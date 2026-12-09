"""Shared outputs in original-frame pixel coordinates."""

from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import NDArray

COCO_KEYPOINTS = (
    "nose", "left_eye", "right_eye", "left_ear", "right_ear",
    "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
    "left_wrist", "right_wrist", "left_hip", "right_hip",
    "left_knee", "right_knee", "left_ankle", "right_ankle",
)


@dataclass(frozen=True, eq=False)
class PoseResult:
    """One person's pose. NaN pairs and score 0 represent missing joints."""

    bbox: tuple[float, float, float, float]
    keypoints: NDArray[np.floating]
    keypoint_scores: NDArray[np.floating]
    detection_score: float | None
    timestamp: float
    model_name: str

    def __post_init__(self) -> None:
        if len(self.bbox) != 4 or not all(isfinite(v) for v in self.bbox):
            raise ValueError("bbox must contain four finite xyxy coordinates")
        x1, y1, x2, y2 = self.bbox
        if x1 < 0 or y1 < 0 or x2 <= x1 or y2 <= y1:
            raise ValueError("bbox must have a nonnegative origin and positive area")

        count = len(COCO_KEYPOINTS)
        if self.keypoints.shape != (count, 2):
            raise ValueError(f"keypoints must have shape ({count}, 2)")
        if self.keypoint_scores.shape != (count,):
            raise ValueError(f"keypoint_scores must have shape ({count},)")

        missing = np.isnan(self.keypoints).all(axis=1)
        valid = np.isfinite(self.keypoints).all(axis=1)
        if not (valid | missing).all():
            raise ValueError("Each keypoint must be finite or a NaN pair")
        if not ((0 <= self.keypoint_scores) & (self.keypoint_scores <= 1)).all():
            raise ValueError("keypoint_scores must be within [0, 1]")
        if (self.keypoint_scores[missing] != 0).any():
            raise ValueError("Missing keypoints must have score 0")

        if self.detection_score is not None and not 0 <= self.detection_score <= 1:
            raise ValueError("detection_score must be None or within [0, 1]")
        if not isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("timestamp must be a finite, nonnegative offset in seconds")
        if not self.model_name.strip():
            raise ValueError("model_name must be nonempty")
