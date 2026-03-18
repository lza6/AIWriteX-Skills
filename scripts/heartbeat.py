#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Heartbeat Script
Called by OpenClaw heartbeat to check task queue and execute pending tasks

支持 OpenClaw 心跳协议:
- 输出 JSON 格式的状态报告
- 支持 --json 参数输出机器可读格式
- 记录心跳历史
"""

import sys
import os
import json
import argparse
from pathlib import Path
from datetime import datetime

# Add src to path
script_dir = Path(__file__).parent
base_dir = script_dir.parent
sys.path.insert(0, str(base_dir / 'src'))


def check_health() -> dict:
    """检查系统健康状态"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "33.0.0",
        "checks": {}
    }
    
    try:
        # 检查 Python 版本
        health_status["checks"]["python"] = {
            "status": "ok",
            "version": sys.version.split()[0]
        }
    except Exception as e:
        health_status["checks"]["python"] = {
            "status": "error",
            "message": str(e)
        }
        health_status["status"] = "degraded"
    
    try:
        # 检查任务队列
        from core.task_queue import TaskQueue
        queue = TaskQueue()
        pending = queue.list_tasks(status='pending')
        health_status["checks"]["task_queue"] = {
            "status": "ok",
            "pending_count": len(pending)
        }
    except Exception as e:
        health_status["checks"]["task_queue"] = {
            "status": "error",
            "message": str(e)
        }
        health_status["status"] = "degraded"
    
    try:
        # 检查数据目录
        data_dir = base_dir / 'data'
        health_status["checks"]["data_dir"] = {
            "status": "ok" if data_dir.exists() else "warning",
            "path": str(data_dir)
        }
    except Exception as e:
        health_status["checks"]["data_dir"] = {
            "status": "error",
            "message": str(e)
        }
        health_status["status"] = "degraded"
    
    return health_status


def run_heartbeat(quiet: bool = False, json_output: bool = False) -> int:
    """运行心跳检查"""
    try:
        # 检查健康状态
        health = check_health()
        
        if json_output:
            print(json.dumps(health, ensure_ascii=False, indent=2))
            return 0 if health["status"] == "healthy" else 1
        
        if not quiet:
            print("💓 AIWriteX Heartbeat 检查")
            print("=" * 40)
            print(f"版本: {health['version']}")
            print(f"状态: {health['status']}")
            print()
            
            # 显示各检查项
            print("📊 健康检查:")
            for check_name, check_result in health["checks"].items():
                status_icon = "✅" if check_result["status"] == "ok" else "⚠️" if check_result["status"] == "warning" else "❌"
                print(f"  {status_icon} {check_name}: {check_result.get('status', 'unknown')}")
            
            print()
        
        # 执行主动建议心跳
        try:
            from core.proactive import get_proactive_assistant
            assistant = get_proactive_assistant()
            assistant.heartbeat()
            if not quiet:
                print("✅ 主动建议心跳完成")
        except Exception as e:
            if not quiet:
                print(f"⚠️ 主动建议心跳跳过: {e}")
        
        # 检查任务队列
        try:
            from core.task_queue import TaskQueue
            queue = TaskQueue()
            pending = queue.list_tasks(status='pending')
            
            if pending and not quiet:
                print(f"📋 发现 {len(pending)} 个待处理任务")
                
                # 执行下一个高优先级任务
                next_task = queue.get_next_task()
                if next_task:
                    print(f"🚀 执行任务: {next_task.get('topic', 'Unknown')}")
                    result = queue.execute_task(next_task['id'])
                    if result:
                        print(f"✅ 任务完成: {next_task.get('topic')}")
            elif not quiet:
                print("ℹ️ 没有待处理任务")
            
            # 记录心跳日志
            queue.log_heartbeat()
            
        except Exception as e:
            if not quiet:
                print(f"⚠️ 任务队列检查跳过: {e}")
        
        if not quiet:
            print()
            print("✅ Heartbeat 完成")
        
        return 0
        
    except Exception as e:
        if json_output:
            print(json.dumps({
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }, ensure_ascii=False, indent=2))
        else:
            print(f"❌ Heartbeat 失败: {e}")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description='AIWriteX Heartbeat - OpenClaw 心跳检查脚本'
    )
    parser.add_argument('--quiet', '-q', action='store_true', 
                       help='静默模式，减少输出')
    parser.add_argument('--json', '-j', action='store_true',
                       help='输出 JSON 格式')
    
    args = parser.parse_args()
    
    exit_code = run_heartbeat(quiet=args.quiet, json_output=args.json)
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
