#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 批量创作任务队列系统
支持批量生成、定时创作、任务调度

灵感来源：agent-autonomy-kit + ping-me + cron-mastery + capability-evolver
"""

import os
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict, field
from enum import Enum
from threading import Thread, Lock
import uuid

from .logger import get_logger

logger = get_logger(__name__)


class TaskStatus(Enum):
    """任务状态"""
    READY = "ready"           # 等待执行
    IN_PROGRESS = "in_progress"  # 执行中
    COMPLETED = "completed"   # 已完成
    FAILED = "failed"         # 失败
    BLOCKED = "blocked"       # 被阻塞
    PENDING_DEPENDENCY = "pending_dependency"  # 等待依赖


class TaskPriority(Enum):
    """任务优先级"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5


@dataclass
class RetryConfig:
    """重试配置"""
    max_retries: int = 3
    initial_delay: int = 60  # 初始延迟（秒）
    max_delay: int = 3600    # 最大延迟（秒）
    backoff_factor: float = 2.0  # 退避因子
    
    def get_delay(self, attempt: int) -> int:
        """计算重试延迟"""
        delay = self.initial_delay * (self.backoff_factor ** attempt)
        return min(delay, self.max_delay)


@dataclass
class WritingTask:
    """写作任务"""
    id: str
    topic: str
    platform: str
    min_length: int
    max_length: int
    status: str
    priority: int  # 1-5, 5最高
    created_at: str
    scheduled_at: Optional[str] = None
    completed_at: Optional[str] = None
    output_path: Optional[str] = None
    error_message: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    # [V34] 新增：增强字段
    dependencies: List[str] = field(default_factory=list)  # 任务依赖ID列表
    retry_config: Optional[Dict] = None  # 重试配置
    progress: int = 0  # 进度 (0-100)
    metadata: Dict[str, Any] = field(default_factory=dict)  # 扩展元数据
    cron_schedule: Optional[str] = None  # Cron 表达式（定时任务）
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.dependencies is None:
            self.dependencies = []
        if self.metadata is None:
            self.metadata = {}
    
    def get(self, key: str, default=None):
        """字典式访问 (兼容接口)"""
        return getattr(self, key, default)
    
    def __getitem__(self, key: str):
        """字典式访问支持"""
        return getattr(self, key)


