# RoboFix Edge 2.0 — supervised autonomous exploration run

> Historical run record. A later supervised run is documented in [HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md](HOMINGO_LATEST_SUBMISSION_EVIDENCE_2026-12-04.md): 55.5% estimated coverage, two goals attempted, zero verified arrivals, two cost-99 footprint cells, zero hard-lethal cells and zero post-stop velocity. Do not treat this earlier run as the latest submission result.

**Date:** 4 December 2026

## Run setup

- Gazebo Fortress server and GUI were already running in the `autofleet-desktop` container.
- SLAM Toolbox and all seven Nav2 lifecycle nodes were active.
- Live map, map-to-robot TF, global costmap and NavigateToPose action server were available.
- Pre-run footprint preflight: zero occupied/inflated cells inside the configured robot footprint; nearest forward inflated obstacle approximately 1.33 m from the footprint.
- Frontier explorer was started in `robofix-nav2`; no world reset, teleport, direct velocity command or collision-check bypass was used.

## Observed results

1. Explorer rejected four initial candidates because their full-footprint global paths crossed hard lethal cells.
2. It selected a short frontier at map pose (1.30, -0.29), approximately 0.6 m away. Nav2 reported goal success; the explorer recorded **1/1 frontier reached** and map coverage 51.5% immediately after arrival.
3. It then selected a longer frontier at (3.32, -4.62), approximately 4.9 m away. The global full-footprint path passed the hard-lethal-only check, but the DWB controller repeatedly logged **“No valid trajectories out of 424”**.
4. The operator-stop topic was published. Nav2 acknowledged goal cancellation and stopped the robot. No direct velocity command was sent.

## Diagnosis

The post-stop live preflight reported:

- Robot odometry pose: x=2.123 m, y=-0.819 m, yaw=-0.279 rad
- Linear and angular velocity: 0
- 43 inscribed/high-inflation costmap cells (cost >= 90) inside the robot footprint
- 0 hard-lethal cells (cost 100) inside the footprint
- Nearest forward inflated obstacle clearance: approximately 0.005 m

The explorer previously treated only cost-100 cells as unsafe in its global path and current-footprint gates. That allowed a goal to be sent even though the long chassis footprint was already inside the high-inflation band. DWB then had no valid local trajectories. This is a frontier safety-gate issue, not a missing Gazebo GUI or missing Nav2 action server.

## Code change

`frontier_explorer.py` now treats cost >= 90 (inscribed/high-inflation band) as unsafe for both the full-footprint global path check and the current local footprint check. This is deliberately conservative: it may reject more frontiers, but it prevents the explorer from handing Nav2 goals when the robot footprint is too close to obstacles for DWB to maneuver safely.

## Verification and limitation

- Python syntax compilation passed.
- Full project test suite: **112 passed**.
- The Gazebo GUI screenshot is saved as `images/robofix-autonomy-run-2026-12-04.png`.
- The live run verified one successful frontier arrival and one safely cancelled, stalled longer goal. It did **not** complete arena exploration.
- The new cost>=90 guard passed static checks and the full test suite, but has not yet been exercised in a fresh simulation run. The current robot is stopped near an obstacle, so the new explorer was not restarted against this compromised starting pose.

## Next validation

Restart the Gazebo world from the normal simulator launch (not by teleporting the model), bring up autonomy, verify the initial footprint preflight is clear, and rerun the explorer. Confirm that it rejects high-inflation paths before sending goals and achieves multiple safe frontier arrivals. Do not claim full autonomous exploration until that test passes.


## Fresh-world validation after the safety-gate patch

A clean simulator restart was performed using `simulation/start_single_robot.sh --restart`, followed by a fresh SLAM/Nav2 bring-up. This reset the world through the normal Gazebo launcher; the robot was not teleported.

- Initial post-restart footprint preflight: 0 cells at cost >= 90 inside the footprint; 0 hard-lethal cells; nearest forward inflated obstacle clearance 1.521 m.
- The patched explorer rejected four candidate paths that entered the inflated safety band, with sampled maximum costs 91–92.
- It selected a different candidate at map pose (1.10, 1.16), about 1.3 m away, after confirming the current footprint had maximum cost 0.
- The robot moved during the goal attempt, but Nav2 did not report a confirmed goal success before the operator-stop request. The run ended with 0 confirmed frontier arrivals in this fresh run; coverage reported 54.5% at stop.
- Final velocity was zero. Final footprint preflight: 0 cells at cost >= 90, 0 hard-lethal cells, and approximately 0.995 m forward clearance to the nearest inflated obstacle.

The updated inflation-band gate is therefore verified to reject unsafe candidate paths before goal dispatch. However, repeatable waypoint arrival is still not established. The next unresolved issue is controller/route execution for the remaining candidate; the simulator is left running with the robot stationary. Do not claim completed autonomous exploration.
