"""Bounded industrial-style waypoint mission for the local RoboFix Gazebo demo.

This is a clear-lane demonstration, not a production navigation stack. It uses
only fixed topics in the autofleet-desktop simulation container and requires
operator confirmation in the Streamlit UI before execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import json
import math
import queue
import re
import subprocess
import threading
import time
from typing import Callable

from live_odometry import collect_live_odometry

CONTAINER = "autofleet-desktop"
VEHICLES = {
    "blue": {
        "cmd_topic": "/model/vehicle_blue/cmd_vel",
        "odom_topic": "/model/vehicle_blue/odometry",
        "world_y_offset": 2.0,
    },
    "green": {
        "cmd_topic": "/model/vehicle_green/cmd_vel",
        "odom_topic": "/model/vehicle_green/odometry",
        "world_y_offset": -2.0,
    },
}
MISSION_DISTANCE_M = 0.75
MISSION_SPEED_MPS = 0.05
MISSION_MAX_ANGULAR_RADPS = 0.12
MISSION_MAX_DURATION_S = 32.0
ARRIVAL_TOLERANCE_M = 0.07
MIN_SAFE_SEPARATION_M = 2.5


def normalize_angle(angle: float) -> float:
    """Normalize an angle to [-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


def target_from_pose(x: float, y: float, yaw: float, distance_m: float = MISSION_DISTANCE_M) -> dict:
    """Return a forward waypoint relative to the robot's current local pose."""
    values = (x, y, yaw, distance_m)
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in values):
        raise ValueError("Waypoint inputs must be finite numbers.")
    if not 0.1 <= distance_m <= MISSION_DISTANCE_M:
        raise ValueError(f"Mission distance must be between 0.1 and {MISSION_DISTANCE_M} m.")
    return {
        "x_m": x + distance_m * math.cos(yaw),
        "y_m": y + distance_m * math.sin(yaw),
    }


def world_xy(vehicle: str, state: dict) -> tuple[float, float]:
    """Map vehicle-local odometry into this SDF's known initial world lanes."""
    if vehicle not in VEHICLES:
        raise ValueError("Unknown vehicle.")
    x = state.get("position_x_m")
    y = state.get("position_y_m")
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (x, y)):
        raise ValueError("Vehicle odometry coordinates are unavailable.")
    return float(x), float(y) + VEHICLES[vehicle]["world_y_offset"]


def planar_distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _docker_exec(script: str, timeout: float = 8.0) -> dict:
    """Run a fixed internally constructed read-only preflight command."""
    full = "source /opt/ros/humble/setup.bash && " + script
    try:
        result = subprocess.run(
            ["docker", "exec", "--user", "ubuntu", CONTAINER, "bash", "-lc", full],
            capture_output=True, text=True, timeout=timeout, check=False,
        )
        return {
            "returncode": result.returncode,
            "stdout": (result.stdout or "")[-4000:],
            "stderr": (result.stderr or "")[-2000:],
        }
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as exc:
        return {"returncode": -1, "stdout": "", "stderr": f"{type(exc).__name__}: {exc}"}


def _result(status: str, explanation: str, **details) -> dict:
    return {
        "status": status,
        "explanation": explanation,
        "simulation_container": CONTAINER,
        "verified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "safety_scope": (
            "Fixed 0.05 m/s, 0.75 m maximum forward waypoint mission in the named "
            "Gazebo simulation container only; no arbitrary user commands and no physical hardware."
        ),
        **details,
    }


def _send_stop(vehicle: str) -> dict:
    """Best-effort host-side stop command to the fixed allow-listed topic."""
    topic = VEHICLES[vehicle]["cmd_topic"]
    return _docker_exec(
        f'ros2 topic pub --once {topic} geometry_msgs/msg/Twist '
        '"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"',
        timeout=6.0,
    )


