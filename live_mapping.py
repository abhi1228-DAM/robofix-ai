"""Read-only live SLAM map, robot pose, LiDAR and Nav2 state from RoboFix containers."""
from __future__ import annotations
import json
import subprocess

CONTAINER = "robofix-slam"


def collect_live_mapping() -> dict:
    command = [
        "docker", "exec", CONTAINER, "bash", "-lc",
        "source /opt/ros/humble/setup.bash && timeout 4s python3 /config/live_map_snapshot.py",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=6, check=False)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or f"exit code {result.returncode}").strip()
            return {"status": "UNAVAILABLE", "error": detail[-500:]}
        lines = [line.strip() for line in result.stdout.splitlines() if line.strip().startswith("{")]
        if not lines:
            return {"status": "INVALID", "error": "The ROS snapshot process returned no JSON data."}
        data = json.loads(lines[-1])
        if data.get("status") == "LIVE" and not data.get("map"):
            data["status"] = "WAITING_FOR_SLAM_MAP"
        # Run the full TF edge check in the Nav2 container, where the
        # verified navigation transform graph is already being consumed.
        tf_result = subprocess.run(
            ["docker", "exec", "robofix-nav2", "bash", "-lc",
             "source /opt/ros/humble/setup.bash && python3 /config/tf_edge_snapshot.py"],
            capture_output=True, text=True, timeout=6, check=False,
        )
        tf_lines = [line.strip() for line in tf_result.stdout.splitlines()
                    if line.strip().startswith("{")]
        if tf_lines:
            tf_data = json.loads(tf_lines[-1])
            if all(tf_data.get(key) for key in (
                "map_to_drive_axle", "odom_to_drive_axle",
                "chassis_to_drive_axle", "chassis_to_lidar",
                "odometry_fresh",
            )):
                data["tf"] = tf_data
                if tf_data.get("pose"):
                    data["robot"] = tf_data["pose"]
            elif not data.get("tf", {}).get("map_to_drive_axle"):
                data["tf"] = tf_data
        # A short-lived dashboard snapshot can miss a volatile ROS state
        # message. Read the controller's own append-only run log as a durable
        # fallback so COURSE COMPLETE / waypoint progress remains visible.
        patrol_log = subprocess.run(
            ["docker", "exec", "robofix-nav2", "bash", "-lc",
             "tail -n 40 /tmp/robofix_frontier_explorer.log 2>/dev/null || true"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        patrol_states = [line.split("ROBOFIX_PATROL:", 1)[1].strip()
                         for line in patrol_log.stdout.splitlines()
                         if "ROBOFIX_PATROL:" in line]
        # Prefer the current ROS topic state, which the explorer republishes
        # each second with fresh coverage/target distance. The file log is a
        # fallback only when no current status message was received.
        topic_state = data.get("navigation")
        if patrol_states and (not topic_state or topic_state in ("IDLE", "UNKNOWN")):
            data["navigation"] = patrol_states[-1]
        return data
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError, json.JSONDecodeError) as exc:
        return {"status": "UNAVAILABLE", "error": f"{type(exc).__name__}: {exc}"}
