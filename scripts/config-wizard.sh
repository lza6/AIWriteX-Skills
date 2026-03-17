#!/bin/bash
# AIWriteX Configuration Wizard
# Interactive setup for first-time users

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

# Detect Python
if command -v python3 &> /dev/null; then
    PYTHON="python3"
else
    PYTHON="python"
fi

echo "✍️ AIWriteX Configuration Wizard"
echo "================================"
echo ""

# Run config wizard
exec "$PYTHON" "$BASE_DIR/src/main.py" config wizard "$@"