def run_industrial_mission(vehicle: str, on_progress: Callable[[str], None] | None = None) -> dict:
    """Run one operator-approved straight waypoint mission in the local Gazebo demo."""
    def note(message: str) -> None:
        if on_progress:
            on_progress(message)

    if vehicle not in VEHICLES:
        return _result("REFUSED", "Only the configured blue or green simulation vehicle is supported.")

    config = VEHICLES[vehicle]
    note("Preflight 1/5 — confirming the named simulation container is running.")
    container = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", CONTAINER],
        capture_output=True, text=True, timeout=8, check=False,
    )
    if container.returncode != 0 or container.stdout.strip().lower() != "true":
        return _result("REFUSED", "The autofleet-desktop simulation container is not confirmed running; no movement command was sent.", container_check=(container.stdout + container.stderr)[-1500:])

    note("Preflight 2/5 — confirming ROS 2 bridge and Gazebo server.")
    nodes = _docker_exec("ros2 node list --no-daemon")
    if nodes["returncode"] != 0 or "/ros_gz_bridge" not in nodes["stdout"]:
        return _result("REFUSED", "The /ros_gz_bridge node was not confirmed; no movement command was sent.", bridge_check=nodes)
    gazebo = _docker_exec("ps -ef | grep -E '[i]gn gazebo server'")
    if gazebo["returncode"] != 0 or "ign gazebo server" not in gazebo["stdout"]:
        return _result("REFUSED", "The Ignition Gazebo server was not confirmed; no movement command was sent.", gazebo_check=gazebo)

    note("Preflight 3/5 — checking the selected Gazebo command subscriber.")
    topic_info = _docker_exec(f"ros2 topic info -v {config['cmd_topic']}")
    subscription = re.search(r"Subscription count:\s*(\d+)", topic_info["stdout"] + topic_info["stderr"])
    if topic_info["returncode"] != 0 or not subscription or int(subscription.group(1)) < 1:
        return _result("REFUSED", "No subscriber was confirmed on the selected Gazebo velocity topic; no movement command was sent.", topic_check=topic_info)

    note("Preflight 4/5 — sampling both vehicles and checking the clear-lane separation.")
    snapshot = collect_live_odometry()
    selected = snapshot.get(vehicle, {})
    other_vehicle = "green" if vehicle == "blue" else "blue"
    other = snapshot.get(other_vehicle, {})
    if selected.get("status") != "LIVE" or other.get("status") != "LIVE":
        return _result("REFUSED", "Fresh odometry for both vehicles is required to verify the simulation lanes; no movement command was sent.", before_selected=selected, before_other=other)
    if selected.get("motion_state") != "STATIONARY" or other.get("motion_state") != "STATIONARY":
        return _result("REFUSED", "Both vehicles must be stationary before this single-vehicle clear-lane mission; no movement command was sent.", before_selected=selected, before_other=other)
    try:
        separation = planar_distance(world_xy(vehicle, selected), world_xy(other_vehicle, other))
    except ValueError as exc:
        return _result("REFUSED", str(exc) + " No movement command was sent.")
    if separation < MIN_SAFE_SEPARATION_M:
        return _result("REFUSED", f"Current vehicle separation is {separation:.2f} m, below the {MIN_SAFE_SEPARATION_M:.2f} m demo clearance; no movement command was sent.", vehicle_separation_m=separation)

    note("Preflight 5/5 — starting the fixed waypoint controller (0.05 m/s, 0.75 m maximum).")
    node_file = Path(__file__).with_name("robofix_mission_node.py")
    if not node_file.is_file():
        return _result("REFUSED", "The internal RoboFix ROS mission node file is missing; no movement command was sent.")
    copy = subprocess.run(
        ["docker", "cp", str(node_file), f"{CONTAINER}:/tmp/robofix_mission_node.py"],
        capture_output=True, text=True, timeout=10, check=False,
    )
    if copy.returncode != 0:
        return _result("REFUSED", "Could not stage the fixed internal mission node in the simulation container; no movement command was sent.", staging_error=(copy.stderr or copy.stdout)[-1500:])

    command = [
        "docker", "exec", "--user", "ubuntu", CONTAINER, "bash", "-lc",
        "source /opt/ros/humble/setup.bash && python3 /tmp/robofix_mission_node.py " + vehicle,
    ]
    progress_queue: queue.Queue[str | None] = queue.Queue()
    output_lines: list[str] = []
    process = None
    final_payload = None
    timed_out = False
    reader_thread = None
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        def read_output() -> None:
            assert process is not None and process.stdout is not None
            for output_line in process.stdout:
                progress_queue.put(output_line.rstrip("\n"))
            progress_queue.put(None)
        reader_thread = threading.Thread(target=read_output, daemon=True)
        reader_thread.start()
        deadline = time.monotonic() + MISSION_MAX_DURATION_S + 18.0
        stream_closed = False
        while time.monotonic() < deadline:
            try:
                line = progress_queue.get(timeout=0.25)
            except queue.Empty:
                if process.poll() is not None and stream_closed:
                    break
                continue
            if line is None:
                stream_closed = True
                if process.poll() is not None:
                    break
                continue
            if line.startswith("ROBOFIX_PROGRESS:"):
                try:
                    progress = json.loads(line.split(":", 1)[1])
                    note(
                        f"{progress.get('phase', 'DRIVING')} — "
                        f"position ({progress.get('x_m', 0):.2f}, {progress.get('y_m', 0):.2f}) m; "
                        f"{progress.get('remaining_m', 0):.2f} m remaining."
                    )
                except (ValueError, TypeError, KeyError):
                    output_lines.append(line[-1000:])
            elif line.startswith("ROBOFIX_RESULT:"):
                try:
                    final_payload = json.loads(line.split(":", 1)[1])
                except ValueError:
                    output_lines.append(line[-2000:])
            elif line.strip():
                output_lines.append(line[-1000:])
        else:
            timed_out = True
            process.kill()
        if process is not None:
            try:
                process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)
    except (OSError, subprocess.SubprocessError) as exc:
        output_lines.append(f"{type(exc).__name__}: {exc}")
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                pass

    note("Sending an independent zero-velocity stop command and collecting final odometry.")
    stop_result = _send_stop(vehicle)
    after_snapshot = collect_live_odometry()
    after = after_snapshot.get(vehicle, {})

    if timed_out:
        return _result("MISSION_TIMEOUT", "The host-side mission timeout was reached. An independent zero-velocity command was attempted; inspect Gazebo before another mission.", before=selected, after=after, stop_command_returncode=stop_result["returncode"], controller_output=output_lines[-15:])
    if not final_payload:
        return _result("CONTROLLER_FAILED", "The ROS 2 mission controller did not return a structured result. An independent zero-velocity command was attempted.", before=selected, after=after, stop_command_returncode=stop_result["returncode"], controller_output=output_lines[-15:])

    final_payload["before"] = final_payload.get("before") or selected
    final_payload["after"] = after if after.get("status") == "LIVE" else final_payload.get("after", after)
    final_payload["host_stop_command_returncode"] = stop_result["returncode"]
    before_for_distance = final_payload.get("before") or {}
    after_for_distance = final_payload.get("after") or {}
    try:
        final_payload["displacement_m"] = round(math.hypot(
            float(after_for_distance["position_x_m"]) - float(before_for_distance["position_x_m"]),
            float(after_for_distance["position_y_m"]) - float(before_for_distance["position_y_m"]),
        ), 3)
    except (KeyError, TypeError, ValueError):
        final_payload["displacement_m"] = None
    try:
        target_for_error = final_payload.get("target") or {}
        final_payload["final_goal_error_m"] = round(math.hypot(
            float(target_for_error["x_m"]) - float(after_for_distance["position_x_m"]),
            float(target_for_error["y_m"]) - float(after_for_distance["position_y_m"]),
        ), 3)
    except (KeyError, TypeError, ValueError):
        final_payload["final_goal_error_m"] = None
    final_payload["vehicle_separation_before_m"] = round(separation, 3)
    final_payload["controller_output"] = output_lines[-12:]
    if stop_result["returncode"] != 0:
        final_payload["status"] = "STOP_NOT_CONFIRMED"
        final_payload["explanation"] = "The mission ended, but the independent host-side zero-velocity command was not confirmed. Inspect the simulation before another mission."
    elif after.get("status") != "LIVE":
        final_payload["status"] = "STOP_OR_ARRIVAL_INCONCLUSIVE"
        final_payload["explanation"] = "The mission controller finished and a stop command was accepted, but fresh final odometry was unavailable; arrival and stationary state remain unverified."
    elif after.get("motion_state") != "STATIONARY":
        final_payload["status"] = "STOP_NOT_VERIFIED"
        final_payload["explanation"] = "A zero-velocity command was accepted, but the latest odometry does not yet classify the robot as stationary. Do not start another mission until the simulation is inspected."
    elif final_payload.get("controller_status") == "ARRIVED":
        target = final_payload.get("target") or {}
        try:
            final_error = math.hypot(float(target["x_m"]) - float(after["position_x_m"]), float(target["y_m"]) - float(after["position_y_m"]))
        except (KeyError, TypeError, ValueError):
            final_error = None
        final_payload["final_goal_error_m"] = round(final_error, 3) if final_error is not None else None
        if final_error is not None and final_error <= ARRIVAL_TOLERANCE_M:
            final_payload["status"] = "MISSION_COMPLETE"
            final_payload["explanation"] = f"The {vehicle} vehicle reached the forward waypoint within {ARRIVAL_TOLERANCE_M:.2f} m, a zero-velocity command was accepted, and fresh odometry confirms it is stationary."
        else:
            final_payload["status"] = "ARRIVAL_NOT_VERIFIED"
            final_payload["explanation"] = "The controller reported waypoint arrival, but final odometry is outside the arrival tolerance. Mission completion is not confirmed."
    else:
        final_payload["status"] = final_payload.get("controller_status", "MISSION_INCOMPLETE")
    final_payload["verified_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    final_payload["simulation_container"] = CONTAINER
    final_payload["safety_scope"] = "Single vehicle, straight clear-lane waypoint, 0.75 m maximum, 0.05 m/s maximum, fixed ROS topics, local Gazebo container only. No obstacle avoidance, cargo handling or physical-hardware control."
    return final_payload
