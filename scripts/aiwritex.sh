#!/bin/bash
# AIWriteX V32.0.0 - OpenClaw Skill Entry
# Standardized script for OpenClaw integration

set -e

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

# Python detection
if command -v python3 &> /dev/null; then
    PYTHON="python3"
elif command -v python &> /dev/null; then
    PYTHON="python"
else
    echo "Error: Python not found. Please install Python 3.10+"
    exit 1
fi

# Run main command
exec "$PYTHON" "$BASE_DIR/src/main.py" "$@"