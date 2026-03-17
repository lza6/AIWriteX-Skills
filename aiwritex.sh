#!/bin/bash
# AIWriteX 快速启动脚本 (Linux/Mac)
# 提供交互式菜单和常用命令快捷方式

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

show_menu() {
    clear
    echo ""
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${NC}                 🤖 AIWriteX V29                              ${CYAN}║${NC}"
    echo -e "${CYAN}║${NC}              智能内容创作平台                                ${CYAN}║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo " 📋 快速入口"
    echo "──────────────────────────────────────────────────────────────"
    echo -e "  [1] 🚀 交互式创作中心    - 对话式一问一答创作"
    echo -e "  [2] ⚙️  配置向导         - 设置API参数"
    echo -e "  [3] 📝 快速创作          - 直接输入主题创作"
    echo -e "  [4] 🔥 查看热点          - 获取全网热点话题"
    echo -e "  [5] 📊 查看状态          - 检查配置和系统状态"
    echo -e "  [6] 📖 帮助文档          - 查看使用说明"
    echo -e "  [0] 🚪 退出"
    echo ""
    echo "──────────────────────────────────────────────────────────────"
    echo -e "  ${YELLOW}💡 提示:${NC} 直接输入主题也可以快速开始创作"
    echo "──────────────────────────────────────────────────────────────"
}

interactive_mode() {
    echo ""
    echo -e "${BLUE}🚀 启动交互式创作中心...${NC}"
    python3 scripts/interactive_cli.py
}

config_wizard() {
    echo ""
    echo -e "${BLUE}⚙️  启动配置向导...${NC}"
    python3 scripts/config_wizard.py
}

quick_generate() {
    echo ""
    read -p "💭 请输入文章主题: " topic
    if [ -n "$topic" ]; then
        ./run.sh generate "$topic"
    fi
}

direct_generate() {
    echo ""
    echo -e "${BLUE}📝 开始创作: $1${NC}"
    ./run.sh generate "$1"
}

show_trend() {
    echo ""
    echo -e "${BLUE}🔥 获取热点话题...${NC}"
    ./run.sh trend --limit 10
}

show_status() {
    echo ""
    echo -e "${BLUE}📊 系统状态...${NC}"
    echo ""
    echo "[配置状态]"
    python3 scripts/config_wizard.py --status
    echo ""
    echo "[系统检查]"
    python3 scripts/validate_env.py
    echo ""
    read -p "按回车键继续..."
}

show_help() {
    echo ""
    echo -e "${CYAN}📖 AIWriteX 使用帮助${NC}"
    echo ""
    echo "──────────────────────────────────────────────────────────────"
    echo " 快速开始:"
    echo "   • 选择 [1] 进入交互式创作中心，一问一答完成创作"
    echo "   • 选择 [2] 运行配置向导，设置API参数"
    echo "   • 直接输入主题，快速开始创作"
    echo ""
    echo " 命令行模式:"
    echo "   ./run.sh generate \"主题\"              - 生成文章"
    echo "   ./run.sh trend --limit 10           - 获取热点"
    echo "   ./run.sh html article.md            - 转换格式"
    echo ""
    echo " 配置方式:"
    echo "   1. 交互式配置: 运行配置向导，一问一答完成配置"
    echo "   2. 环境变量:   设置 AIWRITE_API_KEY 等"
    echo "   3. 配置文件:   编辑 config.yaml"
    echo ""
    echo " 更多信息请查看 README.md"
    echo "──────────────────────────────────────────────────────────────"
    echo ""
    read -p "按回车键继续..."
}

# 检查是否为直接传入主题
if [ $# -gt 0 ]; then
    direct_generate "$*"
    exit 0
fi

# 主循环
while true; do
    show_menu
    read -p "请选择操作 [0-6]: " choice
    
    case $choice in
        1)
            interactive_mode
            ;;
        2)
            config_wizard
            ;;
        3)
            quick_generate
            ;;
        4)
            show_trend
            ;;
        5)
            show_status
            ;;
        6)
            show_help
            ;;
        0)
            echo ""
            echo -e "${GREEN}👋 感谢使用 AIWriteX，再见！${NC}"
            echo ""
            exit 0
            ;;
        "")
            ;;
        *)
            # 如果输入不是数字，可能是主题
            if [[ ! "$choice" =~ ^[0-9]+$ ]]; then
                direct_generate "$choice"
            fi
            ;;
    esac
done
