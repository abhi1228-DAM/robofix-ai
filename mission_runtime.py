"""Thread-safe background execution registry for RoboFix Gazebo missions.

The Streamlit script never blocks while the ROS 2 mission controller runs.
Progress is retained in this process and exposed as copy-only snapshots.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import re
import threading
import time
import uuid
from typing import Callable

from industrial_mission import run_industrial_mission

_ALLOWED_VEHICLES = {"blue", "green"}
_PROGRESS_POSITION = re.compile(
    r"position\s*\(([-+]?\d+(?:\.\d+)?),\s*([-+]?\d+(?:\.\d+)?)\)\s*m;\s*"
    r"([-+]?\d+(?:\.\d+)?)\s*m\s+remaining",
    re.IGNORECASE,
)


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _progress_record(message: str) -> dict:
    text = str(message)
    record = {"at": _timestamp(), "message": text}
    match = _PROGRESS_POSITION.search(text)
    if match:
        try:
            record["x_m"] = float(match.group(1))
            record["y_m"] = float(match.group(2))
            record["remaining_m"] = max(0.0, float(match.group(3)))
        except ValueError:
            pass
    return record


class MissionRunner:
    """Run at most one approved mission concurrently in a daemon worker."""

    def __init__(self, mission_function: Callable | None = None):
        self._mission_function = mission_function or run_industrial_mission
        self._lock = threading.RLock()
        self._tasks: dict[str, dict] = {}
        self._active_task_id: str | None = None

    def start(self, vehicle: str) -> str:
        if vehicle not in _ALLOWED_VEHICLES:
            raise ValueError("Only the configured blue or green Gazebo vehicle is supported.")

        task_id = uuid.uuid4().hex
        now = _timestamp()
        with self._lock:
            if self._active_task_id is not None:
                active = self._tasks.get(self._active_task_id, {})
                if active.get("status") == "RUNNING":
                    raise RuntimeError("A RoboFix Gazebo mission is already running. Wait for it to finish before starting another.")
            self._tasks[task_id] = {
                "task_id": task_id,
                "vehicle": vehicle,
                "status": "RUNNING",
                "started_at": now,
                "updated_at": now,
                "progress": [],
                "result": None,
                "error": None,
            }
            self._active_task_id = task_id

        worker = threading.Thread(
            target=self._run,
            args=(task_id, vehicle),
            name=f"robofix-mission-{vehicle}-{task_id[:8]}",
            daemon=True,
        )
        worker.start()
        return task_id

    def _append_progress(self, task_id: str, message: str) -> None:
        record = _progress_record(message)
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return
            task["progress"].append(record)
            task["progress"] = task["progress"][-100:]
            task["updated_at"] = _timestamp()

    def _run(self, task_id: str, vehicle: str) -> None:
        try:
            result = self._mission_function(
                vehicle,
                on_progress=lambda message: self._append_progress(task_id, message),
            )
            if not isinstance(result, dict):
                raise TypeError("Industrial mission controller returned a non-dictionary result.")
            status = str(result.get("status") or "UNKNOWN")
            with self._lock:
                task = self._tasks.get(task_id)
                if task is not None:
                    task["result"] = result
                    task["status"] = status
                    task["updated_at"] = _timestamp()
        except BaseException as exc:
            with self._lock:
                task = self._tasks.get(task_id)
                if task is not None:
                    task["status"] = "WORKER_FAILED"
                    task["error"] = f"{type(exc).__name__}: {exc}"
                    task["updated_at"] = _timestamp()
        finally:
            with self._lock:
                if self._active_task_id == task_id:
                    self._active_task_id = None

    def snapshot(self, task_id: str) -> dict | None:
        with self._lock:
            task = self._tasks.get(task_id)
            return deepcopy(task) if task is not None else None


_default_runner = MissionRunner()


def start_industrial_mission_background(vehicle: str) -> str:
    """Start a background mission after the UI has obtained operator approval."""
    return _default_runner.start(vehicle)


def get_industrial_mission_snapshot(task_id: str) -> dict | None:
    """Return a safe copy of the mission state for Streamlit rendering."""
    return _default_runner.snapshot(task_id)
