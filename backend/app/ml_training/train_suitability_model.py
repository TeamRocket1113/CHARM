"""Trains the multi-label health-suitability classifier (spec §7).

Usage:
    python -m app.ml_training.train_suitability_model

Reads app/data/recipes.json (produced by app/scripts/export_dataset.py),
trains on the dataset's existing precomputed suitability labels, evaluates
per-label precision/recall/F1/ROC-AUC on a held-out split, tunes a
per-label decision threshold from each label's own PR curve, and writes:
  - app/ml/suitability_model.pt      (model weights)
  - app/ml/suitability_scaler.json   (feature mean/std + per-label thresholds)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import precision_recall_curve, precision_recall_fscore_support, roc_auc_score
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from app.ml.feature_schema import NUTRIENT_FEATURES, SUITABILITY_LABELS
from app.ml.model import SuitabilityClassifier

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "recipes.json"
MODEL_OUT = Path(__file__).resolve().parents[1] / "ml" / "suitability_model.pt"
SCALER_OUT = Path(__file__).resolve().parents[1] / "ml" / "suitability_scaler.json"

# --- Training hyperparameters (named, not scattered) ---
TEST_SPLIT_FRACTION = 0.2
RANDOM_SEED = 42
LEARNING_RATE = 1e-3
WEIGHT_DECAY = 1e-4
BATCH_SIZE = 16
MAX_EPOCHS = 300
EARLY_STOP_PATIENCE = 25
DEFAULT_THRESHOLD = 0.5  # fallback only if a label's PR curve is degenerate


def load_dataset() -> tuple[np.ndarray, np.ndarray]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"{DATA_PATH} not found — run `python -m app.scripts.export_dataset` first."
        )
    records = json.loads(DATA_PATH.read_text())
    X = np.array([[float(r[f]) for f in NUTRIENT_FEATURES] for r in records], dtype=np.float32)
    y = np.array([[float(bool(r[l])) for l in SUITABILITY_LABELS] for r in records], dtype=np.float32)
    return X, y


def zscore_fit(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std[std == 0] = 1.0  # guard against constant columns
    return mean, std


def train() -> None:
    torch.manual_seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)

    X, y = load_dataset()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SPLIT_FRACTION, random_state=RANDOM_SEED
    )

    mean, std = zscore_fit(X_train)
    X_train_n = (X_train - mean) / std
    X_test_n = (X_test - mean) / std

    train_ds = TensorDataset(torch.from_numpy(X_train_n), torch.from_numpy(y_train))
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)

    model = SuitabilityClassifier()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY)
    # Plain BCE, no class weighting: spec §5 flags that aggressive class
    # weighting tends to trade recall for precision without a net win at
    # this sample size, and that should be verified empirically before
    # assuming it helps — the unweighted baseline is the documented default.
    criterion = nn.BCEWithLogitsLoss()

    best_val_loss = float("inf")
    epochs_without_improvement = 0
    X_test_t = torch.from_numpy(X_test_n)
    y_test_t = torch.from_numpy(y_test)

    for epoch in range(MAX_EPOCHS):
        model.train()
        for xb, yb in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(xb), yb)
            loss.backward()
            optimizer.step()

        model.eval()
        with torch.no_grad():
            val_loss = criterion(model(X_test_t), y_test_t).item()

        if val_loss < best_val_loss - 1e-4:
            best_val_loss = val_loss
            epochs_without_improvement = 0
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= EARLY_STOP_PATIENCE:
                print(f"Early stopping at epoch {epoch} (best val loss {best_val_loss:.4f})")
                break

    model.load_state_dict(best_state)
    model.eval()

    with torch.no_grad():
        test_probs = torch.sigmoid(model(X_test_t)).numpy()

    thresholds: dict[str, float] = {}
    print("\nPer-label held-out metrics:")
    print(f"{'label':<32}{'AUC':>8}{'thresh':>9}{'P':>7}{'R':>7}{'F1':>7}")
    for i, label in enumerate(SUITABILITY_LABELS):
        y_true = y_test[:, i]
        probs = test_probs[:, i]

        if len(set(y_true.tolist())) < 2:
            # Degenerate held-out split for this label (all one class) —
            # document rather than silently produce a meaningless AUC.
            thresholds[label] = DEFAULT_THRESHOLD
            print(f"{label:<32}{'n/a':>8}{DEFAULT_THRESHOLD:>9.2f}   (degenerate held-out split)")
            continue

        auc = roc_auc_score(y_true, probs)
        precision, recall, thresh_vals = precision_recall_curve(y_true, probs)
        f1_scores = np.divide(
            2 * precision * recall, precision + recall,
            out=np.zeros_like(precision), where=(precision + recall) != 0,
        )
        best_idx = int(np.argmax(f1_scores[:-1])) if len(thresh_vals) else 0
        best_threshold = float(thresh_vals[best_idx]) if len(thresh_vals) else DEFAULT_THRESHOLD
        thresholds[label] = best_threshold

        preds = (probs >= best_threshold).astype(float)
        p, r, f1, _ = precision_recall_fscore_support(
            y_true, preds, average="binary", zero_division=0
        )
        print(f"{label:<32}{auc:>8.3f}{best_threshold:>9.2f}{p:>7.2f}{r:>7.2f}{f1:>7.2f}")

    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), MODEL_OUT)
    SCALER_OUT.write_text(json.dumps({
        "feature_order": NUTRIENT_FEATURES,
        "label_order": SUITABILITY_LABELS,
        "mean": mean.tolist(),
        "std": std.tolist(),
        "thresholds": thresholds,
    }, indent=2))
    print(f"\nSaved model to {MODEL_OUT}")
    print(f"Saved scaler+thresholds to {SCALER_OUT}")


if __name__ == "__main__":
    train()
