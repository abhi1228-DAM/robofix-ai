import math
import pytest

from industrial_mission import (
    MISSION_DISTANCE_M,
    MISSION_SPEED_MPS,
    normalize_angle,
    planar_distance,
    target_from_pose,
    world_xy,
)


def test_target_is_forward_from_current_pose():
    target = target_from_pose(0.0, 0.0, 0.0)
    assert target["x_m"] == pytest.approx(0.75)
    assert target["y_m"] == pytest.approx(0.0)


def test_target_respects_current_heading():
    target = target_from_pose(1.0, 2.0, math.pi / 2)
    assert target["x_m"] == pytest.approx(1.0)
    assert target["y_m"] == pytest.approx(2.75)


def test_target_distance_is_bounded():
    with pytest.raises(ValueError):
        target_from_pose(0, 0, 0, 1.0)
    with pytest.raises(ValueError):
        target_from_pose(0, 0, 0, 0.05)


def test_target_rejects_non_finite_values():
    with pytest.raises(ValueError):
        target_from_pose(float("nan"), 0, 0)


def test_angle_normalization():
    assert normalize_angle(3 * math.pi) == pytest.approx(math.pi)
    assert normalize_angle(-3 * math.pi) == pytest.approx(-math.pi)


def test_blue_local_odometry_maps_to_blue_world_lane():
    assert world_xy("blue", {"position_x_m": 0.2, "position_y_m": 0.1}) == pytest.approx((0.2, 2.1))


def test_green_local_odometry_maps_to_green_world_lane():
    assert world_xy("green", {"position_x_m": 0.2, "position_y_m": -0.1}) == pytest.approx((0.2, -2.1))


def test_invalid_vehicle_is_rejected():
    with pytest.raises(ValueError):
        world_xy("red", {"position_x_m": 0, "position_y_m": 0})


def test_planar_distance():
    assert planar_distance((0, 0), (3, 4)) == pytest.approx(5.0)


def test_mission_limits_are_intentionally_bounded():
    assert MISSION_DISTANCE_M == 0.75
    assert MISSION_SPEED_MPS == 0.05
