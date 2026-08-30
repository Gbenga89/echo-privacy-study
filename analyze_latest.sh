#!/bin/bash
# Analyse the newest capture under /tmp (override with CAPTURE_DIR).
set -euo pipefail
DIR="${CAPTURE_DIR:-/tmp}"
LATEST=$(ls -t "$DIR"/echo_capture*.pcap 2>/dev/null | head -n 1)
if [ -z "${LATEST:-}" ]; then
  echo "No echo_capture*.pcap files found in $DIR" >&2
  exit 1
fi
python3 "$(dirname "$0")/analyze.py" --pcap "$LATEST" "$@"
