# RoboFix Edge 2.0

**Human-supervised robotics diagnostics and simulation navigation research platform**

RoboFix Edge 2.0 combines a ROS 2 diagnostics dashboard, Gazebo sensor telemetry, a live single-robot 3D digital twin, evidence-based incident analysis, and a simulation-only SLAM Toolbox + Nav2 deployment.

Built for **Homingo Hack Days 2026**.

![RoboFix Edge 2.0 project cover](docs/images/robofix-edge-2-cover.jpg)

> **One robot. One evidence-driven dashboard. A simulation-first autonomy stack.**

## Watch the project highlight

[![Watch RoboFix Edge 2.0 — 26-second visual highlight](docs/images/robofix-edge-2-cover.jpg)](media/robofix-edge-2-highlight.mp4)

[▶ Open the 26-second RoboFix Edge 2.0 highlight reel](media/robofix-edge-2-highlight.mp4)

*This is a curated visual highlight assembled from an earlier dashboard preview, the saved SLAM map and verified runtime/test results. It is not a fresh end-to-end screen recording. A current live walkthrough is still to be recorded.*

## Project showcase

| Project visual | What it shows |
|---|---|
| ![Dashboard preview](docs/images/robofix-edge-2-dashboard-preview.jpg) | Earlier dashboard UI preview; not the latest live LiDAR/SLAM runtime |
| ![SLAM occupancy map](docs/images/robofix-slam-map.png) | Actual saved partial occupancy grid from SLAM Toolbox |
| ![Runtime status](docs/images/robofix-edge-2-runtime-status.jpg) | Verified runtime components from the 3 December simulation session |
| ![Nav2 trial results](docs/images/robofix-edge-2-nav2-trials.jpg) | Recorded short-goal successes and the longer aborted test |


