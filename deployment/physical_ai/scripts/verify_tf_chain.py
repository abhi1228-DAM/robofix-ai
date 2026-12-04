#!/usr/bin/env python3
"""Verify the live map -> odom -> robot TF chain and fresh Gazebo odometry."""
from __future__ import annotations

import math
import time

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from tf2_ros import Buffer, TransformListener


class TfAudit(Node):
    def __init__(self) -> None:
        super().__init__(
            "robofix_tf_chain_audit",
            parameter_overrides=[Parameter("use_sim_time", value=True)],
        )
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=5,
            reliability=ReliabilityPolicy.BEST_EFFORT,
        )
        self.odom = None
        self.create_subscription(
            Odometry,
            "/model/vehicle_blue/odometry",
            self._on_odom,
            qos,
        )

    def _on_odom(self, message: Odometry) -> None:
        self.odom = message


def main() -> int:
    rclpy.init()
    node = TfAudit()
    deadline = time.monotonic() + 8.0
    map_to_drive_axle = None
    chassis_to_drive_axle = None
    chassis_to_lidar = None
    try:
        # TF messages arrive asynchronously on /tf and /tf_static. Wait until
        # both branches of the chain are in the buffer; do not check the static
        # LiDAR transform immediately after the first dynamic lookup succeeds.
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            try:
                map_to_drive_axle = node.buffer.lookup_transform(
                    "map", "vehicle_blue/drive_axle", rclpy.time.Time()
                )
                chassis_to_drive_axle = node.buffer.lookup_transform(
                    "vehicle_blue/chassis", "vehicle_blue/drive_axle", rclpy.time.Time()
                )
                chassis_to_lidar = node.buffer.lookup_transform(
                    "vehicle_blue/chassis", "vehicle_blue/lidar_link", rclpy.time.Time()
                )
                if node.odom is not None:
                    break
            except Exception:
                continue

        if map_to_drive_axle is None:
            print("FAIL: map -> vehicle_blue/drive_axle transform unavailable")
            return 1
        if chassis_to_drive_axle is None:
            print("FAIL: vehicle_blue/chassis -> vehicle_blue/drive_axle TF unavailable")
            return 1
        if chassis_to_lidar is None:
            print("FAIL: vehicle_blue/chassis -> vehicle_blue/lidar_link TF unavailable")
            return 1
        if node.odom is None:
            print("FAIL: fresh Gazebo odometry unavailable")
            return 1

        message = node.odom
        if message.header.frame_id != "vehicle_blue/odom":
            print(f"FAIL: unexpected odometry parent frame {message.header.frame_id!r}")
            return 1
        if message.child_frame_id != "vehicle_blue/chassis":
            print(f"FAIL: unexpected odometry child frame {message.child_frame_id!r}")
            return 1

        axle = chassis_to_drive_axle.transform.translation
        if (abs(axle.x - 0.705710) > 0.03 or abs(axle.y) > 0.03
                or abs(axle.z + 0.200) > 0.03):
            print(
                "FAIL: chassis -> drive axle transform does not match the SDF; "
                f"translation=({axle.x:.3f}, {axle.y:.3f}, {axle.z:.3f}) m"
            )
            return 1

        sensor = chassis_to_lidar.transform.translation
        sensor_offset = math.hypot(sensor.x, sensor.y)
        if abs(sensor_offset - 0.801427) > 0.03 or abs(sensor.z - 0.275) > 0.03:
            print(
                "FAIL: chassis -> lidar transform does not match the Gazebo SDF; "
                f"xy offset={sensor_offset:.3f} m, z={sensor.z:.3f} m"
            )
            return 1

        p = map_to_drive_axle.transform.translation
        q = map_to_drive_axle.transform.rotation
        yaw = math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y * q.y + q.z * q.z),
        )
        age = abs(
            (node.get_clock().now().nanoseconds - (
                message.header.stamp.sec * 1_000_000_000
                + message.header.stamp.nanosec
            )) / 1_000_000_000
        )
        if not all(math.isfinite(v) for v in (p.x, p.y, yaw, age)):
            print("FAIL: non-finite TF or odometry values")
            return 1
        if age > 1.0:
            print(f"FAIL: odometry is stale ({age:.3f} s)")
            return 1

        print(
            "PASS: map -> odom -> drive axle, chassis -> axle and chassis -> LiDAR TF; "
            f"map pose=({p.x:.3f}, {p.y:.3f}, yaw={yaw:.3f} rad), "
            f"odometry age={age:.3f} s"
        )
        return 0
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
