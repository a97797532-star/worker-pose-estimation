"""Pose adapter contract shared by recorded and live sources."""

from abc import ABC, abstractmethod

import numpy as np
from numpy.typing import NDArray

from src.models.types import PoseResult


class PoseEstimator(ABC):
    """Convert model-specific predictions to shared pose results."""

    @abstractmethod
    def predict(
        self, frame: NDArray[np.uint8], *, timestamp: float
    ) -> list[PoseResult]:
        """Predict from one BGR frame with a source-relative timestamp in seconds."""
