#!/bin/bash
# AIWriteX Heartbeat Script
# Called by OpenClaw heartbeat to check task queue and execute pending tasks
#
# 支持参数:
#   --quiet, -q    静默模式
#   --json, -j    JSON 输出格式

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

# Detect Python
if command -v python3 &> /dev/null; then
    PYTHON="python3"
elif command -v python &> /dev/null; then
    PYTHON="python"
else
    echo "Error: Python not found"
    exit 1
fi

# Run heartbeat check with Python script (supports JSON output)
exec "$PYTHON" "$SCRIPT_DIR/heartbeat.py" "$@"
