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
![Tests](https://img.shields.io/badge/Tests-79%20passed-success)

## Project links

- **Repository:** https://github.com/abhi1228-DAM/robofix-edge-2.0
- **Current source branch:** https://github.com/abhi1228-DAM/robofix-edge-2.0/tree/main
- **Physical AI integration report:** [docs/PHYSICAL_AI_INTEGRATION.md](docs/PHYSICAL_AI_INTEGRATION.md)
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

Original map files: [PGM](data/maps/robofix_strict_nav_baseline_partial.pgm) · [YAML metadata](data/maps/robofix_strict_nav_baseline_partial.yaml)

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

## Verified runtime status — 3 December 2026

The Mac simulation was running during verification. The following checks passed at that time:

| Check | Observed result |
|---|---|
| Gazebo simulator container | Running |
| SLAM Toolbox sidecar | Running; `/slam_toolbox` visible |
| Filtered LiDAR | `/model/vehicle_blue/scan_filtered` publishing |
| Occupancy map | `/map` publishing; saved partial map is 233 × 237 cells |
| Nav2 lifecycle | All 7 managed nodes active |
| Sensor inputs | Filtered LaserScan, odometry and TF visible |
| Costmaps | Global and local costmap topics publishing |
| Navigation actions | Both NavigateToPose and NavigateThroughPoses available |
| Velocity relay | Node active and connected to Gazebo command topic |
| Automated tests | **79 passed, 0 failed** |

### Short-goal Nav2 trials

Four repeated 0.20 m same-heading forward goals returned `SUCCEEDED` with a configured 0.05 m XY goal tolerance.

| Trial | Achieved displacement | Final position error | Final yaw error | Elapsed |
|---:|---:|---:|---:|---:|
| 1 | 0.1581 m | 0.0419 m | 0.0000 rad | 4.080 s |
| 2 | 0.1580 m | 0.0420 m | 0.0000 rad | 4.281 s |
| 3 | 0.1581 m | 0.0419 m | 0.0000 rad | 4.264 s |
| 4 | 0.1581 m | 0.0419 m | 0.0000 rad | 4.276 s |
| **Mean** | **0.1581 m** | **0.0419 m** | **0.0000 rad** | **4.225 s** |

A separate 0.35 m test returned `ABORTED` after 44.153 s, with 0.9824 m final position error and 2.5254 rad yaw error. This failed longer-goal attempt is retained in the raw CSV and is a clear limitation to investigate; it is not hidden from the results.

Raw measurements: [data/maps/nav2_goal_trials.csv](data/maps/nav2_goal_trials.csv). These are simulation measurements using the SLAM map transform, not independent physical ground truth. Four short successes do not establish reliable long-route navigation or full-arena obstacle avoidance.

Sensor-rate reference from the initial validated scene: 19.965 Hz odometry, 9.972 Hz LiDAR, median Gazebo RTF 1.0, 360 scan samples and 346 finite returns. These values are a recorded validation sample, not a claim that every later run produces identical readings.

Full verification details: [LIVE_RUNTIME_VERIFICATION_2026-12-03.md](docs/LIVE_RUNTIME_VERIFICATION_2026-12-03.md).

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

Latest local result: **79 passed**.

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

- This is a simulation-only research prototype. No physical robot has been tested or authorized by this project.
- The saved occupancy maps are partial; full-arena exploration and map-quality benchmarking remain outstanding.
- Five short 0.20 m Nav2 goals succeeded in the recorded trials. Two separate 0.35 m goals aborted; the second reproduced an excessive displacement/rotation during the recovery sequence. The exact RPP collision-prediction cause remains unresolved.
- Systematic multi-obstacle routes, repeatable recovery tests and robust obstacle-avoidance benchmarking remain to be done.
- The 0.35 m Nav2 failure reproduced on 4 December 2026; see [the investigation report](docs/NAV2_FAILURE_INVESTIGATION_2026-12-04.md). The autonomy verifier now checks the complete map-to-base TF chain, not merely the presence of `/tf`.
- The project does not contain a trained adaptive controller or demonstrate human-like robot learning.
- AI explanations are not proof of root cause and do not represent completed repairs.
- The velocity relay settings are simulation configuration, not a physical-hardware safety certification.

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
