#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 - 任务代理 (Task Broker)
连接 Cron 调度器与 Workflow 引擎，处理背景任务分发。
"""

import threading
from typing import Dict, Any, Optional
from .logger import get_logger
from .workflow import SevenStageWorkflow
from .task_queue import WritingTask, TaskStatus, get_task_queue
from .budget_manager import get_budget_manager

logger = get_logger(__name__)

class TaskBroker:
    """
    任务代理
    负责将队列中的任务分配给各个工作流实例，并管理并发。
    """
    
    def __init__(self):
        self.queue = get_task_queue()
        self.budget = get_budget_manager()
        self.logger = logger
        self._active_threads = []

    def process_background_task(self, task: WritingTask) -> bool:
        """
        处理单条后台写作任务
        由 CronManager 或 CLI 触发
        """
        if not self.budget.check_budget():
            self.logger.error(f"❌ 预算不足，跳过任务: {task.id}")
            self.queue.update_task_status(task.id, TaskStatus.BLOCKED, error_message="Budget limits reached")
            return False

        self.logger.info(f"🚀 [Broker] 开始处理任务 [{task.id}]: {task.topic}")
        
        try:
            workflow = SevenStageWorkflow()
            result = workflow.execute(
                topic=task.topic,
                platform=task.platform,
                min_length=task.min_length,
                max_length=task.max_length
            )
            
            if result.get('success', False):
                self.logger.info(f"✅ [Broker] 任务 [{task.id}] 处理成功")
                self.queue.update_task_status(task.id, TaskStatus.COMPLETED)
                # 记录 Token 使用 (假设从 result 或 context 获取，此处先占位)
                # usage = result.get('usage', {'p': 0, 'c': 0})
                # self.budget.record_usage(usage['p'], usage['c'])
                return True
            else:
                error = result.get('error', 'Unknown workflow error')
                self.logger.error(f"❌ [Broker] 任务 [{task.id}] 失败: {error}")
                self.queue.update_task_status(task.id, TaskStatus.FAILED, error_message=error)
                return False
                
        except Exception as e:
            self.logger.error(f"❌ [Broker] 处理任务失败 (异常): {e}")
            self.queue.update_task_status(task.id, TaskStatus.FAILED, error_message=str(e))
            return False

    def run_async(self, task: WritingTask):
        """异步执行任务"""
        thread = threading.Thread(target=self.process_background_task, args=(task,), daemon=True)
        thread.start()
        self._active_threads.append(thread)
        # 清理已结束的线程
        self._active_threads = [t for t in self._active_threads if t.is_alive()]

# 全局实例
_broker = None

def get_task_broker() -> TaskBroker:
    global _broker
    if _broker is None:
        _broker = TaskBroker()
    return _broker
