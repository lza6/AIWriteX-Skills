@echo off
chcp 65001 >nul
title AIWriteX V29 - 智能写作助手
echo.
echo ============================================================
echo 🤖 AIWriteX V29 - 智能内容创作平台
echo ============================================================
echo.

REM 检查嵌入式Python
if not exist "%~dp0embedded_python\python.exe" (
    echo ❌ 错误: 未找到嵌入式Python
    echo.
    echo 请先运行 scripts\build_package.bat 完成初始化
    echo 或者手动下载嵌入式Python
    echo.
    pause
    exit /b 1
)

REM 设置环境变量
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "PYTHONPATH=%~dp0embedded_python;%~dp0src"

REM 可选：配置API（取消注释并填写你的API）
REM set AIWRITE_API_URL=https://apis.iflow.cn/v1/chat/completions
REM set AIWRITE_API_KEY=sk-47bd0f1fe1c68029bb9661274b89a938
REM set AIWRITE_MODEL=deepseek-v3

REM 显示信息
echo ✅ 使用嵌入式Python: %~dp0embedded_python
echo.

REM 检查参数
if "%~1"=="" (
    echo 📝 使用方法:
    echo    run_embedded.bat generate "话题" [选项]
    echo.
    echo 📋 示例:
    echo    run_embedded.bat generate "人工智能医疗应用"
    echo    run_embedded.bat generate "远程办公趋势" --platform xiaohongshu
    echo    run_embedded.bat spider weibo
    echo.
    echo 💡 不输入参数将进入交互模式...
    echo.
    
    REM 交互模式
    set /p topic="请输入文章主题: "
    if "!topic!"=="" (
        echo ❌ 主题不能为空
        pause
        exit /b 1
    )
    
    echo.
    echo 🚀 启动工作流...
    "%~dp0embedded_python\python.exe" -m src.main generate "!topic!"
) else (
    REM 命令行模式
    echo 🚀 执行命令: %*
    "%~dp0embedded_python\python.exe" -m src.main %*
)

echo.
echo ============================================================
if %errorlevel% equ 0 (
    echo ✅ 执行完成！
) else (
    echo ❌ 执行出错，错误码: %errorlevel%
)
echo ============================================================
echo.
pause
