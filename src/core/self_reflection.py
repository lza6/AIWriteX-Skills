#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Self-Reflection System - 自我反思系统
灵感来源: self-reflection-1.1.1 + capability-evolver

实现连续自我改进的反馈循环:
1. 定期暂停并反思性能
2. 记录经验教训
3. 建立制度记忆
"""

import os
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

from .logger import get_logger
from .tiered_memory import get_tiered_memory, MemoryEntry

logger = get_logger(__name__)


class ReflectionStatus(Enum):
    OK = "ok"
    ALERT = "alert"
    CRITICAL = "critical"


@dataclass
class ReflectionLog:
    """反思日志条目"""
    id: str
    timestamp: str
    tag: str  # 分类标签: 'quality', 'api', 'formatting', 'creativity'
    miss: str  # 问题/失误
    fix: str  # 解决方案
    context: Dict[str, Any]
    status: str = "active"  # active | resolved | superseded


@dataclass
class ReflectionCheckResult:
    """反思检查结果"""
    status: ReflectionStatus
    last_reflection: Optional[str]
    next_reflection_due: str
    message: str
    pending_count: int


class SelfReflectionSystem:
    """
    自我反思系统
    
    参考: self-reflection-1.1.1 的心跳触发模式
    改进: 集成 tiered_memory 进行跨层存储
    """
    
    # 推荐标签
    RECOMMENDED_TAGS = [
        "quality",      # 内容质量问题
        "api",          # API调用问题
        "formatting",   # 格式问题
        "creativity",   # 创意/写作问题
        "performance",  # 性能问题
        "error-handling",  # 错误处理
        "communication",   # 沟通问题
    ]
    
    def __init__(self, base_path: str = None, threshold_minutes: int = 60):
        self.base_path = Path(base_path or os.getcwd())
        self.data_dir = self.base_path / "data" / "reflection"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # 状态文件 (记录上次反思时间)
        self.state_file = self.data_dir / "reflection_state.json"
        
        # 反思日志存储
        self.log_file = self.data_dir / "reflection_log.jsonl"
        
        self.threshold_minutes = threshold_minutes
        self.memory = get_tiered_memory(base_path)
        
        logger.info(f"🪞 SelfReflectionSystem initialized (threshold: {threshold_minutes}m)")
    
    def check(self) -> ReflectionCheckResult:
        """
        检查是否需要反思
        返回: ReflectionCheckResult 包含状态和消息
        """
        state = self._load_state()
        last_reflection = state.get('last_reflection')
        now = datetime.now()
        
        # 计算下次反思时间
        if last_reflection:
            last_time = datetime.fromisoformat(last_reflection)
            next_due = last_time + timedelta(minutes=self.threshold_minutes)
        else:
            next_due = now - timedelta(minutes=1)  # 从未反思过，立即触发
        
        # 获取待处理的教训数量
        pending_count = len(self.get_recent_lessons(hours=24))
        
        if now >= next_due:
            # 需要进行反思
            if last_reflection:
                minutes_since = (now - datetime.fromisoformat(last_reflection)).total_seconds() / 60
                if minutes_since > self.threshold_minutes * 2:
                    status = ReflectionStatus.CRITICAL
                    message = f"🚨 CRITICAL: Self-reflection overdue by {int(minutes_since)} minutes!"
                else:
                    status = ReflectionStatus.ALERT
                    message = f"⚠️ ALERT: Self-reflection required. Last was {int(minutes_since)} minutes ago."
            else:
                status = ReflectionStatus.ALERT
                message = "⚠️ ALERT: Self-reflection required. Never reflected before."
            
            return ReflectionCheckResult(
                status=status,
                last_reflection=last_reflection,
                next_reflection_due=next_due.isoformat(),
                message=message,
                pending_count=pending_count
            )
        else:
            # 状态正常
            minutes_until = (next_due - now).total_seconds() / 60
            return ReflectionCheckResult(
                status=ReflectionStatus.OK,
                last_reflection=last_reflection,
                next_reflection_due=next_due.isoformat(),
                message=f"✅ OK: Next reflection due in {int(minutes_until)} minutes.",
                pending_count=pending_count
            )
    
    def log(self, tag: str, miss: str, fix: str, 
            context: Dict[str, Any] = None) -> str:
        """
        记录一条反思日志
        
        Args:
            tag: 分类标签 (quality, api, formatting, etc.)
            miss: 问题/失误描述
            fix: 解决方案
            context: 上下文信息
        """
        reflection_id = f"ref_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        timestamp = datetime.now().isoformat()
        
        log_entry = ReflectionLog(
            id=reflection_id,
            timestamp=timestamp,
            tag=tag,
            miss=miss,
            fix=fix,
            context=context or {},
            status="active"
        )
        
        # 保存到 JSONL
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(asdict(log_entry), ensure_ascii=False) + '\n')
        
        # 同时存储到 L1 (Warm Store) 用于快速检索
        memory_entry = MemoryEntry(
            id=reflection_id,
            content=f"[{tag}] {miss} -> {fix}",
            memory_type="reflection",
            layer="L1",
            timestamp=timestamp,
            tags=[tag, "lesson", "self-reflection"],
            metadata={
                "miss": miss,
                "fix": fix,
                "context": context
            }
        )
        self.memory.store_warm(memory_entry)
        
        # 更新状态
        self._save_state({'last_reflection': timestamp})
        
        logger.info(f"🪞 Reflection logged: [{tag}] {miss[:30]}...")
        return reflection_id
    
    def get_recent_lessons(self, hours: int = 24, limit: int = 10) -> List[ReflectionLog]:
        """获取最近的经验教训"""
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        lessons = []
        
        if not self.log_file.exists():
            return lessons
        
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    if data['timestamp'] > cutoff and data['status'] == 'active':
                        lessons.append(ReflectionLog(**data))
                except (json.JSONDecodeError, TypeError):
                    continue
        
        # 按时间倒序，限制数量
        lessons.sort(key=lambda x: x.timestamp, reverse=True)
        return lessons[:limit]
    
    def apply_lesson(self, lesson_id: str) -> bool:
        """标记一条教训已被应用"""
        if not self.log_file.exists():
            return False
        
        updated = False
        lines = []
        
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    if data['id'] == lesson_id:
                        data['status'] = 'resolved'
                        updated = True
                        logger.info(f"✅ Lesson marked as resolved: {lesson_id}")
                    lines.append(json.dumps(data, ensure_ascii=False))
                except (json.JSONDecodeError, TypeError):
                    lines.append(line)
        
        # 写回文件
        with open(self.log_file, 'w', encoding='utf-8') as f:
            for line in lines:
                f.write(line + '\n')
        
        return updated
    
    def get_stats(self) -> Dict[str, Any]:
        """获取反思统计信息"""
        total = 0
        tag_counts = {}
        status_counts = {}
        
        if self.log_file.exists():
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        total += 1
                        tag_counts[data.get('tag', 'unknown')] = tag_counts.get(data.get('tag', 'unknown'), 0) + 1
                        status_counts[data.get('status', 'unknown')] = status_counts.get(data.get('status', 'unknown'), 0) + 1
                    except (json.JSONDecodeError, TypeError):
                        continue
        
        state = self._load_state()
        
        return {
            'total_reflections': total,
            'last_reflection': state.get('last_reflection'),
            'threshold_minutes': self.threshold_minutes,
            'tag_distribution': tag_counts,
            'status_distribution': status_counts,
            'top_tags': sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        }
    
    def generate_insights(self) -> List[str]:
        """基于反思历史生成洞察"""
        lessons = self.get_recent_lessons(hours=168, limit=50)  # 最近一周
        
        if not lessons:
            return ["No recent lessons to analyze."]
        
        insights = []
        
        # 按标签分组分析
        by_tag = {}
        for lesson in lessons:
            tag = lesson.tag
            if tag not in by_tag:
                by_tag[tag] = []
            by_tag[tag].append(lesson)
        
        # 生成洞察
        for tag, tag_lessons in by_tag.items():
            if len(tag_lessons) >= 3:
                insights.append(
                    f"⚠️ Pattern detected: {len(tag_lessons)} '{tag}' issues in the last week. "
                    f"Consider reviewing {tag} workflows."
                )
        
        return insights if insights else ["No significant patterns detected. Keep reflecting!"]
    
    def _load_state(self) -> Dict[str, Any]:
        """加载状态文件"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {}
    
    def _save_state(self, updates: Dict[str, Any]):
        """保存状态文件"""
        state = self._load_state()
        state.update(updates)
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)


# Singleton instance
_reflection_system: Optional[SelfReflectionSystem] = None


def get_reflection_system(base_path: str = None, threshold_minutes: int = 60) -> SelfReflectionSystem:
    """获取 SelfReflectionSystem 单例"""
    global _reflection_system
    if _reflection_system is None:
        _reflection_system = SelfReflectionSystem(base_path, threshold_minutes)
    return _reflection_system
