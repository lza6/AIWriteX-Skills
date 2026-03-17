#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 - 自主管理中心 (Autonomy Hub)
用于监控任务队列、预算和进化状态的交互式中心。
"""

import sys
import os
import argparse
from pathlib import Path
from datetime import datetime

# 完善路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from src.core.task_queue import get_task_queue, TaskStatus
from src.core.budget_manager import get_budget_manager
from src.core.content_memory import get_content_memory
from src.core.cron_manager import get_cron_manager

def show_status():
    """显示系统当前自主状态"""
    queue = get_task_queue()
    budget = get_budget_manager()
    memory = get_content_memory()
    
    print("--------------------------------------------------")
    print("AIWriteX Autonomy Hub (V31)")
    print("--------------------------------------------------")
    
    # 预算状态
    today = datetime.now().strftime("%Y-%m-%d")
    stats = budget.stats
    usage = stats["daily_usage"].get(today, {"cost": 0.0, "prompt_tokens": 0, "completion_tokens": 0})
    limits = stats["limits"]
    
    print(f"\n[Budget] Status ({today}):")
    print(f"   - Cost today: ${usage['cost']:.4f} / ${limits['daily_cost_usd']:.2f}")
    print(f"   - Tokens today: {usage['prompt_tokens'] + usage['completion_tokens']} / {limits['daily_tokens']}")
    
    # 任务队列状态
    q_stats = queue.get_statistics()
    print(f"\n[Queue] Task Queue:")
    print(f"   - Ready: {q_stats['ready']}")
    print(f"   - 进行中: {q_stats['in_progress']}")
    print(f"   - 已完成: {q_stats['completed']}")
    print(f"   - 失败数: {q_stats['failed']}")
    
    # 待进化项
    pending_evos = memory.get_pending_evolutions()
    print(f"\n[Evolution] Pending items: {len(pending_evos)}")
    for i, evo in enumerate(pending_evos[:3], 1):
        print(f"   {i}. [{evo.target_param}] -> {evo.reason}")

    print("\n" + "="*50)

def main():
    parser = argparse.ArgumentParser(description="AIWriteX Autonomy Hub")
    parser.add_argument("--status", action="store_true", help="显示当前状态")
    parser.add_argument("--run-cron", action="store_true", help="单次手动执行 Cron 任务")
    parser.add_argument("--add-task", type=str, help="快速添加写作任务 (主题)")
    parser.add_argument("--platform", type=str, default="wechat", help="指定平台")
    
    args = parser.parse_args()
    
    if args.add_task:
        queue = get_task_queue()
        tid = queue.add_task(args.add_task, platform=args.platform)
        print(f"✅ 任务已添加: {tid}")
        
    if args.run_cron:
        print("⏰ 正在执行单次 Cron 轮询...")
        cron = get_cron_manager()
        cron._process_task_queue()
        cron._default_memory_hygiene()
        
    if args.status or len(sys.argv) == 1:
        show_status()

if __name__ == "__main__":
    main()
