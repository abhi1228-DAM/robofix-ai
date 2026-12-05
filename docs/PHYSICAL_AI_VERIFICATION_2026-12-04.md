# Physical AI integration verification — 4 December 2026

## Geometry and frame corrections

- Drive wheels: axle-aligned cylinders, radius 0.30 m, width 0.12 m; rear caster remains spherical.
- Solid-cylinder inertias for each 2 kg wheel: Ixx=Iyy=0.0474 kg·m² and Izz=0.09 kg·m².
- Chassis origin relative to model: (-0.151427, 0, 0.175) m.
- Drive axle relative to model: (0.554283, 0, -0.025) m.
- Chassis-to-drive-axle offset: (0.705710, 0, -0.200) m.
- LiDAR relative to chassis: (0.801427, 0, 0.275) m.
- Nav2 and SLAM base frame: vehicle_blue/drive_axle.
- Asymmetric costmap footprint relative to drive axle: x=[-1.711, 0.300] m, y=[-0.685, 0.685] m; 0.03 m padding remains.
- Default behavior trees fail fast without blind spin or automatic costmap clearing.

Wheel and axle-frame changes were applied together; their independent effects were not isolated.

## Runtime verification

The live verify_autonomy.sh check passed:

- Live clock, odometry and LiDAR messages.
- LiDAR self-filter and SLAM map publisher active.
- Map-to-odometry-to-drive-axle, chassis-to-axle and chassis-to-LiDAR TF checks pass.
- All seven Nav2 lifecycle nodes active.
- Costmaps, navigation action servers and guarded velocity relay present.
- Stationary footprint preflight: zero lethal cells inside the configured footprint.

## Forward navigation measurements

| Requested | Result | Achieved displacement | Position error | Yaw error | Elapsed |
|---:|---|---:|---:|---:|---:|
| 0.20 m | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.082 s |
| 0.35 m | SUCCEEDED | 0.3088 m | 0.0413 m | 0.0037 rad | 7.762 s |
| 0.35 m | SUCCEEDED | 0.3082 m | 0.0434 m | 0.0398 rad | 7.176 s |

Earlier failures/cancellations remain in data/maps/nav2_goal_trials.csv.

## Pose and waypoint trials

Seven bounded trials succeeded: one lateral/turn goal and six northbound waypoints. Position errors ranged from 0.0418–0.0438 m; yaw errors from 0.0076–0.1453 rad. Detailed records are in data/maps/nav2_pose_trials.csv.

One post-goal spot-check measured Gazebo model x=0.148099 m and ROS odometry x=0.148100 m. This is a single-sample agreement check, not a full calibration.

## SLAM map

Saved files:
- data/maps/robofix_arena_explored_20261204.pgm
- data/maps/robofix_arena_explored_20261204.yaml

Resolution 0.05 m; dimensions 269 × 239 cells. 49,818 of 64,291 cells were known (77.5%). This is a partial map, not a ground-truth completeness score.

## Software tests

Command: PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib

**83 passed, 0 failed.** Regression tests cover wheel geometry/inertia, axle offsets, Nav2/SLAM frames, footprint and behavior-tree policy.

## Remaining limitations

Full-arena exploration, systematic obstacle-by-obstacle navigation, long-route statistics, independent map/odometry ground-truth comparison and physical robot tests remain outstanding. A fresh end-to-end screen recording of the current runtime is also still needed.


## Follow-up runtime recheck — 4 December 2026

A later verification attempt was made after rebuilding the AutoFleet navigation package and restarting the named Gazebo server. The package build initially hit a root-owned generated install file; ownership of the container-local `/home/ubuntu/autofleet_ws` build workspace was corrected to `ubuntu:ubuntu`, and the package then rebuilt successfully.

The simulator startup script confirmed the expected ROS graph endpoints and both integration nodes. However, a fresh live check did **not** pass:

- `verify_autonomy.sh` stopped at the TF audit: `map -> vehicle_blue/drive_axle` was unavailable.
- Subsequent read-only checks found no fresh `/clock`, odometry or LiDAR messages.
- The Gazebo server process remained present, but `/tmp/robofix_gazebo.log` contained `malloc(): unsorted double linked list corrupted`.
- The Ignition world-control state service timed out, indicating that the server was not responding normally to the read-only state query.
- No new navigation goal was sent during this recheck.

The 83 Python tests still pass, but they do not validate a live Gazebo process. Treat the runtime as **BLOCKED / NOT VERIFIED** until the Gazebo server is healthy, fresh clock/odometry/LiDAR messages resume, the complete TF chain passes, and the stationary footprint preflight succeeds. Do not record further Nav2 trials against this stalled runtime, and do not weaken collision checking or the configured footprint to bypass the failure.

