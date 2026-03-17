@echo off
chcp 65001 >nul
:: AIWriteX V29 - 嵌入式Python安装脚本 (Windows)
:: 自动下载并配置嵌入式Python环境

echo ============================================
echo  AIWriteX V29 - 一体化环境安装
echo ============================================
echo.

set "SCRIPT_DIR=%~dp0"
set "PROJECT_ROOT=%SCRIPT_DIR%.."
set "EMBEDDED_DIR=%PROJECT_ROOT%\embedded_python"
set "VENDOR_DIR=%PROJECT_ROOT%\vendor"

:: Python版本和下载链接
set "PYTHON_VERSION=3.11.8"
set "PYTHON_ZIP=python-%PYTHON_VERSION%-embed-amd64.zip"
set "PYTHON_URL=https://www.python.org/ftp/python/%PYTHON_VERSION%/%PYTHON_ZIP%"

echo [1/5] 检查环境...
echo   - 项目目录: %PROJECT_ROOT%
echo   - 嵌入式目录: %EMBEDDED_DIR%
echo.

:: 创建目录
if not exist "%EMBEDDED_DIR%" mkdir "%EMBEDDED_DIR%"
if not exist "%VENDOR_DIR%" mkdir "%VENDOR_DIR%"

:: 检查是否已有Python
echo [2/5] 检查Python...
if exist "%EMBEDDED_DIR%\python.exe" (
    echo   ✓ 找到内置Python
    goto :install_deps
)

:: 下载Python
echo [3/5] 下载嵌入式Python %PYTHON_VERSION%...
echo   从: %PYTHON_URL%
echo   到: %VENDOR_DIR%\%PYTHON_ZIP%

if exist "%VENDOR_DIR%\%PYTHON_ZIP%" (
    echo   ✓ 已下载，跳过
) else (
    powershell -Command "& {$progressPreference='silentlyContinue'; Invoke-WebRequest -Uri '%PYTHON_URL%' -OutFile '%VENDOR_DIR%\%PYTHON_ZIP%'}"
    if errorlevel 1 (
        echo   ✗ 下载失败，请检查网络连接
        pause
        exit /b 1
    )
    echo   ✓ 下载完成
)

:: 解压Python
echo.
echo [4/5] 解压Python...
powershell -Command "& {$progressPreference='silentlyContinue'; Expand-Archive -Path '%VENDOR_DIR%\%PYTHON_ZIP%' -DestinationPath '%EMBEDDED_DIR%' -Force}"
if errorlevel 1 (
    echo   ✗ 解压失败
    pause
    exit /b 1
)
echo   ✓ 解压完成

:: 配置Python
echo   配置Python环境...
(
    echo python311.zip
    echo .
    echo ..\src
    echo ..\..
    echo import site
) > "%EMBEDDED_DIR%\python311._pth"

echo   ✓ 配置完成

:install_deps
echo.
echo [5/5] 安装依赖...

:: 创建get-pip.py
echo   下载pip...
if not exist "%VENDOR_DIR%\get-pip.py" (
    powershell -Command "& {$progressPreference='silentlyContinue'; Invoke-WebRequest -Uri 'https://bootstrap.pypa.io/get-pip.py' -OutFile '%VENDOR_DIR%\get-pip.py'}"
)

:: 安装pip
echo   安装pip...
"%EMBEDDED_DIR%\python.exe" "%VENDOR_DIR%\get-pip.py" --no-warn-script-location >nul 2>&1

:: 安装依赖
echo   安装依赖包...
"%EMBEDDED_DIR%\python.exe" -m pip install -q --upgrade pip setuptools wheel >nul 2>&1

:: 安装requirements
echo   安装项目依赖...
"%EMBEDDED_DIR%\python.exe" -m pip install -q -r "%PROJECT_ROOT%\requirements.txt" >nul 2>&1

echo   ✓ 依赖安装完成

echo.
echo ============================================
echo  安装完成！
echo ============================================
echo.
echo 使用方法:
echo   1. 双击 run.bat 启动
echo   2. 或使用命令行: scripts\aiwritex.bat [命令]
echo.
echo 示例:
echo   scripts\aiwritex.bat trend --limit 5
echo   scripts\aiwritex.bat generate "人工智能" --platform wechat
echo.
pause
