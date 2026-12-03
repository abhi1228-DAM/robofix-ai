#!/usr/bin/env bash
set -euo pipefail
docker rm -f robofix-nav2 robofix-slam >/dev/null 2>&1 || true
echo "Stopped the RoboFix SLAM and Nav2 sidecars. The Gazebo simulator and dashboard were left untouched."