The earlier successful navigation and mapping records in this report remain historical measurements from their recorded session; they are not evidence that the current runtime is healthy.

## Final submission recheck — 4 December 2026

- Current full regression command after the frontier-geometry and dashboard-renderer changes: `PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib` — **112 passed, 0 failed**.
- Live autonomy verification observed the SLAM map publisher (current live grid width 229), LiDAR self-filter, all seven Nav2 lifecycle nodes active, sensor/odometry/TF publishers, the complete map-to-odom-to-drive-axle and chassis-to-LiDAR TF chain, both costmaps, navigation action servers and guarded velocity relay.
- TF spot-check: map pose `(1.935, -0.011, yaw=0.867 rad)`; odometry age `0.048 s`.
- Read-only stationary Nav2 preflight exited `0`: robot linear/angular velocity both `0.0000`; local costmap `160 × 160` at `0.05 m` resolution; zero hard-lethal cost-100 cells inside the configured footprint. There were 27 cost-99 inscribed-inflation gradient cells inside the footprint; the nearest cost-99 gradient cell ahead was 0.002 m beyond the footprint boundary. This is an inflation-cost observation, not a measured physical obstacle clearance.
- No navigation goal was sent during this final recheck. The earlier recorded goal and waypoint trials remain the navigation performance evidence; no claim of physical-robot validation is made.

## Dashboard renderer and live-snapshot stability recheck — 4 December 2026

The 3D digital twin and SLAM map were moved to persistent Streamlit components. Telemetry now comes from an atomic 2 Hz background ROS snapshot on the existing SLAM sidecar. This prevents the two-second UI fragment refresh from recreating the WebGL scene, resetting its camera/lighting/visual pose or starting multiple sequential ROS CLI processes. The single-robot arena display scale is now 0.45 scene units per metre.

- Browser returned HTTP 200 and loaded both persistent component frames.
- Frame `performance.timeOrigin` values remained unchanged across a further 6.5 seconds of updates; each component retained one canvas.
- No JavaScript console errors were observed.
- Snapshot-file read benchmark: 0.584 ms median and 0.762 ms maximum across 30 reads.
- Live snapshot: 180 × 237 map cells, 333/360 valid LiDAR returns, odometry available, map-to-drive-axle and chassis-to-LiDAR TF verified.
- Full regression suite after these fixes: **112 passed, 0 failed**.

The confirmed reset was the dashboard's visual iframe being recreated, not a reproduced Gazebo world reset. During this renderer test the Gazebo process stayed running, and no reset-world, set-model-pose, navigation-goal or velocity command was sent. See [DASHBOARD_RENDERER_FIX_2026-12-04.md](DASHBOARD_RENDERER_FIX_2026-12-04.md).

## Frontier-based autonomous exploration trial — 4 December 2026

> This is an earlier trial record. The later supervised run used for the Homingo submission is documented in [HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md](HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md): 55.5% estimated coverage, two goals attempted, zero verified arrivals, two cost-99 footprint cells, zero hard-lethal cells and zero post-stop velocity.

A separate live simulation trial used the boundary-aware frontier geometry update.

- The explorer treated space beyond the current SLAM grid boundary as unexplored and ranked additional frontier candidates.
- Nav2 path validation and the full asymmetric robot-footprint collision check remained enabled.
- Latest state before the operator stop: **75.6% estimated fixed-arena coverage**.
- Navigation outcome: **4 frontier goals attempted; 0 verified successful arrivals**. Some goals were aborted; one remained approximately 1 m from its target without confirmed arrival.
- The operator stop request was acknowledged. A subsequent odometry check measured linear and angular velocity at 0.0000.
- The saved partial map is 279 × 240 cells at 0.05 m resolution:
  - `data/maps/robofix_frontier_edgeaware_partial_20261204.pgm`
  - `data/maps/robofix_frontier_edgeaware_partial_20261204.yaml`
- The latest complete regression run after the algorithm update was **105 passed, 0 failed**.

This was an incomplete simulation exploration trial. The 75.6% figure is the last-reported arena estimate, not full-arena completion or the fraction of known cells in the exported occupancy grid. Reliable frontier goal completion, longer routes, systematic obstacle traversal and physical-robot testing remain unverified. See [EXPLORATION_TRIAL_2026-12-04.md](EXPLORATION_TRIAL_2026-12-04.md) for the detailed record.
