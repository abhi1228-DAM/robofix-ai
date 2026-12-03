#!/usr/bin/env python3
"""Fast in-process Docker healthcheck for the Nav2 lifecycle and scan input."""
from __future__ import annotations

import rclpy
from lifecycle_msgs.srv import GetState
from rclpy.node import Node

REQUIRED_NODES = ("controller_server", "planner_server")


class HealthProbe(Node):
    def __init__(self) -> None:
        super().__init__("robofix_nav2_health_probe")
        self._state_clients = {
            name: self.create_client(GetState, f"/{name}/get_state")
            for name in REQUIRED_NODES
        }

    def healthy(self) -> bool:
        for name, client in self._state_clients.items():
            if not client.wait_for_service(timeout_sec=0.5):
                return False
            future = client.call_async(GetState.Request())
            rclpy.spin_until_future_complete(self, future, timeout_sec=1.0)
            if not future.done() or future.result() is None:
                return False
            if future.result().current_state.id != 3:
                return False

        publishers = self.get_publishers_info_by_topic(
            "/model/vehicle_blue/scan_filtered"
        )
        return len(publishers) > 0


def main() -> int:
    rclpy.init()
    node = HealthProbe()
    try:
        return 0 if node.healthy() else 1
    except Exception:
        return 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
