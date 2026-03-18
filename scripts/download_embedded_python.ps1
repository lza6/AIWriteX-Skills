#!/usr/bin/env pwsh
# -*- coding: utf-8 -*-
<#
.SYNOPSIS
    下载并配置嵌入式Python环境
.DESCRIPTION
    自动下载Python嵌入式版本，配置环境，预安装所有依赖
#>

$ErrorActionPreference = "Stop"

# 配置
$PythonVersion = "3.11.8"
$PythonUrl = "https://www.python.org/ftp/python/$PythonVersion/python-$PythonVersion-embed-amd64.zip"
$InstallDir = "$PSScriptRoot\..\embedded_python"
$RequirementsFile = "$PSScriptRoot\..\requirements.txt"

Write-Host "="*70 -ForegroundColor Cyan
Write-Host "🐍 AIWriteX 嵌入式Python安装器" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Cyan
Write-Host ""

# 检查是否已存在
if (Test-Path "$InstallDir\python.exe") {
    Write-Host "✅ 嵌入式Python已存在于: $InstallDir" -ForegroundColor Green
    Write-Host "   如需重新安装，请删除 $InstallDir 文件夹后重试" -ForegroundColor Yellow
    exit 0
}

# 创建目录
Write-Host "📁 创建安装目录..." -NoNewline
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Write-Host " ✅" -ForegroundColor Green

# 下载Python
$ZipFile = "$InstallDir\python.zip"
Write-Host "⬇️  下载Python $PythonVersion..." -NoNewline
try {
    Invoke-WebRequest -Uri $PythonUrl -OutFile $ZipFile -UseBasicParsing
    Write-Host " ✅" -ForegroundColor Green
} catch {
    Write-Host " ❌" -ForegroundColor Red
    Write-Host "下载失败，请检查网络连接" -ForegroundColor Red
    exit 1
}

# 解压
Write-Host "📦 解压Python..." -NoNewline
Expand-Archive -Path $ZipFile -DestinationPath $InstallDir -Force
Remove-Item $ZipFile
Write-Host " ✅" -ForegroundColor Green

# 修改python311._pth文件以启用site-packages
Write-Host "⚙️  配置Python环境..." -NoNewline
$PthFile = Get-ChildItem "$InstallDir\*._pth" | Select-Object -First 1
if ($PthFile) {
    $Content = Get-Content $PthFile.FullName
    $Content = $Content -replace "^#import site", "import site"
    Set-Content $PthFile.FullName $Content
}
Write-Host " ✅" -ForegroundColor Green

# 下载get-pip.py
Write-Host "⬇️  下载pip安装器..." -NoNewline
$PipUrl = "https://bootstrap.pypa.io/get-pip.py"
$PipInstaller = "$InstallDir\get-pip.py"
Invoke-WebRequest -Uri $PipUrl -OutFile $PipInstaller -UseBasicParsing
Write-Host " ✅" -ForegroundColor Green

# 安装pip
Write-Host "🔧 安装pip..." -NoNewline
& "$InstallDir\python.exe" $PipInstaller --no-warn-script-location 2>&1 | Out-Null
Remove-Item $PipInstaller
Write-Host " ✅" -ForegroundColor Green

# 升级pip
Write-Host "⬆️  升级pip..." -NoNewline
& "$InstallDir\python.exe" -m pip install --upgrade pip --no-warn-script-location 2>&1 | Out-Null
Write-Host " ✅" -ForegroundColor Green

# 安装依赖
Write-Host ""
Write-Host "📦 安装依赖包（这可能需要几分钟）..." -ForegroundColor Cyan
Write-Host "   依赖列表：" -ForegroundColor Gray
Get-Content $RequirementsFile | Where-Object { $_ -notmatch "^#" -and $_ -notmatch "^$" } | ForEach-Object {
    Write-Host "     - $_" -ForegroundColor Gray
}
Write-Host ""

$DepsStartTime = Get-Date
& "$InstallDir\python.exe" -m pip install -r $RequirementsFile --no-warn-script-location 2>&1 | ForEach-Object {
    if ($_ -match "Successfully installed|Requirement already satisfied") {
        Write-Host "   ✅ $_" -ForegroundColor Green
    } elseif ($_ -match "ERROR|error") {
        Write-Host "   ❌ $_" -ForegroundColor Red
    }
}
$DepsEndTime = Get-Date
$DepsDuration = ($DepsEndTime - $DepsStartTime).TotalSeconds

Write-Host ""
Write-Host "✅ 依赖安装完成！耗时: $([math]::Round($DepsDuration, 1))秒" -ForegroundColor Green

# 创建启动脚本
Write-Host ""
Write-Host "📝 创建启动脚本..." -NoNewline

# run.bat
$RunBat = @"
@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set "PYTHONPATH=%~dp0embedded_python;%~dp0src"
"%~dp0embedded_python\python.exe" -m src.main %*
"@
Set-Content -Path "$PSScriptRoot\..\run_embedded.bat" -Value $RunBat -Encoding UTF8

# 创建配置文件
$ConfigContent = @"
# AIWriteX 嵌入式Python配置
[paths]
python = embedded_python/python.exe
src = src

[env]
PYTHONIOENCODING = utf-8
PYTHONUTF8 = 1
"@
Set-Content -Path "$PSScriptRoot\..\embedded_config.ini" -Value $ConfigContent -Encoding UTF8

Write-Host " ✅" -ForegroundColor Green

# 完成
Write-Host ""
Write-Host "="*70 -ForegroundColor Green
Write-Host "🎉 嵌入式Python安装完成！" -ForegroundColor Green
Write-Host "="*70 -ForegroundColor Green
Write-Host ""
Write-Host "📍 安装位置: $InstallDir" -ForegroundColor Cyan
Write-Host "🐍 Python版本: $PythonVersion" -ForegroundColor Cyan
Write-Host ""
Write-Host "🚀 使用方法:" -ForegroundColor Yellow
Write-Host "   1. 双击 run_embedded.bat 启动" -ForegroundColor White
Write-Host "   2. 或在命令行运行: .\run_embedded.bat generate `"话题`" -ForegroundColor White
Write-Host ""
Write-Host "📦 打包说明:" -ForegroundColor Yellow
Write-Host "   将整个 aiwritex 文件夹压缩发送给用户即可" -ForegroundColor White
Write-Host "   用户无需安装Python，解压即用！" -ForegroundColor White
Write-Host ""
