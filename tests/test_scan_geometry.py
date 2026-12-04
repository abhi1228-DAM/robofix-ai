import math

import pytest

from deployment.physical_ai.scripts.scan_geometry import endpoint_in_robot_footprint


def test_filters_a_return_inside_right_wheel_envelope():
    assert endpoint_in_robot_footprint(0.60, -math.pi / 2) is True


def test_keeps_a_return_outside_cylindrical_wheel_envelope():
    assert endpoint_in_robot_footprint(0.76, -math.pi / 2) is False


def test_keeps_an_external_return_beyond_the_wheel_envelope():
    assert endpoint_in_robot_footprint(0.90, -math.pi / 2) is False


def test_keeps_a_forward_external_obstacle_return():
    assert endpoint_in_robot_footprint(3.34, -math.pi / 6) is False


@pytest.mark.parametrize(
    "distance, angle",
    [
        (float("inf"), 0.0),
        (float("nan"), 0.0),
        (-0.1, 0.0),
        (0.0, 0.0),
        (0.5, float("nan")),
    ],
)
def test_rejects_invalid_scan_endpoints(distance, angle):
    assert endpoint_in_robot_footprint(distance, angle) is False
