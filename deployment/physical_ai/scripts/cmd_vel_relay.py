#!/usr/bin/env python3
"""Guarded ROS 2 velocity relay from Nav2 to the single Gazebo robot."""
from __future__ import annotations

import time

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from velocity_safety import clamp_nav2_command


class GuardedVelocityRelay(Node):
    def __init__(self) -> None:
        super().__init__("robofix_nav2_cmd_vel_relay")
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE)
        self.publisher = self.create_publisher(
            Twist, "/model/vehicle_blue/cmd_vel", qos
        )
        self.subscription = self.create_subscription(
            Twist, "/cmd_vel", self.on_command, qos
        )
        self.last_command_time: float | None = None
        self.last_output = Twist()
        self.watchdog_period = 0.10
        self.timeout_seconds = 0.50
        self.create_timer(self.watchdog_period, self.watchdog)
        self.get_logger().info(
            "Guarded relay active: /cmd_vel -> /model/vehicle_blue/cmd_vel "
            "(linear x -0.02..0.12 m/s, angular z +/-0.25 rad/s, 0.5 s watchdog)"
        )

    def on_command(self, message: Twist) -> None:
        output = Twist()
        output.linear.x, output.angular.z = clamp_nav2_command(
            message.linear.x, message.angular.z
        )
        self.last_output = output
        self.last_command_time = time.monotonic()
        self.publisher.publish(output)

    def watchdog(self) -> None:
        if self.last_command_time is None:
            return
        if time.monotonic() - self.last_command_time > self.timeout_seconds:
            self.publisher.publish(Twist())
            self.last_command_time = None
            self.last_output = Twist()


def main() -> None:
    rclpy.init()
    node = GuardedVelocityRelay()
    try:
        rclpy.spin(node)
    finally:
        node.publisher.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
