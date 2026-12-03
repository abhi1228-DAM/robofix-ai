# RoboFix AI — Updated Physical AI Integration Demo Plan

**Target length:** 90–110 seconds
**Recording rule:** Show only features that are working in the recording session. Do not edit out warnings or present old measurements as live results.

## Shot sequence

| Time | Screen / action | Narration focus |
|---|---|---|
| 0–8 s | Show the RoboFix AI dashboard title and the single-robot 3D scene. | RoboFix is a local ROS 2 diagnostics assistant connected to AutoFleet-Edge. |
| 8–20 s | Open Live Monitoring and collect a fresh ROS 2 resource snapshot. | It verifies the configured bridge, odometry, LiDAR, clock and TF resources. This is software/simulation evidence, not a physical-health claim. |
| 20–35 s | Show the live LiDAR point cloud and current scan metrics. | The points come from actual Gazebo `LaserScan` range returns, not a scripted sweep. Raw returns are not semantic object labels. |
| 35–48 s | Collect telemetry and show odometry and LiDAR rates with Gazebo RTF. | It compares the measured 20 Hz odometry and 10 Hz LiDAR settings against the current RTF-adjusted expectation. Read the fresh values from the recording session. |
| 48–62 s | Show the 3D scene following current odometry and scan updates. | Robot pose comes from odometry; the displayed scan comes from the sensor topic. A stale scan is labelled rather than shown as live. |
| 62–76 s | Open the Research Bridge and import AutoFleet experiment history. | RoboFix validates existing CSV records and summarizes outcomes. It does not send commands or invent missing trials. |
| 76–90 s | Enter a short diagnostic case and show the Incident Center's evidence and human-review workflow. | Local AI explains supplied evidence; the operator remains responsible for decisions. |
| 90–110 s | If the named local Gazebo simulation is verified, show the bounded waypoint demo and final stop verification. Otherwise show the documented limitations. | The waypoint controller is a clear-lane odometry baseline. It is not SLAM, Nav2 or obstacle avoidance. |

## Before recording

- Keep `~/autofleet-edge` and `~/robofix-ai` side by side.
- Start the single-robot environment with `./simulation/start_single_robot.sh` from RoboFix AI.
- Confirm exactly one blue robot, `/model/vehicle_blue/odometry`, `/model/vehicle_blue/scan`, `/clock`, and the two TF publishers.
- Confirm the LiDAR collector reports `LIVE`, with 360 scan samples; do not reuse the sample metrics in this document as current results.
- Start Ollama and confirm the configured `qwen2.5:3b` model responds locally.
- Start Streamlit using the README instructions.
- Run `PYTHONPATH=. .venv/bin/python -m pytest -q` and record the actual result shown in the terminal.
- Do not claim that SLAM mapping, map saving, Nav2 goal execution or obstacle avoidance works. The runtime packages were unavailable in the development container; only the configuration scaffold is present.
- Do not execute the waypoint demo unless the named local Gazebo container, bridge, topic subscriber and clear lane have been checked and the operator has explicitly approved it.

## Suggested closing line

“RoboFix AI now combines ROS 2 diagnostics, live simulated LiDAR, odometry-based 3D visualization, telemetry checks and AutoFleet experiment evidence, while keeping the operator in control. SLAM and Nav2 are the next validation milestone.”
