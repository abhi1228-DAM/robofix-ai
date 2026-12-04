# RoboFix Edge 2.0 — Gazebo obstacle-course upgrade

Date: 4 December 2026

## Implemented

- Kept one `vehicle_blue` robot; no second robot was added.
- Expanded the arena with three additional static collision obstacles: a cylinder, an angled barrier and a pillar. The original four obstacles remain.
- Reduced the GPU LiDAR workload to 360 rays per scan and disabled sensor visualization while retaining a full 360-degree scan at 10 Hz.
- Added a compact live SLAM snapshot process that reads `/map`, odometry, LiDAR, Nav2 action status and TF.
- Added an adjacent occupancy-map display with free, occupied and unknown cells, robot pose, measured trajectory, LiDAR returns, nearest range and navigation state.
- Added a simulation-only Nav2 obstacle-course action client with three odometry-frame waypoints, preflight checks and a stop topic.
- Added a live TF edge snapshot for map/odom/drive axle/chassis/LiDAR.

## Verification evidence

- SDF parsed successfully as XML and reports 13 world models, including all seven obstacle models.
- Gazebo server restarted after the previous stale server was terminated. Fresh `/clock`, odometry and LiDAR messages resumed.
- `start_autonomy.sh` completed; SLAM published `/map`; all seven Nav2 lifecycle nodes activated.
- `verify_autonomy.sh` passed the live transform chain: `map -> odom -> drive axle`, `chassis -> drive axle`, and `chassis -> lidar_link`.
- The stationary footprint preflight reported zero occupied cells inside the footprint and 0.848 m measured clearance to the nearest lethal cell outside the footprint in the final check.
- A short Nav2 goal completed with `SUCCEEDED`.
- The three-waypoint obstacle-course run completed with all three waypoints reporting `SUCCEEDED`. Odometry changed from approximately `(0.89, 0.12)` m to `(2.09, 1.72)` m during that run.
- Python test suite: 83 passed.

## Important limitations

- The successful route is one simulation run, not a statistical reliability benchmark. Repeat it across clean restarts and different obstacle layouts.
- The live display is a digital twin plus a 2D SLAM monitor, not the native Gazebo GUI viewport.
- LiDAR returns are geometric range measurements. Semantic object recognition and camera-based classification are not implemented by this change.
- The obstacle models are static. Dynamic moving-obstacle scenarios need a separate, controlled simulation feature and validation.
- Changes remain local and uncommitted; existing user working-tree changes were preserved.


## Repeatability check and current runtime state

A later clean-start repeat did not reproduce the earlier three-waypoint success. Nav2 aborted the first waypoint with a planner error ("Failed to create a plan from potential when a legal potential was found"). A subsequent short goal moved the robot, but also ended as ABORTED. This means the earlier 3/3 result is a successful individual run, not a repeatable pass.

The patrol client now refuses to start unless the robot is near its validated Gazebo spawn pose and heading. This prevents replaying the spawn-anchored route from an arbitrary position. The dashboard reports a blocked start and tells the operator to reset the simulation first.

Latest live monitor snapshot:
- SLAM map: 229 × 239 source cells.
- Raw occupancy: 26,644 free, 702 occupied and 27,385 unknown cells.
- LiDAR: 176 valid sampled returns; nearest measured return approximately 1.19 m.
- TF: map→drive axle, odom→drive axle, chassis→drive axle and chassis→LiDAR all verified; odometry age approximately 0.045 s.
- Nav2 lifecycle nodes active; stationary footprint preflight passed with zero occupied cells inside the footprint. The nearest lethal cell outside the footprint was 0.397 m away in the latest preflight.

**Current status:** Gazebo, LiDAR, SLAM, live mapping display and TF verification are operational. Autonomous patrol is implemented with preflight and a spawn guard, but clean-start Nav2 route repeatability remains an open issue. Do not describe the obstacle course as fully reliable until the planner failure is fixed and several clean-start trials pass.

## Latest full-arena survey retest

The earlier repeatability warning above describes the state before the latest correction. A wider route was then validated from a clean Gazebo spawn, with the final goal moved into the clear western/southern lane after the central straight-line attempt correctly triggered the controller's collision detector.

### Changes in this retest

