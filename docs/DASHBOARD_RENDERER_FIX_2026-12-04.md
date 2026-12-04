# RoboFix Edge 2.0 — dashboard flicker and pose-reset fix

**Date:** 4 December 2026

## Observed behaviour

On repeated dashboard updates, the 3D robot appeared to jump back to its initial visual position, the camera view restarted, and the main panel intermittently became dim. This was not consistently reproduced as a Gazebo world reset.

## Root causes confirmed in the dashboard

1. The live scene was rendered with `streamlit.components.v1.html()` from a fragment that reran every two seconds. Each rerun rebuilt the iframe and WebGL renderer. The scene recreated the rover from its initial visual coordinates, reset the camera and controls, and re-applied lighting.
2. The SLAM panel used the same iframe-replacement pattern, so its canvas and map view were also recreated at every update.
3. The fragment collected odometry, LiDAR, occupancy map and TF through separate Docker/ROS commands in sequence. That work could take most or all of the two-second refresh interval, leaving Streamlit showing its busy/running state and making the main panel appear dim.
4. The single-robot renderer's arena geometry uses 0.45 display units per metre, while the odometry payload still supplied an older 2.0 scale. This exaggerated the digital-twin displacement.

## Fixes implemented

- Replaced both disposable HTML embeds with stable Streamlit custom components. The existing iframe, WebGL renderer, camera, controls, materials and canvas remain mounted as new telemetry arrives.
- Added a persistent SLAM/odometry/LiDAR/TF monitor inside the `robofix-slam` sidecar. It publishes an atomic JSON snapshot twice per second to the existing `/maps` bind mount.
- Changed the Streamlit fragment to read the local snapshot file instead of launching multiple ROS processes on each redraw. Snapshot reads are checked for freshness; data older than 3.5 seconds is displayed as stale instead of being presented as live.
- Consolidated dashboard telemetry from the same ROS snapshot so the robot pose, LiDAR readings and map correspond to one observation bundle.
- Corrected the dashboard's display scale to 0.45 scene units per metre.
- Disabled automatic camera rotation while retaining manual orbit and zoom. Increased scene exposure and ambient/key illumination slightly for more consistent visibility.
- Added regression tests for persistent frames, snapshot freshness and the display scale.

## Verification performed

- Full Python regression suite: **112 passed, 0 failed**.
- `git diff --check`: passed.
- Live snapshot stream: status `LIVE`; map **180 × 237** cells at 0.05 m/cell; LiDAR **333/360** valid returns; map-to-drive-axle and chassis-to-LiDAR TF checks true.
- Snapshot-file read benchmark: **0.584 ms median**, **0.762 ms maximum** across 30 reads on the local Mac.
- Browser test: Streamlit returned HTTP 200. Both custom-component iframes loaded, each had one canvas, and their `performance.timeOrigin` values were unchanged across a further 6.5 seconds of telemetry updates. No JavaScript console errors were observed.
- Main Streamlit app and main content container both reported CSS opacity 1 during the browser test.
- The saved browser capture is [robofix-dashboard-persistent-render-check-2026-12-04.png](images/robofix-dashboard-persistent-render-check-2026-12-04.png).

## Gazebo reset distinction

During this investigation, the stale Gazebo server was previously replaced after a heap-corruption/unresponsive-clock failure. Since the fresh server restart, its process remained running during this dashboard-renderer check; no reset-world or set-model-pose command was sent by the dashboard fix. The repeatable jump-back was directly reproduced by the old dashboard iframe recreation. The correction therefore addresses the dashboard digital twin and map view. It does not claim to have fixed an independently observed native Gazebo GUI/world reset.

## Startup integration

`deployment/physical_ai/scripts/start_autonomy.sh` now mounts and starts the persistent snapshot monitor after SLAM publishes its first map, then waits for the first snapshot file before continuing Nav2 bring-up. The monitor does not publish velocity commands or send navigation goals.
