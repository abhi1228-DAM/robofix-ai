# Homingo Hack Days 2026 — RoboFix AI submission checklist

**Submission window:** 4–6 December 2026; closes 6 December at 11:59 PM IST.  
**Required:** a public GitHub repository, a README with setup steps, and a short demo video showing the project working. Deployment and a pitch deck are optional.

## Submission identity

- Project: RoboFix AI — human-supervised robotics diagnostics assistant
- Track: Agents (use the track already recorded in the participant dashboard)
- Repository: https://github.com/abhi1228-DAM/robofix-ai/tree/feature/physical-ai-integration
- Companion research project: https://github.com/abhi1228-DAM/autofleet-edge/tree/feature/physical-ai-integration

The project gathers evidence through deterministic ROS 2 and simulation diagnostics, summarizes telemetry and LiDAR observations, and uses a local language model to explain the collected evidence. The operator remains in control. Describe it as a human-supervised diagnostic agent/workflow, not as an autonomous robot that repairs itself or learns independently.

## Before submitting

- [ ] Confirm the participant dashboard shows the correct project, team/solo status and Agents track.
- [ ] Confirm any required parent/guardian consent for an under-18 participant is recorded with the organisers.
- [ ] Open the repository link in a private/logged-out browser and confirm it is public.
- [ ] Confirm the repository opens on the feature/physical-ai-integration branch and shows the current README.
- [ ] Read the README setup steps from top to bottom and verify the commands are accurate.
- [ ] Record a new demo from the current build. Do not submit the older 20-second dashboard walkthrough as proof of the new LiDAR integration.
- [ ] Upload the video to a shareable host and test the link in a private/logged-out browser.
- [ ] Make sure the video demonstrates the application actually running; show fresh ROS 2 discovery, live LiDAR returns, telemetry, and the evidence-based incident workflow.
- [ ] State clearly that SLAM Toolbox and Nav2 are configuration scaffolds only until their runtime tests are completed.
- [ ] Check that no secrets, tokens, environment files, local virtual environments, caches, or development backups are committed.
- [ ] Confirm the repository contains only intended project files and that the latest changes are pushed.
- [ ] Submit the repository and video links from the Homingo dashboard before the deadline; reopen the submission page and verify both saved correctly.

## Demo claims currently supported

- One blue robot in the checked-in Gazebo simulation.
- ROS 2 node/topic/service discovery and configured-resource checks.
- Live odometry and 360-sample Gazebo LaserScan data.
- LiDAR frequency and odometry frequency monitoring with Gazebo RTF.
- LiDAR range-return visualization in the 3D scene (not semantic object detection).
- Local Ollama explanation of supplied evidence.
- Evidence-based incident workflow with human review.
- Bounded, operator-approved waypoint demonstration in the named local simulation, only when simulation preflight succeeds.
- 70 automated tests passed in the latest local run.

## Do not claim yet

- SLAM mapping or map saving.
- Nav2 goal execution or autonomous obstacle avoidance.
- Autonomous recovery in a running Nav2 system.
- A trained adaptive/learning controller.
- Physical robot validation or hardware safety.
- A statistically strong navigation benchmark from the three-trial repeatability check.

## AI tools and dependencies disclosure

List the tools actually used in the final build and be prepared to explain the code. The current stack includes Python, Streamlit, ROS 2 Humble, Gazebo, Docker, ros_gz_bridge, Ollama and the local qwen2.5:3b model. Disclose AI coding assistance used during development in the form requested by the event.

## Final verification

Repository cleanup and tests do not submit the project on your behalf. The final video link and dashboard submission must be added and verified by the participant.
