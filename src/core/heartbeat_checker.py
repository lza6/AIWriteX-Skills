#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V34 - Enhanced Heartbeat Checker for OpenClaw
参考 focus-mind 的 7 维度健康检测设计

维度:
1. 上下文长度 (tokens) - 35%
2. 重复信息比例 - 15%
3. 目标清晰度 - 20%
4. 时间跨度 - 10%
5. 代码密度 - 10%
6. 对话质量 - 5%
7. 思维聚焦度 - 5%
"""

import os
import sys
import json
import time
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum

from .logger import get_logger
from .config import get_config
from .progress_monitor import get_progress_monitor
from .memory_system import get_memory_system

logger = get_logger(__name__)


class HealthLevel(Enum):
    """健康等级"""
    HEALTHY = "healthy"      # 🟢 健康
    WARNING = "warning"      # 🟡 警告
    DANGER = "danger"       # 🔴 危险


@dataclass
class DimensionScore:
    """维度得分"""
    name: str
    score: float  # 0-100
    weight: float  # 权重
    status: HealthLevel
    message: str


@dataclass
class HealthReport:
    """健康报告"""
    overall_score: float
    level: HealthLevel
    dimensions: List[DimensionScore]
    timestamp: str
    recommendations: List[str]
    context_info: Dict[str, Any] = field(default_factory=dict)


class HeartbeatChecker:
    """
    OpenClaw 增强版心跳检查器
    7 维度健康检测 + 任务队列检查 + 记忆系统检查
    """
    
    VERSION = "34.0.0"
    
    # 维度配置
    DIMENSION_CONFIG = {
        "context_length": {
            "weight": 0.35,
            "thresholds": {
                "healthy": 5000,    # < 5000 tokens
                "warning": 10000,   # < 10000 tokens
                "danger": 10000     # > 10000 tokens
            }
        },
        "repetition": {
            "weight": 0.15,
            "thresholds": {
                "healthy": 0.1,    # < 10% 重复
                "warning": 0.2,    # < 20% 重复
                "danger": 0.2     # > 20% 重复
            }
        },
        "goal_clarity": {
            "weight": 0.20,
            "thresholds": {
                "healthy": 0.8,    # > 80% 清晰
                "warning": 0.5,    # > 50% 清晰
                "danger": 0.5      # < 50% 清晰
            }
        },
        "time_span": {
            "weight": 0.10,
            "thresholds": {
                "healthy": 3600,   # < 1 小时
                "warning": 7200,   # < 2 小时
                "danger": 7200     # > 2 小时
            }
        },
        "code_density": {
            "weight": 0.10,
            "thresholds": {
                "healthy": 0.3,    # < 30% 代码
                "warning": 0.5,    # < 50% 代码
                "danger": 0.5      # > 50% 代码
            }
        },
        "conversation_quality": {
            "weight": 0.05,
            "thresholds": {
                "healthy": 0.8,
                "warning": 0.5,
                "danger": 0.5
            }
        },
        "focus": {
            "weight": 0.05,
            "thresholds": {
                "healthy": 0.8,
                "warning": 0.5,
                "danger": 0.5
            }
        }
    }
    
    def __init__(self):
        self.log_dir = Path.cwd() / "logs"
        self.progress_dir = self.log_dir / "progress"
        self.status_file = Path.cwd() / "data" / "status.json"
        self.health_file = Path.cwd() / "data" / "health_report.json"
    
    def check_context_health(self) -> DimensionScore:
        """检查上下文长度健康度"""
        # 尝试从 SESSION_STATE.md 获取上下文信息
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                # 估算 token 数（简单估算：中文约1.5字符/token，英文约4字符/token）
                char_count = len(content)
                tokens = int(char_count / 3)  # 简化估算
                
                if tokens < self.DIMENSION_CONFIG["context_length"]["thresholds"]["healthy"]:
                    return DimensionScore(
                        name="上下文长度",
                        score=100.0,
                        weight=0.35,
                        status=HealthLevel.HEALTHY,
                        message=f"✅ 完美，{tokens} tokens"
                    )
                elif tokens < self.DIMENSION_CONFIG["context_length"]["thresholds"]["warning"]:
                    return DimensionScore(
                        name="上下文长度",
                        score=70.0,
                        weight=0.35,
                        status=HealthLevel.WARNING,
                        message=f"🟡 适中，{tokens} tokens"
                    )
                else:
                    return DimensionScore(
                        name="上下文长度",
                        score=40.0,
                        weight=0.35,
                        status=HealthLevel.DANGER,
                        message=f"🔴 过多，{tokens} tokens，建议清理"
                    )
            except Exception as e:
                logger.warning(f"读取会话文件失败: {e}")
        
        # 默认返回健康
        return DimensionScore(
            name="上下文长度",
            score=100.0,
            weight=0.35,
            status=HealthLevel.HEALTHY,
            message="✅ 无法检测，使用默认值"
        )
    
    def check_repetition(self) -> DimensionScore:
        """检查重复信息比例"""
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                lines = content.split('\n')
                unique_lines = set(lines)
                
                if len(lines) > 0:
                    repetition_rate = 1 - (len(unique_lines) / len(lines))
                    
                    if repetition_rate < self.DIMENSION_CONFIG["repetition"]["thresholds"]["healthy"]:
                        return DimensionScore(
                            name="重复信息",
                            score=100.0,
                            weight=0.15,
                            status=HealthLevel.HEALTHY,
                            message=f"✅ 重复率 {repetition_rate:.1%}"
                        )
                    elif repetition_rate < self.DIMENSION_CONFIG["repetition"]["thresholds"]["warning"]:
                        return DimensionScore(
                            name="重复信息",
                            score=60.0,
                            weight=0.15,
                            status=HealthLevel.WARNING,
                            message=f"🟡 重复率 {repetition_rate:.1%}"
                        )
                    else:
                        return DimensionScore(
                            name="重复信息",
                            score=30.0,
                            weight=0.15,
                            status=HealthLevel.DANGER,
                            message=f"🔴 重复率过高 {repetition_rate:.1%}，建议清理"
                        )
            except Exception as e:
                logger.warning(f"检查重复率失败: {e}")
        
        return DimensionScore(
            name="重复信息",
            score=100.0,
            weight=0.15,
            status=HealthLevel.HEALTHY,
            message="✅ 无法检测，使用默认值"
        )
    
    def check_goal_clarity(self) -> DimensionScore:
        """检查目标清晰度"""
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                
                # 检查是否有明确的目标标记
                goal_markers = ["当前任务", "Current Task", "目标", "Goal"]
                has_goal = any(marker in content for marker in goal_markers)
                
                # 检查是否在特定区域有任务描述
                task_section = re.search(r'(?:当前任务|Current Task|目标|Goal)[:\s]+([^\n]+)', content)
                
                if has_goal and task_section:
                    return DimensionScore(
                        name="目标清晰度",
                        score=100.0,
                        weight=0.20,
                        status=HealthLevel.HEALTHY,
                        message=f"✅ 目标明确: {task_section.group(1)[:30]}"
                    )
                elif has_goal:
                    return DimensionScore(
                        name="目标清晰度",
                        score=70.0,
                        weight=0.20,
                        status=HealthLevel.WARNING,
                        message="🟡 有目标记录，但不明确"
                    )
                else:
                    return DimensionScore(
                        name="目标清晰度",
                        score=40.0,
                        weight=0.20,
                        status=HealthLevel.DANGER,
                        message="🔴 缺少明确目标"
                    )
            except Exception as e:
                logger.warning(f"检查目标清晰度失败: {e}")
        
        return DimensionScore(
            name="目标清晰度",
            score=50.0,
            weight=0.20,
            status=HealthLevel.WARNING,
            message="🟡 无目标记录，建议设置"
        )
    
    def check_time_span(self) -> DimensionScore:
        """检查会话时间跨度"""
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                
                # 查找时间戳
                timestamp_pattern = r'(?:Last Updated|更新时间)[:\s]+([\d\-T:]+)'
                match = re.search(timestamp_pattern, content)
                
                if match:
                    timestamp_str = match.group(1)
                    try:
                        last_update = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                        now = datetime.now()
                        
                        # 如果有时区信息，需要处理
                        if last_update.tzinfo:
                            now = datetime.now(last_update.tzinfo)
                        
                        seconds = (now - last_update).total_seconds()
                        hours = seconds / 3600
                        
                        if hours < 1:
                            return DimensionScore(
                                name="时间跨度",
                                score=100.0,
                                weight=0.10,
                                status=HealthLevel.HEALTHY,
                                message=f"✅ {int(seconds/60)} 分钟前"
                            )
                        elif hours < 2:
                            return DimensionScore(
                                name="时间跨度",
                                score=70.0,
                                weight=0.10,
                                status=HealthLevel.WARNING,
                                message=f"🟡 {hours:.1f} 小时前"
                            )
                        else:
                            return DimensionScore(
                                name="时间跨度",
                                score=40.0,
                                weight=0.10,
                                status=HealthLevel.DANGER,
                                message=f"🔴 {hours:.1f} 小时前，建议新建会话"
                            )
                    except Exception:
                        pass
            except Exception as e:
                logger.warning(f"检查时间跨度失败: {e}")
        
        return DimensionScore(
            name="时间跨度",
            score=100.0,
            weight=0.10,
            status=HealthLevel.HEALTHY,
            message="✅ 无法检测时间"
        )
    
    def check_code_density(self) -> DimensionScore:
        """检查代码密度"""
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                
                # 简单检测代码块
                code_markers = ['```', '```python', '```js', '```bash', '```sh', '`']
                code_count = sum(content.count(marker) for marker in code_markers)
                
                # 估算代码比例
                total_chars = len(content)
                code_ratio = (code_count * 10) / total_chars if total_chars > 0 else 0
                
                if code_ratio < self.DIMENSION_CONFIG["code_density"]["thresholds"]["healthy"]:
                    return DimensionScore(
                        name="代码密度",
                        score=100.0,
                        weight=0.10,
                        status=HealthLevel.HEALTHY,
                        message=f"✅ 代码比例 {code_ratio:.1%}"
                    )
                elif code_ratio < self.DIMENSION_CONFIG["code_density"]["thresholds"]["warning"]:
                    return DimensionScore(
                        name="代码密度",
                        score=70.0,
                        weight=0.10,
                        status=HealthLevel.WARNING,
                        message=f"🟡 代码比例 {code_ratio:.1%}"
                    )
                else:
                    return DimensionScore(
                        name="代码密度",
                        score=40.0,
                        weight=0.10,
                        status=HealthLevel.DANGER,
                        message=f"🔴 代码过多 {code_ratio:.1%}，可能影响创作"
                    )
            except Exception as e:
                logger.warning(f"检查代码密度失败: {e}")
        
        return DimensionScore(
            name="代码密度",
            score=100.0,
            weight=0.10,
            status=HealthLevel.HEALTHY,
            message="✅ 无代码内容"
        )
    
    def check_conversation_quality(self) -> DimensionScore:
        """检查对话质量"""
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                
                # 检查是否有有意义的交互
                meaningful_markers = ["决策", "Decision", "偏好", "Preference", "反馈", "Feedback"]
                meaningful_count = sum(1 for marker in meaningful_markers if marker in content)
                
                if meaningful_count >= 3:
                    return DimensionScore(
                        name="对话质量",
                        score=100.0,
                        weight=0.05,
                        status=HealthLevel.HEALTHY,
                        message=f"✅ 有 {meaningful_count} 个有意义的交互"
                    )
                elif meaningful_count >= 1:
                    return DimensionScore(
                        name="对话质量",
                        score=60.0,
                        weight=0.05,
                        status=HealthLevel.WARNING,
                        message=f"🟡 有 {meaningful_count} 个有意义的交互"
                    )
                else:
                    return DimensionScore(
                        name="对话质量",
                        score=30.0,
                        weight=0.05,
                        status=HealthLevel.DANGER,
                        message="🔴 缺少有意义的交互"
                    )
            except Exception as e:
                logger.warning(f"检查对话质量失败: {e}")
        
        return DimensionScore(
            name="对话质量",
            score=50.0,
            weight=0.05,
            status=HealthLevel.WARNING,
            message="🟡 交互记录较少"
        )
    
    def check_focus(self) -> DimensionScore:
        """检查思维聚焦度"""
        session_file = Path.cwd() / "SESSION_STATE.md"
        
        if session_file.exists():
            try:
                content = session_file.read_text(encoding='utf-8')
                
                # 检查是否有多个不同的主题/任务
                topic_markers = ["主题", "Topic", "任务", "Task"]
                topics = []
                
                for marker in topic_markers:
                    matches = re.findall(rf'{marker}[:\s]+([^\n]+)', content)
                    topics.extend(matches)
                
                unique_topics = set(topics)
                
                if len(unique_topics) <= 1:
                    return DimensionScore(
                        name="思维聚焦度",
                        score=100.0,
                        weight=0.05,
                        status=HealthLevel.HEALTHY,
                        message="✅ 聚焦单一主题"
                    )
                elif len(unique_topics) <= 3:
                    return DimensionScore(
                        name="思维聚焦度",
                        score=60.0,
                        weight=0.05,
                        status=HealthLevel.WARNING,
                        message=f"🟡 有 {len(unique_topics)} 个主题"
                    )
                else:
                    return DimensionScore(
                        name="思维聚焦度",
                        score=30.0,
                        weight=0.05,
                        status=HealthLevel.DANGER,
                        message=f"🔴 主题过多 {len(unique_topics)} 个"
                    )
            except Exception as e:
                logger.warning(f"检查思维聚焦度失败: {e}")
        
        return DimensionScore(
            name="思维聚焦度",
            score=50.0,
            weight=0.05,
            status=HealthLevel.WARNING,
            message="🟡 难以判断"
        )
    
    def check_system_status(self) -> Dict[str, Any]:
        """检查系统状态"""
        status = {
            'is_running': False,
            'current_stage': None,
            'progress_percent': 0,
            'errors': []
        }
        
        # 检查是否有进行中的工作流
        if self.progress_dir.exists():
            progress_files = sorted(self.progress_dir.glob("progress_*.jsonl"), reverse=True)
            
            if progress_files:
                latest_file = progress_files[0]
                
                try:
                    with open(latest_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        if lines:
                            latest = json.loads(lines[-1])
                            progress_data = latest.get('progress', {})
                            
                            if progress_data.get('status') == 'running':
                                status['is_running'] = True
                                status['current_stage'] = {
                                    'num': progress_data.get('stage_num'),
                                    'name': progress_data.get('stage_name')
                                }
                                status['progress_percent'] = (progress_data.get('stage_num', 0) / 7) * 100
                except Exception as e:
                    status['errors'].append(f"读取进度失败: {e}")
        
        return status
    
    def check_task_queue(self) -> Dict[str, Any]:
        """检查任务队列"""
        queue_status = {
            'pending_count': 0,
            'in_progress_count': 0,
            'recommendations': []
        }
        
        queue_file = Path.cwd() / "tasks" / "QUEUE.md"
        if queue_file.exists():
            try:
                content = queue_file.read_text(encoding='utf-8')
                queue_status['pending_count'] = content.count("- [ ]")
                queue_status['in_progress_count'] = content.count("- [-]")
                
                if queue_status['pending_count'] > 0:
                    queue_status['recommendations'].append(
                        f"任务队列中有 {queue_status['pending_count']} 个待处理任务"
                    )
            except Exception as e:
                logger.warning(f"读取任务队列失败: {e}")
        
        return queue_status
    
    def run_health_check(self) -> HealthReport:
        """执行完整的7维度健康检查"""
        dimensions = []
        
        # 1. 上下文长度
        dimensions.append(self.check_context_health())
        
        # 2. 重复信息
        dimensions.append(self.check_repetition())
        
        # 3. 目标清晰度
        dimensions.append(self.check_goal_clarity())
        
        # 4. 时间跨度
        dimensions.append(self.check_time_span())
        
        # 5. 代码密度
        dimensions.append(self.check_code_density())
        
        # 6. 对话质量
        dimensions.append(self.check_conversation_quality())
        
        # 7. 思维聚焦度
        dimensions.append(self.check_focus())
        
        # 计算综合得分
        overall_score = sum(d.score * d.weight for d in dimensions)
        
        # 确定健康等级
        if overall_score >= 80:
            level = HealthLevel.HEALTHY
        elif overall_score >= 60:
            level = HealthLevel.WARNING
        else:
            level = HealthLevel.DANGER
        
        # 生成建议
        recommendations = []
        for d in dimensions:
            if d.status == HealthLevel.DANGER:
                recommendations.append(f"⚠️ {d.name}: {d.message}")
            elif d.status == HealthLevel.WARNING:
                recommendations.append(f"💡 {d.name}: {d.message}")
        
        # 添加系统状态建议
        system_status = self.check_system_status()
        if system_status['is_running']:
            recommendations.append(f"🏃 工作流运行中: {system_status['current_stage']['name']}")
        
        # 添加任务队列建议
        queue_status = self.check_task_queue()
        recommendations.extend(queue_status['recommendations'])
        
        # 添加总体建议
        if level == HealthLevel.DANGER:
            recommendations.append("🔴 建议清理上下文或新建会话")
        elif level == HealthLevel.WARNING:
            recommendations.append("🟡 建议关注上述问题")
        else:
            recommendations.append("✅ 系统状态良好，继续保持！")
        
        return HealthReport(
            overall_score=overall_score,
            level=level,
            dimensions=dimensions,
            timestamp=datetime.now().isoformat(),
            recommendations=recommendations,
            context_info={
                "system_status": system_status,
                "task_queue": queue_status
            }
        )
    
    def generate_report(self) -> str:
        """生成健康检查报告"""
        report = self.run_health_check()
        
        # 状态emoji
        level_emoji = {
            HealthLevel.HEALTHY: "🟢",
            HealthLevel.WARNING: "🟡",
            HealthLevel.DANGER: "🔴"
        }
        
        lines = [
            "=" * 60,
            f"🫀 AIWriteX 7维度健康检查报告 (v{self.VERSION})",
            "=" * 60,
            f"📅 时间: {report.timestamp}",
            "",
            f"总体评分: {level_emoji[report.level]} **{report.overall_score:.1f}/100** ({report.level.value})",
            ""
        ]
        
        # 各维度得分
        lines.append("📊 维度得分:")
        lines.append("")
        
        for d in report.dimensions:
            emoji = level_emoji.get(d.status, "⚪")
            lines.append(f"   {emoji} {d.name}: {d.score:.1f}/100")
            lines.append(f"      └─ {d.message}")
        
        # 建议
        lines.append("")
        lines.append("💡 建议:")
        for rec in report.recommendations[:5]:  # 最多显示5条
            lines.append(f"   {rec}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def check_status(self) -> Dict[str, Any]:
        """检查当前状态（兼容旧接口）"""
        health_report = self.run_health_check()
        
        system_status = self.check_system_status()
        queue_status = self.check_task_queue()
        
        return {
            'timestamp': datetime.now().isoformat(),
            'overall_score': health_report.overall_score,
            'level': health_report.level.value,
            'is_running': system_status['is_running'],
            'current_stage': system_status.get('current_stage'),
            'progress_percent': system_status.get('progress_percent', 0),
            'task_queue': queue_status,
            'recommendations': health_report.recommendations
        }
    
    def save_health_report(self, report: HealthReport):
        """保存健康报告"""
        try:
            self.health_file.parent.mkdir(parents=True, exist_ok=True)
            
            report_dict = {
                'overall_score': report.overall_score,
                'level': report.level.value,
                'timestamp': report.timestamp,
                'dimensions': [
                    {
                        'name': d.name,
                        'score': d.score,
                        'weight': d.weight,
                        'status': d.status.value,
                        'message': d.message
                    }
                    for d in report.dimensions
                ],
                'recommendations': report.recommendations,
                'context_info': report.context_info
            }
            
            with open(self.health_file, 'w', encoding='utf-8') as f:
                json.dump(report_dict, f, ensure_ascii=False, indent=2)
            
            logger.info(f"✅ 健康报告已保存: {self.health_file}")
        except Exception as e:
            logger.error(f"保存健康报告失败: {e}")
    
    def run(self, heartbeat_mode: bool = False) -> int:
        """运行心跳检查"""
        if heartbeat_mode:
            logger.info(f"🫀 Heartbeat check started (v{self.VERSION})")
        
        report = self.generate_report()
        print(report)
        
        # 保存报告
        health_report = self.run_health_check()
        self.save_health_report(health_report)
        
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
        if status['level'] == 'danger':
            return 2  # 危险状态
        elif status['level'] == 'warning':
            return 1  # 警告状态
        return 0


def main():
    """CLI入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AIWriteX Enhanced Heartbeat Checker')
    parser.add_argument('--heartbeat', action='store_true', help='Heartbeat mode')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    parser.add_argument('--save', action='store_true', help='Save report to file')
    args = parser.parse_args()
    
    checker = HeartbeatChecker()
    
    if args.json:
        status = checker.check_status()
        print(json.dumps(status, ensure_ascii=False, indent=2))
    else:
        sys.exit(checker.run(heartbeat_mode=args.heartbeat))


if __name__ == '__main__':
    main()
