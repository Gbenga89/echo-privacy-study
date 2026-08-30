#!/usr/bin/env bash
#
# start_capture.sh — Start/stop rotating tshark capture on the AP interface
#
# What it does:
# - Reads capture settings from config.yaml
# - Ensures capture directory exists and is writable by the current user
# - Starts tshark with file rotation by size; writes PID and log into capture dir
# - Can stop a previously started capture using the stored PID
#
# Usage:
#   ./start_capture.sh start   # begin capture
#   ./start_capture.sh stop    # stop capture

set -euo pipefail

CFG="config.yaml"

# --- Helpers ---------------------------------------------------------------
need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing $1"; exit 1; }; }
info() { echo "[INFO] $*"; }
warn() { echo "[WARN] $*"; }
die()  { echo "[ERROR] $*" >&2; exit 1; }

need yq

# Read values from config.yaml (raw output, no quotes)
WLAN_IFACE=$(yq -r '.wlan_iface' "$CFG")
CAP_DIR=$(yq -r '.capture_dir' "$CFG")
ROTATE_MB=$(yq -r '.capture_rotate_mb' "$CFG")

# Basic validation
[ -n "$WLAN_IFACE" ] || die "wlan_iface missing in $CFG"
[ -n "$CAP_DIR" ] || die "capture_dir missing in $CFG"
[ -n "$ROTATE_MB" ] || die "capture_rotate_mb missing in $CFG"

# Prepare log and capture directories
sudo mkdir -p "$CAP_DIR"
sudo chown "$USER":"$USER" "$CAP_DIR"
LOG_FILE="$CAP_DIR/tshark.log"

CMD=${1:-start}

if [[ "$CMD" == "start" ]]; then
  info "Starting rotating capture on $WLAN_IFACE -> $CAP_DIR (rotate ${ROTATE_MB}MB, keep 100 files)"
  # Rotate by filesize, keep 100 files max. Write pcap base name; tshark adds sequence numbers.
  nohup sudo tshark -i "$WLAN_IFACE" \
    -b filesize:"$ROTATE_MB" \
    -b files:100 \
    -w "$CAP_DIR/echo_capture.pcap" \
    >"$LOG_FILE" 2>&1 </dev/null &

  echo $! | sudo tee "$CAP_DIR/tshark.pid" >/dev/null
  info "tshark started (PID $(cat "$CAP_DIR/tshark.pid")), logging to $LOG_FILE"

elif [[ "$CMD" == "stop" ]]; then
  if [[ -f "$CAP_DIR/tshark.pid" ]]; then
    PID=$(cat "$CAP_DIR/tshark.pid")
    if sudo kill "$PID" 2>/dev/null; then
      info "Stopped tshark (PID $PID)."
    else
      warn "tshark process $PID not running; cleaning up PID file."
    fi
    rm -f "$CAP_DIR/tshark.pid"
  else
    warn "No running tshark found (no PID file at $CAP_DIR/tshark.pid)."
  fi
else
  echo "Usage: $0 [start|stop]"
fi

