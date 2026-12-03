import threading
import time

import pytest

from mission_runtime import MissionRunner


def wait_for_terminal(runner, task_id, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        snapshot = runner.snapshot(task_id)
        if snapshot and snapshot["status"] != "RUNNING":
            return snapshot
        time.sleep(0.01)
    raise AssertionError("Mission worker did not finish before timeout")


def test_background_worker_captures_progress_and_result():
    def fake_mission(vehicle, on_progress=None):
        assert vehicle == "blue"
        on_progress("Preflight passed")
        on_progress("DRIVING — position (0.12, 2.00) m; 0.63 m remaining.")
        return {"status": "MISSION_COMPLETE", "displacement_m": 0.75}

    runner = MissionRunner(fake_mission)
    task_id = runner.start("blue")
    snapshot = wait_for_terminal(runner, task_id)

    assert snapshot["status"] == "MISSION_COMPLETE"
    assert snapshot["result"]["displacement_m"] == 0.75
    assert len(snapshot["progress"]) == 2
    assert snapshot["progress"][1]["x_m"] == 0.12
    assert snapshot["progress"][1]["remaining_m"] == 0.63


def test_runner_rejects_unknown_vehicle():
    runner = MissionRunner(lambda vehicle, on_progress=None: {"status": "OK"})
    with pytest.raises(ValueError):
        runner.start("warehouse_robot")


def test_runner_prevents_concurrent_missions():
    entered = threading.Event()
    release = threading.Event()

    def slow_mission(vehicle, on_progress=None):
        entered.set()
        release.wait(1.0)
        return {"status": "MISSION_COMPLETE"}

    runner = MissionRunner(slow_mission)
    task_id = runner.start("blue")
    assert entered.wait(1.0)
    with pytest.raises(RuntimeError):
        runner.start("green")
    release.set()
    assert wait_for_terminal(runner, task_id)["status"] == "MISSION_COMPLETE"


def test_worker_exception_is_reported():
    def broken_mission(vehicle, on_progress=None):
        raise RuntimeError("test controller failure")

    runner = MissionRunner(broken_mission)
    task_id = runner.start("green")
    snapshot = wait_for_terminal(runner, task_id)

    assert snapshot["status"] == "WORKER_FAILED"
    assert "test controller failure" in snapshot["error"]
