"""Read-only bridge for importing AutoFleet navigation experiment CSV logs.

The bridge copies the CSV from the existing ROS 2 container to a temporary
host file, validates its schema and values, and returns aggregate metrics.
It never publishes ROS messages or changes the simulation.
"""
from __future__ import annotations

import csv
import math
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
from typing import Iterable

CONTAINER = "autofleet-desktop"
CONTAINER_CSV = "/home/ubuntu/experiments/navigation_runs.csv"
EXPECTED_FIELDS = {
    "run_id", "started_at_utc", "ended_at_utc", "goal_x_m", "goal_y_m",
    "initial_x_m", "initial_y_m", "final_x_m", "final_y_m",
    "odometry_frame", "duration_s", "path_length_m", "final_error_m",
    "outcome", "odometry_samples",
}
_NUMERIC_FIELDS = (
    "goal_x_m", "goal_y_m", "initial_x_m", "initial_y_m",
    "final_x_m", "final_y_m", "duration_s", "path_length_m",
    "final_error_m", "odometry_samples",
)
_OUTCOME_GUIDANCE = {
    "STALE_ODOMETRY": "Repeated stale-feedback outcomes warrant checking whether Gazebo is paused or stalled and whether odometry timestamps advance.",
    "BRIDGE_LOST": "Repeated bridge-loss outcomes warrant checking ROS-Gazebo bridge discovery and the active velocity/odometry connections.",
    "TIMEOUT": "Repeated timeouts warrant reviewing target reachability, controller tuning and the run environment; a timeout alone does not identify the cause.",
    "ODOMETRY_FAULT": "Repeated odometry-fault outcomes warrant inspecting message validity, frame consistency and simulation-time resets.",
    "NO_PROGRESS": "Repeated no-progress outcomes warrant checking whether the robot is blocked, the goal is reachable and fresh odometry reflects motion.",
    "MISSION_TIMEOUT": "Repeated mission timeouts warrant reviewing the fixed waypoint assumptions and collecting a controlled trace.",
    "SAFETY_DISTANCE_LIMIT": "A distance-limit stop is a safety outcome; inspect the trace and scene before changing any controller limits.",
    "CANCELLED": "Cancellation is an operator outcome and is not automatically classified as a system fault.",
}


