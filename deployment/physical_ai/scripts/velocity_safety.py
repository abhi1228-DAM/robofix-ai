"""Bounded velocity limits shared by the Nav2-to-Gazebo relay and tests."""
from __future__ import annotations
import math

MIN_LINEAR_X_MPS = -0.02
MAX_LINEAR_X_MPS = 0.12
MAX_ANGULAR_Z_RADPS = 0.25


def clamp_nav2_command(linear_x: float, angular_z: float) -> tuple[float, float]:
    """Keep forward motion capped and permit only the smoother's small reverse trim."""
    linear = float(linear_x)
    angular = float(angular_z)
    if not math.isfinite(linear):
        linear = 0.0
    if not math.isfinite(angular):
        angular = 0.0
    return (
        max(MIN_LINEAR_X_MPS, min(MAX_LINEAR_X_MPS, linear)),
        max(-MAX_ANGULAR_Z_RADPS, min(MAX_ANGULAR_Z_RADPS, angular)),
    )
