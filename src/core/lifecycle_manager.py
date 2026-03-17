#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Lifecycle Manager - 生命周期管理器
灵感来源: capability-evolver/src/ops/ + agent-autonomy-kit

管理技能的完整生命周期:
- 启动/停止控制
- 健康检查
- 自动恢复
- 状态监控
"""

import os
import json
import signal
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import time

from .logger import get_logger
from .health_monitor import get_health_monitor, HealthStatus
from .self_reflection import get_reflection_system, ReflectionStatus

logger = get_logger(__name__)


class LifecycleState(Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    MAINTENANCE = "maintenance"


@dataclass
class LifecycleConfig:
    """生命周期配置"""
    auto_restart: bool = True
    max_restarts: int = 3
    health_check_interval: int = 60  # seconds
    reflection_interval: int = 3600  # seconds (1 hour)
    cleanup_interval: int = 86400    # seconds (1 day)
    enable_proactive: bool = True


@dataclass
class SystemStatus:
    """系统状态报告"""
    state: str
    uptime: float  # seconds
    pid: int
    version: str
    health_score: float
    reflection_status: str
    pending_tasks: int
    memory_usage_mb: float
    last_error: Optional[str] = None


class LifecycleManager:
    """
    生命周期管理器
    
    功能:
    1. 启动/停止技能服务
    2. 定期健康检查
    3. 自动重启恢复
    4. 资源监控
    """
    
    VERSION = "31.5.0"
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path or os.getcwd())
        self.data_dir = self.base_path / "data" / "lifecycle"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # 状态文件
        self.state_file = self.data_dir / "lifecycle_state.json"
        self.pid_file = self.data_dir / "aiwritex.pid"
        
        # 配置
        self.config = self._load_config()
        
        # 子系统
        self.health = get_health_monitor(base_path)
        self.reflection = get_reflection_system(base_path)
        
        # 运行时状态
        self._state = LifecycleState.STOPPED
        self._start_time: Optional[datetime] = None
        self._restart_count = 0
        self._running = False
        self._threads: List[threading.Thread] = []
        
        # 回调函数
        self._on_health_check: Optional[Callable] = None
        self._on_reflection: Optional[Callable] = None
        
        logger.info(f"🔄 LifecycleManager initialized (v{self.VERSION})")
    
    def start(self) -> bool:
        """启动生命周期管理"""
        if self._state == LifecycleState.RUNNING:
            logger.warning("Lifecycle already running")
            return True
        
        logger.info("🚀 Starting AIWriteX lifecycle management...")
        self._state = LifecycleState.STARTING
        
        # 保存 PID
        self._save_pid()
        
        # 记录启动时间
        self._start_time = datetime.now()
        self._save_state({
            'state': 'running',
            'start_time': self._start_time.isoformat(),
            'version': self.VERSION
        })
        
        # 启动后台线程
        self._running = True
        self._state = LifecycleState.RUNNING
        
        # 健康检查线程
        if self.config.health_check_interval > 0:
            t = threading.Thread(target=self._health_check_loop, daemon=True)
            t.start()
            self._threads.append(t)
        
        # 反思检查线程
        if self.config.reflection_interval > 0:
            t = threading.Thread(target=self._reflection_loop, daemon=True)
            t.start()
            self._threads.append(t)
        
        # 清理线程
        if self.config.cleanup_interval > 0:
            t = threading.Thread(target=self._cleanup_loop, daemon=True)
            t.start()
            self._threads.append(t)
        
        logger.info(f"✅ AIWriteX lifecycle started (PID: {os.getpid()})")
        return True
    
    def stop(self, graceful: bool = True) -> bool:
        """停止生命周期管理"""
        logger.info("🛑 Stopping AIWriteX lifecycle management...")
        
        self._running = False
        self._state = LifecycleState.STOPPED
        
        # 保存状态
        self._save_state({
            'state': 'stopped',
            'stop_time': datetime.now().isoformat()
        })
        
        # 清理 PID 文件
        if self.pid_file.exists():
            self.pid_file.unlink()
        
        logger.info("✅ AIWriteX lifecycle stopped")
        return True
    
    def status(self) -> SystemStatus:
        """获取当前系统状态"""
        uptime = 0.0
        if self._start_time:
            uptime = (datetime.now() - self._start_time).total_seconds()
        
        # 获取健康评分
        try:
            report = self.health.generate_report()
            health_score = report.overall_score
        except:
            health_score = 0.0
        
        # 获取反思状态
        try:
            check = self.reflection.check()
            reflection_status = check.status.value
        except:
            reflection_status = "unknown"
        
        # 获取内存使用 (简化实现)
        try:
            import psutil
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
        except:
            memory_mb = 0.0
        
        # 获取待处理任务数
        pending_tasks = 0
        queue_file = self.base_path / "tasks" / "QUEUE.json"
        if queue_file.exists():
            try:
                with open(queue_file, 'r', encoding='utf-8') as f:
                    queue = json.load(f)
                    pending_tasks = len(queue.get('ready', []))
            except:
                pass
        
        return SystemStatus(
            state=self._state.value,
            uptime=uptime,
            pid=os.getpid(),
            version=self.VERSION,
            health_score=health_score,
            reflection_status=reflection_status,
            pending_tasks=pending_tasks,
            memory_usage_mb=memory_mb
        )
    
    def check(self) -> Dict[str, Any]:
        """执行全面健康检查"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'status': 'ok',
            'checks': []
        }
        
        # 1. 检查进程状态
        if self._state != LifecycleState.RUNNING:
            results['checks'].append({
                'name': 'process',
                'status': 'error',
                'message': f'System is not running (state: {self._state.value})'
            })
            results['status'] = 'error'
        else:
            results['checks'].append({
                'name': 'process',
                'status': 'ok',
                'message': 'System is running'
            })
        
        # 2. 检查健康监控
        try:
            report = self.health.generate_report()
            if report.status == HealthStatus.healthy:
                results['checks'].append({
                    'name': 'health',
                    'status': 'ok',
                    'score': report.overall_score
                })
            else:
                results['checks'].append({
                    'name': 'health',
                    'status': 'warning',
                    'score': report.overall_score,
                    'message': f'Health status: {report.status.value}'
                })
        except Exception as e:
            results['checks'].append({
                'name': 'health',
                'status': 'error',
                'message': str(e)
            })
        
        # 3. 检查反思系统
        try:
            check = self.reflection.check()
            if check.status == ReflectionStatus.OK:
                results['checks'].append({
                    'name': 'reflection',
                    'status': 'ok',
                    'message': check.message
                })
            else:
                results['checks'].append({
                    'name': 'reflection',
                    'status': 'warning',
                    'message': check.message
                })
        except Exception as e:
            results['checks'].append({
                'name': 'reflection',
                'status': 'error',
                'message': str(e)
            })
        
        # 确定总体状态
        if any(c['status'] == 'error' for c in results['checks']):
            results['status'] = 'error'
        elif any(c['status'] == 'warning' for c in results['checks']):
            results['status'] = 'warning'
        
        return results
    
    def _health_check_loop(self):
        """健康检查循环线程"""
        logger.info(f"🏥 Health check loop started (interval: {self.config.health_check_interval}s)")
        
        while self._running:
            try:
                time.sleep(self.config.health_check_interval)
                
                if not self._running:
                    break
                
                # 执行健康检查
                report = self.health.generate_report()
                
                if report.status == HealthStatus.critical:
                    logger.error(f"🚨 Critical health status: {report.overall_score}")
                    if self._on_health_check:
                        self._on_health_check(report)
                
            except Exception as e:
                logger.error(f"Error in health check loop: {e}")
    
    def _reflection_loop(self):
        """反思检查循环线程"""
        logger.info(f"🪞 Reflection loop started (interval: {self.config.reflection_interval}s)")
        
        while self._running:
            try:
                time.sleep(self.config.reflection_interval)
                
                if not self._running:
                    break
                
                # 检查是否需要反思
                check = self.reflection.check()
                
                if check.status != ReflectionStatus.OK:
                    logger.warning(f"🪞 Reflection needed: {check.message}")
                    if self._on_reflection:
                        self._on_reflection(check)
                
            except Exception as e:
                logger.error(f"Error in reflection loop: {e}")
    
    def _cleanup_loop(self):
        """清理循环线程"""
        logger.info(f"🧹 Cleanup loop started (interval: {self.config.cleanup_interval}s)")
        
        while self._running:
            try:
                time.sleep(self.config.cleanup_interval)
                
                if not self._running:
                    break
                
                # 执行清理
                from .tiered_memory import get_tiered_memory
                memory = get_tiered_memory(str(self.base_path))
                memory.cleanup_old_memories(days=30)
                
                logger.info("🧹 Cleanup completed")
                
            except Exception as e:
                logger.error(f"Error in cleanup loop: {e}")
    
    def _load_config(self) -> LifecycleConfig:
        """加载配置"""
        config_file = self.base_path / "config.yaml"
        if config_file.exists():
            try:
                import yaml
                with open(config_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    if data and 'lifecycle' in data:
                        return LifecycleConfig(**data['lifecycle'])
            except Exception as e:
                logger.warning(f"Failed to load lifecycle config: {e}")
        
        return LifecycleConfig()
    
    def _save_state(self, state: Dict[str, Any]):
        """保存状态文件"""
        existing = self._load_state()
        existing.update(state)
        existing['updated_at'] = datetime.now().isoformat()
        
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
    
    def _load_state(self) -> Dict[str, Any]:
        """加载状态文件"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Failed to load lifecycle state: {e}")
        return {}
    
    def _save_pid(self):
        """保存 PID 文件"""
        with open(self.pid_file, 'w', encoding='utf-8') as f:
            f.write(str(os.getpid()))
    
    def set_callbacks(self, on_health_check: Callable = None, on_reflection: Callable = None):
        """设置回调函数"""
        self._on_health_check = on_health_check
        self._on_reflection = on_reflection


# Singleton instance
_lifecycle_manager: Optional[LifecycleManager] = None


def get_lifecycle_manager(base_path: str = None) -> LifecycleManager:
    """获取 LifecycleManager 单例"""
    global _lifecycle_manager
    if _lifecycle_manager is None:
        _lifecycle_manager = LifecycleManager(base_path)
    return _lifecycle_manager
