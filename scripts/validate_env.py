#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - Environment Validator
环境验证脚本 - 检查所有依赖是否满足
"""
import sys
import os
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 11:
        return True, f"✅ Python {version.major}.{version.minor}.{version.micro}"
    return False, f"❌ Python {version.major}.{version.minor}.{version.micro} (需要 3.11+)"

def check_module(module_name, min_version=None):
    """检查模块是否安装"""
    try:
        module = __import__(module_name)
        version = getattr(module, '__version__', 'unknown')
        return True, f"✅ {module_name} ({version})"
    except ImportError:
        return False, f"❌ {module_name} (未安装)"

def check_directory_structure():
    """检查目录结构"""
    base = Path(__file__).parent.parent
    required_dirs = ['src', 'tests', 'scripts', 'output']
    missing = []
    for d in required_dirs:
        if not (base / d).exists():
            missing.append(d)
    if missing:
        return False, f"❌ 缺少目录: {', '.join(missing)}"
    return True, "✅ 目录结构完整"

def main():
    print("="*60)
    print("AIWriteX V29 - 环境验证")
    print("="*60)
    print()
    
    checks = [
        ("Python版本", check_python_version()),
        ("目录结构", check_directory_structure()),
        ("requests模块", check_module('requests')),
        ("bs4模块", check_module('bs4')),
        ("yaml模块", check_module('yaml')),
        ("jinja2模块", check_module('jinja2')),
        ("markdown模块", check_module('markdown')),
    ]
    
    all_passed = True
    for name, (passed, message) in checks:
        print(f"{message}")
        if not passed:
            all_passed = False
    
    print()
    print("="*60)
    if all_passed:
        print("✅ 所有检查通过，环境正常！")
        return 0
    else:
        print("⚠️ 部分检查未通过，请安装缺失依赖:")
        print("   .\\embedded_python\\python.exe -m pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(main())