def _finite_number(value: str, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric field: {field}") from exc
    if not math.isfinite(number):
        raise ValueError(f"Non-finite numeric field: {field}")
    return number


def _validated_rows(rows: Iterable[dict]) -> tuple[list[dict], int]:
    valid = []
    rejected = 0
    for raw in rows:
        try:
            row = dict(raw)
            if not EXPECTED_FIELDS.issubset(row):
                raise ValueError("Missing experiment fields")
            if not row.get("run_id") or not row.get("odometry_frame"):
                raise ValueError("Missing run identity or odometry frame")
            outcome = str(row.get("outcome", "")).strip().upper()
            if not outcome:
                raise ValueError("Missing outcome")
            numbers = {field: _finite_number(row[field], field) for field in _NUMERIC_FIELDS}
            if any(numbers[field] < 0 for field in ("duration_s", "path_length_m", "final_error_m", "odometry_samples")):
                raise ValueError("Negative run metric")
            valid.append({
                "run_id": str(row["run_id"]),
                "started_at_utc": str(row.get("started_at_utc", "")),
                "ended_at_utc": str(row.get("ended_at_utc", "")),
                "goal_x_m": numbers["goal_x_m"],
                "goal_y_m": numbers["goal_y_m"],
                "initial_x_m": numbers["initial_x_m"],
                "initial_y_m": numbers["initial_y_m"],
                "final_x_m": numbers["final_x_m"],
                "final_y_m": numbers["final_y_m"],
                "odometry_frame": str(row["odometry_frame"]),
                "duration_s": numbers["duration_s"],
                "path_length_m": numbers["path_length_m"],
                "final_error_m": numbers["final_error_m"],
                "outcome": outcome,
                "odometry_samples": int(numbers["odometry_samples"]),
            })
        except (KeyError, TypeError, ValueError):
            rejected += 1
    return valid, rejected


def summarize_rows(rows: Iterable[dict], source: str = "local CSV") -> dict:
    """Validate run records and calculate descriptive, non-causal metrics."""
    valid, rejected = _validated_rows(rows)
    if not valid:
        return {
            "status": "EMPTY" if rejected == 0 else "INVALID",
            "source": source,
            "run_count": 0,
            "rejected_rows": rejected,
            "outcome_counts": {},
            "success_rate_percent": None,
            "mean_duration_s": None,
            "mean_path_length_m": None,
            "mean_final_error_m": None,
            "median_final_error_m": None,
            "runs": [],
            "limitations": "No valid AutoFleet experiment rows were available.",
        }

    outcomes: dict[str, int] = {}
    for row in valid:
        outcomes[row["outcome"]] = outcomes.get(row["outcome"], 0) + 1
    errors = [row["final_error_m"] for row in valid]
    insights = [
        {"outcome": outcome, "count": count, "interpretation": _OUTCOME_GUIDANCE[outcome]}
        for outcome, count in sorted(outcomes.items())
        if outcome in _OUTCOME_GUIDANCE and count > 0
    ]
    return {
        "status": "AVAILABLE",
        "source": source,
        "run_count": len(valid),
        "rejected_rows": rejected,
        "outcome_counts": outcomes,
        "outcome_insights": insights,
        "success_rate_percent": round(outcomes.get("ARRIVED", 0) / len(valid) * 100, 2),
        "mean_duration_s": round(statistics.mean(row["duration_s"] for row in valid), 4),
        "mean_path_length_m": round(statistics.mean(row["path_length_m"] for row in valid), 4),
        "mean_final_error_m": round(statistics.mean(errors), 4),
        "median_final_error_m": round(statistics.median(errors), 4),
        "runs": valid[-20:],
        "limitations": (
            "Descriptive statistics from logged odometry runs only. They do not establish "
            "ground-truth accuracy, obstacle avoidance, repeatability across environments, "
            "or improvement over a baseline unless a controlled comparison is performed."
        ),
    }


def summarize_csv(path: str | os.PathLike, source: str | None = None) -> dict:
    """Read and summarize an experiment CSV from a local path."""
    csv_path = Path(path).expanduser()
    if not csv_path.is_file():
        return {"status": "UNAVAILABLE", "source": str(csv_path), "reason": "Experiment CSV does not exist."}
    try:
        with csv_path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            fields = set(reader.fieldnames or [])
            if not EXPECTED_FIELDS.issubset(fields):
                return {"status": "INVALID", "source": str(csv_path), "reason": "CSV schema does not match AutoFleet experiment logger."}
            return summarize_rows(reader, source=source or str(csv_path))
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"status": "UNAVAILABLE", "source": str(csv_path), "reason": f"Could not read experiment CSV: {type(exc).__name__}: {exc}"}


def import_container_history(
    container: str = CONTAINER,
    container_csv: str = CONTAINER_CSV,
    docker_runner=subprocess.run,
) -> dict:
    """Copy the known AutoFleet CSV out of Docker and summarize it read-only."""
    if container != CONTAINER or container_csv != CONTAINER_CSV:
        raise ValueError("Only the configured AutoFleet container and CSV path are supported.")
    with tempfile.TemporaryDirectory(prefix="robofix-autofleet-") as temp_dir:
        destination = str(Path(temp_dir) / "navigation_runs.csv")
        try:
            result = docker_runner(
                ["docker", "cp", f"{container}:{container_csv}", destination],
                capture_output=True,
                text=True,
                timeout=12,
                check=False,
            )
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as exc:
            return {"status": "UNAVAILABLE", "source": f"{container}:{container_csv}", "reason": f"Docker copy unavailable: {type(exc).__name__}: {exc}"}
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "Docker copy failed").strip()
            return {"status": "UNAVAILABLE", "source": f"{container}:{container_csv}", "reason": detail[-500:]}
        return summarize_csv(destination, source=f"{container}:{container_csv}")


def load_experiment_history(local_path: str | os.PathLike | None = None) -> dict:
    """Prefer an explicit/local CSV; otherwise import from the ROS container."""
    candidate = local_path or os.environ.get("AUTOFLEET_EXPERIMENTS_CSV")
    if candidate:
        local = summarize_csv(candidate)
        if local.get("status") != "UNAVAILABLE":
            return local
    default_local = Path.home() / "autofleet-edge" / "experiments" / "navigation_runs.csv"
    if default_local.is_file():
        return summarize_csv(default_local)
    return import_container_history()
