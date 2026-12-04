#!/usr/bin/env bash
set -euo pipefail

for container in robofix-slam robofix-nav2; do
  if [[ "$(docker inspect -f '{{.State.Running}}' "$container" 2>/dev/null || true)" != "true" ]]; then
    echo "NOT RUNNING: $container"
    exit 1
  fi
done

echo "=== LiDAR self-filter ==="
docker exec robofix-slam bash -lc 'source /opt/ros/humble/setup.bash && ros2 node list | grep -Fx /robofix_lidar_self_filter'
docker exec robofix-slam bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /model/vehicle_blue/scan_filtered'
docker exec robofix-slam bash -lc 'cat /tmp/scan_self_filter.log 2>/dev/null | tail -8'

echo
echo "=== SLAM Toolbox ==="
docker exec robofix-slam bash -lc 'source /opt/ros/humble/setup.bash && ros2 node list | grep -Fx /slam_toolbox'
docker exec robofix-slam bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /map'
docker exec robofix-slam bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic echo --once /map --field info.width'

echo
echo "=== Nav2 lifecycle ==="
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/wait_nav2_active.py --timeout 8'

echo
echo "=== Sensor and TF inputs ==="
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /model/vehicle_blue/scan_filtered'
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /tf'
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /model/vehicle_blue/odometry'
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/verify_tf_chain.py'

echo
echo "=== Costmaps ==="
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /local_costmap/costmap'
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /global_costmap/costmap'

echo
echo "=== Navigation action ==="
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 action list | grep -E "^/navigate_to_pose$|^/navigate_through_poses$"'

echo
echo "=== Velocity relay and Gazebo command interface ==="
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 node list | grep -Fx /robofix_nav2_cmd_vel_relay'
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /cmd_vel'
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && ros2 topic info /model/vehicle_blue/cmd_vel'


echo
echo "=== Stationary footprint and forward-clearance preflight ==="
docker exec robofix-nav2 bash -lc 'source /opt/ros/humble/setup.bash && python3 /config/preflight_nav2.py'
