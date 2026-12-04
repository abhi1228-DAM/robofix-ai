#!/usr/bin/env python3
"""Run and log a short Nav2 forward-goal test in the SLAM map frame."""
from __future__ import annotations

import argparse
import csv
import math
import os
import time
from pathlib import Path

import rclpy
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.time import Time
from rcl_interfaces.srv import GetParameters
from tf2_ros import Buffer, TransformListener


class Nav2GoalBenchmark(Node):
    def __init__(self) -> None:
        super().__init__("robofix_nav2_goal_benchmark")
        self.client = ActionClient(self, NavigateToPose, "/navigate_to_pose")
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.parameters_client = self.create_client(
            GetParameters, "/controller_server/get_parameters"
        )

    def map_pose(self):
        transform = self.tf_buffer.lookup_transform(
            "map", "vehicle_blue/drive_axle", Time()
        )
        p = transform.transform.translation
        q = transform.transform.rotation
        yaw = math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y * q.y + q.z * q.z),
        )
        return float(p.x), float(p.y), yaw

    def goal_tolerance(self, timeout: float = 10.0) -> float:
        if not self.parameters_client.wait_for_service(timeout_sec=timeout):
            raise RuntimeError("Controller parameter service is unavailable")
        request = GetParameters.Request()
        request.names = ["goal_checker.xy_goal_tolerance"]
        future = self.parameters_client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=timeout)
        if not future.done() or future.result() is None:
            raise RuntimeError("Could not read Nav2 XY goal tolerance")
        values = future.result().values
        if len(values) != 1 or not math.isfinite(values[0].double_value):
            raise RuntimeError("Nav2 returned an invalid XY goal tolerance")
        return float(values[0].double_value)


def append_trial(path: Path, row: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row.keys()), lineterminator="\n")
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--distance", type=float, default=0.20)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--max-position-overshoot", type=float, default=0.15)
    parser.add_argument("--max-yaw-deviation", type=float, default=0.50)
    parser.add_argument(
        "--csv",
        default=os.environ.get("ROBOFIX_TRIALS_CSV", "/maps/nav2_goal_trials.csv"),
    )
    args = parser.parse_args()
    distance = min(0.35, max(0.10, args.distance))

    rclpy.init()
    node = Nav2GoalBenchmark()
    csv_path = Path(args.csv)
    try:
        if not node.client.wait_for_server(timeout_sec=15.0):
            raise RuntimeError("NavigateToPose action server did not become available")

        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            try:
                start_x, start_y, start_yaw = node.map_pose()
                break
            except Exception:
                rclpy.spin_once(node, timeout_sec=0.1)
        else:
            raise RuntimeError("Could not obtain map -> vehicle_blue/drive_axle transform")

        xy_tolerance = node.goal_tolerance()
        goal_x = start_x + distance * math.cos(start_yaw)
        goal_y = start_y + distance * math.sin(start_yaw)

        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x = goal_x
        goal.pose.pose.position.y = goal_y
        goal.pose.pose.position.z = 0.0
        goal.pose.pose.orientation.z = math.sin(start_yaw / 2.0)
        goal.pose.pose.orientation.w = math.cos(start_yaw / 2.0)

        started = time.monotonic()
        send_future = node.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(node, send_future, timeout_sec=15.0)
        if not send_future.done() or send_future.result() is None:
            raise RuntimeError("Timed out while submitting the navigation goal")

        goal_handle = send_future.result()
        if not goal_handle.accepted:
            raise RuntimeError("Nav2 rejected the forward-goal test")

        result_future = goal_handle.get_result_async()
        run_deadline = time.monotonic() + max(1.0, args.timeout)
        safety_cancel_reason = ""
        while not result_future.done() and time.monotonic() < run_deadline:
            rclpy.spin_once(node, timeout_sec=0.05)
            try:
                live_x, live_y, live_yaw = node.map_pose()
            except Exception:
                continue
            live_displacement = math.hypot(live_x - start_x, live_y - start_y)
            live_yaw_error = abs(
                (live_yaw - start_yaw + math.pi) % (2.0 * math.pi) - math.pi
            )
            if live_displacement > distance + max(0.05, args.max_position_overshoot):
                safety_cancel_reason = "OVERSHOOT"
                break
            if live_yaw_error > max(0.10, args.max_yaw_deviation):
                safety_cancel_reason = "YAW_DEVIATION"
                break

        if safety_cancel_reason:
            cancel_future = goal_handle.cancel_goal_async()
            rclpy.spin_until_future_complete(node, cancel_future, timeout_sec=5.0)
            rclpy.spin_until_future_complete(node, result_future, timeout_sec=5.0)
            status = f"SAFETY_CANCELLED_{safety_cancel_reason}"
        elif not result_future.done():
            cancel_future = goal_handle.cancel_goal_async()
            rclpy.spin_until_future_complete(node, cancel_future, timeout_sec=5.0)
            rclpy.spin_until_future_complete(node, result_future, timeout_sec=5.0)
            status = "TIMEOUT"
        else:
            result = result_future.result()
            status_codes = {
                4: "SUCCEEDED",
                5: "CANCELED",
                6: "ABORTED",
            }
            status = status_codes.get(int(result.status), f"STATUS_{result.status}")

        settle_until = time.monotonic() + 1.0
        final_x, final_y, final_yaw = start_x, start_y, start_yaw
        while time.monotonic() < settle_until:
            try:
                final_x, final_y, final_yaw = node.map_pose()
            except Exception:
                pass
            rclpy.spin_once(node, timeout_sec=0.05)

        position_error = math.hypot(final_x - goal_x, final_y - goal_y)
        yaw_error = abs(
            (final_yaw - start_yaw + math.pi) % (2.0 * math.pi) - math.pi
        )
        achieved_displacement = math.hypot(
            final_x - start_x, final_y - start_y
        )
        elapsed = time.monotonic() - started

        row = {
            "timestamp_unix": round(time.time(), 3),
            "status": status,
            "distance_requested_m": round(distance, 4),
            "xy_goal_tolerance_m": round(xy_tolerance, 4),
            "start_x_map_m": round(start_x, 4),
            "start_y_map_m": round(start_y, 4),
            "start_yaw_rad": round(start_yaw, 4),
            "goal_x_map_m": round(goal_x, 4),
            "goal_y_map_m": round(goal_y, 4),
            "final_x_map_m": round(final_x, 4),
            "final_y_map_m": round(final_y, 4),
            "final_yaw_rad": round(final_yaw, 4),
            "achieved_displacement_m": round(achieved_displacement, 4),
            "final_position_error_m": round(position_error, 4),
            "final_yaw_error_rad": round(yaw_error, 4),
            "elapsed_wall_s": round(elapsed, 3),
        }
        append_trial(csv_path, row)

        for key, value in row.items():
            print(f"{key}: {value}")
        print(f"trial_csv: {csv_path}")
        return 0 if status == "SUCCEEDED" else 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
