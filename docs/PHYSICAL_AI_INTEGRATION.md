# RoboFix Edge 2.0 × AutoFleet-Edge: Physical AI integration

**Verification date:** 3 December 2026
**Environment:** Apple Silicon Mac, Docker, ROS 2 Humble, Gazebo Fortress
**Scope:** one blue robot in simulation only

## What is running

RoboFix and AutoFleet-Edge share one single-blue-robot Gazebo world. The simulator publishes odometry, command transport, a 360-sample GPU LiDAR scan and simulation time. The companion AutoFleet navigation package supplies the odometry/base and base/LiDAR TF publishers.

RoboFix reads the live scan, validates finite ranges, converts measurements to 2D returns for the 3D visualization and includes scan frequency in telemetry diagnosis. The autonomy stack consumes a geometry-filtered scan.

The initial sensor validation run on 3 December 2026 recorded:

| Measurement | Value |
|---|---:|
| Odometry rate | 19.965 Hz |
| LiDAR rate | 9.972 Hz |
| Median Gazebo RTF | 1.0 |
| Scan samples | 360 |
| Finite returns | 346 |
| Nearest finite return | 2.0501 m |
| Required ROS 2 application nodes | 3 |
| ROS 2 topics | 8 |

These are historical measurements from that validation sample, not guaranteed values for every run. LiDAR range returns are not semantic object detections.

## Start the integrated environment

Keep the repositories side by side:

- `~/autofleet-edge`
- `~/robofix-edge-2.0`

From the RoboFix root:

```bash
./simulation/start_single_robot.sh
```

This starts the single-robot Gazebo world, bridges odometry/velocity/LiDAR/clock and launches the required TF publishers. It does not send a movement command.

Then start the autonomy runtime:

```bash
./deployment/physical_ai/scripts/start_autonomy.sh
```

The script replaces only the `robofix-slam` and `robofix-nav2` sidecars, confirms that simulator topics are visible, starts the LiDAR self-filter and SLAM, waits for `/map`, starts Nav2 and waits for all seven lifecycle nodes to become active. It does not send a navigation goal.

Start the dashboard:

```bash
source .venv/bin/activate
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8765
```

Open `http://127.0.0.1:8765` on the same Mac.

## Verified autonomy components

The live verification on 3 December 2026 confirmed:

- LiDAR self-filter node `/robofix_lidar_self_filter` and a publisher on `/model/vehicle_blue/scan_filtered`.
- SLAM Toolbox node `/slam_toolbox` and a publisher on `/map`.
- The saved partial map artifact `data/maps/robofix_strict_nav_baseline_partial.pgm` is 233 × 237 cells.
- All seven managed Nav2 lifecycle nodes active: controller, smoother, planner, behavior server, BT navigator, waypoint follower and velocity smoother.
- Filtered scan, odometry and TF visible to Nav2.
- Global and local costmap topics publishing.
- `/navigate_to_pose` and `/navigate_through_poses` action servers available.
- Guarded velocity relay active between Nav2 output and the Gazebo velocity command topic.

The verifier is `deployment/physical_ai/scripts/verify_autonomy.sh`.

## Recorded Nav2 trials

Four 0.20 m same-heading forward goals were executed on 3 December 2026 with an active controller XY goal tolerance of 0.05 m. All four action results were `SUCCEEDED`.

| Trial | Requested goal | Achieved displacement | Final position error | Final yaw error | Elapsed |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.20 m | 0.1581 m | 0.0419 m | 0.0000 rad | 4.080 s |
| 2 | 0.20 m | 0.1580 m | 0.0420 m | 0.0000 rad | 4.281 s |
| 3 | 0.20 m | 0.1581 m | 0.0419 m | 0.0000 rad | 4.264 s |
| 4 | 0.20 m | 0.1581 m | 0.0419 m | 0.0000 rad | 4.276 s |
| **Mean** | **0.20 m** | **0.1581 m** | **0.0419 m** | **0.0000 rad** | **4.225 s** |

A subsequent 0.35 m goal attempt returned `ABORTED` after 44.153 seconds. Its final map-frame position error was 0.9824 m and yaw error was 2.5254 rad. That result remains in the CSV. The cause has not yet been conclusively isolated; it should not be described as a successful long-goal test.

All measurements are from the simulation map frame. They are not independent ground truth or physical robot results. The four short-goal successes do not demonstrate a strong long-route success rate.

The complete trial data, including five earlier 0.15 m-tolerance records and the aborted 0.35 m attempt, is stored in [`data/maps/nav2_goal_trials.csv`](../data/maps/nav2_goal_trials.csv).

## Mapping scope

The occupancy maps in `data/maps/` are intentionally labelled partial. They represent the area observed during the relevant runs, not a complete arena map. Loop-closure performance has not been independently benchmarked. Full-arena exploration, longer multi-obstacle routes, systematic recovery tests and broader navigation benchmarking remain open work.

To save a map:

```bash
./deployment/physical_ai/scripts/save_map.sh robofix_exploration
```

If `autofleet-desktop` is restarted, run `./deployment/physical_ai/scripts/start_autonomy.sh` again after the simulator is ready. This recreates the sidecars in the simulator's current Docker network namespace.

## Evidence, limitations and safety

- The AutoFleet experiment bridge imports CSV records read-only.
- LiDAR ranges are geometric sensor measurements, not object classes.
- Stale or unavailable sensor samples are not presented as current.
- AI explanations do not prove root cause or completed repairs.
- The older operator-approved fixed waypoint workflow is separate from the Nav2 action-based navigation path.
- No physical robot has been tested or authorized by this integration.
- The guarded velocity relay is a simulation configuration, not a physical-hardware safety certification.

See the [deployment guide](../deployment/physical_ai/README.md), [runtime verification record](LIVE_RUNTIME_VERIFICATION_2026-12-03.md) and [RoboFix README](../README.md).
