# RoboFix Edge 2.0 — current Homingo demo recording plan

**Target length:** 90–120 seconds.
**Purpose:** demonstrate the updated single-robot system, including verified SLAM Toolbox and Nav2 runtime features.
**Recording rule:** show fresh values from the recording session. Do not stage, fake or silently remove failed states.

## Before recording

1. Confirm the single `autofleet-desktop` simulator is running with one blue robot.
2. Confirm `robofix-slam` and `robofix-nav2` are running.
3. Run `./deployment/physical_ai/scripts/verify_autonomy.sh`.
4. Confirm the local Ollama model responds.
5. Start the Streamlit dashboard and confirm the app at `http://127.0.0.1:8765`.
6. Collect fresh diagnostics, telemetry and LiDAR measurements before recording the relevant screens.
7. Do not launch a goal during recording unless the simulation state, clear route and operator approval have been checked. Keep it to a short simulation goal already covered by the tested procedure.

## Suggested shot sequence

| Time | Show | Explain |
|---|---|---|
| 0–8 s | RoboFix dashboard title and single-robot 3D digital twin | RoboFix brings ROS 2 diagnostics, measured sensor data and local AI explanations together. |
| 8–22 s | Live Monitoring: collect a fresh node/topic/service snapshot | The dashboard inspects the configured ROS 2 simulation environment. Resource presence is not proof of physical hardware health. |
| 22–35 s | Live odometry and LiDAR metrics; show the measured LiDAR returns | These are actual Gazebo LaserScan returns and odometry samples, not scripted sensor points or semantic object labels. |
| 35–50 s | SLAM map image or live map topic; identify the map as partial | SLAM Toolbox consumes the filtered scan and publishes the occupancy grid. The map shows only the currently explored area. |
| 50–68 s | Nav2 lifecycle status, global/local costmaps and action servers | Nav2's managed nodes and map/costmap inputs were checked in the running Docker sidecars. |
| 68–82 s | A short successful Nav2 goal result or saved trial table | Four short 0.20 m tests succeeded at a 0.05 m XY tolerance. This is simulation-only evidence, not a long-route benchmark. |
| 82–98 s | Incident Center and local AI explanation | RoboFix separates confirmed evidence from possible causes and keeps the operator responsible for decisions. |
| 98–110 s | Research Bridge and project links | RoboFix imports AutoFleet experiment history read-only; it does not silently change the source data. |
| 110–120 s | Limitations slide or README section | A longer 0.35 m goal test aborted; full-arena mapping, robust multi-obstacle navigation and physical validation remain future work. |

## Suggested narration

“RoboFix Edge 2.0 is a human-supervised robotics diagnostics platform. It monitors ROS 2 resources, odometry and real simulated LiDAR data, and visualizes the single robot in a live 3D view. SLAM Toolbox builds a partial occupancy map from filtered LiDAR. Nav2 is running with active lifecycle nodes, costmaps and navigation actions. Four short forward-goal trials succeeded in simulation, while a longer test aborted, so we are still improving and benchmarking the navigation stack. The Incident Center uses local AI to explain collected evidence, but the operator remains in control. No physical robot or autonomous self-repair is claimed.”

## Existing video attachments

The two 20.47-second clips previously linked in the README are byte-identical earlier dashboard previews. They do not show the current SLAM map or Nav2 runtime. Do not submit them as the final current-build demonstration.

Final video link: add the newly uploaded shareable recording to the Homingo dashboard and update the README only after confirming it plays for a logged-out viewer.
