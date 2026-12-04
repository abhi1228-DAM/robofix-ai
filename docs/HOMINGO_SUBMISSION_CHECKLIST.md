# Homingo Hack Days 2026 — RoboFix Edge 2.0 submission checklist

**Submission window:** 4–6 December 2026; closes 6 December 2026 at 11:59 PM IST.
**Required by the participant dashboard:** public GitHub repository and a short demo video. A live website and pitch deck are optional.

## Submission links

- Project: RoboFix Edge 2.0 — human-supervised robotics diagnostics and simulation navigation research.
- Track: Agents (use the track already selected in the participant dashboard).
- Public repository: https://github.com/abhi1228-DAM/robofix-edge-2.0
- Current default branch: https://github.com/abhi1228-DAM/robofix-edge-2.0/tree/main
- Companion AutoFleet-Edge repository: https://github.com/abhi1228-DAM/autofleet-edge/tree/feature/physical-ai-integration
- Live dashboard: local only at http://127.0.0.1:8765; it is not a public deployment link.

## What the project actually does

RoboFix gathers ROS 2 and Gazebo evidence through deterministic Python diagnostics, monitors odometry and LiDAR telemetry, visualizes one blue robot and its sensor returns, integrates SLAM Toolbox and Nav2 in a local simulation, and uses a local language model to explain supplied evidence. The operator remains in control.

## Before submitting

- [ ] Confirm the dashboard shows the correct project name, solo entry and Agents track.
- [ ] Confirm any parent/guardian consent required by the organisers for an under-18 participant.
- [ ] Open the public repository in a logged-out browser and confirm the default branch is `main`.
- [ ] Confirm the README setup commands and deployment guide are readable and accurate.
- [ ] Record a new 90–120 second demo using the current build.
- [ ] Show live ROS 2 resource discovery and fresh odometry/LiDAR telemetry.
- [ ] Show the actual partial SLAM map and explain that it covers only the observed area.
- [ ] Show Nav2 lifecycle readiness and, if the simulation is in a known-safe state, one short 0.20 m goal result. Do not demonstrate a 0.35 m goal until its failure is fixed.
- [ ] Do not hide the recorded 0.35 m aborted attempt if discussing benchmark results; explain the longer route is not yet validated.
- [ ] Show the Incident Center's evidence and human-review workflow.
- [ ] Upload the new video to a shareable host and test the link from a logged-out browser.
- [ ] Do not use the older 20.47-second dashboard preview as proof of the current SLAM/Nav2 features.
- [ ] Confirm no secrets, local environments, caches or development backups are committed.
- [ ] Submit the GitHub URL and final demo-video URL in the Homingo dashboard and reopen the page to verify they were saved.

## Claims currently supported by repository/runtime evidence

- One blue differential-drive robot in the checked-in Gazebo simulation.
- ROS 2 node/topic/service discovery and expected-resource checks.
- Live odometry and a 360-sample Gazebo LaserScan integration.
- LiDAR range-return visualization and odometry/LiDAR telemetry assessment.
- SLAM Toolbox runtime node and `/map` publisher active in the verified Docker session.
- A saved **partial** occupancy map.
- Seven managed Nav2 lifecycle nodes active in the verified session.
- Local and global costmap topics publishing.
- NavigateToPose and NavigateThroughPoses action servers available.
- Five 0.20 m short forward goals returned `SUCCEEDED` at a 0.05 m XY tolerance in simulation; a new 0.20 m repeat also succeeded (0.1578 m measured displacement, 0.0422 m final error).
- Two separate 0.35 m goal attempts returned `ABORTED`. The 4 December repeat measured 1.5565 m displacement and 2.7341 rad yaw error during the failed recovery sequence. See [the investigation report](NAV2_FAILURE_INVESTIGATION_2026-12-04.md); do not claim longer navigation is reliable.
- Local Ollama explanation, evidence-based Incident Center and human review.
- 79 automated tests passed in the recorded local run.

## Do not claim

- Full-arena mapping or independently benchmarked loop closure.
- Reliable long-route navigation or robust multi-obstacle avoidance.
- A completed recovery-behavior benchmark.
- A trained adaptive/learning controller or human-like robot learning.
- Autonomous robot repair.
- Physical robot validation or hardware safety.

## AI and development-tools disclosure

List the tools actually used in the final build and disclose AI coding assistance in the form requested by the event. Be prepared to explain the architecture, implementation choices, test evidence and known limitations.

## Final responsibility

The repository and tests do not submit the project on the participant's behalf. The participant must enter the final video link and complete the Homingo dashboard submission before the deadline.
