"""Read-only sampling and validation of the single blue robot's LaserScan."""
from __future__ import annotations

from datetime import datetime, timezone
import math
import re
import subprocess

CONTAINER = "autofleet-desktop"
TOPIC = "/model/vehicle_blue/scan"


def _scalar(text: str, name: str) -> float:
    match = re.search(rf"(?m)^{re.escape(name)}:\s*([^\s#]+)\s*$", text)
    if not match:
        raise ValueError(f"LaserScan is missing '{name}'.")
    token = match.group(1).strip().strip("'").strip('"')
    aliases = {".inf": math.inf, ".nan": math.nan, "-.inf": -math.inf}
    value = aliases.get(token.lower())
    if value is None:
        try:
            value = float(token)
        except ValueError as exc:
            raise ValueError(f"LaserScan field '{name}' is not numeric.") from exc
    if not math.isfinite(value):
        raise ValueError(f"LaserScan field '{name}' must be finite.")
    return value


def parse_laser_scan_yaml(output: str) -> dict:
    """Parse the ROS 2 YAML echo for a LaserScan without adding YAML dependencies."""
    if not isinstance(output, str) or not output.strip():
        raise ValueError("LaserScan output is empty.")
    frame_match = re.search(r"(?m)^\s*frame_id:\s*([^\s#]+)\s*$", output)
    if not frame_match:
        raise ValueError("LaserScan header is missing frame_id.")
    frame_id = frame_match.group(1).strip().strip("'").strip('"')
    if not frame_id:
        raise ValueError("LaserScan frame_id is empty.")

    angle_min = _scalar(output, "angle_min")
    angle_max = _scalar(output, "angle_max")
    angle_increment = _scalar(output, "angle_increment")
    range_min = _scalar(output, "range_min")
    range_max = _scalar(output, "range_max")
    if angle_increment <= 0 or angle_max <= angle_min:
        raise ValueError("LaserScan angular bounds or increment are invalid.")
    if range_min < 0 or range_max <= range_min:
        raise ValueError("LaserScan range bounds are invalid.")

    ranges_match = re.search(
        r"(?ms)^ranges:\s*\n(?P<items>(?:[ \t]*-[ \t]*[^\n]*\n?)+)",
        output,
    )
    if not ranges_match:
        raise ValueError("LaserScan ranges array is missing or empty.")
    tokens = re.findall(r"(?m)^[ \t]*-[ \t]*([^\s#]+)", ranges_match.group("items"))
    if not 1 <= len(tokens) <= 1440:
        raise ValueError("LaserScan sample count is outside the supported 1–1440 range.")

    ranges = []
    for token in tokens:
        token = token.strip().lower()
        aliases = {".inf": math.inf, "inf": math.inf, ".nan": math.nan, "nan": math.nan, "-.inf": -math.inf, "-inf": -math.inf}
        try:
            ranges.append(aliases[token] if token in aliases else float(token))
        except ValueError as exc:
            raise ValueError("LaserScan contains a non-numeric range sample.") from exc

    points = []
    valid_ranges = []
    front_ranges = []
    for index, distance in enumerate(ranges):
        if not math.isfinite(distance) or distance < range_min or distance > range_max:
            continue
        angle = angle_min + index * angle_increment
        if not math.isfinite(angle):
            continue
        valid_ranges.append(distance)
        if abs(math.atan2(math.sin(angle), math.cos(angle))) <= 0.15:
            front_ranges.append(distance)
        points.append([round(distance * math.cos(angle), 4), round(distance * math.sin(angle), 4)])

    return {
        "status": "LIVE",
        "topic": TOPIC,
        "frame_id": frame_id,
        "sample_count": len(ranges),
        "valid_points": len(points),
        "range_min_m": round(range_min, 4),
        "range_max_m": round(range_max, 4),
        "min_range_m": round(min(valid_ranges), 4) if valid_ranges else None,
        "front_min_range_m": round(min(front_ranges), 4) if front_ranges else None,
        "points": points,
        "sampled_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "explanation": "Points are computed from the current Gazebo LaserScan ranges; missing or infinite returns are omitted.",
    }


def collect_live_lidar() -> dict:
    """Collect one current LaserScan from the fixed simulation container/topic."""
    command = [
        "docker", "exec", "--user", "ubuntu", CONTAINER,
        "bash", "-lc",
        f"source /opt/ros/humble/setup.bash && timeout 4s ros2 topic echo --once --full-length {TOPIC}",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=6, check=False)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or f"exit code {result.returncode}").strip()
            return {"status": "UNAVAILABLE", "topic": TOPIC, "error": detail[-700:]}
        try:
            return parse_laser_scan_yaml(result.stdout)
        except ValueError as exc:
            return {"status": "INVALID", "topic": TOPIC, "error": str(exc)}
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as exc:
        return {"status": "UNAVAILABLE", "topic": TOPIC, "error": f"{type(exc).__name__}: {exc}"}
