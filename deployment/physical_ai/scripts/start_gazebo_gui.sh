#!/usr/bin/env bash
set -euo pipefail

SIM_CONTAINER="${SIM_CONTAINER:-autofleet-desktop}"
DISPLAY_ID="${GAZEBO_DISPLAY:-:1}"

if [[ "$(docker inspect -f '{{.State.Running}}' "$SIM_CONTAINER" 2>/dev/null || true)" != "true" ]]; then
  echo "ERROR: '$SIM_CONTAINER' is not running." >&2
  exit 1
fi

# The GUI is a separate client: the simulation server must already exist.
SERVER_PROCESS="$(docker exec --user ubuntu "$SIM_CONTAINER" ps -eo args | grep -E '^ign gazebo -s -r ' || true)"
if [[ -z "$SERVER_PROCESS" ]]; then
  echo "ERROR: Gazebo server is not running in '$SIM_CONTAINER'." >&2
  exit 1
fi

# This deployment uses the VNC desktop on :1. Do not silently launch a GUI
# without an X server, since that would look like a successful headless start.
if ! docker exec --user ubuntu -e DISPLAY="$DISPLAY_ID" "$SIM_CONTAINER" bash -lc 'xdpyinfo >/dev/null 2>&1'; then
  echo "ERROR: Gazebo VNC display $DISPLAY_ID is not available." >&2
  exit 1
fi

# Keep the VNC desktop visible instead of allowing the MATE screensaver to
# cover the simulator window after periods without keyboard/mouse input.
docker exec --user ubuntu -e DISPLAY="$DISPLAY_ID" -e XAUTHORITY=/home/ubuntu/.Xauthority "$SIM_CONTAINER" \
  bash -lc 'mate-screensaver-command --deactivate >/dev/null 2>&1 || true; mate-screensaver-command --exit >/dev/null 2>&1 || true' || true

GUI_PROCESS="$(docker exec --user ubuntu "$SIM_CONTAINER" ps -eo args | grep -Fx 'ign gazebo -g' || true)"
if [[ -n "$GUI_PROCESS" ]]; then
  echo "Gazebo GUI client is already running on $DISPLAY_ID."
  exit 0
fi

echo "Starting the Gazebo GUI client on VNC display $DISPLAY_ID..."
docker exec -d --user ubuntu \
  --env DISPLAY="$DISPLAY_ID" \
  --env XAUTHORITY=/home/ubuntu/.Xauthority \
  --env QT_X11_NO_MITSHM=1 \
  "$SIM_CONTAINER" bash -lc \
  'exec ign gazebo -g >>/tmp/robofix_gazebo_gui.log 2>&1'

for _ in $(seq 1 20); do
  GUI_PROCESS="$(docker exec --user ubuntu "$SIM_CONTAINER" ps -eo args | grep -Fx 'ign gazebo -g' || true)"
  if [[ -n "$GUI_PROCESS" ]]; then
    echo "Gazebo GUI client process is running."
    exit 0
  fi
  sleep 1
done

echo "ERROR: Gazebo GUI client did not start. Recent GUI log:" >&2
docker exec --user ubuntu "$SIM_CONTAINER" tail -80 /tmp/robofix_gazebo_gui.log >&2 || true
exit 1