- Replaced the short three-goal patrol with a five-waypoint arena survey: `(0, 3) → (2, 3) → (-1, 3) → (-1, -2.5) → (0, -2.5)` in the spawn odometry frame. Nominal waypoint travel is 14.5 m.
- Kept Nav2 local/global obstacle layers, inflation, footprint checks and Regulated Pure Pursuit collision detection enabled. The central path was not forced through an obstacle; the controller reported `detected collision ahead` and stopped that attempt.
- Relaxed only final yaw tolerance for survey waypoints (`3.14159 rad`); position tolerance is 0.12 m. The controller still uses the live costmaps and collision detection.
- Expanded the 3D digital-twin platform to the full 14 m × 12 m Gazebo arena and added visual geometry for the four walls and seven matching static obstacles.
- Corrected occupancy-map downsampling so sparse free cells do not incorrectly paint mostly-unknown blocks as free. The panel now reports explored coverage and observed area.
- Made patrol state publish every second and retained the final state briefly so the dashboard can display `COURSE COMPLETE`.

### Clean-start verification

- `start_single_robot.sh --restart` passed the required odometry broadcaster and LiDAR static-TF readiness checks.
- `start_autonomy.sh` passed; all seven Nav2 lifecycle nodes activated.
- Full-arena survey: **5/5 waypoints SUCCEEDED** from a fresh spawn.
- Final map: `245 × 242` cells at `0.05 m/cell`.
- Final occupancy counts: `36,412` free, `1,600` occupied, `21,278` unknown; `64.1%` of map cells known. This remains a partial map, not full-arena coverage.
- Latest LiDAR sample: `135/180` valid returns; nearest measured return `2.846 m` at the final snapshot.
- Final TF audit passed `map → odom → drive axle`, `chassis → drive axle`, and `chassis → lidar_link`; odometry age was approximately `0.001 s`.
- Saved map: `data/maps/robofix_full_arena_survey_20261204.pgm` and matching `.yaml`.
- Streamlit dashboard returned HTTP 200 after the changes.

The 5/5 result is one successful clean-start survey, not a statistical reliability claim. Repeat trials and systematic coverage/ground-truth benchmarking are still required. The map display shows actual SLAM occupancy data; the 3D view is a scaled digital twin, not the native Gazebo GUI.

### Final dashboard and regression checks

- `live_mapping.collect_live_mapping()` returned `status=LIVE`, `navigation=COURSE COMPLETE`, a live map pose, and both displayed TF checks true.
- The live map panel uses the measured LiDAR-to-drive-axle offset (0.247 m) when drawing current scan rays. The 3D scan cloud now uses the arena display scale only once.
- Final regression suite: `PYTHONPATH=. python -m pytest -q` — **83 passed**.
- `verify_autonomy.sh` passed; all seven Nav2 lifecycle nodes were active, the footprint preflight found zero occupied cells inside the robot footprint, and the final TF audit passed.
- Streamlit returned HTTP 200; `git diff --check` passed.
- The startup warning about duplicate ROS node names appeared during restart. A subsequent hidden-node listing did not show duplicate exact node names, so the warning's intermittent source is not yet confirmed.


## Frontier-based exploration upgrade

The fixed waypoint survey is being replaced by a receding-horizon frontier explorer. It computes known-free/unknown boundaries from the latest SLAM occupancy grid, clusters frontier cells, estimates obstacle clearance and information gain, chooses the best candidate, and sends a Nav2 goal. After arrival it waits for SLAM to integrate the new scan and recalculates frontiers. Failed targets are temporarily blacklisted; the robot does not bypass Nav2 footprint or collision checks.

- New pure-Python frontier ranking module: deployment/physical_ai/scripts/frontier_geometry.py, with regression tests.
- New ROS 2 exploration node: deployment/physical_ai/scripts/frontier_explorer.py, with stop control, target/frontier topics, progress metrics, bounded runtime and goal count.
- Display now renders candidate frontiers and the active target, and uses 10 cm display cells (raw SLAM remains 5 cm).
- Gazebo LiDAR increased from 180/8 Hz to 360/10 Hz; Nav2 unknown-space path planning is disabled so a planned route must stay in known costmap space.
- Nav2 linear speed set to 0.16 m/s with collision detection retained.

The frontier process declares completion only when it can no longer find reachable frontier targets; that is not proof that every grid cell in the simulation world is known. The next clean-start run must validate whether the explorer can cover all accessible corridors and obstacles without repeatedly failing goals.

## Final regression recheck — 4 December 2026

The current repository regression suite now reports **97 passed** using `PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib`. The final live autonomy recheck observed all seven Nav2 lifecycle nodes active, a live SLAM map, fresh odometry and TF, costmaps, navigation action servers and the guarded velocity relay. The read-only stationary footprint preflight exited successfully with zero hard-lethal cost-100 cells inside the footprint. See `docs/PHYSICAL_AI_VERIFICATION_2026-12-04.md` for the exact measurements and cost-99 inflation-gradient qualification. No new navigation goal was sent during this recheck.
