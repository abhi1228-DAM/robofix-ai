"""Read-only ROS 2 odometry sampling for RoboFix's digital twin."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import math
import re
import subprocess

CONTAINER = "autofleet-desktop"
TOPICS = {
    "blue": "/model/vehicle_blue/odometry",
    "green": "/model/vehicle_green/odometry",
}
_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"


def _section(text: str, name: str, indent: int, stop_names: tuple[str, ...] = ()) -> str:
    """Return a YAML indentation-delimited section."""
    prefix = " " * indent
    start = re.search(rf"(?m)^{re.escape(prefix)}{re.escape(name)}:\s*$", text)
    if not start:
        raise ValueError(f"Odometry message is missing '{name}'.")
    body_start = start.end()
    if body_start < len(text) and text[body_start] == "\n":
        body_start += 1
    if stop_names:
        alternatives = "|".join(re.escape(item) for item in stop_names)
        end = re.search(rf"(?m)^{re.escape(prefix)}(?:{alternatives}):\s*$", text[body_start:])
        if end:
            return text[body_start:body_start + end.start()]
    return text[body_start:]


def _number(block: str, field: str) -> float:
    match = re.search(rf"(?m)^\s+{re.escape(field)}:\s*({_NUMBER})\s*$", block)
    if not match:
        raise ValueError(f"Odometry message is missing numeric field '{field}'.")
    value = float(match.group(1))
    if not math.isfinite(value):
        raise ValueError(f"Odometry field '{field}' is not finite.")
    return value


def parse_odometry_message(text: str) -> dict:
    """Parse the position, yaw and planar velocities from nav_msgs/Odometry."""
    pose = _section(text, "pose", 2, ("covariance",))
    position = _section(pose, "position", 4, ("orientation",))
    orientation = _section(pose, "orientation", 4, ("covariance",))

    twist = _section(text, "twist", 2, ("covariance",))
    linear = _section(twist, "linear", 4, ("angular",))
    angular = _section(twist, "angular", 4, ("covariance",))

    x = _number(position, "x")
    y = _number(position, "y")
    qx = _number(orientation, "x")
    qy = _number(orientation, "y")
    qz = _number(orientation, "z")
    qw = _number(orientation, "w")
    linear_x = _number(linear, "x")
    angular_z = _number(angular, "z")

    norm = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
    if norm <= 1e-12:
        raise ValueError("Odometry orientation quaternion has zero magnitude.")
    qx, qy, qz, qw = qx / norm, qy / norm, qz / norm, qw / norm
    yaw = math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))

    # These are display classifications, not safety limits or fault thresholds.
    motion_threshold = 0.02
    if abs(linear_x) < motion_threshold and abs(angular_z) < motion_threshold:
        motion_state = "STATIONARY"
        explanation = "Measured forward and angular velocities are both close to zero."
    elif abs(angular_z) >= motion_threshold and abs(linear_x) < motion_threshold:
        motion_state = "TURNING"
        explanation = "Measured angular velocity indicates rotation with little forward motion."
    elif abs(angular_z) >= motion_threshold:
        motion_state = "MOVING_AND_TURNING"
        explanation = "Measured forward and angular velocities indicate translation and rotation."
    else:
        motion_state = "MOVING"
        explanation = "Measured forward velocity indicates translation; angular velocity is small."

    return {
        "status": "LIVE",
        "position_x_m": x,
        "position_y_m": y,
        "yaw_rad": yaw,
        "linear_x_mps": linear_x,
        "angular_z_radps": angular_z,
        "motion_state": motion_state,
        "motion_explanation": explanation,
        "classification_threshold": motion_threshold,
    }


def _sample_one(topic: str) -> dict:
    command = [
        "docker", "exec", "--user", "ubuntu", CONTAINER,
        "bash", "-lc",
        "source /opt/ros/humble/setup.bash && timeout 3s ros2 topic echo --once " + topic,
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=5, check=False)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or f"exit code {result.returncode}").strip()
            return {"status": "UNAVAILABLE", "error": detail[-700:]}
        parsed = parse_odometry_message(result.stdout)
        parsed["sampled_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return parsed
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError, ValueError) as exc:
        return {"status": "UNAVAILABLE", "error": f"{type(exc).__name__}: {exc}"}


def collect_live_odometry() -> dict:
    """Collect one current sample from each vehicle concurrently; read-only."""
    with ThreadPoolExecutor(max_workers=2) as pool:
        blue_future = pool.submit(_sample_one, TOPICS["blue"])
        green_future = pool.submit(_sample_one, TOPICS["green"])
        blue = blue_future.result()
        green = green_future.result()
    return {
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "blue": blue,
        "green": green,
        "perception": {
            "available": False,
            "explanation": "The inspected ROS topic list did not include camera or LiDAR sensor topics; object detection is not active.",
        },
        "display_scale": 2.0,
        "display_note": "Separate visual lanes are used because the inspected frame IDs are vehicle-specific odom frames; X/Y readouts remain each vehicle local odometry coordinates.",
    }
