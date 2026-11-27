"""Model architecture for the health-suitability multi-label classifier.

Deliberately small (spec §7): the dataset is ~300 rows, so a couple of
hidden layers with dropout is appropriate — a deep network would overfit.
"""
import torch
from torch import nn

from app.ml.feature_schema import NUTRIENT_FEATURES, SUITABILITY_LABELS

HIDDEN_DIM_1 = 32
HIDDEN_DIM_2 = 16
DROPOUT_P = 0.3


class SuitabilityClassifier(nn.Module):
    """16 nutrient features -> 9 independent suitability probabilities."""

    def __init__(
        self,
        n_features: int = len(NUTRIENT_FEATURES),
        n_labels: int = len(SUITABILITY_LABELS),
    ) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, HIDDEN_DIM_1),
            nn.ReLU(),
            nn.Dropout(DROPOUT_P),
            nn.Linear(HIDDEN_DIM_1, HIDDEN_DIM_2),
            nn.ReLU(),
            nn.Dropout(DROPOUT_P),
            nn.Linear(HIDDEN_DIM_2, n_labels),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Returns raw logits — apply sigmoid separately for probabilities."""
        return self.net(x)
