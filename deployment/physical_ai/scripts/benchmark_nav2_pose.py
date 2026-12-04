#!/usr/bin/env python3
"""Run a bounded Nav2 pose-goal trial from the live drive-axle frame."""
from __future__ import annotations
import argparse
import csv
import math
import time
from datetime import datetime
from pathlib import Path
import rclpy
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener

class PoseTrial(Node):
    def __init__(self):
        super().__init__("robofix_nav2_pose_trial",
            parameter_overrides=[Parameter("use_sim_time", Parameter.Type.BOOL, True)])
        self.tf = Buffer()
        self.listener = TransformListener(self.tf, self)
        self.client = ActionClient(self, NavigateToPose, "/navigate_to_pose")

    def pose(self):
        t = self.tf.lookup_transform("map", "vehicle_blue/drive_axle", Time())
        p, q = t.transform.translation, t.transform.rotation
        yaw = math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))
        return p.x, p.y, yaw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dy", type=float, default=0.35)
    ap.add_argument("--yaw-deg", type=float, default=90.0)
    ap.add_argument("--max-displacement", type=float, default=0.65)
    ap.add_argument("--timeout", type=float, default=25.0)
    ap.add_argument("--csv", default="/maps/nav2_pose_trials.csv")
    args = ap.parse_args()
    rclpy.init()
    n = PoseTrial()
    try:
        if not n.client.wait_for_server(timeout_sec=10):
            raise RuntimeError("NavigateToPose unavailable")
        deadline = time.monotonic()+8
        while time.monotonic()<deadline:
            try: sx, sy, syaw = n.pose(); break
            except Exception: rclpy.spin_once(n, timeout_sec=.1)
        else: raise RuntimeError("map -> drive_axle TF unavailable")
        target_yaw = math.radians(args.yaw_deg)
        g = NavigateToPose.Goal()
        g.pose.header.frame_id="map"
        g.pose.header.stamp=n.get_clock().now().to_msg()
        g.pose.pose.position.x=sx
        g.pose.pose.position.y=sy+args.dy
        g.pose.pose.orientation.z=math.sin(target_yaw/2)
        g.pose.pose.orientation.w=math.cos(target_yaw/2)
        sent=time.monotonic()
        sf=n.client.send_goal_async(g)
        rclpy.spin_until_future_complete(n,sf,timeout_sec=10)
        if not sf.done() or not sf.result() or not sf.result().accepted:
            raise RuntimeError("Navigation goal was not accepted")
        gh=sf.result(); rf=gh.get_result_async()
        cancel_reason=""
        while not rf.done() and time.monotonic()-sent<args.timeout:
            rclpy.spin_once(n,timeout_sec=.05)
            try: x,y,yaw=n.pose()
            except Exception: continue
            if math.hypot(x-sx,y-sy)>args.max_displacement:
                cancel_reason="DISPLACEMENT_LIMIT"; break
        if cancel_reason or not rf.done():
            cf=gh.cancel_goal_async();rclpy.spin_until_future_complete(n,cf,timeout_sec=5)
            rclpy.spin_until_future_complete(n,rf,timeout_sec=5)
            status="SAFETY_CANCELLED_"+cancel_reason if cancel_reason else "TIMEOUT"
        else:
            result=rf.result()
            status={4:"SUCCEEDED",5:"CANCELED",6:"ABORTED"}.get(int(result.status),str(result.status))
        settle=time.monotonic()+1
        fx,fy,fyaw=sx,sy,syaw
        while time.monotonic()<settle:
            try:fx,fy,fyaw=n.pose()
            except Exception:pass
            rclpy.spin_once(n,timeout_sec=.05)
        err=math.hypot(fx-g.pose.pose.position.x,fy-g.pose.pose.position.y)
        yawerr=abs((fyaw-target_yaw+math.pi)%(2*math.pi)-math.pi)
        print(f"status: {status}")
        print(f"start: ({sx:.4f},{sy:.4f},{math.degrees(syaw):.2f} deg)")
        print(f"goal: ({g.pose.pose.position.x:.4f},{g.pose.pose.position.y:.4f},{math.degrees(target_yaw):.2f} deg)")
        print(f"final: ({fx:.4f},{fy:.4f},{math.degrees(fyaw):.2f} deg)")
        print(f"position_error_m: {err:.4f}")
        print(f"yaw_error_rad: {yawerr:.4f}")
        print(f"displacement_m: {math.hypot(fx-sx,fy-sy):.4f}")
        elapsed = time.monotonic()-sent
        print(f"elapsed_wall_s: {elapsed:.3f}")
        if args.csv:
            csv_path = Path(args.csv)
            csv_path.parent.mkdir(parents=True, exist_ok=True)
            row = {
                "date_local": datetime.now().astimezone().date().isoformat(),
                "status": status,
                "goal_dy_m": args.dy,
                "goal_yaw_deg": args.yaw_deg,
                "start_x_map_m": sx,
                "start_y_map_m": sy,
                "start_yaw_rad": syaw,
                "goal_x_map_m": g.pose.pose.position.x,
                "goal_y_map_m": g.pose.pose.position.y,
                "goal_yaw_rad": target_yaw,
                "final_x_map_m": fx,
                "final_y_map_m": fy,
                "final_yaw_rad": fyaw,
                "final_position_error_m": err,
                "final_yaw_error_rad": yawerr,
                "achieved_displacement_m": math.hypot(fx-sx,fy-sy),
                "elapsed_wall_s": elapsed,
            }
            exists = csv_path.exists() and csv_path.stat().st_size > 0
            with csv_path.open("a", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(row), lineterminator="\n")
                if not exists:
                    writer.writeheader()
                writer.writerow(row)
            print(f"trial_csv: {csv_path}")
        return 0 if status=="SUCCEEDED" else 1
    finally:
        n.destroy_node();rclpy.shutdown()
if __name__=="__main__": raise SystemExit(main())
