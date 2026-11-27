"""Batches opted-in user-submitted recipes and retriggers training when the
threshold is hit (spec §9). Runs as a background task from the recipes
router; not a standalone server process, though it could be adapted into
one (e.g. a periodic job) without changing its core logic.
"""
from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import f1_score
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.ml.feature_schema import NUTRIENT_FEATURES, SUITABILITY_LABELS
from app.ml.model import SuitabilityClassifier
from app.models.models import Recipe, RecipeSubmission, RecipeSubmissionStatus, RetrainBatch

logger = logging.getLogger("charm.retrain")
settings = get_settings()

MODEL_DIR = Path(__file__).resolve().parents[1] / "ml"
MODEL_PATH = MODEL_DIR / "suitability_model.pt"
SCALER_PATH = MODEL_DIR / "suitability_scaler.json"
PREVIOUS_CHECKPOINT_PATH = MODEL_DIR / "suitability_model.previous.pt"

# A retrained model must not regress held-out macro-F1 by more than this
# before it's allowed to replace the live checkpoint.
MAX_ACCEPTABLE_F1_REGRESSION = 0.05


def maybe_trigger_retrain(db: Session) -> RetrainBatch | None:
    """Called after each opted-in, validated submission. Batches rather than
    retraining per-submission (spec §9) — only fires once the threshold of
    unbatched, opted-in, valid submissions is reached."""
    pending = (
        db.query(RecipeSubmission)
        .filter(
            RecipeSubmission.status == RecipeSubmissionStatus.valid,
            RecipeSubmission.opted_in_to_sharing.is_(True),
            RecipeSubmission.retrain_batch_id.is_(None),
        )
        .all()
    )
    if len(pending) < settings.RETRAIN_BATCH_THRESHOLD:
        return None

    batch = RetrainBatch(recipe_count=len(pending), status="running")
    db.add(batch)
    db.flush()
    for sub in pending:
        sub.retrain_batch_id = batch.id
    db.commit()

    run_retrain_batch(db, batch.id, [s.recipe_id for s in pending])
    return batch


def run_retrain_batch(db: Session, batch_id: int, new_recipe_ids: list[str]) -> None:
    """Retrain on curated + newly opted-in recipes, sanity-check against a
    held-out split, and hot-swap the checkpoint only if it doesn't regress.
    The previous checkpoint is always kept so a rollback is a file copy."""
    batch = db.get(RetrainBatch, batch_id)
    try:
        recipes = db.query(Recipe).filter(
            (Recipe.is_curated.is_(True)) | (Recipe.recipe_id.in_(new_recipe_ids))
        ).all()
        X = np.array([[getattr(r, f) for f in NUTRIENT_FEATURES] for r in recipes], dtype=np.float32)
        y = np.array([[getattr(r, l) for l in SUITABILITY_LABELS] for r in recipes], dtype=np.float32)

        rng = np.random.default_rng(42)
        idx = rng.permutation(len(X))
        split = int(len(X) * 0.8)
        train_idx, test_idx = idx[:split], idx[split:]

        mean, std = X[train_idx].mean(axis=0), X[train_idx].std(axis=0)
        std[std == 0] = 1.0
        X_train = (X[train_idx] - mean) / std
        X_test = (X[test_idx] - mean) / std

        candidate_model = SuitabilityClassifier()
        optimizer = torch.optim.Adam(candidate_model.parameters(), lr=1e-3, weight_decay=1e-4)
        criterion = torch.nn.BCEWithLogitsLoss()
        X_train_t, y_train_t = torch.from_numpy(X_train), torch.from_numpy(y[train_idx])
        for _ in range(150):
            optimizer.zero_grad()
            loss = criterion(candidate_model(X_train_t), y_train_t)
            loss.backward()
            optimizer.step()

        candidate_model.eval()
        with torch.no_grad():
            probs = torch.sigmoid(candidate_model(torch.from_numpy(X_test))).numpy()
        candidate_f1 = f1_score(y[test_idx], (probs >= 0.5).astype(float), average="macro", zero_division=0)

        # Compare against the currently deployed checkpoint on the same split.
        deployed_f1 = _score_deployed_checkpoint(X[test_idx], y[test_idx])

        if deployed_f1 is not None and candidate_f1 < deployed_f1 - MAX_ACCEPTABLE_F1_REGRESSION:
            batch.status = "rolled_back"
            batch.held_out_metrics = {"candidate_macro_f1": candidate_f1, "deployed_macro_f1": deployed_f1}
            logger.warning(
                "retrain_rejected batch_id=%s candidate_f1=%.3f deployed_f1=%.3f",
                batch_id, candidate_f1, deployed_f1,
            )
        else:
            if MODEL_PATH.exists():
                shutil.copy(MODEL_PATH, PREVIOUS_CHECKPOINT_PATH)
            torch.save(candidate_model.state_dict(), MODEL_PATH)
            SCALER_PATH.write_text(json.dumps({
                "feature_order": NUTRIENT_FEATURES,
                "label_order": SUITABILITY_LABELS,
                "mean": mean.tolist(),
                "std": std.tolist(),
                "thresholds": {label: 0.5 for label in SUITABILITY_LABELS},
            }, indent=2))
            batch.status = "succeeded"
            batch.checkpoint_path = str(MODEL_PATH)
            batch.held_out_metrics = {"candidate_macro_f1": candidate_f1, "deployed_macro_f1": deployed_f1}
            for sub in db.query(RecipeSubmission).filter(RecipeSubmission.retrain_batch_id == batch_id):
                sub.status = RecipeSubmissionStatus.folded_into_retrain
            logger.info("retrain_succeeded batch_id=%s candidate_f1=%.3f", batch_id, candidate_f1)

        batch.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception:
        batch.status = "rolled_back"
        batch.completed_at = datetime.now(timezone.utc)
        db.commit()
        logger.exception("retrain_failed batch_id=%s", batch_id)


def _score_deployed_checkpoint(X_test: np.ndarray, y_test: np.ndarray) -> float | None:
    if not MODEL_PATH.exists() or not SCALER_PATH.exists():
        return None
    scaler = json.loads(SCALER_PATH.read_text())
    mean, std = np.array(scaler["mean"]), np.array(scaler["std"])
    model = SuitabilityClassifier()
    model.load_state_dict(torch.load(MODEL_PATH, map_location="cpu"))
    model.eval()
    with torch.no_grad():
        probs = torch.sigmoid(model(torch.from_numpy(((X_test * std + mean) - mean) / std).float())).numpy()
    return f1_score(y_test, (probs >= 0.5).astype(float), average="macro", zero_division=0)


def rollback_last_batch() -> bool:
    """Restore the previous checkpoint if it exists. Manual escape hatch."""
    if PREVIOUS_CHECKPOINT_PATH.exists():
        shutil.copy(PREVIOUS_CHECKPOINT_PATH, MODEL_PATH)
        logger.warning("model_rolled_back_manually")
        return True
    return False
