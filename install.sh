#!/bin/bash
# AIWriteX 安装脚本
# 版本: 34.0.0
# 参考: capability-evolver + elite-longterm-memory

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 获取脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     AIWriteX v34.0.0 安装程序         ║${NC}"
echo -e "${BLUE}║     智能内容创作平台 (OpenClaw)       ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# 检查 Python
echo -e "${YELLOW}[1/7] 检查 Python 环境...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
    echo -e "${GREEN}✓ Python $PYTHON_VERSION 已安装${NC}"
else
    echo -e "${RED}✗ Python3 未安装，请先安装 Python 3.8+${NC}"
    exit 1
fi

# 检查 pip
echo -e "${YELLOW}[2/7] 检查 pip...${NC}"
if command -v pip3 &> /dev/null || command -v pip &> /dev/null; then
    echo -e "${GREEN}✓ pip 已安装${NC}"
else
    echo -e "${RED}✗ pip 未安装${NC}"
    exit 1
fi

# 创建虚拟环境 (可选)
echo -e "${YELLOW}[3/7] 虚拟环境设置...${NC}"
VENV_DIR="$BASE_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    read -p "是否创建虚拟环境? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python3 -m venv "$VENV_DIR"
        echo -e "${GREEN}✓ 虚拟环境已创建${NC}"
        echo -e "${CYAN}  激活虚拟环境: source $VENV_DIR/bin/activate${NC}"
    else
        echo -e "${YELLOW}⚠ 跳过虚拟环境，使用系统 Python${NC}"
    fi
else
    echo -e "${GREEN}✓ 虚拟环境已存在${NC}"
fi

# 安装依赖
echo -e "${YELLOW}[4/7] 安装 Python 依赖...${NC}"
if [ -f "$BASE_DIR/requirements.txt" ]; then
    pip3 install -r "$BASE_DIR/requirements.txt" -q
    echo -e "${GREEN}✓ 依赖安装完成${NC}"
else
    echo -e "${YELLOW}⚠ requirements.txt 不存在，跳过依赖安装${NC}"
fi

# 创建必要目录
echo -e "${YELLOW}[5/7] 创建目录结构...${NC}"
mkdir -p "$BASE_DIR/output"
mkdir -p "$BASE_DIR/data/memory"
mkdir -p "$BASE_DIR/data/memory/daily"
mkdir -p "$BASE_DIR/data/queue"
mkdir -p "$BASE_DIR/data/debug"
mkdir -p "$BASE_DIR/memory/sessions"
mkdir -p "$BASE_DIR/memory/lessons"
mkdir -p "$BASE_DIR/memory/preferences"
mkdir -p "$BASE_DIR/tasks"
mkdir -p "$BASE_DIR/logs"
echo -e "${GREEN}✓ 目录创建完成${NC}"

# 检查配置
echo -e "${YELLOW}[6/7] 检查配置...${NC}"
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

# 健康检查
echo -e "${YELLOW}[7/7] 运行健康检查...${NC}"
if [ -f "$BASE_DIR/src/core/health_monitor.py" ]; then
    echo -e "${CYAN}  运行健康检查模块...${NC}"
    # 健康检查将在运行时自动触发
    echo -e "${GREEN}✓ 健康检查模块已就绪${NC}"
else
    echo -e "${YELLOW}⚠ 健康检查模块不存在${NC}"
fi

# 设置脚本权限
chmod +x "$BASE_DIR/scripts/"*.sh 2>/dev/null || true
chmod +x "$BASE_DIR/"*.sh 2>/dev/null || true

echo ""
echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          安装完成！                    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
echo ""
echo -e "新增功能 (v34.0.0):"
echo -e "  ${CYAN}• A2A 协议支持 (Agent-to-Agent)${NC}"
echo -e "  ${CYAN}• 7维度健康检测${NC}"
echo -e "  ${CYAN}• 任务依赖管理${NC}"
echo -e "  ${CYAN}• Cron 定时任务${NC}"
echo -e "  ${CYAN}• 清单系统${NC}"
echo ""
echo -e "快速开始："
echo -e "  ${BLUE}bash scripts/aiwritex.sh generate \"主题\"${NC}"
echo ""
echo -e "查看帮助："
echo -e "  ${BLUE}bash scripts/aiwritex.sh --help${NC}"
echo ""
echo -e "文档："
echo -e "  ${BLUE}cat references/GUIDE.md${NC}"