![Python](https://img.shields.io/badge/Python-3.x-blue)
![ROS 2](https://img.shields.io/badge/ROS%202-Humble-22314E)
![Gazebo](https://img.shields.io/badge/Simulation-Gazebo%20Fortress-4B6EAF)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B)
![AI](https://img.shields.io/badge/Local%20AI-Ollama-444444)
![Tests](https://img.shields.io/badge/Tests-97%20passed-success)

## Project links

- **Repository:** https://github.com/abhi1228-DAM/robofix-edge-2.0
- **Current source branch:** https://github.com/abhi1228-DAM/robofix-edge-2.0/tree/feature/physical-ai-integration
- **Physical AI integration report:** [docs/PHYSICAL_AI_VERIFICATION_2026-12-04.md](docs/PHYSICAL_AI_VERIFICATION_2026-12-04.md)
- **Live verification evidence:** [docs/LIVE_RUNTIME_VERIFICATION_2026-12-03.md](docs/LIVE_RUNTIME_VERIFICATION_2026-12-03.md)
- **SLAM + Nav2 deployment guide:** [deployment/physical_ai/README.md](deployment/physical_ai/README.md)
- **Companion AutoFleet-Edge project:** https://github.com/abhi1228-DAM/autofleet-edge/tree/feature/physical-ai-integration
- **Homingo demo recording guide:** [docs/HOMINGO_DEMO_SCRIPT.md](docs/HOMINGO_DEMO_SCRIPT.md)
- **Homingo submission checklist:** [docs/HOMINGO_SUBMISSION_CHECKLIST.md](docs/HOMINGO_SUBMISSION_CHECKLIST.md)
- **LinkedIn launch post draft:** [docs/LINKEDIN_LAUNCH_POST.md](docs/LINKEDIN_LAUNCH_POST.md)
- **26-second project highlight:** [media/robofix-edge-2-highlight.mp4](media/robofix-edge-2-highlight.mp4)
- **LinkedIn project post:** https://lnkd.in/p/djr2E7E6

The Streamlit dashboard is a local application, not a public website. When it is running on the Mac, open [http://127.0.0.1:8765](http://127.0.0.1:8765). This address is not accessible to judges on the public internet.

## What RoboFix does

RoboFix helps a robotics developer inspect a ROS 2 simulation from one dashboard. Deterministic Python checks gather system and sensor evidence; a locally hosted language model explains that evidence; and the operator remains responsible for decisions.

### 1. Live ROS 2 diagnostics

- Discovers ROS 2 nodes, topics and services from the configured Docker container.
- Compares discovered resources against the expected application configuration.
- Reports missing resources separately from confirmed hardware faults.
- Produces downloadable diagnostic evidence.

### 2. Telemetry and performance analysis

- Measures odometry and LiDAR topic publication rates.
- Compares observed rates with configured baselines adjusted by Gazebo real-time factor.
- Classifies measurements as `NORMAL`, `LOW`, `HIGH` or `INCONCLUSIVE`.
- Keeps observations separate from possible explanations.

### 3. Live 3D digital twin and LiDAR

- Displays one blue robot in the Gazebo simulation.
- Updates robot pose and heading from ROS 2 odometry.
- Reads the real 360-sample Gazebo `LaserScan` topic.
- Converts valid scan ranges into measured 2D returns for visualization.
- Labels stale or unavailable sensor samples instead of presenting them as live.

LiDAR range points are not semantic object detections.

### 4. SLAM Toolbox mapping

The companion SLAM sidecar consumes the geometry-filtered LiDAR scan and publishes an occupancy grid on `/map`. The map-to-odometry transform is available to the navigation stack.

<figure>
  <img src="docs/images/robofix-slam-map.png" alt="Partial occupancy grid exported from the RoboFix SLAM Toolbox simulation run" width="700" />
  <figcaption>Actual saved SLAM occupancy-grid output from the simulation. This is a partial map of the area observed during that run, not a complete arena map.</figcaption>
</figure>

Current saved map: [PGM](data/maps/robofix_arena_explored_20261204.pgm) · [YAML metadata](data/maps/robofix_arena_explored_20261204.yaml). The grid is 269 × 239 cells at 0.05 m resolution; 77.5% of its cells are known, so it remains partial.

### 5. Nav2 navigation runtime

- Nav2 lifecycle-managed controller, planner, smoother, behavior server, BT navigator, waypoint follower and velocity smoother.
- Global and local costmaps with LiDAR obstacle observations.
- `/navigate_to_pose` and `/navigate_through_poses` action servers.
- Guarded velocity relay to the Gazebo command topic, with configured speed caps, reverse-command blocking and a command watchdog.
- ARM64-compatible ROS 2 Humble sidecar containers for Apple Silicon Docker.

### 6. Evidence-based Incident Center

- Brings together diagnostics, telemetry and bounded sensor summaries.
- Uses local Ollama inference to explain supplied evidence.
- Separates measured observations from possible causes.
- Supports human review and a verification record.
- Does not execute repairs or autonomously control the robot.

### 7. AutoFleet-Edge research bridge

The read-only bridge imports AutoFleet navigation experiment CSV records, validates the data and summarizes run outcomes. It does not publish ROS messages or change AutoFleet records.

## Verified runtime status — 4 December 2026

The single-blue-robot Gazebo simulation was restarted from the corrected SDF. Live checks passed for the clock, odometry and LiDAR bridge; LiDAR self-filter; SLAM map; full TF chain; all seven Nav2 lifecycle nodes; navigation actions; guarded velocity relay; and stationary footprint preflight.

| Metric | Verified result |
|---|---|
| Drive wheels | Axle-aligned cylinders, radius 0.30 m and width 0.12 m |
| TF/base frame | Nav2 and SLAM use vehicle_blue/drive_axle; chassis and LiDAR remain separate frames |
| Map size | 269 × 239 cells, 0.05 m resolution |
| Map known cells | 49,818 / 64,291 (77.5%); partial map |
| Nav2 lifecycle | 7 of 7 active |
| Footprint preflight | 0 lethal cells inside the stationary footprint |
| Tests | **97 passed, 0 failed** |

### Forward navigation trials after the geometry/base-frame correction

| Requested | Result | Achieved displacement | Final position error | Final yaw error | Elapsed |
|---:|---|---:|---:|---:|---:|
| 0.20 m | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.082 s |
| 0.35 m | SUCCEEDED | 0.3088 m | 0.0413 m | 0.0037 rad | 7.762 s |
| 0.35 m repeat | SUCCEEDED | 0.3082 m | 0.0434 m | 0.0398 rad | 7.176 s |

Seven additional bounded pose/waypoint trials succeeded: one lateral turn and six northbound waypoints. Position errors ranged from 0.0418–0.0438 m, yaw errors from 0.0076–0.1453 rad. See [nav2_pose_trials.csv](data/maps/nav2_pose_trials.csv). Earlier failures remain in [nav2_goal_trials.csv](data/maps/nav2_goal_trials.csv) as an audit trail.

One post-goal spot-check measured Gazebo model x=0.148099 m and ROS odometry x=0.148100 m. These are simulation results, not physical robot validation. The map is still partial and only the explored corridor has been tested.

Full implementation details: [PHYSICAL_AI_VERIFICATION_2026-12-04.md](docs/PHYSICAL_AI_VERIFICATION_2026-12-04.md).

## Run RoboFix on the Mac

### Requirements

- macOS on Apple Silicon with Docker Desktop.
- Python 3 and the project virtual environment.
- ROS 2 Humble Gazebo simulator container.
- The companion AutoFleet-Edge repository at `~/autofleet-edge`.
- Ollama with `qwen2.5:3b` available locally.

### 1. Start the single-robot simulation

Keep both repositories next to each other in your home directory:

- `~/robofix-edge-2.0`
- `~/autofleet-edge`

From the RoboFix repository root:

```bash
./simulation/start_single_robot.sh
```

This starts the existing single-blue-robot Gazebo world and the required ROS 2 bridge/TF publishers. The startup script does not send a navigation goal.

### 2. Start SLAM Toolbox and Nav2

After the simulator is running:

```bash
./deployment/physical_ai/scripts/start_autonomy.sh
```

This starts the self-filter and SLAM sidecar, waits for the map publisher, then starts Nav2 and waits for all seven lifecycle nodes to become active. It does not send a navigation goal.

Verify the live runtime:

```bash
./deployment/physical_ai/scripts/verify_autonomy.sh
```

### 3. Start the local AI model

```bash
ollama pull qwen2.5:3b
```

Make sure the local Ollama service is running.

### 4. Start the dashboard

```bash
source .venv/bin/activate
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8765
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765) on the same Mac.

### 5. Run the automated tests

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib
```

Latest local result: **97 passed** (including SDF, TF and Nav2 footprint regression checks).

### 6. Save a partial map

```bash
./deployment/physical_ai/scripts/save_map.sh robofix_exploration
```

Saved map files are written under `data/maps/`. Review the map before describing it as complete.

### 7. Stop the environment

Stop only the autonomy sidecars:

```bash
./deployment/physical_ai/scripts/stop_autonomy.sh
```

Stop the simulator separately when finished:

```bash
docker stop autofleet-desktop
```

## Project architecture

```mermaid
flowchart TD
    A[Gazebo Fortress: one blue robot] --> B[ROS 2 Humble bridge]
    B --> C[Odometry and TF]
    B --> D[360-sample LiDAR]
    C --> E[Live diagnostics and telemetry]
    D --> F[LiDAR self-filter]
    F --> G[SLAM Toolbox]
    G --> H[Partial occupancy map]
    F --> I[Nav2 costmaps]
    H --> I
    I --> J[Nav2 planner and controller]
    J --> K[Guarded velocity relay]
    K --> A
    E --> L[Streamlit dashboard]
    C --> M[Odometry-driven 3D digital twin]
    D --> M
    L --> N[Evidence-based Incident Center]
    O[Ollama: qwen2.5:3b] --> N
    P[AutoFleet experiment CSV] --> Q[Read-only research bridge]
    Q --> L
```

## Limitations and responsible-use notes

- Simulation-only research prototype; no physical robot has been tested.
- The current occupancy grid is partial: 77.5% of its cells are known. This is not a ground-truth arena-completeness score.
- Validation covers short forward goals and one northbound waypoint corridor. Long multi-obstacle routes and systematic obstacle avoidance remain outstanding.
- Wheel-geometry and drive-axle-frame changes were applied together; their separate contributions were not isolated in an A/B experiment.
- Default behavior trees fail fast rather than invoking blind spin or automatic costmap clearing. Complex recovery behavior remains unverified.
- No trained adaptive controller or human-like robot learning is claimed.
- AI explanations are not proof of root cause. The velocity relay is not a physical-hardware safety certification.

## Demo video status

The two video attachments previously added to the README are identical 20.47-second recordings. They show an earlier dashboard walkthrough and do not demonstrate the current SLAM Toolbox map or Nav2 runtime. Keep them as earlier previews only:

- [Earlier dashboard preview](https://github.com/user-attachments/assets/88c837b7-bad4-449f-88b9-b15206ddc7f8)
- [Duplicate uploaded copy](https://github.com/user-attachments/assets/ac16f233-c605-4a58-99a3-99fb80c8305e)

**A new end-to-end recording of the current build is still needed for the Homingo demo-video field.** Follow [the current demo recording plan](docs/HOMINGO_DEMO_SCRIPT.md), upload the new recording to a shareable host and test its access from a logged-out browser.

## Author

**Abhilash B**
B.Tech Artificial Intelligence and Robotics
Dayananda Sagar University, Bengaluru

- GitHub: https://github.com/abhi1228-DAM
- LinkedIn: https://www.linkedin.com/in/abhi1228-dam/

## Live Gazebo obstacle course, SLAM and perception display

RoboFix Edge 2.0 now includes a single-robot Gazebo arena with a centre-lane obstacle course, live 360-degree LiDAR, SLAM Toolbox mapping and Nav2 patrol controls. The Streamlit view places the 3D digital twin beside a live occupancy map. The map panel displays only the current `/map`, `/model/vehicle_blue/scan`, odometry and TF observations; it does not fabricate a map when those streams are unavailable.

### Start the simulation and autonomy stack

From the RoboFix Edge 2.0 repository root:

```bash
./simulation/start_single_robot.sh --restart
./deployment/physical_ai/scripts/start_autonomy.sh
./deployment/physical_ai/scripts/verify_autonomy.sh
```

The verification script checks live simulation time, odometry, LiDAR, SLAM, Nav2 lifecycle state, TF connectivity and the stationary footprint preflight. Do not send navigation goals when any preflight or TF check fails.

### Run the obstacle course

Open the Streamlit app and use **Start Nav2 obstacle-course patrol**. The control runs a bounded three-waypoint route through the local Gazebo simulation using the Nav2 `NavigateToPose` action. It first runs the live TF and footprint preflight. Use **Stop patrol** to request cancellation. The route uses the current SLAM map and LiDAR obstacle layer; it is not a direct open-loop velocity animation.

### What the adjacent monitor displays

- Live occupancy grid from SLAM Toolbox (`/map`).
- Robot pose and measured trajectory from the TF tree.
- Current LiDAR returns and nearest valid range.
- Patrol / Nav2 state and live TF edge verification.
- A clear waiting or unavailable state when a required ROS stream is missing.

Gazebo obstacles are static collision models in `simulation/robofix_single_robot.sdf`. The 3D twin is a browser-rendered visualization; the adjacent occupancy map and telemetry are the live ROS data.


**Patrol note:** The current three-waypoint route is spawn-anchored. Reset Gazebo to its initial pose before repeating it. A clean-start repeatability issue is documented in `docs/GAZEBO_OBSTACLE_COURSE_2026-12-04.md`; the patrol control blocks when the robot is not at the validated spawn pose.

### Full-arena survey update (4 Dec 2026)

The RoboFix Gazebo survey now uses a five-waypoint route spanning approximately 14.5 m of nominal waypoint travel. A clean-start run completed 5/5 goals with Nav2 obstacle layers and collision checking enabled. The adjacent dashboard panel displays the live SLAM occupancy grid, robot pose, LiDAR returns, TF state and mapping coverage; the 3D twin now represents the full 14 m × 12 m arena and its seven static obstacles. A saved partial map is available at `data/maps/robofix_full_arena_survey_20261204.pgm` with metadata in the matching YAML. Latest map coverage was 64.1% known cells; do not describe this as full-arena mapping or statistically reliable navigation yet.

Final verification: 97 Python tests pass; live dashboard snapshot reports `COURSE COMPLETE`, current map pose and TF checks; Nav2 lifecycle and footprint preflight pass. The intermittent ROS duplicate-node-name startup warning remains under observation, although the final node listing contained no duplicate exact names.


### Frontier-based autonomous exploration

The fixed survey route is being superseded by a frontier explorer. It ranks boundaries between known-free and unknown SLAM cells, navigates to selected targets using Nav2, waits for new LiDAR observations, and replans exploration until the reachable frontier set is exhausted or the configured time/goal limit is reached. The map panel displays candidate frontiers and the active target. LiDAR is configured for 360 samples at 10 Hz; Nav2 does not plan through unknown cells, and collision detection remains enabled.
