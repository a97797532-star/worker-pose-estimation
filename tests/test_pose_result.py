from dataclasses import replace

import numpy as np
import pytest

from src.models.types import COCO_KEYPOINTS, PoseResult


@pytest.fixture
def pose() -> PoseResult:
    return PoseResult(
        bbox=(0, 0, 20, 40),
        keypoints=np.full((len(COCO_KEYPOINTS), 2), 12.0),
        keypoint_scores=np.full(len(COCO_KEYPOINTS), 0.8),
        detection_score=0.9,
        timestamp=1.25,
        model_name="synthetic",
    )


def test_pose_result_accepts_coco_layout(pose: PoseResult) -> None:
    assert pose.keypoints.shape == (17, 2)
    assert pose.keypoint_scores.shape == (17,)
    assert pose.bbox == (0, 0, 20, 40)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("bbox", (20, 0, 10, 40)),
        ("bbox", (0, 0, np.inf, 40)),
        ("keypoints", np.zeros((17, 3))),
        ("keypoint_scores", np.zeros((17, 1))),
        ("keypoint_scores", np.full(17, 1.1)),
        ("detection_score", np.nan),
        ("timestamp", -1),
    ],
)
def test_pose_result_rejects_invalid_fields(pose, field, value) -> None:
    with pytest.raises(ValueError, match=field):
        replace(pose, **{field: value})


def test_missing_joint_requires_zero_score(pose: PoseResult) -> None:
    points = pose.keypoints.copy()
    points[0] = np.nan
    with pytest.raises(ValueError, match="Missing keypoints"):
        replace(pose, keypoints=points)
    scores = pose.keypoint_scores.copy()
    scores[0] = 0
    assert np.isnan(replace(pose, keypoints=points, keypoint_scores=scores).keypoints[0]).all()
