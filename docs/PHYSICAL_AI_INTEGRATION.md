# RoboFix AI × AutoFleet-Edge integration

## What is live

RoboFix and AutoFleet-Edge share one blue-robot Gazebo world. The running simulator publishes odometry, velocity-command transport, a real 360-ray LiDAR scan and the simulation clock. The AutoFleet navigation package supplies the odometry-to-base TF broadcaster and the static base-to-LiDAR transform. RoboFix reads the current scan, validates finite ranges, plots measured returns in the 3D scene and includes scan frequency in telemetry diagnosis.

The initial sensor validation run on 2026-12-03 reported:

| Measurement | Value |
|---|---:|
| Odometry rate | 19.965 Hz |
| LiDAR rate | 9.972 Hz |
| Gazebo median RTF | 1.0 |
| Scan samples | 360 |
| Finite scan returns | 346 |
| Nearest finite return | 2.0501 m |
| Required ROS 2 application nodes | 3 |
| ROS 2 topics | 8 |

Those are measurements from the validated scene at that time. LiDAR range returns are not semantic object detections.

## Start the integrated environment

Keep these repositories side by side in the Mac home directory:

- `~/autofleet-edge`
- `~/robofix-ai`

From `~/robofix-ai`:

```bash
./simulation/start_single_robot.sh
```

The simulator start script copies/builds the AutoFleet navigation package, starts the single-robot Gazebo world, bridges odometry/velocity/LiDAR/clock and launches both TF publishers. It does not issue a movement command.

Then start RoboFix:

```bash
.venv/bin/python -m streamlit run app.py \
  --server.address 127.0.0.1 \
  --server.port 8765
```

The dashboard's 3D scene refreshes live odometry and LaserScan measurements. The Live Monitoring tab reports current scan points, nearest returns and front clearance. Telemetry diagnosis measures odometry and LiDAR rates against the explicit 20 Hz and 10 Hz Gazebo settings, adjusted by the observed median RTF.

## SLAM Toolbox and Nav2 runtime deployment

The SLAM Toolbox and Nav2 stack now run in two ARM64-compatible ROS 2 Humble sidecar containers alongside the existing `autofleet-desktop` simulator. The deployment instructions and scripts are in [`deployment/physical_ai/README.md`](../deployment/physical_ai/README.md).

Verified runtime components:

- A geometric LiDAR self-filter uses the measured LiDAR-to-chassis transform and the actual chassis-plus-wheel footprint. It publishes `/model/vehicle_blue/scan_filtered`, leaving external obstacle returns intact.
- SLAM Toolbox consumes that scan, publishes `/map` as an occupancy grid and publishes the `map -> vehicle_blue/odom` transform.
- Nav2's seven managed lifecycle nodes become active: controller, smoother, planner, behavior server, BT navigator, waypoint follower and velocity smoother.
- Both global and local costmaps publish; their obstacle layers subscribe to the filtered LiDAR scan.
- `/navigate_to_pose` and `/navigate_through_poses` action servers are available.
- A guarded velocity relay connects Nav2's smoothed output to the Gazebo command topic. Its limits are simulation configuration, not a physical-robot safety certificate.
- The Docker Nav2 healthcheck uses ROS lifecycle readiness and the filtered scan publisher.

### Measured short-goal results

Three same-heading forward goals were executed through Nav2's `NavigateToPose` action on 2026-12-03. All returned `SUCCEEDED`:

| Requested distance | Final position error | Final yaw error | Elapsed wall time |
|---:|---:|---:|---:|
| 0.30 m | 0.1432 m | 0.0123 rad | 4.868 s |
| 0.20 m | 0.1402 m | 0.0000 rad | 2.273 s |
| 0.20 m | 0.1419 m | 0.0000 rad | 2.271 s |

The configured position tolerance is 0.15 m. These results demonstrate short forward-goal execution in the simulation only; they are not a long-route success-rate benchmark or evidence of full-arena obstacle avoidance.

### Mapping scope and remaining validation

The occupancy grids saved in `data/maps/` are deliberately labelled partial. They show the local environment observed during those runs, not a completed map of the full arena. SLAM loop-closing configuration is enabled but has not been independently benchmarked. Longer multi-obstacle routes, broader obstacle-avoidance tests, repeatable recovery tests and full-arena exploration remain to be completed.

If `autofleet-desktop` is restarted, rerun `./deployment/physical_ai/scripts/start_autonomy.sh` after the simulator is live. The script recreates the two sidecars so they attach to the simulator's current Docker network namespace.

## Evidence and limitations

- The experiment-history bridge imports AutoFleet CSV records read-only.
- LiDAR returns are sampled from `/model/vehicle_blue/scan` and converted to 2D points; the autonomy stack uses the self-filtered `/model/vehicle_blue/scan_filtered`.
- A stale or unavailable scan is labelled and is not presented as current.
- AI explanations do not establish root cause or prove a repair.
- The operator-approved bounded waypoint workflow remains separate from the new Nav2 action path.
- No physical robot has been tested or authorized by this integration.
