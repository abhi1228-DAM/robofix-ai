"""Case classification and bounded, explicitly approved Gazebo tests.

Only fixed allow-listed ROS topics and a fixed low-speed, short-duration test
are supported. User-entered case text is never interpreted as a shell command.
"""
from __future__ import annotations

from datetime import datetime, timezone
import math
import re
import subprocess
import time
from typing import Callable

from live_odometry import collect_live_odometry

CONTAINER = "autofleet-desktop"
COMMAND_TOPICS = {
    "blue": "/model/vehicle_blue/cmd_vel",
}
ODOMETRY_TOPICS = {
    "blue": "/model/vehicle_blue/odometry",
}
TEST_SPEED_MPS = 0.05
TEST_PUBLISH_HZ = 5
TEST_MESSAGE_COUNT = 10  # approximately two seconds at 5 Hz
MIN_VERIFIED_DISPLACEMENT_M = 0.01


def classify_case(description: str) -> dict:
    """Classify common robotics cases without executing or trusting user text."""
    text = (description or "").strip().lower()
    vehicle = "green" if re.search(r"\b(green|vehicle_green)\b", text) else (
        "blue" if re.search(r"\b(blue|vehicle_blue)\b", text) else None
    )
    if not text:
        return {"kind": "EMPTY", "label": "Describe a robotics case", "vehicle": vehicle}

    no_motion_terms = (
        "not moving", "does not move", "doesn't move", "won't move",
        "wont move", "cannot move", "can't move", "stationary",
        "stuck", "no motion", "not responding", "not driving",
    )
    if any(term in text for term in no_motion_terms):
        return {
            "kind": "NO_MOTION",
            "label": "Robot movement not observed",
            "vehicle": vehicle,
            "action": "BOUNDED_GAZEBO_MOTION_TEST",
        }

    mission_terms = (
        "transport", "deliver", "delivery", "material transfer",
        "loading station", "drop-off", "drop off", "warehouse",
        "waypoint", "industrial mission", "move to", "navigate to",
        "go to the station", "work order",
    )
    if any(term in text for term in mission_terms):
        return {
            "kind": "INDUSTRIAL_MISSION",
            "label": "Industrial waypoint mission",
            "vehicle": vehicle,
            "action": "APPROVED_CLEAR_LANE_WAYPOINT",
        }
    if any(term in text for term in ("camera", "lidar", "laser scan", "object detection", "perception")):
        return {"kind": "PERCEPTION", "label": "Perception / sensor availability", "vehicle": vehicle}
    if any(term in text for term in ("frequency", "message rate", "low rate", "slow odometry", "telemetry", "hz")):
        return {"kind": "TELEMETRY", "label": "Telemetry / publication frequency", "vehicle": vehicle}
    if any(term in text for term in ("missing topic", "topic missing", "missing node", "node missing", "bridge", "ros graph", "resource")):
        return {"kind": "RESOURCE_DISCOVERY", "label": "ROS 2 resource / bridge discovery", "vehicle": vehicle}
    return {"kind": "GENERAL", "label": "General robotics investigation", "vehicle": vehicle}


def displacement_m(before: dict | None, after: dict | None) -> float | None:
    """Return planar displacement between two valid odometry samples."""
    if not before or not after:
        return None
    fields = ("position_x_m", "position_y_m")
    try:
        values = [before[k] for k in fields] + [after[k] for k in fields]
        if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in values):
            return None
        return math.hypot(after[fields[0]] - before[fields[0]], after[fields[1]] - before[fields[1]])
    except (KeyError, TypeError):
        return None


