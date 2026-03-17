@echo off
chcp 65001 >nul
title AIWriteX 智能内容创作平台

:: AIWriteX 快速启动脚本
:: 提供交互式菜单和常用命令快捷方式

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:MENU
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                 🤖 AIWriteX V29                              ║
echo ║              智能内容创作平台                                ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo  📋 快速入口
echo ──────────────────────────────────────────────────────────────
echo   [1] 🚀 交互式创作中心    - 对话式一问一答创作
echo   [2] ⚙️  配置向导         - 设置API参数
echo   [3] 📝 快速创作          - 直接输入主题创作
echo   [4] 🔥 查看热点          - 获取全网热点话题
echo   [5] 📊 查看状态          - 检查配置和系统状态
echo   [6] 📖 帮助文档          - 查看使用说明
echo   [0] 🚪 退出
echo.
echo ──────────────────────────────────────────────────────────────
echo  💡 提示: 直接输入主题也可以快速开始创作
echo ──────────────────────────────────────────────────────────────
set /p choice="请选择操作 [0-6]: "

if "%choice%"=="1" goto INTERACTIVE
if "%choice%"=="2" goto CONFIG
if "%choice%"=="3" goto QUICK_GENERATE
if "%choice%"=="4" goto TREND
if "%choice%"=="5" goto STATUS
if "%choice%"=="6" goto HELP
if "%choice%"=="0" goto EXIT

:: 如果输入不是数字，可能是主题，直接进入创作
if not "%choice%"=="" goto DIRECT_GENERATE
goto MENU

:INTERACTIVE
echo.
echo 🚀 启动交互式创作中心...
python scripts\interactive_cli.py
goto MENU

:CONFIG
echo.
echo ⚙️  启动配置向导...
python scripts\config_wizard.py
goto MENU

:QUICK_GENERATE
echo.
set /p topic="💭 请输入文章主题: "
if "%topic%"=="" goto MENU
call run.bat generate "%topic%"
goto MENU

:DIRECT_GENERATE
echo.
echo 📝 开始创作: %choice%
call run.bat generate "%choice%"
goto MENU

:TREND
echo.
echo 🔥 获取热点话题...
call run.bat trend --limit 10
goto MENU

:STATUS
echo.
echo 📊 系统状态...
echo.
echo [配置状态]
python scripts\config_wizard.py --status
echo.
echo [系统检查]
python scripts\validate_env.py
echo.
pause
goto MENU

:HELP
echo.
echo 📖 AIWriteX 使用帮助
echo.
echo ──────────────────────────────────────────────────────────────
echo  快速开始:
echo    • 选择 [1] 进入交互式创作中心，一问一答完成创作
echo    • 选择 [2] 运行配置向导，设置API参数
echo    • 直接输入主题，快速开始创作
echo.
echo  命令行模式:
echo    run.bat generate "主题"              - 生成文章
echo    run.bat trend --limit 10           - 获取热点
echo    run.bat html article.md            - 转换格式
echo.
echo  配置方式:
echo    1. 交互式配置: 运行配置向导，一问一答完成配置
echo    2. 环境变量:   设置 AIWRITE_API_KEY 等
echo    3. 配置文件:   编辑 config.yaml
echo.
echo  更多信息请查看 README.md
echo ──────────────────────────────────────────────────────────────
echo.
pause
goto MENU

:EXIT
echo.
echo 👋 感谢使用 AIWriteX，再见！
echo.
timeout /t 2 /nobreak >nul
exit /b 0
