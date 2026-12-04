import math
import pytest
from live_odometry import parse_odometry_message

SAMPLE = """header:
  stamp:
    sec: 17034
    nanosec: 0
  frame_id: vehicle_blue/odom
child_frame_id: vehicle_blue/chassis
pose:
  pose:
    position:
      x: 1.25
      y: -2.5
      z: 0.0
    orientation:
      x: 0.0
      y: 0.0
      z: 0.0
      w: 1.0
  covariance: [0.0]
twist:
  twist:
    linear:
      x: 0.4
      y: 0.0
      z: 0.0
    angular:
      x: 0.0
      y: 0.0
      z: 0.2
  covariance: [0.0]
"""


def test_parse_position_velocity_and_yaw():
    result = parse_odometry_message(SAMPLE)
    assert result["status"] == "LIVE"
    assert result["position_x_m"] == pytest.approx(1.25)
    assert result["position_y_m"] == pytest.approx(-2.5)
    assert result["yaw_rad"] == pytest.approx(0.0)
    assert result["linear_x_mps"] == pytest.approx(0.4)
    assert result["angular_z_radps"] == pytest.approx(0.2)
    assert result["motion_state"] == "MOVING_AND_TURNING"


def test_stationary_classification_is_explicit_heuristic():
    sample = SAMPLE.replace("x: 0.4", "x: 0.0").replace("z: 0.2", "z: 0.0")
    result = parse_odometry_message(sample)
    assert result["motion_state"] == "STATIONARY"
    assert result["classification_threshold"] == pytest.approx(0.02)


def test_quaternion_yaw_is_converted():
    half = math.sqrt(0.5)
    sample = SAMPLE.replace("z: 0.0\n      w: 1.0", f"z: {half}\n      w: {half}")
    result = parse_odometry_message(sample)
    assert result["yaw_rad"] == pytest.approx(math.pi / 2)


def test_incomplete_message_is_rejected():
    with pytest.raises(ValueError):
        parse_odometry_message("pose:\\n  pose:\\n    position:\\n      x: 1.0\\n")


def test_single_robot_display_scale_matches_arena_renderer(monkeypatch):
    import live_odometry

    monkeypatch.setattr(
        live_odometry,
        "_sample_one",
        lambda topic: {
            "status": "LIVE",
            "position_x_m": 1.0,
            "position_y_m": -0.5,
            "yaw_rad": 0.0,
            "linear_x_mps": 0.0,
            "angular_z_radps": 0.0,
            "motion_state": "STATIONARY",
            "motion_explanation": "Test fixture",
        },
    )

    snapshot = live_odometry.collect_live_odometry()
    assert snapshot["display_scale"] == pytest.approx(0.45)
    assert snapshot["blue"]["position_x_m"] == pytest.approx(1.0)
