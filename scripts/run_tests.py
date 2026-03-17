#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - Test Runner
使用标准库unittest运行测试（无需pytest）
"""
import unittest
import sys
import os
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

def run_tests(test_pattern='test_*.py', verbosity=2):
    """运行所有测试"""
    # 发现测试
    loader = unittest.TestLoader()
    start_dir = Path(__file__).parent.parent / 'tests'
    
    if not start_dir.exists():
        print(f"[ERROR] 测试目录不存在: {start_dir}")
        return 1
    
    suite = loader.discover(str(start_dir), pattern=test_pattern)
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    
    # 返回结果
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='AIWriteX Test Runner')
    parser.add_argument('--pattern', default='test_*.py', help='测试文件匹配模式')
    parser.add_argument('--quiet', action='store_true', help='简洁输出')
    args = parser.parse_args()
    
    verbosity = 1 if args.quiet else 2
    sys.exit(run_tests(args.pattern, verbosity))
