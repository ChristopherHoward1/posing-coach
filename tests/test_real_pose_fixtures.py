"""Smoke tests for pose estimation on personal real-world fixtures."""

from pathlib import Path

import pytest

from pose_estimation import estimate_pose

FIXTURES = Path(__file__).parent / "fixtures"
LANDMARK_SCHEMA = {"name", "x", "y", "z", "visibility"}
POSE_STEMS = (
    "back_double_bicep",
    "front_double_bicep",
    "front_relaxed",
    "rear_lat_spread",
    "right_side_chest",
    "right_side_tricep",
)


def _assert_structured_landmarks(landmarks: list[dict]) -> None:
    assert len(landmarks) == 33
    for landmark in landmarks:
        assert set(landmark) == LANDMARK_SCHEMA
        assert isinstance(landmark["name"], str)
        for field in ("x", "y", "z", "visibility"):
            assert isinstance(landmark[field], (float, int))


@pytest.mark.parametrize("pose_stem", POSE_STEMS)
def test_estimate_pose_on_real_pose_fixture(pose_stem: str) -> None:
    pose_name = " ".join(pose_stem.split("_"))
    image_path = FIXTURES / "personal" / f"{pose_stem}.jpeg"
    if not image_path.exists():
        pytest.skip(f"personal fixture is absent for {pose_name}")

    landmarks = estimate_pose(str(image_path))

    _assert_structured_landmarks(landmarks)
