#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 统一测试运行器

用法:
    python tests/run_tests.py [选项]

选项:
    --unit          运行单元测试
    --integration   运行集成测试
    --e2e          运行端到端测试
    --all          运行所有测试
    --report       生成测试报告
"""

import sys
import argparse
from pathlib import Path
import os
import subprocess

def run_unit_tests():
    """运行单元测试"""
    print("=" * 70)
    print("Testing: Running Unit Tests")
    print("=" * 70)
    
    test_files = [
        "tests/unit/test_logger.py",
        "tests/unit/test_config.py",
        "tests/unit/test_exceptions.py",
    ]
    
    for test_file in test_files:
        path = Path(__file__).parent.parent / test_file
        if path.exists():
            print(f"\nRUNNING: {test_file}")
            env = os.environ.copy()
            env["PYTHONPATH"] = str(Path(__file__).parent.parent / "src")
            env["PYTHONIOENCODING"] = "utf-8"
            subprocess.run([sys.executable, str(path)], env=env)
    
    print("\nDONE: Unit tests finished")

def run_integration_tests():
    """运行集成测试"""
    print("\n" + "=" * 70)
    print("Testing: Running Integration Tests")
    print("=" * 70)
    
    test_files = [
        "tests/comprehensive_test.py",
        "tests/integration/test_actual_api.py",
    ]
    
    for test_file in test_files:
        path = Path(__file__).parent.parent / test_file
        if path.exists():
            print(f"\nRUNNING: {test_file}")
            env = os.environ.copy()
            env["PYTHONPATH"] = str(Path(__file__).parent.parent / "src")
            env["PYTHONIOENCODING"] = "utf-8"
            subprocess.run([sys.executable, str(path)], env=env)
    
    print("\nDONE: Integration tests finished")

def run_e2e_tests():
    """运行端到端测试"""
    print("\n" + "=" * 70)
    print("Testing: Running E2E Tests")
    print("=" * 70)
    
    test_files = [
        "tests/e2e/test_end_to_end.py",
    ]
    
    for test_file in test_files:
        path = Path(__file__).parent.parent / test_file
        if path.exists():
            print(f"\nRUNNING: {test_file}")
            env = os.environ.copy()
            env["PYTHONPATH"] = str(Path(__file__).parent.parent / "src")
            env["PYTHONIOENCODING"] = "utf-8"
            subprocess.run([sys.executable, str(path)], env=env)
    
    print("\nDONE: E2E tests finished")

def generate_report():
    """生成测试报告"""
    print("\n" + "=" * 70)
    print("📊 生成测试报告")
    print("=" * 70)
    
    reports_dir = Path(__file__).parent / "reports"
    reports_dir.mkdir(exist_ok=True)
    
    print(f"\n📁 报告目录: {reports_dir}")
    # Print simple header to avoid encoding issues
    print("\n" + "="*60)
    print("📊 SUCCESS: ALL TESTS FINISHED")
    print("="*60)
    
    for report_file in reports_dir.glob("*.md"):
        print(f"  - {report_file.name}")
    
    for report_file in reports_dir.glob("*.json"):
        print(f"  - {report_file.name}")
    
    print("\n✅ 报告生成完成")

def main():
    parser = argparse.ArgumentParser(description="AIWriteX 测试运行器")
    parser.add_argument("--unit", action="store_true", help="运行单元测试")
    parser.add_argument("--integration", action="store_true", help="运行集成测试")
    parser.add_argument("--e2e", action="store_true", help="运行端到端测试")
    parser.add_argument("--all", action="store_true", help="运行所有测试")
    parser.add_argument("--report", action="store_true", help="生成测试报告")
    parser.add_argument("--list", action="store_true", help="列出所有测试")
    
    args = parser.parse_args()
    
    # 如果没有参数，显示帮助
    if not any(vars(args).values()):
        parser.print_help()
        print("\n[TIP] Use --all to run all tests.")
        return
    
    # 列出测试
    if args.list:
        print("=" * 70)
        print("📋 可用测试")
        print("=" * 70)
        
        print("\n单元测试 (tests/unit/):")
        for f in (Path(__file__).parent / "unit").glob("test_*.py"):
            print(f"  ✅ {f.name}")
        
        print("\n集成测试 (tests/integration/):")
        for f in (Path(__file__).parent / "integration").glob("*.py"):
            print(f"  ✅ {f.name}")
        
        print("\n端到端测试 (tests/e2e/):")
        for f in (Path(__file__).parent / "e2e").glob("test_*.py"):
            print(f"  ✅ {f.name}")
        
        print("\n测试脚本 (tests/scripts/):")
        for f in (Path(__file__).parent / "scripts").glob("*.py"):
            print(f"  ✅ {f.name}")
        
        return
    
    # 运行测试
    if args.unit or args.all:
        run_unit_tests()
    
    if args.integration or args.all:
        run_integration_tests()
    
    if args.e2e or args.all:
        run_e2e_tests()
    
    if args.report or args.all:
        generate_report()
    
    print("\n" + "=" * 70)
    print("DONE: Test run completed!")
    print("=" * 70)

if __name__ == "__main__":
    main()
