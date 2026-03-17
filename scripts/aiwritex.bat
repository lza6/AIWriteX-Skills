@echo off
:: AIWriteX V32.0.0 - OpenClaw Skill Entry (Windows)
:: Standardized script for OpenClaw integration

setlocal enabledelayedexpansion

:: Get script directory
set "SCRIPT_DIR=%~dp0"
set "BASE_DIR=%SCRIPT_DIR%.."

:: Python detection
python --version >nul 2>&1
if %errorlevel% equ 0 (
    set "PYTHON=python"
) else (
    python3 --version >nul 2>&1
    if %errorlevel% equ 0 (
        set "PYTHON=python3"
    ) else (
        echo Error: Python not found. Please install Python 3.10+
        exit /b 1
    )
)

:: Run main command
"%PYTHON%" "%BASE_DIR%\src\main.py" %*