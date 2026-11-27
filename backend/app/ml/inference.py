"""Loads the trained suitability classifier once per process and exposes a
single predict_suitability() entry point used by the scoring engine (§6).

The scoring engine uses the raw probability, never a thresholded yes/no —
per-label thresholds are for classification reporting only (spec §7).
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

from app.core.config import get_settings
from app.ml.feature_schema import NUTRIENT_FEATURES, SUITABILITY_LABELS
from app.ml.model import SuitabilityClassifier
from app.models.models import Recipe

logger = logging.getLogger("charm.ml")
settings = get_settings()


@dataclass
class SuitabilityPrediction:
    probabilities: dict[str, float]        # label -> raw model probability
    classifications: dict[str, bool]       # label -> thresholded yes/no (reporting only)


class _SuitabilityModelRegistry:
    """Lazily loads and caches the model + scaler; reload() supports hot-swap
    after a background retrain (spec §9) without restarting the process."""

    def __init__(self) -> None:
        self._model: SuitabilityClassifier | None = None
        self._mean: np.ndarray | None = None
        self._std: np.ndarray | None = None
        self._thresholds: dict[str, float] = {}

    def _paths(self) -> tuple[Path, Path]:
        base = Path(__file__).resolve().parents[2]
        return base / settings.ML_MODEL_PATH, base / settings.ML_SCALER_PATH

    def reload(self) -> None:
        model_path, scaler_path = self._paths()
        if not model_path.exists() or not scaler_path.exists():
            logger.warning(
                "Suitability model not found at %s — falling back to a fresh, "
                "untrained model (heuristic 0.5 probabilities) until trained.",
                model_path,
            )
            self._model = SuitabilityClassifier()
            self._model.eval()
            self._mean = np.zeros(len(NUTRIENT_FEATURES), dtype=np.float32)
            self._std = np.ones(len(NUTRIENT_FEATURES), dtype=np.float32)
            self._thresholds = {label: 0.5 for label in SUITABILITY_LABELS}
            return

        scaler = json.loads(scaler_path.read_text())
        self._mean = np.array(scaler["mean"], dtype=np.float32)
        self._std = np.array(scaler["std"], dtype=np.float32)
        self._thresholds = scaler.get("thresholds", {label: 0.5 for label in SUITABILITY_LABELS})

        model = SuitabilityClassifier()
        model.load_state_dict(torch.load(model_path, map_location="cpu"))
        model.eval()
        self._model = model

    def predict(self, feature_vector: np.ndarray) -> SuitabilityPrediction:
        if self._model is None:
            self.reload()
        normalized = (feature_vector - self._mean) / self._std
        with torch.no_grad():
            logits = self._model(torch.from_numpy(normalized.astype(np.float32)).unsqueeze(0))
            probs = torch.sigmoid(logits).squeeze(0).numpy()

        probabilities = {label: float(probs[i]) for i, label in enumerate(SUITABILITY_LABELS)}
        classifications = {
            label: probabilities[label] >= self._thresholds.get(label, 0.5)
            for label in SUITABILITY_LABELS
        }
        return SuitabilityPrediction(probabilities=probabilities, classifications=classifications)


_registry = _SuitabilityModelRegistry()


def reload_model() -> None:
    """Call after a successful retrain to hot-swap the in-memory model."""
    _registry.reload()


def predict_suitability(recipe: Recipe) -> SuitabilityPrediction:
    """Predict suitability probabilities for a single recipe's nutrient
    vector. Works for curated and user-submitted recipes alike — the model
    generalizes to any nutrient vector, no retrain required (spec §9)."""
    vector = np.array([getattr(recipe, f) for f in NUTRIENT_FEATURES], dtype=np.float32)
    return _registry.predict(vector)
