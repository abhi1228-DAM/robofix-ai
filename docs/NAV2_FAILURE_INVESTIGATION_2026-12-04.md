# Nav2 longer-goal investigation — 4 December 2026

## Scope

A controlled 0.20 m same-heading goal and a separate 0.35 m goal were run in the single-blue-robot Gazebo simulation. No physical hardware was involved. The 0.35 m trial was allowed to complete its configured timeout/recovery sequence; a zero-velocity command was then sent and odometry was checked.

## Reproduced results

| Requested distance | Nav2 result | Measured displacement | Final position error | Final yaw error | Duration |
|---:|---|---:|---:|---:|---:|
| 0.20 m | SUCCEEDED | 0.1578 m | 0.0422 m | 0.0000 rad | 4.073 s |
| 0.35 m | ABORTED | 1.5565 m | 1.2108 m | 2.7341 rad | 40.618 s |

The 0.35 m goal began at map pose (0.1578, 0.0000, 0.0000 rad) and targeted (0.5078, 0.0000). It ended at (1.6992, -0.2160, 2.7341 rad). The displacement and rotation substantially exceeded the requested short goal. This is a failed trial, not a successful navigation result.

## Observed controller behavior

Nav2 logs contained repeated `RegulatedPurePursuitController detected collision ahead!`, `Controller patience exceeded`, and recovery messages including `Collision Ahead - Exiting Spin`. The controller's collision checking remained enabled. The configured velocity relay and watchdog remained in place.

A read-only post-abort snapshot found the local raw costmap contained free and high-cost cells, but no high-cost cells in the robot-forward half-plane at that later snapshot. The front LiDAR sector was clear in that later snapshot. These observations do not establish the cause of the earlier collision prediction because the robot pose and recovery state had changed by then.

## TF-chain verification improvement

The autonomy verifier previously checked only that `/tf` existed. It now also runs `verify_tf_chain.py`, which waits for and verifies the complete `map -> vehicle_blue/odom -> vehicle_blue/chassis` transform chain and a fresh odometry message with the expected parent/child frame IDs. The script was run successfully after the test:

`PASS: map -> vehicle_blue/odom -> vehicle_blue/chassis TF chain; map pose=(1.699, -0.216, yaw=2.734 rad), odometry age=0.000 s`

This verifies frame availability and fresh odometry; it does not prove that the planner/controller collision behavior is correct.

## Stop verification

After the aborted trial, a zero-velocity command was published. A subsequent live odometry sample reported linear velocity 0.0 m/s and angular velocity 0.0 rad/s. No further navigation goal was issued.

## Current conclusion

- Short 0.20 m goals continue to succeed in this simulation.
- The 0.35 m same-heading goal failure has now reproduced twice.
- The exact source of the RPP collision prediction remains unresolved.
- Do not disable collision checking, reduce the footprint, or claim reliable longer-distance navigation as a workaround.
- Keep longer autonomous routes and obstacle-avoidance performance marked as unverified until a root cause is established and repeatable trials pass.

## Reproduction and evidence

Run the health/TF checks with:

```bash
./deployment/physical_ai/scripts/verify_autonomy.sh
```

Run a bounded short-goal measurement only in the controlled Gazebo simulation:

```bash
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/benchmark_nav2_goal.py --distance 0.20 --timeout 55 --csv /maps/nav2_goal_trials.csv'
```

The full trial history is retained in `data/maps/nav2_goal_trials.csv`, including both aborted 0.35 m trials.
