#!/usr/bin/env python3
"""Read-only preflight for robot pose, scan and Nav2 local-costmap clearance."""
from __future__ import annotations
import math
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from nav_msgs.msg import Odometry, OccupancyGrid
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener
from rclpy.time import Time

class Preflight(Node):
    def __init__(self):
        super().__init__('robofix_nav2_preflight')
        qos = QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=20, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.odom = None
        self.scan = None
        self.costmap = None
        self.tf = Buffer()
        self.listener = TransformListener(self.tf, self)
        self.create_subscription(Odometry, '/model/vehicle_blue/odometry', lambda m: setattr(self, 'odom', m), qos)
        self.create_subscription(LaserScan, '/model/vehicle_blue/scan_filtered', lambda m: setattr(self, 'scan', m), qos)
        self.create_subscription(OccupancyGrid, '/local_costmap/costmap', lambda m: setattr(self, 'costmap', m), qos)

def main():
    rclpy.init()
    node = Preflight()
    deadline = time.monotonic() + 8
    try:
        while time.monotonic() < deadline and (node.odom is None or node.scan is None or node.costmap is None):
            rclpy.spin_once(node, timeout_sec=0.1)
        if node.odom is None or node.scan is None or node.costmap is None:
            missing = [name for name, v in [('odometry', node.odom), ('scan', node.scan), ('local costmap', node.costmap)] if v is None]
            print('FAIL: missing ' + ', '.join(missing)); return 1
        tr = None
        tf_deadline = time.monotonic() + 5.0
        last_tf_error = 'transform not yet available'
        while time.monotonic() < tf_deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            try:
                tr = node.tf.lookup_transform(node.costmap.header.frame_id, 'vehicle_blue/drive_axle', Time())
                break
            except Exception as exc:
                last_tf_error = str(exc)
        if tr is None:
            print(f'FAIL: cannot locate robot in local costmap frame: {last_tf_error}'); return 1
        tx, ty = tr.transform.translation.x, tr.transform.translation.y
        q = tr.transform.rotation
        yaw = math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))
        speed = math.hypot(node.odom.twist.twist.linear.x, node.odom.twist.twist.linear.y)
        omega = abs(node.odom.twist.twist.angular.z)
        scan = node.scan
        front = [r for i, r in enumerate(scan.ranges) if abs(scan.angle_min+i*scan.angle_increment) <= 0.45 and math.isfinite(r) and scan.range_min <= r <= scan.range_max]
        front_min = min(front) if front else float('inf')
        g = node.costmap
        res = g.info.resolution
        ox, oy = g.info.origin.position.x, g.info.origin.position.y
        width, height = g.info.width, g.info.height
        hard_lethal_inside = 0; inscribed_inside = 0; occupied_inside = 0
        lethal_front = []; lethal_all = []
        for iy in range(height):
            cy = oy + (iy + 0.5)*res
            for ix in range(width):
                value = g.data[iy*width+ix]
                if value < 0: continue
                cx = ox + (ix + 0.5)*res
                dx, dy = cx-tx, cy-ty
                rx = math.cos(yaw)*dx + math.sin(yaw)*dy
                ry = -math.sin(yaw)*dx + math.cos(yaw)*dy
                inside = -1.711 <= rx <= 0.300 and abs(ry) <= 0.685
                if inside:
                    occupied_inside += int(value >= 90)
                    inscribed_inside += int(value == 99)
                    hard_lethal_inside += int(value >= 100)
                if value >= 99:
                    dist = math.hypot(rx, ry)
                    lethal_all.append((dist, rx, ry, value))
                    if rx > 0.300 and abs(ry) <= 0.685:
                        lethal_front.append((rx-0.300, rx, ry, value))
        lethal_front.sort()
        lethal_all.sort()
        print(f'pose_{g.header.frame_id}: x={tx:.3f}, y={ty:.3f}, yaw={yaw:.3f} rad')
        print(f'odometry_velocity: linear={speed:.4f} m/s, angular={omega:.4f} rad/s')
        print(f'local_costmap: {width}x{height}, resolution={res:.3f} m, frame={g.header.frame_id}')
        print(
            f'costmap_inside_footprint: occupied/inflated_cells(>=90)={occupied_inside}, '
            f'inscribed_gradient_cells(99)={inscribed_inside}, '
            f'hard_lethal_cells(100)={hard_lethal_inside}'
        )
        print(f'front_scan_min_range_within_ +/-0.45_rad: {front_min:.3f} m (samples={len(front)})')
        if lethal_front:
            d, x, y, v = lethal_front[0]
            print(f'nearest_lethal_in_front_outside_footprint: clearance={d:.3f} m, center=({x:.3f},{y:.3f}), cost={v}')
        if lethal_all:
            d, x, y, v = lethal_all[0]
            print(f'nearest_lethal_cell: distance_from_drive_axle={d:.3f} m, drive_axle_frame=({x:.3f},{y:.3f}), cost={v}')
        # Cost 99 is Nav2's inscribed-inflation gradient; it is not a hard
        # occupied cell. DWB scores it and collision checks remain active.
        # Refuse motion only when a hard lethal (100) cell overlaps the full
        # footprint, or when the robot is not stationary at preflight time.
        return 0 if speed < 0.01 and omega < 0.01 and hard_lethal_inside == 0 else 2
    finally:
        node.destroy_node(); rclpy.shutdown()
if __name__ == '__main__': raise SystemExit(main())
