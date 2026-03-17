#!/bin/bash
# 预下载所有依赖包，用于离线安装

set -e

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENDOR_DIR="$SKILL_DIR/vendor"
REQUIREMENTS_FILE="$SKILL_DIR/requirements-full.txt"

echo "🚀 AIWriteX 依赖预下载工具"
echo "============================"

# 创建 vendor 目录
mkdir -p "$VENDOR_DIR"

# 生成完整依赖列表
cat > "$REQUIREMENTS_FILE" << 'EOF'
# Core dependencies
requests>=2.31.0
pyyaml>=6.0.1
markdown>=3.5.0

# Web scraping
aiohttp>=3.9.0
lxml>=4.9.0
chardet>=5.2.0
beautifulsoup4>=4.12.0

# Database
peewee>=3.17.0

# HTTP client
httpx>=0.25.0

# Async
asyncio>=3.4.3

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0

# Utilities
python-dateutil>=2.8.2
rich>=13.0.0

# Image processing
Pillow>=10.0.0
EOF

echo "📦 依赖列表："
cat "$REQUIREMENTS_FILE"
echo ""

# 检查 Python
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "❌ 错误：需要 Python 来下载依赖"
    exit 1
fi

echo "🐍 使用 Python: $PYTHON"

# 安装/升级 pip、wheel、setuptools
echo "📥 安装打包工具..."
$PYTHON -m pip install --upgrade pip wheel setuptools -q

# 下载所有依赖
echo "⬇️  开始下载依赖包到 vendor/ 目录..."
$PYTHON -m pip download \
    -r "$REQUIREMENTS_FILE" \
    -d "$VENDOR_DIR" \
    --only-binary=:all: \
    --platform win_amd64 \
    --python-version 311 \
    --no-deps 2>/dev/null || \
$PYTHON -m pip download \
    -r "$REQUIREMENTS_FILE" \
    -d "$VENDOR_DIR" \
    --prefer-binary

echo ""
echo "✅ 依赖下载完成！"
echo ""
echo "📊 下载统计："
ls -lh "$VENDOR_DIR" | tail -n +2 | wc -l | xargs echo "  共下载包数:"
du -sh "$VENDOR_DIR" | xargs echo "  总大小:"
echo ""
echo "💡 使用方式："
echo "  1. 将 vendor/ 目录打包随 Skill 一起分发"
echo "  2. 离线安装时运行: pip install --no-index --find-links vendor -r requirements.txt"
echo ""