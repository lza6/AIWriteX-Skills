#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V32 - Heartbeat Checker Test
测试心跳检查和状态报告功能
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.heartbeat_checker import HeartbeatChecker

def main():
    print("=" * 70)
    print("🫀 AIWriteX V32 心跳检查测试")
    print("=" * 70)
    print()
    
    checker = HeartbeatChecker()
    
    print("💡 正在检查系统状态...")
    print()
    
    # 获取状态报告
    report = checker.generate_report()
    print(report)
    
    print()
    print("✅ 心跳检查完成！")
    
    # 获取详细状态（JSON格式）
    print()
    print("📊 JSON 状态数据:")
    print("-" * 70)
    import json
    status = checker.check_status()
    print(json.dumps(status, indent=2, ensure_ascii=False))
    print("-" * 70)
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
