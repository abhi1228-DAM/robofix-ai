# Autonomous Exploration Trial — 4 December 2026

## Summary

RoboFix Edge 2.0 completed a live frontier-exploration software trial in the single-robot Gazebo Fortress simulation. The run did **not** complete the arena. The latest run reported **75.6% estimated arena coverage** before the operator stop request. Four frontier navigation goals were attempted and none returned a verified successful arrival in this run. The explorer stopped safely, the stop request was acknowledged, and odometry returned to zero velocity.

This report intentionally distinguishes software test success, navigation stack readiness, and autonomous exploration completion.

## Environment and preflight

- ROS 2 Humble with Gazebo Fortress.
- Single blue differential-drive robot in simulation.
- SLAM Toolbox publishing a live occupancy grid.
- Nav2 lifecycle nodes: **7/7 active** during preflight.
- Global and local costmaps available.
- LiDAR, odometry, simulation clock and TF inputs were live.
- Stationary footprint preflight: **0 hard-lethal cells** inside the measured footprint.
- No physical robot or hardware test was performed.

## Frontier algorithm changes

The frontier geometry module was updated to treat cells immediately beyond the current SLAM grid as unexplored space. Previously, the grid border was excluded from candidate detection, which could hide valid frontiers when the published map reached its current boundary.

The update also:
- keeps grid indices bounded during clearance propagation and connected-component search;
- avoids row-wrap adjacency when frontier components are grouped;
- includes out-of-grid neighbours in the information-gain direction;
- retains independent arena-wall filtering, Nav2 path planning and hard full-footprint collision checks.

Four regression tests were added for map-edge candidates, frontier headings, component row-wrap prevention and edge clearance handling.

## Latest live exploration run

| Measurement | Result |
|---|---:|
| Latest reported arena coverage before stop | **75.6%** |
| Goals attempted | 4 |
| Goals with verified successful arrival | 0 |
| Nav2 lifecycle nodes active at preflight | 7/7 |
| Hard-lethal cells inside stationary footprint at preflight | 0 |
| Operator stop | Acknowledged |
| Measured odometry velocity after stop | 0.000 m/s and 0.000 rad/s |
| Final status | **Incomplete — safely stopped** |

The explorer validated global full-footprint paths before sending goals. Multiple goals subsequently aborted in Nav2; one target remained about one metre away without verified arrival. The explorer did not claim completion. The safety checks were not disabled to force progress.

A partial map was saved after the stop:

- [Occupancy grid image](images/robofix-frontier-edgeaware-partial-2026-12-04.png)
- [PGM map data](../data/maps/robofix_frontier_edgeaware_partial_20261204.pgm)
- [YAML metadata](../data/maps/robofix_frontier_edgeaware_partial_20261204.yaml)

The exported map is **279 × 240 cells at 0.05 m/cell**. The 75.6% figure is the explorer's fixed-arena coverage estimate at the last observed state; it is not a statement that the exported grid is fully known or that the arena is complete.

## Automated tests

Command:

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q tests --import-mode=importlib
```

Latest local result after the frontier geometry update: **105 passed, 0 failed**.

These tests validate deterministic code paths and geometry logic. They do not establish reliable full-arena exploration.

## Known limitations

1. Full-arena mapping has not been achieved.
2. Frontier navigation goal completion is not reliable yet; the latest run had four attempts and zero verified arrivals.
3. Longer-route and systematic multi-obstacle exploration remain unverified.
4. No physical robot or hardware safety validation has been performed.
5. The system is not a trained adaptive controller and does not autonomously repair hardware.

## Next engineering work

- Diagnose why the Nav2 controller aborts after path validation, using fresh controller, odometry, costmap and action-result traces.
- Improve frontier target accessibility and controller progress without weakening hard collision checks or the operator stop.
- Repeat the exploration trial from a reproducible initial robot pose and clean simulator state.
- Report repeated trials, completed goals, coverage, runtime and failure reasons together.
- Only claim completion after the run reaches the configured completion threshold and the saved map confirms the full arena is represented.
