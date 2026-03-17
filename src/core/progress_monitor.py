#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V32 - Progress Monitor
Real-time progress tracking and notification for workflow stages
"""
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass, asdict

from .logger import get_logger

logger = get_logger(__name__)


@dataclass
class StageProgress:
    """单个阶段的进度信息"""
    stage_num: int
    stage_name: str
    status: str  # pending, running, completed, failed
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    duration: float = 0.0
    message: str = ""
    details: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.details is None:
            self.details = {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'stage_num': self.stage_num,
            'stage_name': self.stage_name,
            'status': self.status,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration': self.duration,
            'message': self.message,
            'details': self.details
        }


class ProgressMonitor:
    """工作流进度监控器 - 单例模式"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.stages: Dict[int, StageProgress] = {}
        self.current_stage: Optional[int] = None
        self.workflow_start_time: Optional[float] = None
        self.workflow_end_time: Optional[float] = None
        self.callbacks: List[Callable] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 进度文件路径
        self.progress_dir = Path.cwd() / "logs" / "progress"
        self.progress_dir.mkdir(parents=True, exist_ok=True)
        self.progress_file = self.progress_dir / f"progress_{self.session_id}.jsonl"
    
    def register_callback(self, callback: Callable):
        """注册进度回调函数"""
        self.callbacks.append(callback)
    
    def notify(self, progress: StageProgress):
        """通知所有回调"""
        for callback in self.callbacks:
            try:
                callback(progress)
            except Exception as e:
                logger.error(f"Progress callback error: {e}")
        
        # 保存到文件
        self._save_progress(progress)
    
    def _save_progress(self, progress: StageProgress):
        """保存进度到文件"""
        try:
            with open(self.progress_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps({
                    'timestamp': datetime.now().isoformat(),
                    'progress': progress.to_dict()
                }, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.error(f"Failed to save progress: {e}")
    
    def start_workflow(self, topic: str):
        """开始工作流"""
        self.workflow_start_time = time.time()
        self.stages = {}
        self.current_stage = None
        
        logger.info(f"🚀 [Workflow] 开始创作: {topic}")
        logger.info("=" * 60)
        
        # 保存工作流开始信息
        self._save_progress(StageProgress(
            stage_num=0,
            stage_name="workflow_start",
            status="started",
            start_time=self.workflow_start_time,
            message=f"开始创作: {topic}"
        ))
    
    def start_stage(self, stage_num: int, stage_name: str):
        """开始一个阶段"""
        self.current_stage = stage_num
        
        progress = StageProgress(
            stage_num=stage_num,
            stage_name=stage_name,
            status="running",
            start_time=time.time()
        )
        self.stages[stage_num] = progress
        
        # 输出进度信息
        stage_icons = {
            1: "🔍",  # Logic Deep Dive
            2: "💡",  # Creative Blueprint
            3: "✍️",  # Writing
            4: "🔎",  # Review
            5: "🎨",  # Visual
            6: "✅",  # Audit
            7: "💾",  # Persistence
        }
        icon = stage_icons.get(stage_num, "⚙️")
        
        logger.info(f"{icon} [Stage {stage_num}/7] {stage_name} - 开始执行...")
        
        self.notify(progress)
    
    def end_stage(self, stage_num: int, success: bool = True, message: str = "", details: Dict = None):
        """结束一个阶段"""
        if stage_num not in self.stages:
            return
        
        progress = self.stages[stage_num]
        progress.end_time = time.time()
        progress.duration = progress.end_time - progress.start_time
        progress.status = "completed" if success else "failed"
        progress.message = message
        if details:
            progress.details.update(details)
        
        # 输出完成信息
        icon = "✅" if success else "❌"
        logger.info(f"{icon} [Stage {stage_num}/7] {progress.stage_name} - "
                   f"完成 ({progress.duration:.1f}s)")
        
        if message:
            logger.info(f"   📋 {message}")
        
        self.notify(progress)
    
    def end_workflow(self, success: bool = True, output_path: str = None):
        """结束工作流"""
        self.workflow_end_time = time.time()
        total_duration = self.workflow_end_time - self.workflow_start_time
        
        # 统计各阶段耗时
        stage_summary = []
        for num in sorted(self.stages.keys()):
            stage = self.stages[num]
            if stage.duration > 0:
                stage_summary.append(f"  Stage {num}: {stage.duration:.1f}s")
        
        icon = "✨" if success else "💥"
        logger.info("=" * 60)
        logger.info(f"{icon} [Workflow] 创作完成 - 总耗时: {total_duration:.1f}s")
        
        if stage_summary:
            logger.info("📊 各阶段耗时:")
            for summary in stage_summary:
                logger.info(summary)
        
        if output_path:
            logger.info(f"📄 输出文件: {output_path}")
        
        # 保存工作流结束信息
        self._save_progress(StageProgress(
            stage_num=8,
            stage_name="workflow_end",
            status="completed" if success else "failed",
            start_time=self.workflow_start_time,
            end_time=self.workflow_end_time,
            duration=total_duration,
            message=f"总耗时: {total_duration:.1f}s",
            details={'output_path': output_path}
        ))
    
    def get_current_progress(self) -> Optional[StageProgress]:
        """获取当前进度"""
        if self.current_stage and self.current_stage in self.stages:
            return self.stages[self.current_stage]
        return None
    
    def get_summary(self) -> Dict[str, Any]:
        """获取进度摘要"""
        total_stages = len(self.stages)
        completed = sum(1 for s in self.stages.values() if s.status == "completed")
        failed = sum(1 for s in self.stages.values() if s.status == "failed")
        running = sum(1 for s in self.stages.values() if s.status == "running")
        
        return {
            'session_id': self.session_id,
            'total_stages': total_stages,
            'completed': completed,
            'failed': failed,
            'running': running,
            'current_stage': self.current_stage,
            'progress_percent': (completed / 7 * 100) if total_stages > 0 else 0,
            'stages': {num: stage.to_dict() for num, stage in self.stages.items()}
        }
    
    def format_progress_bar(self, width: int = 40) -> str:
        """格式化进度条"""
        summary = self.get_summary()
        percent = summary['progress_percent']
        filled = int(width * percent / 100)
        bar = "█" * filled + "░" * (width - filled)
        return f"[{bar}] {percent:.1f}%"


# 全局实例
_progress_monitor = None

def get_progress_monitor() -> ProgressMonitor:
    """获取进度监控器实例"""
    global _progress_monitor
    if _progress_monitor is None:
        _progress_monitor = ProgressMonitor()
    return _progress_monitor


# OpenClaw 进度回调示例
def openclaw_progress_callback(progress: StageProgress):
    """OpenClaw 进度回调 - 可用于发送通知"""
    # 这里可以集成 OpenClaw 的通知机制
    if progress.status == "completed":
        logger.info(f"🎯 [OpenClaw] Stage {progress.stage_num} completed: {progress.stage_name}")


# 便捷函数
def log_stage_start(stage_num: int, stage_name: str):
    """记录阶段开始"""
    monitor = get_progress_monitor()
    monitor.start_stage(stage_num, stage_name)


def log_stage_end(stage_num: int, success: bool = True, message: str = "", details: Dict = None):
    """记录阶段结束"""
    monitor = get_progress_monitor()
    monitor.end_stage(stage_num, success, message, details)


def log_workflow_start(topic: str):
    """记录工作流开始"""
    monitor = get_progress_monitor()
    monitor.start_workflow(topic)


def log_workflow_end(success: bool = True, output_path: str = None):
    """记录工作流结束"""
    monitor = get_progress_monitor()
    monitor.end_workflow(success, output_path)
