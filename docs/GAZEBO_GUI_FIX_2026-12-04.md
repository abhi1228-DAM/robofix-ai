# Gazebo GUI visibility and motion verification

**Date:** 4 December 2026

## Root cause

The Gazebo Fortress server was running with `ign gazebo -s -r`, which explicitly starts server-only/headless mode. There was no Gazebo GUI client in the VNC desktop. The MATE screensaver was also covering the desktop after inactivity.

This explains the mismatch: the Gazebo world and ROS simulation were active, and Nav2 could move the model, but the user-facing Gazebo desktop did not show the simulation.

## Fix

- Started the separate GUI client with `ign gazebo -g` on the existing VNC display `:1`; the existing server and world were not restarted.
- Dismissed and exited the MATE screensaver so it no longer covers the Gazebo window.
- Added `deployment/physical_ai/scripts/start_gazebo_gui.sh`. It checks the running server and X display, avoids launching duplicate GUI clients, and starts the GUI-only process.
- Integrated the helper into `start_autonomy.sh`. Set `START_GAZEBO_GUI=0` for a deliberately headless run.
- Documented the local noVNC address: `http://127.0.0.1:6080/`.

## Live verification

- Gazebo server remained running as `ign gazebo -s -r /tmp/robofix_single_robot.sdf`.
- Exactly one GUI client remained running as `ign gazebo -g`.
- Gazebo VNC desktop showed the `diff_drive` world, arena, obstacle models and `vehicle_blue` in the entity tree.
- Gazebo world clock was advancing.
- A bounded Nav2 goal was sent with the GUI visible: requested 0.20 m; Nav2 result `SUCCEEDED`; achieved displacement 0.0885 m; final position error 0.1115 m; yaw error 0 rad; elapsed 2.198 s. The configured XY tolerance for this benchmark was 0.12 m, so this is a short movement smoke test, not a 0.20 m accuracy claim.
- The test used the existing guarded Nav2 action path; no direct velocity command, world reset, or model teleport was used.
- The screenshot `images/robofix-gazebo-vnc-gui-check-2026-12-04.png` captures the visible Gazebo desktop after the test.

## Rendering limitation

The VNC container uses Mesa llvmpipe software rendering, not hardware-accelerated OpenGL. Gazebo GUI therefore has a higher CPU cost and lower rendering performance than a native GPU-backed desktop. This is a Docker/VNC rendering limitation, not a ROS motion-control failure.
