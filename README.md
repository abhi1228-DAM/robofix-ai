# 🤖 RoboFix AI

**Local AI-Powered Robotics Diagnostics Assistant**

Built by **Abhilash B** for **Homingo Hack Days 2026**.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![ROS 2](https://img.shields.io/badge/ROS%202-Humble-22314E)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Ollama](https://img.shields.io/badge/AI-Local%20Ollama-444444)
![Testing](https://img.shields.io/badge/Automated%20Tests-62%20Passed-success)


## Overview
<img width="1466" height="872" alt="Screenshot 2026-12-01 at 10 08 01 am" src="https://github.com/user-attachments/assets/ee0c901d-e6a7-4593-81b1-99fa5ef3303e" />
<img width="1486" height="857" alt="Screenshot 2026-12-01 at 10 08 21 am" src="https://github.com/user-attachments/assets/b4bd1327-f13f-4b4f-a636-60bfbe808741" />
<img width="1470" height="872" alt="Screenshot 2026-12-01 at 10 09 02 am" src="https://github.com/user-attachments/assets/224cfd59-22c0-4485-8fd7-a53484962c5a" />



RoboFix AI is an educational robotics diagnostics prototype that combines ROS 2 monitoring, Gazebo telemetry analysis and locally hosted AI to help developers investigate robotics software issues.

It collects information from a running ROS 2 environment, evaluates configured node and topic availability, measures vehicle odometry publication frequency, and compares observed frequencies against simulation-adjusted expectations.

A locally running Ollama model provides natural-language explanations of diagnostic observations and ROS 2 log messages.

**RoboFix AI is designed to assist diagnosis, not autonomously repair robots or control physical hardware. A separately approved, bounded waypoint demonstration is limited to the named local Gazebo simulation.**

## Problem Statement

Robotics developers often need to inspect multiple sources of information when investigating system problems:

- ROS 2 nodes, topics and services.
- Simulation performance and real-time factor.
- Message publication frequencies.
- Warning and error messages in ROS 2 logs.
- Configuration and communication issues.

RoboFix AI brings these diagnostic workflows together in a single dashboard and uses local AI to make the observations easier to understand. The project also includes an odometry-driven 3D digital twin with one visible mobile robot, an evidence-based case workbench, and an operator-approved, bounded waypoint demonstration for the local Gazebo simulation.



## Key Features

### 1. Live ROS 2 System Monitoring

Collects live information from the configured Docker-based ROS 2 Humble environment.

- ROS 2 node discovery.
- ROS 2 topic discovery.
- ROS 2 service discovery.
- Comparison against configured expected nodes and topics.
- Detection of missing configured resources.
- Downloadable diagnostic reports.

### 2. Automated Fault Detection

Uses Python-based checks to compare discovered ROS 2 resources with the expected system configuration.

Detected missing resources are distinguished from possible hardware problems.

### 3. Live Telemetry and Performance Monitoring

Collects vehicle odometry publication frequencies and Gazebo simulation performance.

The current implementation monitors:

| Robot | ROS 2 topic | Configured baseline |
|---|---|---:|
| Blue (single robot) | `/model/vehicle_blue/odometry` | 20 Hz |

The monitoring engine calculates the expected publication frequency using:

`Expected frequency = Configured frequency × Median Gazebo RTF`

The initial classification policy uses a 20% deviation tolerance.

### 4. Deterministic Telemetry Diagnosis

The Python diagnosis engine classifies telemetry into four states:

| Status | Meaning |
|---|---|
| NORMAL | Observed frequency is within tolerance |
| LOW | Observed frequency is below expectation |
| HIGH | Observed frequency is above expectation |
| INCONCLUSIVE | Insufficient valid measurement data |

For abnormal measurements, RoboFix provides:

- Confirmed measurement evidence.
- Possible root causes.
- Recommended troubleshooting steps.
- Read-only verification commands.
- Suggestions for corrective action requiring human approval.

### 5. Local AI-Powered Robotics Diagnosis

Uses Ollama with the `qwen2.5:3b` model.

The AI explains supplied ROS 2 diagnostic observations and telemetry assessments.

Important design principles:

- Use the collected evidence rather than inventing measurements.
- Respect Python-based fault and telemetry classifications.
- Distinguish confirmed observations from possible causes.
- Explain limitations of the available evidence.
- Do not claim to have executed repairs.

### 6. Manual ROS 2 Log Analyzer

Accepts pasted ROS 2 logs and uploaded `.log` or `.txt` files.

It produces structured analysis containing:

- System health assessment.
- INFO messages.
- Warnings.
- Errors.
- Possible causes.
- Recommended read-only checks.
- Limitations.

### 7. Diagnostic Command Validation

Includes preliminary validation of supported ROS 2 diagnostic command forms.

The command validator is not a complete ROS command parser or a security boundary. Generated suggestions must be reviewed before use.

### 8. Single-Robot 3D Digital Twin

Renders one detailed mobile robot in a Three.js industrial-style scene. Its displayed position and heading are updated from measured ROS 2 odometry; the trajectory is built from collected position samples.

- One robot model is rendered in the 3D scene.
- Position, heading and motion state are driven by odometry rather than a scripted movement animation.
- A stale or unavailable sample is labelled instead of being presented as live motion.
- The scene's LiDAR sweep and background particles are decorative; they are not live sensor visualizations.

### 9. Evidence-Based Case Workbench

Classifies common robotics symptoms and gathers relevant odometry, ROS 2 resource and telemetry evidence. Local Ollama explains the collected evidence while separating observations from possible causes. It does not treat an AI explanation as proof of a root cause.

### 10. Operator-Approved Gazebo Waypoint Demonstration

For the configured local simulation only, the workbench includes a fixed, short waypoint demonstration with preflight checks, odometry feedback, bounded speed and distance, a watchdog and a final stop/arrival verification attempt. The operator must explicitly confirm the simulation before starting it.

This is a clear-lane waypoint controller, not SLAM, Nav2, obstacle avoidance, autonomous warehouse navigation or physical-robot control. The virtual loading/delivery language in the UI does not represent real cargo handling.

### 11. Incident Evidence and Human Review

The Incident Center combines collected diagnostic and telemetry evidence, local AI interpretation, a human approval record and a verification workflow. The approval record is session-scoped; it is not a digital signature or proof that an external repair was performed.

### 12. AutoFleet-Edge Research Bridge

Imports the navigation experiment CSV recorded by AutoFleet-Edge from the shared `autofleet-desktop` ROS 2 container. The bridge validates the CSV schema and numeric fields, then reports run outcomes, odometry-based arrival rate, mean duration, mean path length and final target error.

- Uses a fixed, read-only `docker cp` source path.
- Rejects malformed and non-finite measurements.
- Distinguishes unavailable history from an empty history.
- Does not publish ROS messages, move the robot or modify AutoFleet records.
- Reports descriptive statistics only; it does not claim learning or improvement without a controlled baseline comparison.

### 13. Downloadable Reports

Supports downloadable diagnostic, AI analysis, mission evidence and AutoFleet experiment summary reports.

---

## System Architecture

```mermaid
flowchart TD
    A[ROS 2 Humble Environment] --> B[Docker Container]
    B --> C[Live Diagnostics]
    B --> D[Telemetry Monitor]
    C --> E[Fault Detector]
    D --> F[Telemetry Diagnosis Engine]
    E --> G[Streamlit Dashboard]
    F --> G
    H[ROS 2 Log Input] --> I[Log Analyzer]
    I --> J[Local Ollama Qwen 2.5]
    G --> J
    J --> K[AI Diagnostic Explanation]
    K --> G
    G --> M[Evidence-Based Case Workbench]
    M --> N[Human Approval and Verification]
    B --> O[Live Odometry]
    O --> P[Single-Robot 3D Digital Twin]
    G --> Q[Operator-Approved Simulation Waypoint]
    Q --> B
    B --> R[AutoFleet Navigation Experiment CSV]
    R --> S[Read-Only Research Bridge]
    S --> G
    G --> L[Diagnostic, Mission and Research Reports]
```

### Software Components

| Component | Responsibility |
|---|---|
| `app.py` | Streamlit dashboard, workflows and Ollama integration |
| `case_workflow.py` | Case classification and vehicle-state explanation |
| `industrial_mission.py` | Industrial simulation mission execution |
| `mission_runtime.py` | Background mission execution and status tracking |
| `autofleet_experiment_bridge.py` | Read-only import, schema validation and descriptive analysis of AutoFleet navigation run CSVs |
| `live_odometry.py` | Live ROS 2 odometry collection |
| `robofix_3d_scene.py` | 3D scene visualization |
| `robofix_mission_node.py` | Fixed ROS 2 waypoint controller executed inside the simulation container |
| `live_diagnostics.py` | Docker-based ROS 2 resource collection |
| `fault_detector.py` | Expected-resource comparison |
| `telemetry_monitor.py` | ROS 2 frequency collection and RTF-based assessment |
| `telemetry_diagnosis.py` | Deterministic diagnosis and percentage calculations |
| `command_validator.py` | Preliminary diagnostic command validation |
| `tests/` | Automated tests for workflows, missions, odometry and telemetry |

## Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python |
| Dashboard | Streamlit |
| Robotics middleware | ROS 2 Humble |
| Simulation | Gazebo Fortress |
| Container environment | Docker |
| Local AI inference | Ollama |
| AI model | Qwen 2.5 3B |
| Automated testing | pytest |
| Report format | Markdown |

## Demonstration Results

The following are observations from one successful live demonstration. They are examples, not guaranteed performance values.

### Live ROS 2 discovery

| Measurement | Observed result |
|---|---:|
| ROS 2 nodes | 2 |
| ROS 2 topics | 6 |
| ROS 2 services | 6 |
| Configured resource faults | 0 |

### Live AutoFleet-Edge integration smoke test (2026-12-03)

The integrated single-blue-robot simulation was checked using the AutoFleet controller and the RoboFix read-only research bridge.

| Measurement | Observed value |
|---|---:|
| AutoFleet outcome | `ARRIVED` |
| Target error from odometry | 0.0975 m (within 0.10 m tolerance) |
| Run duration | 8.9064 s |
| Estimated path length | 0.9043 m |
| Odometry samples | 73 |
| RoboFix imported runs | 1 |
| Rejected CSV rows | 0 |
| Post-run velocity | 0 m/s linear; 0 rad/s angular |

The run was performed in simulation only. It is a single smoke test, not a repeatability or baseline comparison. The measured position is odometry-derived, not independent ground truth.

### Historical two-vehicle telemetry example

The following values are retained as a historical benchmark from an earlier two-vehicle simulation configuration. The current live RoboFix simulation workflow is configured for one blue robot with a 20 Hz odometry plugin baseline.

| Metric | Blue vehicle (historical) | Green vehicle (historical) |
|---|---:|---:|
| Observed frequency | 0.768 Hz | 36.755 Hz |
| Configured baseline | 1 Hz | 50 Hz |
| RTF-adjusted expected frequency | 0.773 Hz | 38.667 Hz |
| Deviation | -0.69% | -4.95% |
| Assessment | NORMAL | NORMAL |

Observed Gazebo median real-time factor: **0.7733**

Valid Gazebo RTF samples: **78**

### Automated Testing

The automated test suite reported:

**62 tests passed, 0 failed** in the current single-robot configuration.

The tests cover:

- ROS 2 command validation and configured-resource checks.
- Telemetry frequency classification and Gazebo real-time-factor processing.
- Telemetry output parsing and deterministic LOW, HIGH, NORMAL and INCONCLUSIVE diagnosis.
- Odometry parsing, quaternion-to-yaw conversion and motion-state classification.
- Case classification, waypoint geometry, mission limits and background mission state.
- The single-robot 3D scene structure.

The tests validate selected software functions, including six read-only AutoFleet CSV bridge checks. `pytest.ini` limits collection to this repository’s `tests/` directory so an older nested checkout is not collected accidentally. They do not establish complete system reliability, live cross-process integration or physical robot health.

## Installation and Setup

### Prerequisites

- Python 3.
- Docker Desktop.
- A compatible ROS 2 Humble Docker environment.
- Ollama installed locally.
- Sufficient local resources to run the selected language model.

### 1. Clone the repository

```bash
git clone https://github.com/abhi1228-DAM/robofix-ai.git
cd robofix-ai
```

### 2. Create a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 4. Download the local AI model

```bash
ollama pull qwen2.5:3b
```

Ensure the Ollama service is available at:

`http://127.0.0.1:11434`

### 5. Configure the ROS 2 environment

The current implementation uses:

- Container: `autofleet-desktop`
- ROS distribution: Humble
- ROS installation: `/opt/ros/humble`
- Container user: `ubuntu`

The container must be running and accessible through Docker.

The configured container and ROS environment must match your installation.

### 6. Start the single-robot Gazebo environment

From the repository root, run:

```bash
./simulation/start_single_robot.sh
```

This starts the checked-in `simulation/robofix_single_robot.sdf` world with exactly one blue differential-drive robot, then bridges its odometry and velocity topics into ROS 2. The configured odometry baseline is 20 Hz. Starting the environment does not send a movement command. The mission controller remains behind the operator-confirmation checkbox in the app.

To stop the simulation container when finished:

```bash
docker stop autofleet-desktop
```

### 7. Run RoboFix AI

```bash
.venv/bin/python -m streamlit run app.py \
  --server.address 127.0.0.1 \
  --server.port 8765
```

Open:

`http://127.0.0.1:8765`

## Running Automated Tests

Run the complete test suite:

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib
```

Validate Python syntax:

```bash
.venv/bin/python -m py_compile \
  app.py \
  live_diagnostics.py \
  fault_detector.py \
  command_validator.py \
  telemetry_monitor.py \
  telemetry_diagnosis.py \
  case_workflow.py \
  industrial_mission.py \
  live_odometry.py \
  mission_runtime.py \
  robofix_3d_scene.py \
  robofix_mission_node.py
```

Validate Git patches:

```bash
git diff --check
```

## Limitations and Responsible Use

RoboFix AI is an educational and experimental diagnostics prototype.

- AI-generated explanations may be inaccurate and require human review.
- Resource discovery does not prove that a robot is physically healthy.
- Topic availability does not guarantee that valid messages are being received.
- Telemetry frequency measurements depend on the simulation and observation conditions.
- The current live simulation workflow is configured for one blue robot; older two-vehicle telemetry figures are historical and are not treated as current live measurements.
- The 20% deviation threshold is an initial engineering policy, not a universal robotics standard.
- Possible causes are not confirmed root causes without additional evidence.
- Diagnostic commands are intended for manual review.
- RoboFix AI does not automatically execute AI-generated commands, modify robot configurations or perform repairs.

## Future Development

Potential future improvements include:

- More configurable telemetry baselines and thresholds.
- Additional ROS 2 distributions and simulator integrations.
- Better source-side versus receiving-side message comparison.
- Improved diagnostic confidence and evidence tracking.
- Expanded automated integration tests.
- Additional sensor and controller diagnostics.
- More detailed diagnostic history and report export.
- Controlled baseline-versus-upgrade navigation experiments with independent ground truth.
- A shared experiment schema for additional ROS 2 navigation controllers.
- Improved command validation and structured troubleshooting workflows.

## Project Demonstration

**Demo video:** 


https://github.com/user-attachments/assets/f8f1e5f8-0875-48b2-aeec-99577669c3ba



**Demo plan:** See [`docs/HOMINGO_DEMO_SCRIPT.md`](docs/HOMINGO_DEMO_SCRIPT.md) for a short, evidence-led recording sequence.

**Screenshots:** The repository currently contains earlier dashboard screenshots in `docs/images/`. Refresh them after recording the final build so the public images match the submitted version.

## Author

**Abhilash B**

B.Tech Artificial Intelligence and Robotics  
Dayananda Sagar University, Bengaluru

- GitHub: https://github.com/abhi1228-DAM
- LinkedIn: https://www.linkedin.com/in/abhi1228-dam/

**Project:** RoboFix AI  
**Event:** Homingo Hack Days 2026
**And I'm still working on this project with combining with (autofleet edge) one of my project with robofix combine it will give the best output I think so... coming to that building robotix with advanced features and naming it as robofix 2.0 with autofleet edge.
---

*Built to make robotics diagnostics more understandable through evidence-based monitoring, local AI and reproducible software tests.*