def _run_in_simulation(script: str, timeout: float = 7.0) -> dict:
    """Run a fixed internally constructed command inside the named simulation container."""
    full_script = "source /opt/ros/humble/setup.bash && " + script
    try:
        result = subprocess.run(
            ["docker", "exec", "--user", "ubuntu", CONTAINER, "bash", "-lc", full_script],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return {
            "returncode": result.returncode,
            "stdout": (result.stdout or "")[-2500:],
            "stderr": (result.stderr or "")[-2500:],
        }
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as exc:
        return {"returncode": -1, "stdout": "", "stderr": f"{type(exc).__name__}: {exc}"}


def _step(callback: Callable[[str], None] | None, message: str) -> None:
    if callback:
        callback(message)


def run_safe_motion_test(vehicle: str, on_step: Callable[[str], None] | None = None) -> dict:
    """Run one bounded low-speed test only after verifying the local Gazebo bridge.

    The target is selected from a fixed allow-list. It sends ten 0.05 m/s
    forward messages at 5 Hz, then attempts a zero-velocity command in a
    finally block. It never accepts a user-provided command or topic string.
    """
    if vehicle not in COMMAND_TOPICS:
        return {"status": "REFUSED", "explanation": "This RoboFix simulation is configured for one blue robot only."}

    topic = COMMAND_TOPICS[vehicle]
    _step(on_step, "Checking for a live ROS 2 odometry publisher from the Gazebo bridge.")
    odom_info = _run_in_simulation(f"ros2 topic info -v {ODOMETRY_TOPICS[vehicle]}")
    publisher = re.search(r"Publisher count:\s*(\d+)", odom_info["stdout"] + odom_info["stderr"])
    if odom_info["returncode"] != 0 or not publisher or int(publisher.group(1)) < 1:
        return {
            "status": "REFUSED",
            "explanation": "A live ROS 2 odometry publisher from the Gazebo bridge was not confirmed. No movement command was sent.",
            "bridge_check": odom_info,
        }

    _step(on_step, "Checking that the Gazebo server process is present.")
    gazebo = _run_in_simulation("ps -ef | grep -E '[i]gn gazebo'")
    if gazebo["returncode"] != 0 or "ign gazebo" not in gazebo["stdout"]:
        return {
            "status": "REFUSED",
            "explanation": "A running Ignition Gazebo process was not confirmed. No movement command was sent.",
            "gazebo_check": gazebo,
        }

    _step(on_step, f"Checking the subscriber connection for {topic}.")
    topic_info = _run_in_simulation(f"ros2 topic info -v {topic}")
    subscription = re.search(r"Subscription count:\s*(\d+)", topic_info["stdout"] + topic_info["stderr"])
    if topic_info["returncode"] != 0 or not subscription or int(subscription.group(1)) < 1:
        return {
            "status": "REFUSED",
            "explanation": "No Gazebo-side subscriber was confirmed for the selected command topic. No movement command was sent.",
            "topic_check": topic_info,
        }

    _step(on_step, "Collecting the selected robot's starting odometry.")
    before_snapshot = collect_live_odometry()
    before = before_snapshot.get(vehicle, {})
    if before.get("status") != "LIVE":
        return {
            "status": "REFUSED",
            "explanation": "A fresh starting odometry sample was unavailable. No movement command was sent.",
            "before": before,
        }
    if before.get("motion_state") != "STATIONARY":
        return {
            "status": "REFUSED",
            "explanation": "The selected vehicle is not classified as stationary. The bounded motion test was not started.",
            "before": before,
        }

    publish_script = (
        f'ros2 topic pub --rate {TEST_PUBLISH_HZ} --times {TEST_MESSAGE_COUNT} '
        f'{topic} geometry_msgs/msg/Twist '
        '"{linear: {x: 0.05}, angular: {z: 0.0}}"'
    )
    stop_script = (
        f'ros2 topic pub --once {topic} geometry_msgs/msg/Twist '
        '"{linear: {x: 0.0}, angular: {z: 0.0}}"'
    )

    publish_result = None
    stop_result = None
    _step(on_step, "Gazebo and bridge checks passed. Sending a fixed 0.05 m/s command for approximately two seconds.")
    try:
        publish_result = _run_in_simulation(publish_script, timeout=8.0)
    finally:
        _step(on_step, "Sending a zero-velocity command to stop the selected simulated vehicle.")
        stop_result = _run_in_simulation(stop_script, timeout=5.0)

    _step(on_step, "Collecting fresh odometry after the stop command.")
    time.sleep(0.35)
    after_snapshot = collect_live_odometry()
    after = after_snapshot.get(vehicle, {})
    distance = displacement_m(before, after) if after.get("status") == "LIVE" else None

    if stop_result is None or stop_result["returncode"] != 0:
        status = "STOP_NOT_CONFIRMED"
        explanation = "The zero-velocity stop command could not be confirmed. Inspect the simulation before any further test."
    elif publish_result is None or publish_result["returncode"] != 0:
        status = "COMMAND_FAILED"
        explanation = "The bounded velocity publication did not complete successfully; the stop command was attempted."
    elif distance is None:
        status = "INCONCLUSIVE"
        explanation = "The command and stop were published, but fresh before/after odometry could not be compared."
    elif distance >= MIN_VERIFIED_DISPLACEMENT_M:
        status = "MOVEMENT_VERIFIED"
        explanation = (
            f"Gazebo movement was observed: the {vehicle} vehicle's local odometry position changed by "
            f"{distance:.3f} m during the bounded test. The zero-velocity command was then published."
        )
    else:
        status = "NO_DISPLACEMENT_OBSERVED"
        explanation = (
            f"The command and stop were published, but measured displacement was only {distance:.3f} m. "
            "This test did not verify movement; inspect the plugin, bridge and simulation state."
        )

    return {
        "status": status,
        "vehicle": vehicle,
        "command_topic": topic,
        "test_speed_mps": TEST_SPEED_MPS,
        "publish_rate_hz": TEST_PUBLISH_HZ,
        "publish_count": TEST_MESSAGE_COUNT,
        "nominal_duration_seconds": TEST_MESSAGE_COUNT / TEST_PUBLISH_HZ,
        "before": before,
        "after": after,
        "displacement_m": distance,
        "publish_result": publish_result,
        "stop_result": stop_result,
        "verified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "explanation": explanation,
        "safety_scope": "Fixed low-speed command to the verified Gazebo simulation container only; no arbitrary commands and no physical-hardware target.",
    }


def explain_vehicle_state(state: dict | None) -> str:
    """Produce a factual plain-language explanation from one odometry sample."""
    if not state or state.get("status") != "LIVE":
        detail = (state or {}).get("error")
        return "No current odometry sample is available; RoboFix cannot infer the robot's motion." + (
            f" Collection detail: {detail}" if detail else ""
        )

    motion = state.get("motion_state", "UNKNOWN")
    vx = state.get("linear_x_mps")
    wz = state.get("angular_z_radps")
    x = state.get("position_x_m")
    y = state.get("position_y_m")
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (vx, wz, x, y)):
        return "The odometry sample is marked LIVE, but required numeric fields are invalid; motion is inconclusive."

    if motion == "STATIONARY":
        interpretation = "Measured forward and angular velocities are both below the display classification threshold; no movement is currently observed."
    elif motion == "TURNING":
        interpretation = "Measured angular velocity indicates the robot is turning with little forward motion."
    elif motion == "MOVING_AND_TURNING":
        interpretation = "Measured forward and angular velocities indicate translation and rotation."
    elif motion == "MOVING":
        interpretation = "Measured forward velocity indicates translation, with little angular motion."
    else:
        interpretation = "The motion state is not recognized; no stronger conclusion is made."

    return (
        f"ROS 2 odometry is live. Local pose: X={x:.3f} m, Y={y:.3f} m. "
        f"Measured Vx={vx:.3f} m/s and ωz={wz:.3f} rad/s. {interpretation}"
    )
