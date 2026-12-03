#!/usr/bin/env python3
"""Internal ROS 2 feedback controller for RoboFix's bounded Gazebo waypoint."""
import json
import math
import sys
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

VEHICLES = {
    "blue": ("/model/vehicle_blue/cmd_vel", "/model/vehicle_blue/odometry"),
    "green": ("/model/vehicle_green/cmd_vel", "/model/vehicle_green/odometry"),
}
SPEED = 0.05
MAX_ANGULAR = 0.12
DISTANCE = 0.75
ARRIVAL_TOLERANCE = 0.07
MAX_DURATION = 32.0
ODOM_STALE_SECONDS = 4.0


def clamp(value, low, high):
    return max(low, min(high, value))


def normalize_angle(value):
    return math.atan2(math.sin(value), math.cos(value))


class WaypointMission(Node):
    def __init__(self, vehicle):
        super().__init__("robofix_industrial_waypoint_mission")
        self.vehicle = vehicle
        cmd_topic, odom_topic = VEHICLES[vehicle]
        self.publisher = self.create_publisher(Twist, cmd_topic, 10)
        self.subscription = self.create_subscription(Odometry, odom_topic, self.on_odometry, 10)
        self.timer = self.create_timer(0.1, self.control_step)
        self.started = time.monotonic()
        self.last_odom_time = None
        self.state = None
        self.before = None
        self.target = None
        self.result = None
        self.best_distance = float("inf")
        self.last_progress_time = self.started
        self.last_report_time = 0.0
        self.started_motion = False

    def on_odometry(self, message):
        p = message.pose.pose.position
        q = message.pose.pose.orientation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        self.state = {
            "position_x_m": float(p.x),
            "position_y_m": float(p.y),
            "yaw_rad": float(yaw),
            "linear_x_mps": float(message.twist.twist.linear.x),
            "angular_z_radps": float(message.twist.twist.angular.z),
        }
        self.last_odom_time = time.monotonic()
        if self.before is None:
            if abs(self.state["linear_x_mps"]) >= 0.02 or abs(self.state["angular_z_radps"]) >= 0.02:
                self.result = "REFUSED_NOT_STATIONARY"
                return
            self.before = dict(self.state)
            self.target = {
                "x_m": self.before["position_x_m"] + DISTANCE * math.cos(self.before["yaw_rad"]),
                "y_m": self.before["position_y_m"] + DISTANCE * math.sin(self.before["yaw_rad"]),
            }

    def publish_velocity(self, linear, angular):
        message = Twist()
        message.linear.x = float(clamp(linear, -SPEED, SPEED))
        message.angular.z = float(clamp(angular, -MAX_ANGULAR, MAX_ANGULAR))
        self.publisher.publish(message)

    def finish(self, result):
        if self.result is None:
            self.result = result

    def control_step(self):
        now = time.monotonic()
        if self.result is not None:
            self.publish_velocity(0.0, 0.0)
            return
        if self.before is None:
            if now - self.started > 7.0:
                self.finish("NO_ODOMETRY")
            self.publish_velocity(0.0, 0.0)
            return
        if self.last_odom_time is None or now - self.last_odom_time > ODOM_STALE_SECONDS:
            self.finish("ODOMETRY_STALE")
            self.publish_velocity(0.0, 0.0)
            return
        elapsed = now - self.started
        if elapsed > MAX_DURATION:
            self.finish("MISSION_TIMEOUT")
            self.publish_velocity(0.0, 0.0)
            return
        dx = self.target["x_m"] - self.state["position_x_m"]
        dy = self.target["y_m"] - self.state["position_y_m"]
        remaining = math.hypot(dx, dy)
        travelled = math.hypot(
            self.state["position_x_m"] - self.before["position_x_m"],
            self.state["position_y_m"] - self.before["position_y_m"],
        )
        if travelled > DISTANCE + 0.25:
            self.finish("SAFETY_DISTANCE_LIMIT")
            self.publish_velocity(0.0, 0.0)
            return
        if remaining <= ARRIVAL_TOLERANCE:
            self.finish("ARRIVED")
            self.publish_velocity(0.0, 0.0)
            return
        if remaining < self.best_distance - 0.005:
            self.best_distance = remaining
            self.last_progress_time = now
        elif now - self.last_progress_time > 7.0:
            self.finish("NO_PROGRESS")
            self.publish_velocity(0.0, 0.0)
            return
        desired_yaw = math.atan2(dy, dx)
        yaw_error = normalize_angle(desired_yaw - self.state["yaw_rad"])
        if abs(yaw_error) > 0.25:
            linear = 0.0
            angular = clamp(0.8 * yaw_error, -MAX_ANGULAR, MAX_ANGULAR)
            phase = "ALIGNING"
        else:
            linear = min(SPEED, max(0.015, remaining * 0.16))
            angular = clamp(0.8 * yaw_error, -0.08, 0.08)
            phase = "DRIVING"
        self.publish_velocity(linear, angular)
        if now - self.last_report_time >= 1.0:
            self.last_report_time = now
            progress = {
                "phase": phase,
                "x_m": self.state["position_x_m"],
                "y_m": self.state["position_y_m"],
                "remaining_m": remaining,
                "travelled_m": travelled,
                "elapsed_s": elapsed,
                "linear_command_mps": linear,
                "angular_command_radps": angular,
            }
            print("ROBOFIX_PROGRESS:" + json.dumps(progress, separators=(",", ":")), flush=True)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in VEHICLES:
        print("ROBOFIX_RESULT:" + json.dumps({"controller_status": "REFUSED", "explanation": "Unsupported vehicle selector."}), flush=True)
        return 2
    vehicle = sys.argv[1]
    rclpy.init()
    node = WaypointMission(vehicle)
    try:
        while rclpy.ok() and node.result is None:
            rclpy.spin_once(node, timeout_sec=0.1)
        # Continue spinning while repeatedly sending zero velocity so the stop
        # command is transmitted even when the odometry publisher is slow.
        stop_until = time.monotonic() + 1.5
        while rclpy.ok() and time.monotonic() < stop_until:
            node.publish_velocity(0.0, 0.0)
            rclpy.spin_once(node, timeout_sec=0.1)
        after = dict(node.state) if node.state else None
        report = {
            "controller_status": node.result or "UNKNOWN",
            "vehicle": vehicle,
            "before": node.before,
            "after": after,
            "target": node.target,
            "nominal_distance_m": DISTANCE,
            "max_linear_speed_mps": SPEED,
            "max_angular_speed_radps": MAX_ANGULAR,
            "arrival_tolerance_m": ARRIVAL_TOLERANCE,
            "elapsed_seconds": round(time.monotonic() - node.started, 2),
            "stop_messages_published": True,
            "explanation": "Feedback controller ended and repeatedly published zero velocity. Host-side fresh odometry is checked separately by RoboFix.",
        }
        print("ROBOFIX_RESULT:" + json.dumps(report, separators=(",", ":")), flush=True)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
