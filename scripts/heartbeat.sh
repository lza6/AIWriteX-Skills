#!/bin/bash
# AIWriteX Heartbeat Script
# Called by OpenClaw heartbeat to check task queue and execute pending tasks

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

# Detect Python
if command -v python3 &> /dev/null; then
    PYTHON="python3"
else
    PYTHON="python"
fi

# Run heartbeat check
exec "$PYTHON" "$BASE_DIR/src/main.py" heartbeat "$@"
