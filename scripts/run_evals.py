#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Eval Runner
运行预定义的测试用例，验证skill质量

用法:
    python run_evals.py --all                    # 运行所有测试
    python run_evals.py --test <test_name>       # 运行特定测试
    python run_evals.py --report                 # 查看测试报告
    python run_evals.py --list                   # 列出所有测试
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Optional

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.logger import get_logger

logger = get_logger(__name__)


def load_evals(evals_path: Path) -> Dict:
    """加载evals配置文件"""
    try:
        with open(evals_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"加载evals文件失败: {e}")
        return {}


def list_tests(evals_data: Dict) -> None:
    """列出所有可用测试"""
    print("\n📋 可用测试列表:\n")
    print(f"{'ID':<5} {'测试名称':<30} {'类别':<20} {'难度':<10}")
    print("-" * 70)
    
    for eval_item in evals_data.get('evals', []):
        test_id = eval_item.get('id', 'N/A')
        name = eval_item.get('name', 'N/A')
        # 从expectations推断类别
        category = "general"
        if 'platform' in name.lower():
            category = "platform-adaptation"
        elif 'generation' in name.lower():
            category = "content-generation"
        elif 'humanize' in name.lower():
            category = "quality-optimization"
        elif 'audit' in name.lower():
            category = "quality-optimization"
        elif 'chain' in name.lower():
            category = "workflow"
        
        # 推断难度
        difficulty = "medium"
        if test_id <= 3:
            difficulty = "easy"
        elif test_id >= 7:
            difficulty = "hard"
            
        print(f"{test_id:<5} {name:<30} {category:<20} {difficulty:<10}")
    
    print(f"\n总计: {len(evals_data.get('evals', []))} 个测试")


def run_test(evals_data: Dict, test_name: Optional[str] = None, test_id: Optional[int] = None) -> bool:
    """运行指定测试"""
    evals = evals_data.get('evals', [])
    
    # 查找要运行的测试
    target_eval = None
    for eval_item in evals:
        if test_name and eval_item.get('name') == test_name:
            target_eval = eval_item
            break
        if test_id and eval_item.get('id') == test_id:
            target_eval = eval_item
            break
    
    if not target_eval:
        logger.error(f"未找到测试: name={test_name}, id={test_id}")
        return False
    
    # 运行测试
    print(f"\n🧪 运行测试: {target_eval.get('name', 'Unknown')}")
    print(f"描述: {target_eval.get('prompt', 'No description')[:100]}...")
    print("\n期望输出:")
    print(f"  {target_eval.get('expected_output', 'N/A')[:150]}...")
    print("\n验证标准:")
    for expectation in target_eval.get('expectations', []):
        print(f"  ✅ {expectation}")
    
    print("\n" + "="*70)
    print("注意: 这是手动测试指南，请按以下步骤执行:")
    print("1. 复制上面的prompt到对话中")
    print("2. 观察AIWriteX的输出")
    print("3. 对照验证标准检查输出质量")
    print("4. 记录通过/失败结果")
    print("="*70 + "\n")
    
    return True


def run_all_tests(evals_data: Dict) -> None:
    """运行所有测试"""
    evals = evals_data.get('evals', [])
    
    print(f"\n🚀 准备运行 {len(evals)} 个测试...\n")
    
    passed = 0
    failed = 0
    
    for eval_item in evals:
        test_name = eval_item.get('name', 'Unknown')
        print(f"\n{'='*70}")
        print(f"测试 {eval_item.get('id', 'N/A')}: {test_name}")
        print(f"{'='*70}")
        
        success = run_test(evals_data, test_name=test_name)
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\n\n📊 测试总结:")
    print(f"  总计: {len(evals)}")
    print(f"  成功: {passed}")
    print(f"  失败: {failed}")


def generate_report(evals_data: Dict) -> None:
    """生成测试报告模板"""
    print("\n📈 测试报告模板\n")
    print("| 测试ID | 测试名称 | 状态 | 备注 |")
    print("|--------|----------|------|------|")
    
    for eval_item in evals_data.get('evals', []):
        test_id = eval_item.get('id', 'N/A')
        name = eval_item.get('name', 'N/A')
        print(f"| {test_id} | {name} | ⬜ 待测 | - |")
    
    print("\n使用说明:")
    print("1. 运行每个测试并记录结果")
    print("2. 将⬜更新为 ✅ 通过 或 ❌ 失败")
    print("3. 在备注栏记录具体问题或改进建议")


def main():
    parser = argparse.ArgumentParser(
        description='AIWriteX Eval Runner - 测试验证工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run_evals.py --all                    # 运行所有测试
  python run_evals.py --test basic-article     # 运行特定测试
  python run_evals.py --id 1                   # 按ID运行测试
  python run_evals.py --list                   # 列出所有测试
  python run_evals.py --report                 # 生成报告模板
        """
    )
    
    parser.add_argument('--all', action='store_true', help='运行所有测试')
    parser.add_argument('--test', type=str, help='运行指定名称的测试')
    parser.add_argument('--id', type=int, help='运行指定ID的测试')
    parser.add_argument('--list', action='store_true', help='列出所有测试')
    parser.add_argument('--report', action='store_true', help='生成测试报告模板')
    
    args = parser.parse_args()
    
    # 加载evals配置
    base_dir = Path(__file__).parent.parent
    evals_path = base_dir / 'evals' / 'evals.json'
    
    if not evals_path.exists():
        logger.error(f"找不到evals文件: {evals_path}")
        sys.exit(1)
    
    evals_data = load_evals(evals_path)
    
    if not evals_data:
        logger.error("加载evals数据失败")
        sys.exit(1)
    
    # 执行命令
    if args.list:
        list_tests(evals_data)
    elif args.report:
        generate_report(evals_data)
    elif args.all:
        run_all_tests(evals_data)
    elif args.test:
        run_test(evals_data, test_name=args.test)
    elif args.id:
        run_test(evals_data, test_id=args.id)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
