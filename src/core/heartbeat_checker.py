#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V32 - Heartbeat Checker for OpenClaw
Monitors workflow status and reports to OpenClaw
"""
import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List

from .logger import get_logger
from .config import get_config
from .progress_monitor import get_progress_monitor

logger = get_logger(__name__)


class HeartbeatChecker:
    """OpenClaw 心跳检查器"""
    
    def __init__(self):
        self.log_dir = Path.cwd() / "logs"
        self.progress_dir = self.log_dir / "progress"
        self.status_file = Path.cwd() / "data" / "status.json"
        
    def check_status(self) -> Dict[str, Any]:
        """检查当前状态"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'is_running': False,
            'current_stage': None,
            'progress_percent': 0,
            'recent_logs': [],
            'errors': [],
            'recommendations': []
        }
        
        # 检查是否有进行中的工作流
        if self.progress_dir.exists():
            progress_files = sorted(self.progress_dir.glob("progress_*.jsonl"), reverse=True)
            
            if progress_files:
                latest_file = progress_files[0]
                status['latest_progress_file'] = str(latest_file)
                
                try:
                    with open(latest_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        if lines:
                            # 获取最新进度
                            latest = json.loads(lines[-1])
                            progress_data = latest.get('progress', {})
                            
                            if progress_data.get('status') == 'running':
                                status['is_running'] = True
                                status['current_stage'] = {
                                    'num': progress_data.get('stage_num'),
                                    'name': progress_data.get('stage_name'),
                                    'message': progress_data.get('message')
                                }
                                status['progress_percent'] = (progress_data.get('stage_num', 0) / 7) * 100
                            
                            # 获取最近完成的阶段
                            for line in reversed(lines[-7:]):  # 最近7条
                                try:
                                    entry = json.loads(line)
                                    prog = entry.get('progress', {})
                                    if prog.get('status') == 'completed':
                                        status['recent_logs'].append({
                                            'time': entry.get('timestamp'),
                                            'stage': prog.get('stage_name'),
                                            'duration': prog.get('duration', 0)
                                        })
                                except:
                                    pass
                                    
                except Exception as e:
                    logger.error(f"Error reading progress file: {e}")
                    status['errors'].append(f"无法读取进度文件: {e}")
        
        # 检查错误日志
        error_dir = self.log_dir / "errors"
        if error_dir.exists():
            today_errors = list(error_dir.glob(f"error_{datetime.now():%Y%m%d}*.log"))
            if today_errors:
                status['errors'].append(f"今日有 {len(today_errors)} 个错误日志文件")
        
        # 生成建议
        if status['is_running']:
            status['recommendations'].append("工作流正在运行中，请等待完成")
            if status['current_stage']:
                stage = status['current_stage']
                status['recommendations'].append(f"当前阶段: Stage {stage['num']} - {stage['name']}")
        else:
            status['recommendations'].append("系统空闲，可以开始新的创作任务")
            
            # 检查是否有待处理的任务队列
            queue_file = Path.cwd() / "tasks" / "QUEUE.md"
            if queue_file.exists():
                try:
                    content = queue_file.read_text(encoding='utf-8')
                    ready_count = content.count("- [ ]")
                    if ready_count > 0:
                        status['recommendations'].append(f"任务队列中有 {ready_count} 个待处理任务")
                except:
                    pass
        
        return status
    
    def generate_report(self) -> str:
        """生成状态报告"""
        status = self.check_status()
        
        lines = [
            "=" * 60,
            "🫀 AIWriteX 心跳检查报告",
            "=" * 60,
            f"📅 时间: {status['timestamp']}",
            "",
        ]
        
        # 运行状态
        if status['is_running']:
            lines.append("🏃 状态: 工作流运行中")
            if status['current_stage']:
                stage = status['current_stage']
                lines.append(f"🎯 当前阶段: Stage {stage['num']}/7 - {stage['name']}")
                if stage.get('message'):
                    lines.append(f"   {stage['message']}")
            lines.append(f"📊 总进度: {status['progress_percent']:.1f}%")
        else:
            lines.append("😴 状态: 系统空闲")
        
        # 最近完成的阶段
        if status['recent_logs']:
            lines.append("")
            lines.append("📋 最近完成的阶段:")
            for log in status['recent_logs'][:5]:
                lines.append(f"   ✅ {log['stage']} ({log['duration']:.1f}s)")
        
        # 错误信息
        if status['errors']:
            lines.append("")
            lines.append("⚠️  注意事项:")
            for error in status['errors']:
                lines.append(f"   {error}")
        
        # 建议
        if status['recommendations']:
            lines.append("")
            lines.append("💡 建议:")
            for rec in status['recommendations']:
                lines.append(f"   • {rec}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def run(self, heartbeat_mode: bool = False) -> int:
        """运行心跳检查"""
        if heartbeat_mode:
            logger.info("🫀 Heartbeat check started")
        
        report = self.generate_report()
        print(report)
        
        # 保存状态
        try:
            status = self.check_status()
            self.status_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(status, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save status: {e}")
        
        # 根据状态返回退出码
        status = self.check_status()
        if status['errors'] and not status['is_running']:
            return 1  # 有错误且不在运行中
        return 0


def main():
    """CLI入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AIWriteX Heartbeat Checker')
    parser.add_argument('--heartbeat', action='store_true', help='Heartbeat mode')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    args = parser.parse_args()
    
    checker = HeartbeatChecker()
    
    if args.json:
        status = checker.check_status()
        print(json.dumps(status, ensure_ascii=False, indent=2))
    else:
        sys.exit(checker.run(heartbeat_mode=args.heartbeat))


if __name__ == '__main__':
    main()
