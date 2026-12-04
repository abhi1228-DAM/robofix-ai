# RoboFix Edge 2.0 — live robot motion recheck

**Date:** 4 December 2026

## Initial diagnosis

At the time of the report, the live snapshot was fresh but odometry position and velocity were unchanged at approximately zero. The 3D digital twin was following that pose correctly. No frontier explorer process and no active navigation goal were running. Opening the dashboard does not itself issue a navigation goal; the robot remains stationary until an operator starts a mission.

The camera's automatic orbit was disabled in the dashboard renderer fix to preserve a stable user-controlled viewpoint. This setting does not disable robot motion.

## Read-only preflight

- All seven Nav2 lifecycle nodes were active.
- SLAM map and LiDAR self-filter were publishing.
- Sensor and odometry topics had publishers.
- Stationary footprint preflight: zero occupied/inflated cells inside the configured footprint, zero hard-lethal cells inside, and 1.521 m measured distance to the nearest forward lethal/inflation obstacle cell outside the footprint.
- The test used the Gazebo simulation and the Nav2 action interface. No direct velocity command was sent.

## Bounded Nav2 motion test

A short forward Nav2 goal was sent using the existing guarded benchmark action client:

| Measurement | Result |
|---|---:|
| Requested displacement | 0.2000 m |
| Nav2 result | **SUCCEEDED** |
| Start map X | 0.5543 m |
| Goal map X | 0.7543 m |
| Final map X | 0.6666 m |
| Achieved displacement | 0.1123 m |
| Final position error | 0.0877 m |
| Final yaw error | 0.0000 rad |
| Elapsed time | 2.067 s |

The goal was accepted as complete within the configured 0.12 m XY goal tolerance; it did not travel the full requested 0.20 m. Subsequent live odometry reported X=0.1023 m in the odometry frame, zero linear/angular velocity after completion, and the SLAM map pose X=0.6666 m.

## Dashboard verification

- Browser HTTP status: 200.
- The persistent 3D scene readout showed `X 0.102 m · Y 0.000 m` and `LIVE · STATIONARY` after the goal completed.
- The screenshot [robofix-dashboard-motion-recheck-2026-12-04.png](images/robofix-dashboard-motion-recheck-2026-12-04.png) was captured from the running dashboard after the test.
- This verifies that the 3D digital twin receives and displays the updated odometry pose.

## Operator behaviour

The dashboard is a monitor, not an auto-start motion command. To request autonomous movement, the operator must explicitly confirm the Gazebo simulation and press **Start autonomous mapping exploration** in the frontier-mapping section. Opening or refreshing the app alone leaves the robot idle.

The frontier explorer remains experimental: the latest recorded full exploration attempt had four goals and zero verified arrivals. The successful 0.20 m Nav2 action above verifies bounded point-to-point movement only; it does not establish repeatable full-arena exploration or physical-robot capability.
