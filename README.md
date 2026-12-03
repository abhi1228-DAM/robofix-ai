
https://github.com/user-attachments/assets/ac16f233-c605-4a58-99a3-99fb80c8305e
# 🤖 RoboFix AI

**Local AI-Powered Robotics Diagnostics Assistant**

Built by **Abhilash B** for **Homingo Hack Days 2026**.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![ROS 2](https://img.shields.io/badge/ROS%202-Humble-22314E)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Ollama](https://img.shields.io/badge/AI-Local%20Ollama-444444)
![Testing](https://img.shields.io/badge/Automated%20Tests-26%20Passed-success)


## Overview
<img width="1466" height="872" alt="Screenshot 2026-12-01 at 10 08 01 am" src="https://github.com/user-attachments/assets/ee0c901d-e6a7-4593-81b1-99fa5ef3303e" />
<img width="1486" height="857" alt="Screenshot 2026-12-01 at 10 08 21 am" src="https://github.com/user-attachments/assets/b4bd1327-f13f-4b4f-a636-60bfbe808741" />
<img width="1470" height="872" alt="Screenshot 2026-12-01 at 10 09 02 am" src="https://github.com/user-attachments/assets/224cfd59-22c0-4485-8fd7-a53484962c5a" />



RoboFix AI is an educational robotics diagnostics prototype that combines ROS 2 monitoring, Gazebo telemetry analysis and locally hosted AI to help developers investigate robotics software issues.

It collects information from a running ROS 2 environment, evaluates configured node and topic availability, measures vehicle odometry publication frequency, and compares observed frequencies against simulation-adjusted expectations.

A locally running Ollama model provides natural-language explanations of diagnostic observations and ROS 2 log messages.

**RoboFix AI is designed to assist diagnosis, not autonomously repair or control a robot.**

## Problem Statement

Robotics developers often need to inspect multiple sources of information when investigating system problems:

- ROS 2 nodes, topics and services.
- Simulation performance and real-time factor.
- Message publication frequencies.
- Warning and error messages in ROS 2 logs.
- Configuration and communication issues.

RoboFix AI brings these diagnostic workflows together in a single dashboard and uses local AI to make the observations easier to understand.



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

| Vehicle | ROS 2 topic | Configured baseline |
|---|---|---:|
| Blue | `/model/vehicle_blue/odometry` | 1 Hz |
| Green | `/model/vehicle_green/odometry` | 50 Hz |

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

### 8. Downloadable Reports

Supports downloading diagnostic and AI analysis reports in Markdown format.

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
    G --> L[Markdown Reports]
```

### Software Components

| Component | Responsibility |
|---|---|
| `app.py` | Streamlit dashboard and Ollama integration |
| `live_diagnostics.py` | Docker-based ROS 2 resource collection |
| `fault_detector.py` | Expected-resource comparison |
| `telemetry_monitor.py` | ROS 2 frequency collection and RTF-based assessment |
| `telemetry_diagnosis.py` | Deterministic diagnosis and percentage calculations |
| `command_validator.py` | Preliminary diagnostic command validation |
| `tests/` | Automated unit tests |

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
| Automated testing | Python unittest |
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

### Telemetry example

| Metric | Blue vehicle | Green vehicle |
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

**26 tests passed, 0 failed.**

The tests cover:

- ROS 2 command validation.
- Missing and available resource detection.
- Telemetry frequency classification.
- Gazebo real-time-factor processing.
- Telemetry output parsing.
- Deterministic LOW, HIGH, NORMAL and INCONCLUSIVE diagnosis.
- Frequency percentage calculations.

The tests validate selected software functions. They do not establish complete system reliability or physical robot health.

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
 python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8765
2026-12-03 13:25:27.441 Uvicorn server started on 127.0.0.1:8765
```

### 4. Download the local AI model

```bash
ollama pull qwen2.5:3b
```

Ensure the Ollama service is available at:

http://127.0.0.1:8765


### 5. Configure the ROS 2 environment

The current implementation uses:

- Container: `autofleet-desktop`
- ROS distribution: Humble
- ROS installation: `/opt/ros/humble`
- Container user: `ubuntu`

The container must be running and accessible through Docker.

The configured container and ROS environment must match your installation.

### 6. Run RoboFix AI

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
PYTHONPATH=. .venv/bin/python -m unittest discover -s tests -v
```

Validate Python syntax:

```bash
.venv/bin/python -m py_compile \
  app.py \
  live_diagnostics.py \
  fault_detector.py \
  command_validator.py \
  telemetry_monitor.py \
  telemetry_diagnosis.py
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
- The green vehicle's 50 Hz baseline is based on the inspected Gazebo Fortress plugin default and should be checked against the active model configuration.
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
- Improved command validation and structured troubleshooting workflows.

## Project Demonstration

**Demo video:**  1.0 first one....
[Watch RoboFix AI on LinkedIn](https://lnkd.in/p/djr2E7E6)

**Screenshots:**  
`docs/images/`
<img width="1164" height="870" alt="Screenshot 2026-12-01 at 10 14 23 am" src="https://github.com/user-attachments/assets/09e3bd2e-7f8f-4cb8-be73-5f5b28ca2e9b" />
<img width="1161" height="862" alt="Screenshot 2026-12-01 at 10 14 09 am" src="https://github.com/user-attachments/assets/962bf4f4-4b1a-449a-b1c7-3f4ca80fbd81" />
<img width="1167" height="868" alt="Screenshot 2026-12-01 at 10 13 55 am" src="https://github.com/user-attachments/assets/d977127f-4482-4378-b80c-e77fef9bc431" />
<img width="1166" height="776" alt="Screenshot 2026-12-01 at 10 12 39 am" src="https://github.com/user-attachments/assets/029dca98-eebd-46c7-b393-cc4bcb7bb3dd" />

**Demo video**
https://github.com/user-attachments/assets/88c837b7-bad4-449f-88b9-b15206ddc7f8











## Author



**Abhilash B**

B.Tech Artificial Intelligence and Robotics  
Dayananda Sagar University, Bengaluru

- GitHub: https://github.com/abhi1228-DAM
- LinkedIn: https://www.linkedin.com/in/abhi1228-dam/

**Project:** RoboFix AI  
**Event:** Homingo Hack Days 2026

---

*Built to make robotics diagnostics more understandable through evidence-based monitoring, local AI and reproducible software tests.*
