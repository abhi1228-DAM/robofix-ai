# RoboFix Edge 2.0 — industrial visual environment upgrade

**Date:** 4 December 2026
**Branch:** `feature/physical-ai-integration`

## What changed

The simulator presentation has been upgraded with a restrained, game-inspired industrial test-facility look. The existing 3D robot, odometry, LiDAR and SLAM integration remain in place.

- Dark asphalt-style floor material in the Gazebo ground plane and the browser-based Three.js digital twin.
- Perimeter safety lines, a dashed centre guide, a pedestrian crossing and a marked loading-bay zone.
- Roller-door details, a facility sign, wall ribs and perimeter beacons in the 3D digital-twin scene.
- Corrected the digital twin's static arena bounds and seven obstacle placements to match the checked-in Gazebo SDF coordinates.
- Reworked the digital-twin rover geometry to match the SDF mobile base: one chassis, two drive wheels, one rear caster and the LiDAR shroud. Removed the decorative manipulator that was not part of the simulated robot.
- Refined the Gazebo robot body and LiDAR housing with visual-only trim and a blue finish; underlying chassis/wheel collision and inertial definitions remain unchanged.
- Captured fresh dashboard and Gazebo screenshots from the running application.

## Safety and scope

The Gazebo decorative floor-marking layer contains 31 visual-only elements; five additional robot trim/shroud visuals refine the chassis and LiDAR appearance. These visuals add no collision geometry and no sensor publishers. The SDF comparison before and after the change found 16 collision elements both before and after, with exactly one differential-drive mobile robot in both versions.

The Three.js facility decorations and robot finish are visual-only. Live robot pose remains sourced from ROS 2 odometry; LiDAR points remain sourced from the live LaserScan snapshot; measured trajectories remain odometry-derived. The digital twin no longer depicts a manipulator or RGB-D camera that the Gazebo model does not contain. No fabricated sensor returns or trajectory points were introduced.

This is a presentation upgrade, not an autonomy upgrade. It does not prove full-area mapping, successful frontier exploration, robust long-route navigation, physical-robot performance, or hardware safety.

## Verification on 4 December 2026

| Check | Result |
|---|---|
| Python regression suite | 112 passed, 0 failed |
| Three.js component JavaScript syntax | Passed with Node.js `--check` |
| Gazebo SDF XML parse | Passed |
| SDF collision count | 16 before / 16 after |
| Differential-drive robot count | 1 before / 1 after |
| Added Gazebo visual details | 31 arena-marking visuals + 5 robot trim/shroud visuals; no added collisions |
| Gazebo server and GUI | Both running after normal world restart |
| SLAM map topic | `/map` publisher present |
| Nav2 health check | Passed; all managed lifecycle nodes listed |
| Streamlit dashboard | HTTP 200; browser console/page errors not observed in the screenshot check |

## Fresh visual evidence

- [Updated live dashboard screenshot](images/robofix-visual-upgrade-dashboard-2026-12-04.png)
- [Updated Gazebo VNC screenshot](images/robofix-gazebo-visual-upgrade-2026-12-04.png)

The screenshot captures show the updated presentation layer. They are screenshots, not a new narrated screen recording. The existing narrated MP4 has not been regenerated as part of this visual-only change.

## Known project limitation retained

The latest supervised frontier-exploration report still records incomplete exploration. Do not describe the robot as having completed autonomous full-arena exploration. See [AUTONOMOUS_EXPLORATION_RUN_2026-12-04.md](AUTONOMOUS_EXPLORATION_RUN_2026-12-04.md) for the exact navigation outcome and operator stop.
