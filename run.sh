#!/bin/bash
# AIWriteX V29 - 一键启动脚本
# 使用内置Python环境，无需外部Python

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$SCRIPT_DIR/scripts/aiwritex.sh" "$@"
