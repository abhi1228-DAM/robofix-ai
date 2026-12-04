#!/usr/bin/env python3
"""Fast live TF edge audit for the RoboFix monitoring panel."""
import json
import math
import time
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from tf2_ros import Buffer, TransformListener
from nav_msgs.msg import Odometry
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

class Audit(Node):
    def __init__(self):
        super().__init__("robofix_live_tf_edge_audit",
                         parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self, spin_thread=False)
        self.odom = None
        qos = QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=5,
                         reliability=ReliabilityPolicy.BEST_EFFORT)
        self.create_subscription(Odometry, "/model/vehicle_blue/odometry",
                                 lambda msg: setattr(self, "odom", msg), qos)

def main():
    rclpy.init()
    node = Audit()
    result = {"map_to_drive_axle": False, "odom_to_drive_axle": False,
              "chassis_to_drive_axle": False, "chassis_to_lidar": False,
              "odometry_fresh": False, "pose": None, "error": None}
    deadline = time.monotonic() + 5.0
    try:
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.06)
            try:
                map_axle = node.buffer.lookup_transform("map", "vehicle_blue/drive_axle",
                                                        rclpy.time.Time())
                odom_axle = node.buffer.lookup_transform("vehicle_blue/odom",
                                                         "vehicle_blue/drive_axle",
                                                         rclpy.time.Time())
                chassis_axle = node.buffer.lookup_transform("vehicle_blue/chassis",
                                                            "vehicle_blue/drive_axle",
                                                            rclpy.time.Time())
                chassis_lidar = node.buffer.lookup_transform("vehicle_blue/chassis",
                                                             "vehicle_blue/lidar_link",
                                                             rclpy.time.Time())
                result["map_to_drive_axle"] = True
                result["odom_to_drive_axle"] = True
                result["chassis_to_drive_axle"] = True
                result["chassis_to_lidar"] = True
                result["error"] = None
                t = map_axle.transform.translation
                q = map_axle.transform.rotation
                yaw = math.atan2(2*(q.w*q.z+q.x*q.y),
                                 1-2*(q.y*q.y+q.z*q.z))
                result["pose"] = {"x": float(t.x), "y": float(t.y), "yaw": yaw}
                if node.odom is not None:
                    stamp = node.odom.header.stamp
                    age = abs((node.get_clock().now().nanoseconds -
                               (stamp.sec*1_000_000_000+stamp.nanosec))/1e9)
                    result["odometry_age_s"] = float(age)
                    result["odometry_fresh"] = age <= 1.0
                break
            except Exception as exc:
                result["error"] = str(exc)
        print(json.dumps(result, separators=(",", ":"), allow_nan=False), flush=True)
        return 0 if all((result["map_to_drive_axle"], result["odom_to_drive_axle"],
                         result["chassis_to_drive_axle"], result["chassis_to_lidar"],
                         result["odometry_fresh"])) else 1
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    raise SystemExit(main())
