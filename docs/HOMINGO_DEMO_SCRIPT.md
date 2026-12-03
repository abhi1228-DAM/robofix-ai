# RoboFix AI — Homingo Demo Recording Plan

**Target length:** 75–100 seconds  
**Recording rule:** Show only features that are working in the recording session. Do not edit out warnings or present old measurements as live results.

## Shot sequence

| Time | Screen / action | Narration focus |
|---|---|---|
| 0–8 s | Show the RoboFix AI dashboard title and project overview. | RoboFix is a local robotics diagnostics assistant for ROS 2 and Gazebo. |
| 8–22 s | Show Live Monitoring and collect a fresh ROS 2 resource snapshot. | It inspects configured nodes, topics and services; distinguish a successful check from a physical-health claim. |
| 22–35 s | Collect telemetry and show the measured frequency assessment. | It compares measured odometry frequency with an RTF-adjusted configured baseline. State that results depend on the current simulation. |
| 35–50 s | Show the 3D scene and the single robot responding to current odometry. | The one rendered robot's pose and trajectory are driven by ROS 2 odometry; stale data is labelled. |
| 50–68 s | Enter a short case such as “Blue robot is not moving” and investigate. | RoboFix gathers evidence first; local AI explains observations and possible causes without inventing readings. |
| 68–82 s | Show the Incident Center's evidence and human-review workflow. | The operator reviews evidence and records approval; the AI does not autonomously repair the robot. |
| 82–100 s | If the local Gazebo setup is verified and safe, show the bounded waypoint demo and final verification. Otherwise show the documented simulation-only limits. | The waypoint demo is fixed, bounded and simulation-only; it is not SLAM, obstacle avoidance or physical-robot control. |

## Before recording

- Start the configured ROS 2 Humble/Gazebo simulation and confirm the bridge and expected odometry topics are present.
- Start Ollama and confirm the configured `qwen2.5:3b` model responds locally.
- Start Streamlit using the README instructions.
- Run `PYTHONPATH=. .venv/bin/python -m pytest -q` and record the actual result shown on screen or in the terminal.
- Use fresh measurements from the recording session. Do not reuse historical README demonstration values as if they were collected now.
- If a service is unavailable, show the truthful unavailable state or omit that shot; do not fabricate a successful result.
- Do not execute the waypoint demo unless the named local Gazebo container, bridge, topic subscriber and clear lane have been checked and the operator has explicitly approved it.

## Suggested closing line

“RoboFix AI combines ROS 2 monitoring, deterministic telemetry checks, a single-robot odometry digital twin and local AI explanations to make simulation diagnostics easier to inspect — while keeping the operator in control.”
