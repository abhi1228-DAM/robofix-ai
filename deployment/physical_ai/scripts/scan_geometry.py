"""Pure geometry helpers for the RoboFix single-robot LiDAR self-filter."""
from __future__ import annotations

import math


def endpoint_in_robot_footprint(
    distance: float,
    angle: float,
    *,
    lidar_x: float = 0.801,
    lidar_y: float = 0.0,
    footprint_half_length: float = 1.01,
    footprint_half_width: float = 0.925,
) -> bool:
    """Return true when a LiDAR endpoint falls inside the robot footprint.

    The angle is measured in the LiDAR frame. The defaults use the measured
    chassis-to-LiDAR offset and the actual chassis-plus-wheel envelope from
    the active Gazebo SDF.
    """
    if not math.isfinite(distance) or distance <= 0.0:
        return False
    if not math.isfinite(angle):
        return False
    x = lidar_x + distance * math.cos(angle)
    y = lidar_y + distance * math.sin(angle)
    return (
        -footprint_half_length <= x <= footprint_half_length
        and -footprint_half_width <= y <= footprint_half_width
    )
