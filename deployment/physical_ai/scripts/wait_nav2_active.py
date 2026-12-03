#!/usr/bin/env python3
"""Wait for every managed Nav2 lifecycle node to reach ACTIVE."""
from __future__ import annotations

import argparse
import sys
import time

import rclpy
from lifecycle_msgs.srv import GetState
from rclpy.node import Node

NODES = (
    "controller_server",
    "smoother_server",
    "planner_server",
    "behavior_server",
    "bt_navigator",
    "waypoint_follower",
    "velocity_smoother",
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=90.0)
    args = parser.parse_args()

    rclpy.init()
    node = Node("robofix_nav2_readiness_check")
    clients = {
        name: node.create_client(GetState, f"/{name}/get_state")
        for name in NODES
    }
    deadline = time.monotonic() + max(1.0, args.timeout)
    last = {}

    try:
        while time.monotonic() < deadline and rclpy.ok():
            futures = {}
            for name, client in clients.items():
                if not client.service_is_ready():
                    client.wait_for_service(timeout_sec=0.05)
                if client.service_is_ready():
                    futures[name] = client.call_async(GetState.Request())

            future_deadline = min(deadline, time.monotonic() + 3.0)
            while futures and not all(f.done() for f in futures.values()):
                rclpy.spin_once(node, timeout_sec=0.05)
                if time.monotonic() >= future_deadline:
                    break

            for name, future in futures.items():
                if future.done():
                    try:
                        last[name] = future.result().current_state.label
                    except Exception as exc:  # report service-level errors clearly
                        last[name] = f"ERROR: {exc}"
                else:
                    last[name] = "service timeout"

            for name in NODES:
                last.setdefault(name, "service unavailable")

            if all(last.get(name) == "active" for name in NODES):
                print("All Nav2 lifecycle nodes are active:")
                for name in NODES:
                    print(f"  {name}: active")
                return 0

            time.sleep(0.5)

        print("Nav2 is not fully active:")
        for name in NODES:
            print(f"  {name}: {last.get(name, 'not checked')}")
        return 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    sys.exit(main())
