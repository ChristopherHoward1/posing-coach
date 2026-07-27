"""Tests for pose estimation."""

from pathlib import Path

import pytest

from pose_estimation import estimate_pose

FIXTURES = Path(__file__).parent / "fixtures"
LANDMARK_SCHEMA = {"name", "x", "y", "z", "visibility"}
COORDINATE_FIELDS = ("x", "y")
LANDMARK_TOLERANCE = 1e-2


def _assert_structured_landmarks(landmarks: list[dict]) -> None:
    assert len(landmarks) == 33
    for landmark in landmarks:
        assert set(landmark) == LANDMARK_SCHEMA
        assert isinstance(landmark["name"], str)
        for field in ("x", "y", "z", "visibility"):
            assert isinstance(landmark[field], (float, int))


def _assert_landmarks_match(
    actual_landmarks: list[dict], expected_landmarks: list[dict]
) -> None:
    _assert_structured_landmarks(actual_landmarks)
    _assert_structured_landmarks(expected_landmarks)

    for actual, expected in zip(actual_landmarks, expected_landmarks, strict=True):
        assert actual["name"] == expected["name"]
        for field in COORDINATE_FIELDS:
            assert abs(actual[field] - expected[field]) < LANDMARK_TOLERANCE


def test_estimate_pose_returns_33_structured_landmarks() -> None:
    image_path = FIXTURES / "test_image.jpeg"

    landmarks = estimate_pose(str(image_path))

    _assert_structured_landmarks(landmarks)


def test_estimate_pose_loads_heic_image() -> None:
    image_path = FIXTURES / "test_image.heic"

    landmarks = estimate_pose(str(image_path))

    _assert_structured_landmarks(landmarks)


def test_estimate_pose_honors_jpeg_exif_orientation() -> None:
    upright_landmarks = estimate_pose(str(FIXTURES / "test_image.jpeg"))
    rotated_landmarks = estimate_pose(str(FIXTURES / "test_image_rotated_exif.jpeg"))

    _assert_landmarks_match(rotated_landmarks, upright_landmarks)


def test_estimate_pose_honors_heic_exif_orientation() -> None:
    upright_landmarks = estimate_pose(str(FIXTURES / "test_image.heic"))
    rotated_landmarks = estimate_pose(str(FIXTURES / "test_image_rotated_exif.heic"))

    _assert_landmarks_match(rotated_landmarks, upright_landmarks)


def test_estimate_pose_raises_value_error_for_corrupt_input() -> None:
    image_path = FIXTURES / "corrupt.bin"

    with pytest.raises(ValueError, match="Could not decode image"):
        estimate_pose(str(image_path))
