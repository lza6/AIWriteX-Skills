#!/bin/bash
# AIWriteX 安装脚本
# 版本: 33.0.0

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 获取脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     AIWriteX v33.0.0 安装程序         ║${NC}"
echo -e "${BLUE}║     智能内容创作平台                    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# 检查 Python
echo -e "${YELLOW}[1/5] 检查 Python 环境...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
    echo -e "${GREEN}✓ Python $PYTHON_VERSION 已安装${NC}"
else
    echo -e "${RED}✗ Python3 未安装，请先安装 Python 3.8+${NC}"
    exit 1
fi

# 检查 pip
echo -e "${YELLOW}[2/5] 检查 pip...${NC}"
if command -v pip3 &> /dev/null || command -v pip &> /dev/null; then
    echo -e "${GREEN}✓ pip 已安装${NC}"
else
    echo -e "${RED}✗ pip 未安装${NC}"
    exit 1
fi

# 安装依赖
echo -e "${YELLOW}[3/5] 安装 Python 依赖...${NC}"
if [ -f "$BASE_DIR/requirements.txt" ]; then
    pip3 install -r "$BASE_DIR/requirements.txt" -q
    echo -e "${GREEN}✓ 依赖安装完成${NC}"
else
    echo -e "${YELLOW}⚠ requirements.txt 不存在，跳过依赖安装${NC}"
fi

# 创建必要目录
echo -e "${YELLOW}[4/5] 创建目录结构...${NC}"
mkdir -p "$BASE_DIR/output"
mkdir -p "$BASE_DIR/memory/sessions"
mkdir -p "$BASE_DIR/memory/lessons"
mkdir -p "$BASE_DIR/memory/preferences"
mkdir -p "$BASE_DIR/tasks"
mkdir -p "$BASE_DIR/logs"
echo -e "${GREEN}✓ 目录创建完成${NC}"

# 检查配置
echo -e "${YELLOW}[5/5] 检查配置...${NC}"
if [ ! -f "$BASE_DIR/.env" ] && [ ! -f "$BASE_DIR/config.yaml" ]; then
    echo -e "${YELLOW}⚠ 未检测到配置文件${NC}"
    echo ""
    echo -e "请设置环境变量或运行配置向导："
    echo -e "  ${BLUE}bash $BASE_DIR/scripts/config-wizard.sh${NC}"
    echo ""
    echo -e "必需环境变量："
    echo -e "  ${GREEN}AIWRITE_API_KEY${NC} - API密钥"
    echo ""
    echo -e "可选环境变量："
    echo -e "  AIWRITE_API_URL - API地址"
    echo -e "  AIWRITE_MODEL - 模型名称"
    echo -e "  WECHAT_APPID - 微信AppID"
    echo -e "  WECHAT_SECRET - 微信Secret"
else
    echo -e "${GREEN}✓ 配置文件已存在${NC}"
fi

# 设置脚本权限
chmod +x "$BASE_DIR/scripts/"*.sh 2>/dev/null || true

echo ""
echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          安装完成！                    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
echo ""
echo -e "快速开始："
echo -e "  ${BLUE}bash scripts/aiwritex.sh generate \"主题\"${NC}"
echo ""
echo -e "查看帮助："
echo -e "  ${BLUE}bash scripts/aiwritex.sh --help${NC}"
echo ""
echo -e "文档："
echo -e "  ${BLUE}cat references/GUIDE.md${NC}"
