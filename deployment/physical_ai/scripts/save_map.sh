#!/usr/bin/env bash
set -euo pipefail

PHYSICAL_AI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT_ROOT="$(cd "$PHYSICAL_AI_DIR/../.." && pwd)"
MAP_DIR="$PROJECT_ROOT/data/maps"
MAP_NAME="${1:-robofix_arena}"

if [[ "$(docker inspect -f '{{.State.Running}}' robofix-nav2 2>/dev/null || true)" != "true" ]]; then
  echo "ERROR: Nav2 is not running. Start the autonomy stack first." >&2
  exit 1
fi

mkdir -p "$MAP_DIR"
docker exec robofix-nav2 bash -lc "source /opt/ros/humble/setup.bash && ros2 run nav2_map_server map_saver_cli -f /maps/$MAP_NAME --ros-args -p save_map_timeout:=15.0 -p free_thresh_default:=0.25 -p occupied_thresh_default:=0.65 -p map_subscribe_transient_local:=true"
echo "Map output directory: $MAP_DIR"
