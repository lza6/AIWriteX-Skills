@echo off
chcp 65001 >nul
title AIWriteX V29 - 智能写作助手
cls

echo ============================================================
echo  AIWriteX V29 - 智能内容创作平台
echo ============================================================
echo.

REM 检查内置Python
if not exist "%~dp0embedded_python\python.exe" (
    echo [ERROR] 未找到内置Python环境
    echo.
    echo 请确保 embedded_python 文件夹存在
    pause
    exit /b 1
)

REM 设置环境变量
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "PYTHONPATH=%~dp0;%~dp0src"

REM 可选：配置API（取消下一行的注释并填写你的API）
REM set AIWRITE_API_URL=https://apis.iflow.cn/v1/chat/completions
REM set AIWRITE_API_KEY=sk-47bd0f1fe1c68029bb9661274b89a938
REM set AIWRITE_MODEL=deepseek-v3

echo [INFO] 使用内置Python: %~dp0embedded_python
echo [INFO] 工作目录: %~dp0
echo.

REM 检查参数
if "%~1"=="" (
    echo 使用方法:
    echo   run.bat generate "话题" [选项]
    echo   run.bat spider [平台]
    echo   run.bat html input.md output.html
    echo.
    echo 示例:
    echo   run.bat generate "人工智能医疗应用"
    echo   run.bat generate "远程办公趋势" --platform xiaohongshu
    echo   run.bat spider weibo
    echo.
    
    set /p topic="请输入文章主题: "
    if "!topic!"=="" (
        echo [ERROR] 主题不能为空
        pause
        exit /b 1
    )
    echo.
    echo [INFO] 启动工作流...
    "%~dp0embedded_python\python.exe" "%~dp0src\main.py" generate "!topic!"
) else (
    echo [INFO] 执行命令: %*
    "%~dp0embedded_python\python.exe" "%~dp0src\main.py" %*
)

echo.
if %errorlevel% equ 0 (
    echo [SUCCESS] 执行完成！
) else (
    echo [ERROR] 执行出错，错误码: %errorlevel%
)
echo.
pause