class WritingTaskQueue:
    """
    写作任务队列管理器
    """
    
    def __init__(self, queue_dir: Optional[str] = None):
        if queue_dir is None:
            queue_dir = os.environ.get("AIWRITE_QUEUE_DIR", "data/queue")
        
        self.queue_dir = Path(queue_dir)
        self.queue_file = self.queue_dir / "tasks.json"
        self.md_queue_file = Path("tasks/QUEUE.md")
        self.archive_dir = self.queue_dir / "archive"
        
        # 初始化目录
        self.queue_dir.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(exist_ok=True)
        
        # 任务存储
        self.tasks: Dict[str, WritingTask] = {}
        self._lock = Lock()
        
        # 加载已有任务
        self._load_tasks()
        self._sync_md_queue()
        
        # 后台调度线程
        self._scheduler_thread: Optional[Thread] = None
        self._running = False
        
        logger.info(f"✅ 任务队列初始化完成: {queue_dir}")
    
    def _load_tasks(self):
        """从文件加载任务"""
        if self.queue_file.exists():
            try:
                with open(self.queue_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for task_id, task_data in data.items():
                        self.tasks[task_id] = WritingTask(**task_data)
                logger.info(f"📂 已加载 {len(self.tasks)} 个任务")
            except Exception as e:
                logger.error(f"❌ 加载任务失败: {e}")
    
    def _save_tasks(self):
        """保存任务到文件"""
        with self._lock:
            try:
                data = {task_id: asdict(task) for task_id, task in self.tasks.items()}
                with open(self.queue_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception as e:
                logger.error(f"❌ 保存任务失败: {e}")
    
    def add_task(self, topic: str, platform: str = "wechat",
                 min_length: int = 800, max_length: int = 3000,
                 priority: int = 3, scheduled_at: Optional[str] = None,
                 tags: List[str] = None) -> str:
        """添加写作任务"""
        task_id = str(uuid.uuid4())[:8]
        
        task = WritingTask(
            id=task_id,
            topic=topic,
            platform=platform,
            min_length=min_length,
            max_length=max_length,
            status=TaskStatus.READY.value,
            priority=priority,
            created_at=datetime.now().isoformat(),
            scheduled_at=scheduled_at,
            tags=tags or []
        )
        
        with self._lock:
            self.tasks[task_id] = task
        
        self._save_tasks()
        logger.info(f"✅ 任务已添加 [{task_id}]: {topic[:30]}...")
        return task_id

    def update_task_status(self, task_id: str, status: TaskStatus,
                          output_path: str = None, error_message: str = None):
        """更新任务状态"""
        with self._lock:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                task.status = status.value
                
                if output_path:
                    task.output_path = output_path
                if error_message:
                    task.error_message = error_message
                
                if status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
                    task.completed_at = datetime.now().isoformat()
                
                self._save_tasks()
                self._update_md_task_status(task.topic, status)
                logger.info(f"🔄 任务 [{task_id}] 状态更新为 {status.value}")

    def get_ready_tasks(self, limit: int = None) -> List[WritingTask]:
        """获取待执行的任务"""
        ready_tasks = [
            task for task in self.tasks.values()
            if task.status == TaskStatus.READY.value
            and (task.scheduled_at is None or task.scheduled_at <= datetime.now().isoformat())
        ]
        # 安全排序：确保 priority 是整数
        def get_sort_key(task):
            priority = task.priority
            if isinstance(priority, str):
                priority_map = {'high': 3, 'medium': 2, 'low': 1}
                priority = priority_map.get(priority.lower(), 2)
            try:
                return (-int(priority), task.created_at)
            except (ValueError, TypeError):
                return (0, task.created_at)
        
        ready_tasks.sort(key=get_sort_key)
        if limit:
            return ready_tasks[:limit]
        return ready_tasks

    def _sync_md_queue(self):
        """[V31] 同步 Markdown 队列文件到 JSON 内存"""
        if not self.md_queue_file.exists():
            return
            
        try:
            content = self.md_queue_file.read_text(encoding='utf-8')
            lines = content.split('\n')
            new_tasks_added = 0
            
            for line in lines:
                if line.startswith("- [ ] "):
                    parts = line[6:].split('|')
                    topic = parts[0].strip()
                    platform = "wechat"
                    priority = 3
                    
                    if len(parts) > 1:
                        platform = parts[1].strip()
                    if len(parts) > 2:
                        p_part = parts[2].strip().lower()
                        if "high" in p_part: priority = 5
                        elif "low" in p_part: priority = 1
                    
                    exists = any(t.topic == topic and t.status == TaskStatus.READY.value for t in self.tasks.values())
                    if not exists:
                        self.add_task(topic, platform, priority=priority)
                        new_tasks_added += 1
            
            if new_tasks_added > 0:
                logger.info(f"✨ [Markdown Sync] 从 QUEUE.md 导入了 {new_tasks_added} 个新任务")
        except Exception as e:
            logger.error(f"❌ [Markdown Sync] 解析失败: {e}")

    def _update_md_task_status(self, topic: str, status: TaskStatus):
        """[V31] 更新 Markdown 队列中的任务状态"""
        if not self.md_queue_file.exists():
            return
            
        try:
            content = self.md_queue_file.read_text(encoding='utf-8')
            new_status_char = "x" if status == TaskStatus.COMPLETED else ("!" if status == TaskStatus.FAILED else " ")
            
            lines = content.split('\n')
            new_lines = []
            updated = False
            for line in lines:
                if "- [ ]" in line and topic in line:
                    new_line = line.replace("- [ ]", f"- [{new_status_char}]")
                    new_lines.append(new_line)
                    updated = True
                else:
                    new_lines.append(line)
            
            if updated:
                self.md_queue_file.write_text('\n'.join(new_lines), encoding='utf-8')
                logger.info(f"📝 [Markdown Sync] 已更新 QUEUE.md 中的任务状态: {topic} -> {new_status_char}")
        except Exception as e:
            logger.error(f"❌ [Markdown Sync] 更新失败: {e}")

    def get_task(self, task_id: str): return self.tasks.get(task_id)
    def cancel_task(self, task_id: str): 
        with self._lock:
            if task_id in self.tasks:
                del self.tasks[task_id]
                self._save_tasks()
                return True
        return False
    def get_all_tasks(self): return list(self.tasks.values())
    
    def list_tasks(self, status=None):
        """列出任务 (兼容接口)"""
        tasks = self.get_all_tasks()
        if status:
            return [t for t in tasks if t.status == status]
        return tasks
    
    def log_heartbeat(self):
        """记录心跳 (兼容接口)"""
        pass  # No-op for compatibility
    def get_statistics(self):
        stats = {"total": len(self.tasks), "ready": 0, "completed": 0, "failed": 0, "in_progress": 0}
        for t in self.tasks.values():
            if t.status in stats: stats[t.status] += 1
        return stats
    def retry_failed(self):
        count = 0
        for t in self.tasks.values():
            if t.status == TaskStatus.FAILED.value:
                t.status = TaskStatus.READY.value
                count += 1
        if count > 0: self._save_tasks()
        return count

# 全局任务队列实例
_task_queue = None

# 别名，保持向后兼容
TaskQueue = WritingTaskQueue


class TaskScheduler:
    """
    [V34] 任务调度器 - 支持定时任务和依赖管理
    灵感来源：cron-mastery + capability-evolver
    """
    
    def __init__(self, task_queue: WritingTaskQueue):
        self.task_queue = task_queue
        self._scheduler_thread: Optional[Thread] = None
        self._running = False
        self._check_interval = 60  # 每60秒检查一次
    
    def start(self):
        """启动调度器"""
        if self._running:
            return
        self._running = True
        self._scheduler_thread = Thread(target=self._run_scheduler, daemon=True)
        self._scheduler_thread.start()
        logger.info("🚀 任务调度器已启动")
    
    def stop(self):
        """停止调度器"""
        self._running = False
        if self._scheduler_thread:
            self._scheduler_thread.join(timeout=5)
        logger.info("🛑 任务调度器已停止")
    
    def _run_scheduler(self):
        """调度器主循环"""
        while self._running:
            try:
                self._check_pending_tasks()
                self._check_dependencies()
                self._check_scheduled_tasks()
            except Exception as e:
                logger.error(f"❌ 调度器错误: {e}")
            time.sleep(self._check_interval)
    
    def _check_pending_tasks(self):
        """检查待执行任务"""
        for task in self.task_queue.get_ready_tasks():
            if task.status == TaskStatus.READY.value:
                logger.info(f"📋 任务就绪: [{task.id}] {task.topic[:30]}...")
    
    def _check_dependencies(self):
        """检查任务依赖 - 引用 capability-evolver 的依赖管理"""
        for task in self.task_queue.tasks.values():
            if task.status == TaskStatus.PENDING_DEPENDENCY.value:
                if self._are_dependencies_met(task):
                    task.status = TaskStatus.READY.value
                    self.task_queue._save_tasks()
                    logger.info(f"✅ 依赖已满足: [{task.id}] {task.topic[:30]}...")
    
    def _are_dependencies_met(self, task: WritingTask) -> bool:
        """检查任务依赖是否全部满足"""
        for dep_id in task.dependencies:
            dep_task = self.task_queue.get_task(dep_id)
            if dep_task is None or dep_task.status != TaskStatus.COMPLETED.value:
                return False
        return True
    
    def _check_scheduled_tasks(self):
        """检查定时任务 - 参考 cron-mastery 的精确调度"""
        now = datetime.now()
        for task in self.task_queue.tasks.values():
            if task.scheduled_at:
                try:
                    scheduled_time = datetime.fromisoformat(task.scheduled_at.replace('Z', '+00:00'))
                    if now >= scheduled_time and task.status == TaskStatus.READY.value:
                        logger.info(f"⏰ 定时任务触发: [{task.id}] {task.topic[:30]}...")
                except Exception as e:
                    logger.warning(f"⚠️ 解析定时任务失败 [{task.id}]: {e}")
    
    def add_task_with_dependencies(
        self, 
        topic: str, 
        dependencies: List[str],
        platform: str = "wechat",
        min_length: int = 800, 
        max_length: int = 3000,
        priority: int = 3,
        scheduled_at: Optional[str] = None,
        tags: List[str] = None
    ) -> str:
        """
        添加带依赖的任务
        
        依赖任务全部完成后，此任务才会变为 READY 状态
        """
        task_id = self.task_queue.add_task(
            topic=topic,
            platform=platform,
            min_length=min_length,
            max_length=max_length,
            priority=priority,
            scheduled_at=scheduled_at,
            tags=tags
        )
        
        # 更新依赖
        task = self.task_queue.get_task(task_id)
        if task:
            task.dependencies = dependencies
            # 检查依赖是否满足
            if not self._are_dependencies_met(task):
                task.status = TaskStatus.PENDING_DEPENDENCY.value
            self.task_queue._save_tasks()
        
        return task_id
    
    def schedule_recurring(
        self,
        topic: str,
        cron_expr: str,
        platform: str = "wechat",
        min_length: int = 800,
        max_length: int = 3000,
        tags: List[str] = None
    ) -> str:
        """
        添加周期性任务 (Cron 表达式)
        
        参考 cron-mastery 的精确调度模式
        支持的 Cron 表达式格式:
        - "0 * * *" : 每小时
        - "0 9 * * *" : 每天早上9点
        - "0 9 * * 1" : 每周一早上9点
        """
        task_id = self.task_queue.add_task(
            topic=topic,
            platform=platform,
            min_length=min_length,
            max_length=max_length,
            priority=3,
            tags=tags
        )
        
        task = self.task_queue.get_task(task_id)
        if task:
            task.cron_schedule = cron_expr
            self.task_queue._save_tasks()
            logger.info(f"🔄 周期性任务已创建: [{task_id}] {topic[:30]}... (cron: {cron_expr})")
        
        return task_id


def get_task_queue() -> WritingTaskQueue:
    """获取全局任务队列实例"""
    global _task_queue
    if _task_queue is None:
        _task_queue = WritingTaskQueue()
    return _task_queue


def get_scheduler() -> TaskScheduler:
    """获取全局任务调度器实例"""
    global _task_queue
    if _task_queue is None:
        _task_queue = WritingTaskQueue()
    return TaskScheduler(_task_queue)
