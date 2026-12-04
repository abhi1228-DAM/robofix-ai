# Homingo Hack Days 2026 — RoboFix Edge 2.0 submission checklist

**Submission window:** 4–6 December 2026; closes 6 December 2026 at 11:59 PM IST.
**Participant-provided requirements:** public GitHub repository, a short narrated demo video and a PowerPoint presentation.

## Submission assets

- Project: RoboFix Edge 2.0 — human-supervised robotics diagnostics and simulation navigation research.
- Track: Agents (use the track already selected in the participant dashboard).
- Public repository: https://github.com/abhi1228-DAM/robofix-edge-2.0
- Current working branch: https://github.com/abhi1228-DAM/robofix-edge-2.0/tree/feature/physical-ai-integration
- Voice-over demo: [media/robofix-edge-2-voiceover-demo-2026-12-04.mp4](../media/robofix-edge-2-voiceover-demo-2026-12-04.mp4)
- PowerPoint: [presentations/Robofix-Edge-2-Homing-2026-12-04.pptx](../presentations/Robofix-Edge-2-Homing-2026-12-04.pptx)
- Updated dashboard visual: [robofix-visual-upgrade-dashboard-2026-12-04.png](images/robofix-visual-upgrade-dashboard-2026-12-04.png)
- Updated Gazebo visual: [robofix-gazebo-visual-upgrade-2026-12-04.png](images/robofix-gazebo-visual-upgrade-2026-12-04.png)
- Visual-upgrade verification: [VISUAL_ENVIRONMENT_UPGRADE_2026-12-04.md](VISUAL_ENVIRONMENT_UPGRADE_2026-12-04.md)
- Exploration trial report: [EXPLORATION_TRIAL_2026-12-04.md](EXPLORATION_TRIAL_2026-12-04.md)
- Local dashboard: http://127.0.0.1:8765 (not a public website).

## Before submitting

- [ ] Confirm the participant dashboard shows the correct project, solo entry and Agents track.
- [ ] Confirm any parent/guardian consent required by the organisers for an under-18 participant.
- [ ] Open the public repository in a logged-out browser and confirm that all submitted files are accessible.
- [ ] Play the narrated MP4 from start to finish and check the audio and picture are in sync.
- [ ] Open the PPTX and check all slides, images, labels and source notes.
- [ ] Upload the MP4 and PPTX using the submission fields specified by the organisers.
- [ ] Test the uploaded video and presentation links from a logged-out browser.
- [ ] Do not submit the older 20.47-second dashboard-preview clips as the current-build demonstration.
- [ ] Confirm no secrets, local environments, caches or development backups are committed.
- [ ] Reopen the Homingo dashboard and verify the repository, video and presentation links were saved.

## Evidence-supported project claims

- One blue differential-drive robot in the checked-in Gazebo simulation.
- ROS 2 node/topic/service discovery and expected-resource checks.
- Live odometry and 360-sample Gazebo LaserScan integration.
- SLAM Toolbox map publisher and saved **partial** occupancy grids.
- Seven Nav2 lifecycle nodes active in the verified runtime session.
- Global and local costmap topics and navigation action servers available.
- Guarded velocity relay and operator stop path.
- Latest frontier-exploration development run: **75.6% estimated arena coverage before stop; four navigation goals attempted; zero verified arrivals; run incomplete**.
- Latest automated regression suite: **112 passed, 0 failed**.
- Local Ollama explanation, evidence-based Incident Center and human review.

## Do not claim

- Full-arena mapping or verified exploration completion.
- Reliable long-route navigation or robust multi-obstacle navigation.
- A completed recovery-behavior benchmark.
- A trained adaptive controller or human-like robot learning.
- Autonomous robot repair.
- Physical robot validation or hardware safety.

## AI and development-tools disclosure

The demo voice-over is computer-generated English narration. Disclose coding and AI assistance and all tools actually used in the final build in the form requested by the organisers. Be prepared to explain the architecture, implementation choices, regression tests and known limitations.

## Final responsibility

The repository contains the prepared submission assets, but the participant must still upload the files and complete the Homingo dashboard submission. Reopen the dashboard to verify that each upload/link was saved before the deadline.
