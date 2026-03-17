#!/bin/bash
# AIWriteX 嵌入式 Python 环境安装脚本
# 自动下载并配置便携版 Python，无需系统安装

set -e

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EMBEDDED_DIR="$SKILL_DIR/embedded_python"
VENDOR_DIR="$SKILL_DIR/vendor"

PYTHON_VERSION="3.11.8"
PYTHON_ZIP="python-${PYTHON_VERSION}-embed-amd64.zip"
PYTHON_URL="https://www.python.org/ftp/python/${PYTHON_VERSION}/${PYTHON_ZIP}"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查系统 Python
check_system_python() {
    if command -v python3 &> /dev/null || command -v python &> /dev/null; then
        log_info "检测到系统已安装 Python"
        return 0
    fi
    return 1
}

# 下载嵌入式 Python
download_embedded_python() {
    log_info "下载嵌入式 Python ${PYTHON_VERSION}..."
    
    mkdir -p "$EMBEDDED_DIR"
    cd "$EMBEDDED_DIR"
    
    if [ -f "$PYTHON_ZIP" ]; then
        log_warn "Python 压缩包已存在，跳过下载"
    else
        if command -v curl &> /dev/null; then
            curl -L -o "$PYTHON_ZIP" "$PYTHON_URL"
        elif command -v wget &> /dev/null; then
            wget -O "$PYTHON_ZIP" "$PYTHON_URL"
        else
            log_error "需要 curl 或 wget 来下载 Python"
            exit 1
        fi
    fi
    
    # 解压
    if [ ! -f "python.exe" ]; then
        log_info "解压 Python..."
        unzip -o "$PYTHON_ZIP"
    fi
    
    # 启用 pip
    if [ -f "python311._pth" ]; then
        log_info "配置 Python 路径..."
        sed -i 's/^#import site/import site/' python311._pth
    fi
    
    log_info "✅ 嵌入式 Python 准备完成"
}

# 安装 pip
install_pip() {
    log_info "安装 pip..."
    
    cd "$EMBEDDED_DIR"
    
    if [ -f "Scripts/pip.exe" ]; then
        log_info "pip 已安装"
        return 0
    fi
    
    # 下载 get-pip.py
    curl -L -o get-pip.py https://bootstrap.pypa.io/get-pip.py
    ./python.exe get-pip.py --no-warn-script-location
    
    log_info "✅ pip 安装完成"
}

# 安装依赖
install_dependencies() {
    log_info "安装项目依赖..."
    
    cd "$SKILL_DIR"
    
    # 使用预下载的依赖包
    if [ -d "$VENDOR_DIR" ] && [ "$(ls -A $VENDOR_DIR)" ]; then
        log_info "使用预下载的依赖包..."
        "$EMBEDDED_DIR/Scripts/pip.exe" install --no-index --find-links "$VENDOR_DIR" -r requirements.txt
    else
        log_warn "未找到预下载依赖，将在线安装..."
        "$EMBEDDED_DIR/Scripts/pip.exe" install -r requirements.txt
    fi
    
    log_info "✅ 依赖安装完成"
}

# 创建启动器
create_launcher() {
    log_info "创建启动器..."
    
    cat > "$SKILL_DIR/aiwritex.cmd" << 'EOF'
@echo off
setlocal

set "SKILL_DIR=%~dp0"
set "EMBEDDED_DIR=%SKILL_DIR%embedded_python"

if exist "%EMBEDDED_DIR%\python.exe" (
    "%EMBEDDED_DIR%\python.exe" "%SKILL_DIR%\src\main.py" %*
) else if exist "%EMBEDDED_DIR%\Scripts\python.exe" (
    "%EMBEDDED_DIR%\Scripts\python.exe" "%SKILL_DIR%\src\main.py" %*
) else (
    echo [错误] 未找到嵌入式 Python，请先运行 setup-embedded-python.sh
    exit /b 1
)
EOF

    cat > "$SKILL_DIR/aiwritex" << 'EOF'
#!/bin/bash
# AIWriteX 启动脚本

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EMBEDDED_DIR="$SKILL_DIR/embedded_python"

if [ -f "$EMBEDDED_DIR/python" ]; then
    "$EMBEDDED_DIR/python" "$SKILL_DIR/src/main.py" "$@"
elif [ -f "$EMBEDDED_DIR/bin/python3" ]; then
    "$EMBEDDED_DIR/bin/python3" "$SKILL_DIR/src/main.py" "$@"
else
    # 尝试系统 Python
    if command -v python3 &> /dev/null; then
        python3 "$SKILL_DIR/src/main.py" "$@"
    elif command -v python &> /dev/null; then
        python "$SKILL_DIR/src/main.py" "$@"
    else
        echo "[错误] 未找到 Python，请先运行 setup-embedded-python.sh"
        exit 1
    fi
fi
EOF

    chmod +x "$SKILL_DIR/aiwritex"
    
    log_info "✅ 启动器创建完成"
}

# 主函数
main() {
    log_info "🚀 AIWriteX 嵌入式 Python 环境安装"
    echo "========================================"
    
    # 检查是否已有系统 Python
    if check_system_python; then
        log_info "使用系统 Python"
        PYTHON_CMD="python3"
        if ! command -v python3 &> /dev/null; then
            PYTHON_CMD="python"
        fi
    else
        log_warn "未检测到系统 Python，将安装嵌入式版本"
        download_embedded_python
        install_pip
        PYTHON_CMD="$EMBEDDED_DIR/python.exe"
    fi
    
    # 安装依赖
    install_dependencies
    
    # 创建启动器
    create_launcher
    
    # 初始化数据库
    log_info "初始化数据库..."
    cd "$SKILL_DIR"
    $PYTHON_CMD -c "from src.database.models import create_tables; create_tables()"
    
    echo ""
    echo "========================================"
    log_info "✅ 安装完成！"
    echo ""
    echo "使用方法："
    echo "  ./aiwritex generate '话题' --platform wechat"
    echo "  ./aiwritex scrape --source weibo"
    echo "  ./aiwritex test"
    echo ""
}

main "$@"
