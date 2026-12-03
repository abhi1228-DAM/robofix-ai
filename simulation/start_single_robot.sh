#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONTAINER="autofleet-desktop"
WORLD="${ROOT}/simulation/robofix_single_robot.sdf"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is required."
  exit 1
fi

if ! docker inspect -f '{{.State.Running}}' "$CONTAINER" 2>/dev/null | grep -qx true; then
  docker start "$CONTAINER" >/dev/null
fi

docker cp "$WORLD" "${CONTAINER}:/tmp/robofix_single_robot.sdf" >/dev/null

# Start exactly one headless Gazebo server for the checked-in single-robot world.
docker exec --user ubuntu "$CONTAINER" bash -lc '
  if ! pgrep -f "[i]gn gazebo -s -r /tmp/robofix_single_robot.sdf" >/dev/null; then
    nohup ign gazebo -s -r /tmp/robofix_single_robot.sdf >/tmp/robofix_gazebo.log 2>&1 </dev/null &
  fi
'

# One bridge process exposes blue odometry and the blue velocity subscriber.
# This creates a control channel but sends no velocity command.
docker exec --user ubuntu "$CONTAINER" bash -lc '
  source /opt/ros/humble/setup.bash
  if ! ros2 topic info /model/vehicle_blue/odometry 2>/dev/null | grep -q "Publisher count: 1" \
     || ! ros2 topic info /model/vehicle_blue/cmd_vel 2>/dev/null | grep -q "Subscription count: 1"; then
    if pgrep -af "[p]arameter_bridge" | grep -q .; then
      echo "A different ROS-Gazebo bridge is already running. Stop the old bridge or restart autofleet-desktop before retrying." >&2
      exit 1
    fi
    nohup ros2 run ros_gz_bridge parameter_bridge \
      "/model/vehicle_blue/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" \
      "/model/vehicle_blue/odometry@nav_msgs/msg/Odometry[ignition.msgs.Odometry" \
      >/tmp/robofix_bridge.log 2>&1 </dev/null &
  fi
'

sleep 2
echo "RoboFix single-robot Gazebo environment started. No movement command was sent."
docker exec --user ubuntu "$CONTAINER" bash -lc '
  source /opt/ros/humble/setup.bash
  if ros2 topic list | grep -q "/model/vehicle_green/"; then
    echo "Legacy two-robot ROS topics are still active. Stop the old diff_drive demo and reset the ROS graph before using the single-robot workflow." >&2
    exit 1
  fi
  echo "--- Blue robot topics ---"
  ros2 topic list | grep "/model/vehicle_blue/"
  echo "--- Odometry publisher ---"
  ros2 topic info /model/vehicle_blue/odometry
  echo "--- Velocity subscriber ---"
  ros2 topic info /model/vehicle_blue/cmd_vel
'
