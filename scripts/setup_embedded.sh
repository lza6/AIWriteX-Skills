#!/bin/bash
# AIWriteX V29 - 嵌入式Python安装脚本 (Linux/Mac)
# 自动下载并配置嵌入式Python环境

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
EMBEDDED_DIR="$PROJECT_ROOT/embedded_python"
VENDOR_DIR="$PROJECT_ROOT/vendor"

PYTHON_VERSION="3.11.8"
PYTHON_URL="https://github.com/indygreg/python-build-standalone/releases/download/20240107/cpython-${PYTHON_VERSION}+20240107-x86_64-unknown-linux-gnu-install_only.tar.gz"

echo "============================================"
echo " AIWriteX V29 - 一体化环境安装"
echo "============================================"
echo ""

echo "[1/5] 检查环境..."
echo "  - 项目目录: $PROJECT_ROOT"
echo "  - 嵌入式目录: $EMBEDDED_DIR"
echo ""

# 创建目录
mkdir -p "$EMBEDDED_DIR"
mkdir -p "$VENDOR_DIR"

# 检查是否已有Python
echo "[2/5] 检查Python..."
if [ -f "$EMBEDDED_DIR/bin/python3" ] || [ -f "$EMBEDDED_DIR/python" ]; then
    echo "  ✓ 找到内置Python"
    INSTALL_DEPS=true
else
    INSTALL_DEPS=true
    
    # 下载Python
    echo "[3/5] 下载嵌入式Python $PYTHON_VERSION..."
    PYTHON_TAR="$VENDOR_DIR/python-${PYTHON_VERSION}.tar.gz"
    
    if [ -f "$PYTHON_TAR" ]; then
        echo "  ✓ 已下载，跳过"
    else
        echo "  下载中..."
        if command -v wget &> /dev/null; then
            wget -q --show-progress "$PYTHON_URL" -O "$PYTHON_TAR"
        elif command -v curl &> /dev/null; then
            curl -L --progress-bar "$PYTHON_URL" -o "$PYTHON_TAR"
        else
            echo "  ✗ 需要wget或curl来下载"
            exit 1
        fi
        echo "  ✓ 下载完成"
    fi
    
    # 解压Python
    echo ""
    echo "[4/5] 解压Python..."
    tar -xzf "$PYTHON_TAR" -C "$EMBEDDED_DIR" --strip-components=1
    echo "  ✓ 解压完成"
fi

# 安装依赖
if [ "$INSTALL_DEPS" = true ]; then
    echo ""
    echo "[5/5] 安装依赖..."
    
    # 确定Python可执行文件
    if [ -f "$EMBEDDED_DIR/bin/python3" ]; then
        PYTHON="$EMBEDDED_DIR/bin/python3"
    elif [ -f "$EMBEDDED_DIR/bin/python" ]; then
        PYTHON="$EMBEDDED_DIR/bin/python"
    else
        PYTHON="$EMBEDDED_DIR/python"
    fi
    
    echo "  使用Python: $PYTHON"
    
    # 升级pip
    echo "  安装/升级pip..."
    "$PYTHON" -m ensurepip --upgrade 2>/dev/null || true
    "$PYTHON" -m pip install -q --upgrade pip setuptools wheel
    
    # 安装依赖
    echo "  安装项目依赖..."
    "$PYTHON" -m pip install -q -r "$PROJECT_ROOT/requirements.txt"
    
    echo "  ✓ 依赖安装完成"
fi

echo ""
echo "============================================"
echo " 安装完成！"
echo "============================================"
echo ""
echo "使用方法:"
echo "   ./run.sh [命令]"
echo ""
echo "示例:"
echo "   ./run.sh trend --limit 5"
echo "   ./run.sh generate \"人工智能\" --platform wechat"
echo ""