# RoboFix Edge 2.0: SLAM Toolbox + Nav2 deployment

This deployment adds LiDAR mapping and map-based navigation to the existing single-blue-robot Gazebo Fortress simulation. It keeps the existing `autofleet-desktop` simulator and RoboFix Streamlit dashboard; it does not spawn another robot.

## Architecture

- Simulator: `autofleet-desktop` (ROS 2 Humble, Gazebo Fortress, `ros_gz_bridge`, Fast DDS).
- SLAM sidecar: `husarion/slam-toolbox:humble`.
- Nav2 sidecar: `husarion/navigation2:humble`.
- The autonomy sidecars use Cyclone DDS and share the simulator's current network namespace. The startup script recreates both sidecars after each launch so they cannot remain attached to a stale namespace following a simulator restart.
- A geometry-based LiDAR self-filter removes only scan endpoints inside the actual chassis-and-wheel envelope. It publishes `/model/vehicle_blue/scan_filtered`.
- SLAM Toolbox consumes the filtered scan and publishes an occupancy grid on `/map` plus the `map -> vehicle_blue/odom` transform.
- Nav2 global and rolling local costmaps consume the filtered scan. The NavFn planner and Regulated Pure Pursuit controller retain obstacle marking, ray clearing and collision checking.
- Nav2 controller output passes through the velocity smoother and a guarded relay to `/model/vehicle_blue/cmd_vel`.
- The relay clamps forward speed to 0.12 m/s, angular speed to +/-0.25 rad/s, blocks reverse commands and publishes zero after 0.5 seconds without a command.
- Nav2's built-in lifecycle auto-start is disabled. `bringup_nav2.py` configures and activates the seven managed nodes in a deterministic sequence, then `wait_nav2_active.py` verifies every node.
- The Docker healthcheck uses a single in-process ROS 2 probe for controller/planner lifecycle state and the filtered LiDAR publisher; it does not spawn repeated ROS CLI subprocesses.

The Humble images are ARM64-compatible. Husarion documents these images for a ROS 2 Humble SLAM + Nav2 container setup:
https://husarion.com/software/docker/examples/

## Start

Make sure the existing single-robot Gazebo simulator is running. From the RoboFix repository root:

```bash
chmod +x deployment/physical_ai/scripts/*.sh
./deployment/physical_ai/scripts/start_autonomy.sh
```

The script checks the simulator topics, starts the self-filter and SLAM, waits for the first `/map` publisher, starts Nav2 with lifecycle auto-start disabled, and then invokes `bringup_nav2.py`. It waits for all seven lifecycle nodes to become active. It sends no navigation goal.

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

The benchmark reads the live `map -> vehicle_blue/chassis` transform and the controller's configured `goal_checker.xy_goal_tolerance`. It creates a short same-heading forward goal, waits for the Nav2 action result, then measures achieved displacement and final position/yaw error in the map frame. The goal distance is clamped to 0.10–0.35 m. The CSV records the tolerance used for every trial, so results from different controller settings are not mixed silently.

### Strict 0.05 m tolerance baseline

Four repeated 0.20 m same-heading forward goals were run on 3 December 2026 with the controller XY goal tolerance set to 0.05 m. All four returned `SUCCEEDED`:

| Trial | Requested | Achieved displacement | Final position error | Final yaw error | Elapsed |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.20 m | 0.1581 m | 0.0419 m | 0.0000 rad | 4.080 s |
| 2 | 0.20 m | 0.1580 m | 0.0420 m | 0.0000 rad | 4.281 s |
| 3 | 0.20 m | 0.1581 m | 0.0419 m | 0.0000 rad | 4.264 s |
| 4 | 0.20 m | 0.1581 m | 0.0419 m | 0.0000 rad | 4.276 s |
| **Mean** | **0.20 m** | **0.1581 m** | **0.0419 m** | **0.0000 rad** | **4.225 s** |

These are short straight-line simulation trials, not a long-route success-rate or obstacle-avoidance benchmark. Five earlier records in the CSV used a looser 0.15 m goal tolerance and are retained for traceability, but are not included in this strict baseline.

A later 0.35 m extension attempt returned `ABORTED`. Its recorded final position error was 0.9824 m, achieved displacement was 1.2877 m, and yaw error was 2.5254 rad. The controller log showed repeated collision-check and recovery warnings. This failed run is retained in the CSV but excluded from the strict baseline; longer-goal motion needs further investigation.

The script appends all trials to `data/maps/nav2_goal_trials.csv`, including the live configured tolerance and achieved displacement.

## Save a map

SLAM maps the surroundings observed from the robot's current position and movement. Saved files are labelled partial because the arena has not yet been fully explored. Save the current occupancy grid with:

```bash
./deployment/physical_ai/scripts/save_map.sh robofix_exploration
```

Map files and trial CSVs are stored in `data/maps/`. The checked-in map artifacts are partial simulation maps, not a complete ground-truth arena map.

## Stop

```bash
./deployment/physical_ai/scripts/stop_autonomy.sh
```

Only the two autonomy sidecars are stopped. The Gazebo simulator and dashboard are left untouched.

## Robot-specific tuning and limitations

- The active Gazebo model has a 2.01 m chassis length and about 1.85 m total width across the wheel envelope. Nav2 uses a matching rectangular footprint with 0.03 m padding.
- The controller XY goal tolerance is 0.05 m. Regulated Pure Pursuit desired forward speed is capped at 0.12 m/s. Automatic reversing is disabled.
- Recovery actions exposed are spin and wait. The default behavior trees were copied with their `BackUp` recovery leaf removed.
- SLAM uses a 0.05 m grid resolution and loop-closing configuration; loop-closure performance has not been independently benchmarked.
- The current occupancy maps cover only the observed local area. Full-arena exploration, longer multi-obstacle routes, robust recovery behaviour and systematic obstacle-avoidance benchmarks remain outstanding.

This configuration is simulation-only, not a safety certification. Do not connect it to physical hardware.
