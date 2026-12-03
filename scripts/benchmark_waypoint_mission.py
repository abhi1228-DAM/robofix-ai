#!/usr/bin/env python3
"""Run a fixed three-trial waypoint benchmark in the local RoboFix Gazebo world.

This script is intentionally restricted to the named simulation container and
one blue robot. It stops the sequence after the first non-verified result.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
CONTAINER = "autofleet-desktop"
TRIALS = 3


def main() -> int:
    running = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", CONTAINER],
        capture_output=True, text=True, timeout=8, check=False,
    )
    if running.returncode != 0 or running.stdout.strip().lower() != "true":
        print("REFUSED: named local Gazebo container is not running; no mission started.")
        return 2

    from industrial_mission import run_industrial_mission

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = ROOT / "data" / f"waypoint_benchmark_{timestamp}.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "trial", "status", "controller_status", "elapsed_seconds",
        "start_x_m", "start_y_m", "end_x_m", "end_y_m",
        "displacement_m", "final_goal_error_m", "stop_command_returncode",
        "verified_at", "simulation_container",
    ]
    rows = []
    for trial in range(1, TRIALS + 1):
        print(f"\n=== WAYPOINT BENCHMARK TRIAL {trial}/{TRIALS} ===", flush=True)
        result = run_industrial_mission(
            "blue", on_progress=lambda message: print(message, flush=True)
        )
        before = result.get("before") or {}
        after = result.get("after") or {}
        row = {
            "trial": trial,
            "status": result.get("status"),
            "controller_status": result.get("controller_status"),
            "elapsed_seconds": result.get("elapsed_seconds"),
            "start_x_m": before.get("position_x_m"),
            "start_y_m": before.get("position_y_m"),
            "end_x_m": after.get("position_x_m"),
            "end_y_m": after.get("position_y_m"),
            "displacement_m": result.get("displacement_m"),
            "final_goal_error_m": result.get("final_goal_error_m"),
            "stop_command_returncode": result.get("host_stop_command_returncode"),
            "verified_at": result.get("verified_at"),
            "simulation_container": result.get("simulation_container"),
        }
        rows.append(row)
        print("TRIAL_RESULT:", row, flush=True)
        if result.get("status") != "MISSION_COMPLETE":
            print("Stopping benchmark after first non-verified result.", flush=True)
            break
        if trial < TRIALS:
            time.sleep(2)

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nBENCHMARK_CSV: {output}", flush=True)
    print(f"VERIFIED_TRIALS: {sum(r['status'] == 'MISSION_COMPLETE' for r in rows)}/{TRIALS}", flush=True)
    return 0 if len(rows) == TRIALS and all(r["status"] == "MISSION_COMPLETE" for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
