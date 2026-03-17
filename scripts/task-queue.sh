#!/bin/bash
# AIWriteX Task Queue Management
# Manage creation tasks in QUEUE.md

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

# Detect Python
if command -v python3 &> /dev/null; then
    PYTHON="python3"
else
    PYTHON="python"
fi

# Run task queue command
exec "$PYTHON" "$BASE_DIR/src/main.py" task "$@"
