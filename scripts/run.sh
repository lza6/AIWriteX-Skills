#!/bin/bash
# AIWriteX V29 - Skill Runner Script
# Main entry point for OpenClaw Skill execution

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
SRC_DIR="$SKILL_DIR/src"

# Python executable
PYTHON_CMD="${PYTHON_CMD:-python3}"

# Log functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check Python version
check_python() {
    if ! command -v "$PYTHON_CMD" &> /dev/null; then
        log_error "Python3 not found. Please install Python 3.8 or higher."
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    log_info "Python version: $PYTHON_VERSION"
}

# Check and install dependencies
check_dependencies() {
    log_info "Checking dependencies..."
    
    # Check if required packages are installed
    REQUIRED_PACKAGES="requests pyyaml markdown"
    MISSING_PACKAGES=""
    
    for package in $REQUIRED_PACKAGES; do
        if ! $PYTHON_CMD -c "import $package" 2>/dev/null; then
            MISSING_PACKAGES="$MISSING_PACKAGES $package"
        fi
    done
    
    if [ -n "$MISSING_PACKAGES" ]; then
        log_warning "Missing packages:$MISSING_PACKAGES"
        log_info "Installing dependencies..."
        
        # Try to install from requirements.txt
        if [ -f "$SKILL_DIR/requirements.txt" ]; then
            pip3 install -q -r "$SKILL_DIR/requirements.txt"
        else
            pip3 install -q $MISSING_PACKAGES
        fi
        
        log_success "Dependencies installed"
    else
        log_info "All dependencies satisfied"
    fi
}

# Show help
show_help() {
    cat << EOF
AIWriteX V29 - 智能内容创作平台

用法: $0 <command> [options]

命令:
  generate <topic>     生成文章
  publish <file>       发布文章
  config <action>      配置管理
  test [options]       运行测试
  help                 显示帮助

generate 选项:
  -p, --platform       目标平台 (wechat|xiaohongshu|zhihu|douyin|toutiao|baijiahao)
  -r, --reference      参考素材文件路径
  -o, --output         输出文件路径
  --min-length         最小字数 (默认: 800)
  --max-length         最大字数 (默认: 3000)
  --debug              调试模式

config 操作:
  init                 交互式初始化
  show                 显示配置
  set <key> <value>    设置配置项

test 选项:
  --all                运行所有测试
  --stage <name>       测试指定阶段
  --coverage           生成覆盖率报告

示例:
  $0 generate "人工智能应用" --platform wechat
  $0 publish ./article.html --platform wechat
  $0 config init
  $0 test --all

环境变量:
  AIWRITE_API_KEY      AI API密钥
  AIWRITE_API_URL      AI API地址
  AIWRITE_MODEL        模型名称
  PYTHON_CMD           Python命令 (默认: python3)

EOF
}

# Main execution
main() {
    # Check if any arguments provided
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi
    
    # Setup environment
    check_python
    check_dependencies
    
    # Set PYTHONPATH
    export PYTHONPATH="$SRC_DIR:$PYTHONPATH"
    
    # Parse command
    COMMAND="$1"
    shift
    
    case "$COMMAND" in
        generate|publish|config|test)
            # Run Python main module
            $PYTHON_CMD "$SRC_DIR/main.py" "$COMMAND" "$@"
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            log_error "Unknown command: $COMMAND"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# Run main
main "$@"