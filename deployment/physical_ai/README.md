# RoboFix Edge 2.0: SLAM Toolbox + Nav2 deployment

This deployment adds LiDAR mapping and map-based navigation to the existing single-blue-robot Gazebo Fortress simulation. It retains the existing simulator and Streamlit dashboard and does not spawn another robot.

## Architecture and geometry

- ROS 2 Humble and Gazebo Fortress run in autofleet-desktop. SLAM and Nav2 run in ARM64-compatible sidecar containers.
- Gazebo odometry represents the model origin. The odometry TF broadcaster publishes separate vehicle_blue/chassis and vehicle_blue/drive_axle child frames.
- Chassis origin relative to model: (-0.151427, 0, 0.175) m.
- Differential-drive axle relative to model: (0.554283, 0, -0.025) m.
- Chassis-to-drive-axle transform: (0.705710, 0, -0.200) m.
- Drive wheels are axle-aligned cylinders, radius 0.30 m and width 0.12 m; the rear caster remains spherical. Wheel inertias match solid cylinders.
- LiDAR relative to chassis: (0.801427, 0, 0.275) m.
- The geometry-based self-filter publishes /model/vehicle_blue/scan_filtered.
- SLAM Toolbox and Nav2 use vehicle_blue/drive_axle as their base frame. Chassis and LiDAR remain separate TF frames.
- Costmap footprint relative to the drive axle: x=[-1.711, 0.300] m and y=[-0.685, 0.685] m, with 0.03 m padding.
- NavFn and Regulated Pure Pursuit retain obstacle marking, ray clearing and collision checking.
- The guarded velocity relay caps forward speed at 0.12 m/s, angular speed at +/-0.25 rad/s, blocks reverse commands and publishes zero after 0.5 seconds without a command.
- Default behavior trees fail fast; they do not invoke blind spin, automatic costmap clearing or repeated recovery loops.

## Start

~~~bash
./simulation/start_single_robot.sh
./deployment/physical_ai/scripts/start_autonomy.sh
~~~

The simulator startup verifies live clock, odometry, LiDAR and command endpoints. The autonomy startup starts the separate Gazebo GUI client on the VNC display (unless `START_GAZEBO_GUI=0` is set), checks live inputs as the same ubuntu user as the bridge, starts the self-filter and SLAM, waits for the map, then activates all seven Nav2 lifecycle nodes. It sends no navigation goal. Open the Gazebo desktop at `http://127.0.0.1:6080/` on the Mac running Docker. The GUI helper avoids duplicate clients and prevents the MATE screensaver from covering the simulator.

## Verify

~~~bash
./deployment/physical_ai/scripts/verify_autonomy.sh
~~~

This checks the self-filter, map, lifecycle nodes, sensors, the complete map/odometry/drive-axle/chassis/LiDAR TF chain, costmaps, navigation actions, relay, Gazebo command topic and stationary footprint clearance.

## Forward-goal benchmark

~~~bash
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/benchmark_nav2_goal.py --distance 0.35 --timeout 15 --max-position-overshoot 0.12 --max-yaw-deviation 0.35 --csv /maps/nav2_goal_trials.csv'
~~~

Post-correction 4 December results:

| Requested | Result | Displacement | Position error | Yaw error | Elapsed |
|---:|---|---:|---:|---:|---:|
| 0.20 m | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.082 s |
| 0.35 m | SUCCEEDED | 0.3088 m | 0.0413 m | 0.0037 rad | 7.762 s |
| 0.35 m | SUCCEEDED | 0.3082 m | 0.0434 m | 0.0398 rad | 7.176 s |

The configured XY goal tolerance is 0.05 m. Older failures/cancellations remain in data/maps/nav2_goal_trials.csv as an audit trail.

## Pose-goal and waypoint benchmark

~~~bash
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/benchmark_nav2_pose.py --dy 0.75 --yaw-deg 90 --max-displacement 0.95 --timeout 25 --csv /maps/nav2_pose_trials.csv'
~~~

Seven bounded trials succeeded: one lateral turn and six northbound waypoints. Position errors were 0.0418–0.0438 m; yaw errors were 0.0076–0.1453 rad. See data/maps/nav2_pose_trials.csv.

## Save a map

~~~bash
./deployment/physical_ai/scripts/save_map.sh robofix_exploration
~~~

Latest saved map: data/maps/robofix_arena_explored_20261204.pgm and .yaml. It is 269 × 239 cells at 0.05 m resolution; 49,818 of 64,291 cells were known (77.5%). It is a partial map, not a complete ground-truth arena map.

## Tests

~~~bash
PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib
~~~

Latest result: **112 passed**.

## Stop

~~~bash
./deployment/physical_ai/scripts/stop_autonomy.sh
~~~

Only the autonomy sidecars are stopped; the simulator and dashboard remain running.

## Remaining validation

- Full-arena mapping and ground-truth map-quality scoring.
- Systematic navigation around all arena obstacles and in multiple directions.
- Long-route success rate, path length, clearance and recovery benchmarks.
- Fresh end-to-end screen recording of the current runtime.
- Physical hardware has not been tested; this is simulation-only, not a safety certification.
