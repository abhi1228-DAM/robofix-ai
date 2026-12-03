#!/usr/bin/env python3
"""Remove LiDAR returns that fall inside the robot's own 2D footprint."""
from __future__ import annotations

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan

from scan_geometry import endpoint_in_robot_footprint


class ScanSelfFilter(Node):
    def __init__(self) -> None:
        super().__init__("robofix_lidar_self_filter")
        qos = QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.publisher = self.create_publisher(
            LaserScan, "/model/vehicle_blue/scan_filtered", qos
        )
        self.subscription = self.create_subscription(
            LaserScan, "/model/vehicle_blue/scan", self.on_scan, qos
        )
        self.scans = 0
        self.filtered_returns = 0
        self.create_timer(5.0, self.report)
        self.get_logger().info(
            "Filtering self-returns against chassis footprint "
            "x=[-1.01, 1.01] m, y=[-0.925, 0.925] m; "
            "LiDAR transform in chassis frame=(0.801, 0.0, 0.0) m/rad"
        )

    def on_scan(self, message: LaserScan) -> None:
        filtered = list(message.ranges)
        removed = 0
        for index, distance in enumerate(message.ranges):
            angle = message.angle_min + index * message.angle_increment
            if endpoint_in_robot_footprint(distance, angle):
                filtered[index] = float("inf")
                removed += 1

        output = LaserScan()
        output.header = message.header
        output.angle_min = message.angle_min
        output.angle_max = message.angle_max
        output.angle_increment = message.angle_increment
        output.time_increment = message.time_increment
        output.scan_time = message.scan_time
        output.range_min = message.range_min
        output.range_max = message.range_max
        output.ranges = filtered
        output.intensities = list(message.intensities)
        self.publisher.publish(output)
        self.scans += 1
        self.filtered_returns += removed

    def report(self) -> None:
        if self.scans:
            self.get_logger().info(
                f"Scans={self.scans}; self-returns filtered={self.filtered_returns}"
            )


def main() -> None:
    rclpy.init()
    node = ScanSelfFilter()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
