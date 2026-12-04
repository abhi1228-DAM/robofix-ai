"""Bounded Nav2 relay velocity policy tests."""
import math

from deployment.physical_ai.scripts.velocity_safety import clamp_nav2_command


def test_allows_only_small_reverse_trim_needed_by_nav2():
    assert clamp_nav2_command(-0.012, 0.0) == (-0.012, 0.0)
    assert clamp_nav2_command(-0.2, 0.0) == (-0.02, 0.0)


def test_caps_forward_and_turning_speeds():
    assert clamp_nav2_command(0.5, 0.8) == (0.12, 0.25)
    assert clamp_nav2_command(-0.5, -0.8) == (-0.02, -0.25)


def test_non_finite_commands_are_replaced_by_zero():
    assert clamp_nav2_command(math.nan, math.inf) == (0.0, 0.0)
