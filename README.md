# RoboFix Edge 2.0

**Human-supervised robotics diagnostics and simulation navigation research platform**

RoboFix Edge 2.0 combines a ROS 2 diagnostics dashboard, Gazebo sensor telemetry, a live single-robot 3D digital twin, evidence-based incident analysis, and a simulation-only SLAM Toolbox + Nav2 deployment.

Built for **Homingo Hack Days 2026**.

![RoboFix Edge 2.0 project cover](docs/images/robofix-edge-2-cover.jpg)

> **One robot. One evidence-driven dashboard. A simulation-first autonomy stack.**

## Current narrated demo

[![Watch the RoboFix Edge 2.0 narrated demo](docs/images/robofix-live-dashboard-hero-2026-12-04.png)](media/robofix-edge-2-voiceover-demo-2026-12-04.mp4)

[▶ Watch the 4 December 2026 voice-over demo (MP4)](media/robofix-edge-2-voiceover-demo-2026-12-04.mp4) · [Open the updated 10-slide pitch deck](presentations/RoboFix-Edge-2-Homing-Submission-Updated.pptx) · [Watch the public screen-recording link](https://drive.google.com/file/d/1opAtQP-sXVWfhfqBv4QZ3DPltdZgkDo5/view?usp=share_link)

*The narration is computer-generated English voice-over. This is an earlier 4 December capture: its spoken 75.6% coverage, four attempted goals and 105-test count are historical. The later supervised run is the submission's current result: 55.5% estimated coverage, two goals attempted, zero verified arrivals, and 120 tracked regression tests passing. The updated pitch deck and latest evidence report take precedence for current metrics.*

## Fresh current-session dashboard capture

[▶ Watch the current-session dashboard screen recording (MP4)](media/robofix-edge-2-live-dashboard-demo-2026-12-04.mp4)

*This is a browser-page recording of the local Streamlit app, not a physical-robot demo or a full desktop capture. It shows the restored Gazebo/SLAM view and dashboard sections. At recording time the dashboard flagged odometry as stale, the displayed map remained partial, and Nav2 lifecycle activation was incomplete. No navigation goal was sent.*

## Project showcase

| Project visual | What it shows |
|---|---|
| ![Fresh live dashboard capture](docs/images/robofix-dashboard-persistent-render-check-2026-12-04.png) | Current dashboard with stable 3D and SLAM components after the renderer fix on 4 December 2026 |
| ![Updated industrial test-facility digital twin](docs/images/robofix-visual-upgrade-dashboard-2026-12-04.png) | Fresh browser capture of the upgraded 3D scene: asphalt-style surface, facility signage, loading bay and painted safety markings |
| ![Updated Gazebo industrial arena](docs/images/robofix-gazebo-visual-upgrade-2026-12-04.png) | Fresh Gazebo VNC capture showing the SDF visual-only arena markings and updated facility presentation |
| ![Dashboard hero capture](docs/images/robofix-live-dashboard-hero-2026-12-04.png) | Running Streamlit dashboard, captured on 4 December 2026 |
| ![Earlier partial SLAM occupancy grid](docs/images/robofix-frontier-edgeaware-partial-2026-12-04.png) | Actual saved 279 × 240 occupancy grid from an earlier frontier-exploration attempt |
| ![Earlier runtime status](docs/images/robofix-edge-2-runtime-status.jpg) | Historical runtime evidence from an earlier simulation session |
| ![Earlier Nav2 trial results](docs/images/robofix-edge-2-nav2-trials.jpg) | Previously recorded short-goal results; not the outcome of the latest frontier run |


![Python](https://img.shields.io/badge/Python-3.x-blue)
![ROS 2](https://img.shields.io/badge/ROS%202-Humble-22314E)
![Gazebo](https://img.shields.io/badge/Simulation-Gazebo%20Fortress-4B6EAF)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B)
![AI](https://img.shields.io/badge/Local%20AI-Ollama-444444)
![Tests](https://img.shields.io/badge/Tests-120%20passed-success)
**Demo video**
https://drive.google.com/file/d/1opAtQP-sXVWfhfqBv4QZ3DPltdZgkDo5/view?usp=share_link







## Project links

- **Repository:** https://github.com/abhi1228-DAM/robofix-edge-2.0
- **Submission branch:** https://github.com/abhi1228-DAM/robofix-edge-2.0/tree/main
- **Development branch:** https://github.com/abhi1228-DAM/robofix-edge-2.0/tree/feature/physical-ai-integration
- **Physical AI integration report:** [docs/PHYSICAL_AI_VERIFICATION_2026-12-04.md](docs/PHYSICAL_AI_VERIFICATION_2026-12-04.md)
- **Dashboard renderer stability fix:** [docs/DASHBOARD_RENDERER_FIX_2026-12-04.md](docs/DASHBOARD_RENDERER_FIX_2026-12-04.md)
- **Industrial visual environment upgrade:** [docs/VISUAL_ENVIRONMENT_UPGRADE_2026-12-04.md](docs/VISUAL_ENVIRONMENT_UPGRADE_2026-12-04.md)
- **Gazebo GUI visibility fix:** [docs/GAZEBO_GUI_FIX_2026-12-04.md](docs/GAZEBO_GUI_FIX_2026-12-04.md)
- **Gazebo GUI helper:** [deployment/physical_ai/scripts/start_gazebo_gui.sh](deployment/physical_ai/scripts/start_gazebo_gui.sh)
- **Gazebo VNC desktop:** open `http://127.0.0.1:6080/` on the Mac running Docker
- **Live robot motion recheck:** [docs/DASHBOARD_MOTION_RECHECK_2026-12-04.md](docs/DASHBOARD_MOTION_RECHECK_2026-12-04.md)
- **Live verification evidence:** [docs/LIVE_RUNTIME_VERIFICATION_2026-12-03.md](docs/LIVE_RUNTIME_VERIFICATION_2026-12-03.md)
- **SLAM + Nav2 deployment guide:** [deployment/physical_ai/README.md](deployment/physical_ai/README.md)
- **Companion AutoFleet-Edge project:** https://github.com/abhi1228-DAM/autofleet-edge/tree/feature/physical-ai-integration
- **Homingo voice-over demo script:** [docs/HOMINGO_DEMO_SCRIPT.md](docs/HOMINGO_DEMO_SCRIPT.md)
- **Homingo submission checklist:** [docs/HOMINGO_SUBMISSION_CHECKLIST.md](docs/HOMINGO_SUBMISSION_CHECKLIST.md)
- **Latest exploration trial report:** [docs/EXPLORATION_TRIAL_2026-12-04.md](docs/EXPLORATION_TRIAL_2026-12-04.md)
- **Supervised live Gazebo exploration run:** [docs/AUTONOMOUS_EXPLORATION_RUN_2026-12-04.md](docs/AUTONOMOUS_EXPLORATION_RUN_2026-12-04.md)
- **Updated Homingo pitch deck (10 slides):** [presentations/RoboFix-Edge-2-Homing-Submission-Updated.pptx](presentations/RoboFix-Edge-2-Homing-Submission-Updated.pptx)
- **Latest Homingo submission evidence:** [docs/HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md](docs/HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md)
- **Narrated demo video:** [media/robofix-edge-2-voiceover-demo-2026-12-04.mp4](media/robofix-edge-2-voiceover-demo-2026-12-04.mp4)
- **LinkedIn launch post draft:** [docs/LINKEDIN_LAUNCH_POST.md](docs/LINKEDIN_LAUNCH_POST.md)
- **Earlier visual highlight (preview only):** [media/robofix-edge-2-highlight.mp4](media/robofix-edge-2-highlight.mp4)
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
- Uses persistent Streamlit visual components so the WebGL scene, camera and SLAM canvas survive telemetry refreshes without returning to their initial visual state.
- Receives map, odometry, LiDAR and TF from one background ROS snapshot monitor, rather than launching several ROS CLI processes on each dashboard redraw.
- Reuses the Gazebo arena display scale (0.45 scene units per metre) for the digital twin.

See [the dashboard renderer stability report](docs/DASHBOARD_RENDERER_FIX_2026-12-04.md) for the root cause and browser verification. LiDAR range points are not semantic object detections.

### 4. SLAM Toolbox mapping

The companion SLAM sidecar consumes the geometry-filtered LiDAR scan and publishes an occupancy grid on `/map`. The map-to-odometry transform is available to the navigation stack.

<figure>
  <img src="docs/images/robofix-slam-map.png" alt="Partial occupancy grid exported from the RoboFix SLAM Toolbox simulation run" width="700" />
  <figcaption>Actual saved SLAM occupancy-grid output from the simulation. This is a partial map of the area observed during that run, not a complete arena map.</figcaption>
</figure>

Earlier frontier-trial map: [PGM](data/maps/robofix_frontier_edgeaware_partial_20261204.pgm) · [YAML metadata](data/maps/robofix_frontier_edgeaware_partial_20261204.yaml) · [PNG preview](docs/images/robofix-frontier-edgeaware-partial-2026-12-04.png). That saved grid is 279 × 240 cells at 0.05 m resolution and belongs to the earlier 75.6% trial. The later supervised run's latest estimate was 55.5%, with two goals attempted and zero verified arrivals; it also ended with a partial map.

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
| Earlier reference map | 269 × 239 cells, 0.05 m resolution; 77.5% known cells in that saved grid |
| Earlier frontier map export | 279 × 240 cells, 0.05 m resolution; partial grid |
| Latest supervised exploration estimate | 55.5% before stop; arena completion not achieved |
| Frontier goals in latest supervised run | 2 attempted; 0 verified arrivals |
| Nav2 lifecycle | 7 of 7 active at preflight |
| Final footprint check | 2 cells at inflation cost 99; 0 hard-lethal cells at cost 100 |
| Post-stop velocity | 0.000 m/s; 0.000 rad/s |
| Tracked regression suite | **120 passed, 0 failed** |

### Forward navigation trials after the geometry/base-frame correction

| Requested | Result | Achieved displacement | Final position error | Final yaw error | Elapsed |
|---:|---|---:|---:|---:|---:|
| 0.20 m | SUCCEEDED | 0.1581 m | 0.0419 m | 0.0000 rad | 4.082 s |
| 0.35 m | SUCCEEDED | 0.3088 m | 0.0413 m | 0.0037 rad | 7.762 s |
| 0.35 m repeat | SUCCEEDED | 0.3082 m | 0.0434 m | 0.0398 rad | 7.176 s |

Seven additional bounded pose/waypoint trials succeeded: one lateral turn and six northbound waypoints. Position errors ranged from 0.0418–0.0438 m, yaw errors from 0.0076–0.1453 rad. See [nav2_pose_trials.csv](data/maps/nav2_pose_trials.csv). Earlier failures remain in [nav2_goal_trials.csv](data/maps/nav2_goal_trials.csv) as an audit trail.

One post-goal spot-check measured Gazebo model x=0.148099 m and ROS odometry x=0.148100 m. These are simulation results, not physical robot validation. The map is still partial and only the explored corridor has been tested.

Latest supervised frontier-exploration outcome: two navigation goals attempted and zero verified arrivals. The run stopped when the footprint safety check detected two cells in the high-inflation band; there were zero hard-lethal cells and measured velocity returned to zero. The earlier 75.6% / four-goal trial is historical. See [latest Homingo submission evidence](docs/HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md) and the [earlier exploration trial report](docs/EXPLORATION_TRIAL_2026-12-04.md) for the separate run records.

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

Latest local result on 5 December 2026: **120 passed, 0 failed** (including frontier geometry, map-edge handling, persistent dashboard components, snapshot-cache freshness, SDF, TF and Nav2 footprint regression checks). This is a software regression result, not proof of complete autonomous exploration.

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

## AI tools and models used

- **AI-assisted development:** ChatGPT was used for planning, debugging assistance, code review support and documentation during the build.
- **Application-side inference:** Ollama serving the local Qwen2.5:3B model is used to explain supplied diagnostic evidence.
- AI-generated explanations are advisory. Deterministic checks and the human operator remain responsible for system decisions.

## Limitations and responsible-use notes

- Simulation-only research prototype; no physical robot has been tested.
- The earlier reference occupancy grid was partial at 77.5% known cells. The later supervised frontier run reported 55.5% estimated fixed-arena coverage before it was safely stopped; an earlier run reported 75.6%. Neither metric represents full-arena completion or a ground-truth completeness score.
- Validation covers short forward goals and one northbound waypoint corridor. Long multi-obstacle routes and systematic obstacle avoidance remain outstanding.
- Wheel-geometry and drive-axle-frame changes were applied together; their separate contributions were not isolated in an A/B experiment.
- Default behavior trees fail fast rather than invoking blind spin or automatic costmap clearing. Complex recovery behavior remains unverified.
- No trained adaptive controller or human-like robot learning is claimed.
- AI explanations are not proof of root cause. The velocity relay is not a physical-hardware safety certification.

## Demo and presentation status

A new narrated MP4 and a PowerPoint deck are included in the repository:

- [Narrated demo MP4](media/robofix-edge-2-voiceover-demo-2026-12-04.mp4)
- [PowerPoint deck](presentations/Robofix-Edge-2-Homing-2026-12-04.pptx)
- [Voice-over script and scene timings](docs/HOMINGO_DEMO_SCRIPT.md)

The narration is computer-generated English voice-over. The participant still needs to upload the video and presentation to the exact Homingo submission fields and verify the links from a logged-out browser.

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

Historical survey-route result: a separate fixed five-waypoint route recorded 5/5 goals in its own session with a 64.1% known-cell partial map. This is not the latest frontier-exploration result. The latest regression suite reports 105 passing tests; the latest frontier attempt is documented separately as incomplete. The intermittent ROS duplicate-node-name startup warning remains under observation, although the final node listing contained no duplicate exact names.


### Frontier-based autonomous exploration

The frontier explorer ranks boundaries between known-free and unknown SLAM cells, navigates to selected targets using Nav2, waits for new LiDAR observations and replans exploration. The current code includes boundary-aware frontier detection, an arena wall/footprint filter, global full-footprint path validation, collision-aware recovery and operator stop handling. The earlier 4 December trial reported 75.6% estimated coverage with four goals attempted and zero verified arrivals. The later supervised run reported 55.5%, two goals attempted and zero verified arrivals; the footprint safety check stopped the run, and measured velocity returned to zero. See [latest submission evidence](docs/HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md) for the current submission snapshot and [the earlier exploration trial report](docs/EXPLORATION_TRIAL_2026-12-04.md) for historical details.

## Olostep-powered robotics web research

RoboFix includes an optional **Robotics Web Research** page powered by the
Olostep Answers API. Ask ROS 2, Gazebo Fortress, SLAM Toolbox and Nav2 questions,
optionally attach live diagnostics already collected in the Streamlit session,
and review source URLs returned with the answer. It separates web research from
measured robot telemetry and does not execute commands or control the robot.

- [Integration and setup guide](docs/OLOSTEP_ROBOTICS_RESEARCH.md)
- [Olostep Answers API documentation](https://docs.olostep.com/features/answers)

Configure `OLOSTEP_API_KEY` locally; never commit credentials. Account setup and
credit redemption must follow Olostep's age and guardian-permission terms.
