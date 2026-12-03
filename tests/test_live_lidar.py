import math
import pytest

from live_lidar import parse_laser_scan_yaml


def sample_scan(ranges="- .inf\n- 2.0\n- 3.0\n- .nan\n"):
    return f'''header:
  stamp:
    sec: 10
    nanosec: 0
  frame_id: vehicle_blue/lidar_link
angle_min: -1.0471975
angle_max: 0.52359875
angle_increment: 0.52359875
range_min: 0.15
range_max: 10.0
ranges:
{ranges}intensities: []
'''


def test_parses_real_scan_fields_and_builds_only_finite_points():
    result = parse_laser_scan_yaml(sample_scan())
    assert result["status"] == "LIVE"
    assert result["frame_id"] == "vehicle_blue/lidar_link"
    assert result["sample_count"] == 4
    assert result["valid_points"] == 2
    assert result["min_range_m"] == 2.0
    assert result["front_min_range_m"] == 3.0
    assert all(math.isfinite(value) for point in result["points"] for value in point)


def test_rejects_missing_frame_id():
    with pytest.raises(ValueError, match="frame_id"):
        parse_laser_scan_yaml("angle_min: 0\nangle_max: 1\nangle_increment: 1\nrange_min: 0.1\nrange_max: 5\nranges:\n- 1.0\n")


def test_rejects_invalid_angular_increment():
    text = sample_scan().replace("angle_increment: 0.52359875", "angle_increment: 0")
    with pytest.raises(ValueError, match="angular bounds"):
        parse_laser_scan_yaml(text)


def test_rejects_truncated_ros_echo_array():
    with pytest.raises(ValueError, match="non-numeric"):
        parse_laser_scan_yaml(sample_scan("- 1.0\n- '...'\n"))


def test_rejects_non_finite_scalar_range_limits():
    text = sample_scan().replace("range_max: 10.0", "range_max: .inf")
    with pytest.raises(ValueError, match="finite"):
        parse_laser_scan_yaml(text)
