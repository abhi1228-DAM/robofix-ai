# Live runtime verification — 3 December 2026

This file records one verified runtime session. Container and ROS graph status can change after restarts; use the verification script to check the current state rather than treating this snapshot as a permanent health guarantee.

## Environment

- MacBook Air with Apple Silicon.
- Docker Desktop.
- Existing `autofleet-desktop` container using ROS 2 Humble and Gazebo Fortress.
- `robofix-slam` using `husarion/slam-toolbox:humble`.
- `robofix-nav2` using `husarion/navigation2:humble`.
- RoboFix Streamlit dashboard listening on `127.0.0.1:8765`.

At verification time, all three Docker containers were running; the Nav2 sidecar health was `healthy`.

## ROS 2 graph checks

| Component | Observed result |
|---|---|
| LiDAR self-filter node | `/robofix_lidar_self_filter` visible |
| Filtered LiDAR | `/model/vehicle_blue/scan_filtered`: one publisher |
| SLAM Toolbox | `/slam_toolbox` visible |
| SLAM map | `/map`: one publisher |
| Map artifact | `robofix_strict_nav_baseline_partial.pgm`, 233 × 237 cells |
| Nav2 controller | active |
| Nav2 smoother | active |
| Nav2 planner | active |
| Nav2 behavior server | active |
| Nav2 BT navigator | active |
| Nav2 waypoint follower | active |
| Nav2 velocity smoother | active |
| Odometry input | one publisher visible |
| TF | three publishers visible |
| Local costmap | one publisher visible |
| Global costmap | one publisher visible |
| `/navigate_to_pose` | action server visible |
| `/navigate_through_poses` | action server visible |
| Guarded velocity relay | node visible; Gazebo command topic connected |

The self-filter log showed increasing scan counts and increasing filtered-return totals during the check. This verifies that it was processing incoming scans in that session; it does not independently prove semantic obstacle recognition.

## Nav2 goal measurements

Four short 0.20 m same-heading forward goals returned `SUCCEEDED` using a 0.05 m controller XY tolerance.

| Trial | Result | Achieved displacement | Position error | Yaw error | Duration |
|---:|---|---:|---:|---:|---:|
| 1 | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.080 s |
| 2 | SUCCEEDED | 0.1580 m | 0.0420 m | 0.0000 rad | 4.281 s |
| 3 | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.264 s |
| 4 | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.276 s |

A separate 0.35 m test returned `ABORTED` after 44.153 s, with 0.9824 m final position error and 2.5254 rad yaw error. The recorded result remains in `data/maps/nav2_goal_trials.csv`; its cause needs further investigation. It must not be counted as a successful goal.

The map is partial. These are short simulation runs, not a statistical long-route benchmark or a physical navigation claim.

## Automated tests

Command:

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib
```

Observed result in this session:

```text
79 passed in 0.19s
```

## Reproduce the live checks

From the RoboFix repository root, while the simulator is running:

```bash
./deployment/physical_ai/scripts/verify_autonomy.sh
```

Run the automated tests separately:

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib
```

Saved map preview: [`docs/images/robofix-slam-map.png`](images/robofix-slam-map.png). Original occupancy map: [`data/maps/robofix_strict_nav_baseline_partial.pgm`](../data/maps/robofix_strict_nav_baseline_partial.pgm).

## Scope not yet established

- Complete full-arena mapping.
- Independently measured SLAM loop-closure quality.
- Reliable long-distance or multi-obstacle navigation.
- Systematic obstacle-avoidance and recovery success rates.
- A trained adaptive or learning controller.
- Physical robot performance or hardware safety.


## Follow-up verification — 4 December 2026

A repeat 0.20 m goal returned `SUCCEEDED` (0.1578 m measured displacement, 0.0422 m final position error, 4.073 s). A subsequent 0.35 m goal returned `ABORTED` after 40.618 s and recorded 1.5565 m displacement with 2.7341 rad yaw error. The second failure is documented in [NAV2_FAILURE_INVESTIGATION_2026-12-04.md](NAV2_FAILURE_INVESTIGATION_2026-12-04.md). A zero-velocity command was published and the next odometry sample reported zero linear and angular velocity.

The autonomy verifier now additionally checks the live `map -> vehicle_blue/odom -> vehicle_blue/chassis` transform chain and fresh odometry via `verify_tf_chain.py`. The full verifier completed successfully after this change. This does not resolve the longer-goal controller failure.
