# RoboFix AI: SLAM Toolbox + Nav2 deployment

This deployment adds LiDAR mapping and map-based navigation to the existing single-blue-robot Gazebo Fortress simulation. It keeps the existing `autofleet-desktop` simulator and RoboFix Streamlit dashboard; it does not spawn another robot.

## Architecture

- Simulator: `autofleet-desktop` (ROS 2 Humble, Gazebo Fortress, `ros_gz_bridge`, Fast DDS).
- SLAM sidecar: `husarion/slam-toolbox:humble`.
- Nav2 sidecar: `husarion/navigation2:humble`.
- The autonomy sidecars use Cyclone DDS. They share the simulator's network namespace so the ROS graph is visible from both images. The startup script recreates the sidecars each time it runs; this matters after the simulator container is restarted because the old sidecars would otherwise remain attached to its previous network namespace.
- A geometry-based LiDAR self-filter removes only scan endpoints that fall inside the robot's actual chassis-and-wheel footprint. It publishes `/model/vehicle_blue/scan_filtered`.
- SLAM Toolbox consumes the filtered scan and publishes an occupancy grid on `/map` plus the `map -> vehicle_blue/odom` transform.
- Nav2 global and rolling local costmaps consume the filtered scan. The NavFn planner and Regulated Pure Pursuit controller use the configured robot footprint and collision checks.
- Nav2 controller output passes through the velocity smoother and a guarded relay to `/model/vehicle_blue/cmd_vel`.
- The relay clamps forward speed to 0.12 m/s, angular speed to +/-0.25 rad/s, blocks reverse commands and publishes zero after 0.5 seconds without a command.
- Docker health for the Nav2 sidecar checks controller/planner lifecycle state and the filtered LiDAR publisher.

The Humble images are ARM64-compatible. Husarion documents these images for a ROS 2 Humble SLAM + Nav2 container setup:
https://husarion.com/software/docker/examples/

## Start

Make sure the existing single-robot Gazebo simulator is running. From the RoboFix repository root:

```bash
chmod +x deployment/physical_ai/scripts/*.sh
./deployment/physical_ai/scripts/start_autonomy.sh
```

The script checks the simulator topics, starts the self-filter and SLAM, waits for the first `/map` publisher, then launches Nav2 and waits for all seven managed lifecycle nodes to become active. It sends no navigation goal.

If `autofleet-desktop` is stopped and restarted, run this start script again. It removes and recreates only `robofix-slam` and `robofix-nav2`, attaching them to the simulator's current network namespace. It leaves the simulator and dashboard alone.

## Verify

```bash
./deployment/physical_ai/scripts/verify_autonomy.sh
```

The verifier checks the self-filter, SLAM map, seven Nav2 lifecycle states, scan and odometry inputs, TF, both costmaps, action servers, velocity relay and Gazebo command topic.

## Repeatable Nav2 goal benchmark

```bash
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/benchmark_nav2_goal.py --distance 0.20 --timeout 60'
```

The benchmark reads the live `map -> vehicle_blue/chassis` transform, creates a short same-heading forward goal, waits for the Nav2 action result, measures the final position and yaw error in the map frame, and appends the result to `data/maps/nav2_goal_trials.csv`. The goal distance is clamped to 0.10–0.35 m. It does not substitute raw odometry coordinates for map-frame coordinates.

The three recorded simulation trials on 2026-12-03 succeeded:

| Requested distance | Final position error | Final yaw error | Elapsed |
|---:|---:|---:|---:|
| 0.30 m | 0.1432 m | 0.0123 rad | 4.868 s |
| 0.20 m | 0.1402 m | 0.0000 rad | 2.273 s |
| 0.20 m | 0.1419 m | 0.0000 rad | 2.271 s |

All three were short forward tests and finished within the configured 0.15 m position tolerance. They do not establish reliable long-route navigation or obstacle avoidance across the complete arena.

## Save a map

SLAM maps the surroundings observed from the robot's current position and movement. The saved files are labelled partial because the arena has not yet been fully explored. Save the current occupancy grid with:

```bash
./deployment/physical_ai/scripts/save_map.sh robofix_exploration
```

Map files and trial CSVs are stored in `data/maps/`. The checked-in map artifacts are examples of partial simulation maps, not a complete ground-truth arena map.

## Stop

```bash
./deployment/physical_ai/scripts/stop_autonomy.sh
```

Only the two autonomy sidecars are stopped. The Gazebo simulator and dashboard are left untouched.

## Robot-specific tuning and limitations

- The active Gazebo model has a 2.01 m chassis length and about 1.85 m total width across the wheel envelope. Nav2 uses a matching rectangular footprint with 0.03 m padding.
- Regulated Pure Pursuit desired forward speed is capped at 0.12 m/s. Automatic reversing is disabled.
- Recovery actions exposed are spin and wait. The default behavior trees were copied with their `BackUp` recovery leaf removed.
- SLAM uses a 0.05 m grid resolution and loop-closing configuration; loop-closure performance has not been independently benchmarked.
- The current occupancy maps cover only the observed local area. Full-arena exploration, longer multi-obstacle routes, robust recovery behaviour and systematic obstacle-avoidance benchmarks remain outstanding.

This configuration is simulation-only, not a safety certification. Do not connect it to physical hardware.
