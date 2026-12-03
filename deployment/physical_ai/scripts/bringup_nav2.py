#!/usr/bin/env python3
"""Configure and activate the Nav2 lifecycle nodes in a deterministic order."""
from __future__ import annotations

import argparse
import time

import rclpy
from lifecycle_msgs.srv import ChangeState, GetState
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
CONFIGURE = 1
ACTIVATE = 3
ACTIVE_STATE = 3
INACTIVE_STATE = 2


class Nav2Bringup(Node):
    def __init__(self) -> None:
        super().__init__("robofix_nav2_bringup")
        self.state_clients = {
            name: self.create_client(GetState, f"/{name}/get_state")
            for name in NODES
        }
        self.change_clients = {
            name: self.create_client(ChangeState, f"/{name}/change_state")
            for name in NODES
        }

    def call(self, client, request, timeout: float, description: str):
        if not client.wait_for_service(timeout_sec=timeout):
            raise RuntimeError(f"Service unavailable: {description}")
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=timeout)
        if not future.done():
            raise RuntimeError(f"Timed out: {description}")
        response = future.result()
        if response is None:
            raise RuntimeError(f"Empty service response: {description}")
        return response

    def state(self, name: str, timeout: float):
        response = self.call(
            self.state_clients[name],
            GetState.Request(),
            timeout,
            f"/{name}/get_state",
        )
        return response.current_state.id, response.current_state.label

    def transition(self, name: str, transition_id: int, timeout: float):
        request = ChangeState.Request()
        request.transition.id = transition_id
        label = "configure" if transition_id == CONFIGURE else "activate"
        response = self.call(
            self.change_clients[name],
            request,
            timeout,
            f"/{name}/change_state ({label})",
        )
        if not response.success:
            raise RuntimeError(f"Nav2 refused {label} transition for {name}")
        print(f"{name}: {label} successful", flush=True)

    def ensure_active(self, name: str, timeout: float):
        state_id, label = self.state(name, timeout)
        if state_id == ACTIVE_STATE:
            print(f"{name}: already active", flush=True)
            return
        if state_id == 1:
            self.transition(name, CONFIGURE, timeout)
            state_id, label = self.state(name, timeout)
        if state_id == INACTIVE_STATE:
            self.transition(name, ACTIVATE, timeout)
            state_id, label = self.state(name, timeout)
        if state_id != ACTIVE_STATE:
            raise RuntimeError(
                f"{name} did not reach active state; current state={label} ({state_id})"
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=90.0)
    args = parser.parse_args()
    per_service_timeout = max(3.0, min(20.0, args.timeout))

    rclpy.init()
    node = Nav2Bringup()
    try:
        deadline = time.monotonic() + max(10.0, args.timeout)
        for name in NODES:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RuntimeError("Overall Nav2 bring-up timeout exceeded")
            node.ensure_active(name, min(per_service_timeout, remaining))

        print("All seven Nav2 lifecycle nodes are active.", flush=True)
        return 0
    except Exception as exc:
        print(f"Nav2 bring-up failed: {exc}", flush=True)
        return 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
