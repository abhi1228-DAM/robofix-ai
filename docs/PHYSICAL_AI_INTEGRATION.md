# RoboFix AI × AutoFleet-Edge integration

## What is live now

The RoboFix dashboard and AutoFleet-Edge simulation share one blue-robot Gazebo world. The simulation publishes odometry, velocity-command transport, a real 360-ray LiDAR scan and the simulation clock. AutoFleet's navigation package supplies the odometry-to-base TF broadcaster and the static base-to-LiDAR transform. RoboFix reads the current scan, validates finite ranges, plots measured returns in the 3D scene and includes scan frequency in telemetry diagnosis.

The current measured run (2026-12-03) reported:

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

The LiDAR sample is actual Gazebo sensor output. It is not semantic object detection, a saved map or proof that the robot can avoid obstacles autonomously.

## Start the integrated environment

Keep these repositories side by side in the Mac home directory:

- `~/autofleet-edge`
- `~/robofix-ai`

From `~/robofix-ai`:

```bash
./simulation/start_single_robot.sh
```

The script copies and builds the AutoFleet navigation package, starts the single-robot Gazebo world, bridges odometry/velocity/LiDAR/clock and launches both TF publishers. It does not issue a movement command.

Then start RoboFix:

```bash
.venv/bin/python -m streamlit run app.py \
  --server.address 127.0.0.1 \
  --server.port 8765
```

The dashboard's 3D scene refreshes live odometry and LaserScan measurements. The Live Monitoring tab reports current scan points, nearest returns and front clearance. Telemetry diagnosis measures odometry and LiDAR rates against the explicit 20 Hz and 10 Hz Gazebo settings, adjusted by the observed median RTF.

## SLAM and Nav2 status

AutoFleet contains a ROS 2 package with SLAM Toolbox and Nav2 configuration/launch files. The live LiDAR and TF layers are verified. SLAM Toolbox and Nav2 runtime packages could not be installed in the development container because its configured package repositories returned HTTP 403. Mapping, map persistence, Nav2 goal execution and obstacle avoidance remain unverified and must not be presented as completed features.

## Evidence and limitations

- The experiment-history bridge imports AutoFleet CSV records read-only.
- LiDAR returns are sampled from `/model/vehicle_blue/scan` and converted to 2D points.
- A stale or unavailable scan is labelled and is not presented as current.
- AI explanations do not establish root cause or prove a repair.
- The mission workflow remains an operator-approved, bounded simulation demonstration.
- No physical robot has been tested or authorized by this integration.
