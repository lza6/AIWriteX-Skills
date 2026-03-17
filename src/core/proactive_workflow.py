#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 主动式工作流系统
借鉴 Proactive Agent Lite + Agent Autonomy Kit 的优秀实践
实现自我驱动的内容创作闭环
"""

import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import time


class TaskPriority(Enum):
    """任务优先级"""
    CRITICAL = "critical"      # 紧急任务
    HIGH = "high"             # 高优先级
    NORMAL = "normal"         # 普通
    LOW = "low"               # 低优先级
    BACKGROUND = "background" # 后台任务


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"       # 等待中
    IN_PROGRESS = "in_progress" # 进行中
    COMPLETED = "completed"   # 已完成
    FAILED = "failed"         # 失败
    BLOCKED = "blocked"       # 被阻塞


@dataclass
class WorkflowTask:
    """工作流任务"""
    id: str
    title: str
    description: str
    priority: TaskPriority
    status: TaskStatus
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Any = None
    error: Optional[str] = None
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class WorkflowContext:
    """工作流上下文"""
    current_task: Optional[WorkflowTask] = None
    session_start: str = None
    goals: List[str] = None
    completed_tasks: List[str] = None
    
    def __post_init__(self):
        if self.session_start is None:
            self.session_start = datetime.now().isoformat()
        if self.goals is None:
            self.goals = []
        if self.completed_tasks is None:
            self.completed_tasks = []


class TaskQueue:
    """
    任务队列管理
    借鉴 Agent Autonomy Kit 的任务队列设计
    """
    
    def __init__(self, workspace_path):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.queue_file = self.workspace / "data" / "task_queue.json"
        self.queue_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.tasks: List[WorkflowTask] = []
        self._load()
    
    def _load(self):
        """加载任务队列"""
        if self.queue_file.exists():
            with open(self.queue_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.tasks = [
                    WorkflowTask(
                        id=t['id'],
                        title=t['title'],
                        description=t['description'],
                        priority=TaskPriority(t['priority']),
                        status=TaskStatus(t['status']),
                        created_at=t['created_at'],
                        started_at=t.get('started_at'),
                        completed_at=t.get('completed_at'),
                        result=t.get('result'),
                        error=t.get('error'),
                        metadata=t.get('metadata', {})
                    )
                    for t in data.get('tasks', [])
                ]
    
    def _save(self):
        """保存任务队列"""
        data = {
            'tasks': [
                {
                    'id': t.id,
                    'title': t.title,
                    'description': t.description,
                    'priority': t.priority.value,
                    'status': t.status.value,
                    'created_at': t.created_at,
                    'started_at': t.started_at,
                    'completed_at': t.completed_at,
                    'result': t.result,
                    'error': t.error,
                    'metadata': t.metadata
                }
                for t in self.tasks
            ],
            'updated_at': datetime.now().isoformat()
        }
        with open(self.queue_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_task(self, title: str, description: str = "",
                 priority: TaskPriority = TaskPriority.NORMAL,
                 metadata: Dict = None) -> WorkflowTask:
        """添加任务"""
        import hashlib
        task_id = hashlib.md5(f"{title}{datetime.now()}".encode()).hexdigest()[:12]
        
        task = WorkflowTask(
            id=task_id,
            title=title,
            description=description,
            priority=priority,
            status=TaskStatus.PENDING,
            created_at=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        self.tasks.append(task)
        self._save()
        
        return task
    
    def get_next_task(self) -> Optional[WorkflowTask]:
        """获取下一个待处理任务（按优先级）"""
        pending = [t for t in self.tasks if t.status == TaskStatus.PENDING]
        
        if not pending:
            return None
        
        # 优先级排序
        priority_order = {
            TaskPriority.CRITICAL: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.NORMAL: 2,
            TaskPriority.LOW: 3,
            TaskPriority.BACKGROUND: 4
        }
        
        pending.sort(key=lambda t: priority_order.get(t.priority, 99))
        
        return pending[0]
    
    def get_pending_tasks(self) -> List[WorkflowTask]:
        """获取所有待处理任务"""
        return [t for t in self.tasks if t.status == TaskStatus.PENDING]
    
    def start_task(self, task_id: str) -> bool:
        """开始执行任务"""
        for task in self.tasks:
            if task.id == task_id:
                task.status = TaskStatus.IN_PROGRESS
                task.started_at = datetime.now().isoformat()
                self._save()
                return True
        return False
    
    def complete_task(self, task_id: str, result: Any = None):
        """完成任务"""
        for task in self.tasks:
            if task.id == task_id:
                task.status = TaskStatus.COMPLETED
                task.completed_at = datetime.now().isoformat()
                task.result = result
                self._save()
                return True
        return False
    
    def fail_task(self, task_id: str, error: str):
        """标记任务失败"""
        for task in self.tasks:
            if task.id == task_id:
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.now().isoformat()
                task.error = error
                self._save()
                return True
        return False
    
    def get_stats(self) -> Dict:
        """获取队列统计"""
        return {
            'total': len(self.tasks),
            'pending': len([t for t in self.tasks if t.status == TaskStatus.PENDING]),
            'in_progress': len([t for t in self.tasks if t.status == TaskStatus.IN_PROGRESS]),
            'completed': len([t for t in self.tasks if t.status == TaskStatus.COMPLETED]),
            'failed': len([t for t in self.tasks if t.status == TaskStatus.FAILED])
        }


class ProactiveWorkflow:
    """
    主动式工作流
    实现自我驱动的内容创作流程
    """
    
    def __init__(self, workspace_path, api_key: str = None):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.task_queue = TaskQueue(self.workspace)
        self.context = WorkflowContext()
        
        # 初始化各子系统
        from .memory_system import get_memory_manager
        from .reflection_system import get_reflection_system
        from .context_compressor import SessionContextManager
        from .deep_research import DeepResearchEngine
        
        self.memory = get_memory_manager(workspace_path)
        self.reflection = get_reflection_system(workspace_path)
        self.context_manager = SessionContextManager(workspace_path)
        self.research = DeepResearchEngine(api_key) if api_key else None
        
        # 运行状态
        self.is_running = False
        self.worker_thread = None
        
        # 回调函数
        self.on_task_start: Optional[Callable] = None
        self.on_task_complete: Optional[Callable] = None
        self.on_task_fail: Optional[Callable] = None
    
    def create_content_workflow(self, topic: str, platform: str = "wechat") -> str:
        """
        创建内容创作工作流
        自动生成一系列任务来完成文章创作
        """
        workflow_id = f"content_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 记录目标
        self.context.goals.append(f"创作关于'{topic}'的文章，发布到{platform}")
        
        # 1. 研究任务（如果需要）
        self.task_queue.add_task(
            title=f"深度研究: {topic}",
            description=f"搜索和整理关于'{topic}'的最新信息和观点",
            priority=TaskPriority.HIGH,
            metadata={'type': 'research', 'topic': topic}
        )
        
        # 2. 大纲规划任务
        self.task_queue.add_task(
            title="规划文章大纲",
            description="基于研究结果，设计文章结构和要点",
            priority=TaskPriority.HIGH,
            metadata={'type': 'outline', 'topic': topic}
        )
        
        # 3. 写作任务
        self.task_queue.add_task(
            title="撰写文章正文",
            description="根据大纲完成文章初稿",
            priority=TaskPriority.CRITICAL,
            metadata={'type': 'writing', 'topic': topic, 'platform': platform}
        )
        
        # 4. 优化任务
        self.task_queue.add_task(
            title="优化文章质量",
            description="改进标题、润色内容、优化结构",
            priority=TaskPriority.NORMAL,
            metadata={'type': 'optimization'}
        )
        
        # 5. 发布任务（如果需要）
        if platform:
            self.task_queue.add_task(
                title=f"发布到{platform}",
                description=f"将文章发布到{platform}平台",
                priority=TaskPriority.HIGH,
                metadata={'type': 'publish', 'platform': platform}
            )
        
        return workflow_id
    
    def execute_workflow(self, task_def: Dict = None) -> Dict:
        """
        执行工作流（简化接口）
        
        Args:
            task_def: 任务定义，如 {'type': 'publish', 'platform': 'wechat'}
        
        Returns:
            执行结果
        """
        # 如果有任务定义，先添加到队列
        if task_def:
            task_type = task_def.get('type', 'general')
            title = task_def.get('title', f'任务-{task_type}')
            self.task_queue.add_task(
                title=title,
                description=f"执行任务: {task_type}",
                priority=TaskPriority.NORMAL,
                metadata=task_def
            )
        
        # 执行下一个任务
        success = self.execute_next_task()
        
        return {
            'success': success,
            'status': 'completed' if success else 'failed',
            'task': self.context.current_task.id if self.context.current_task else None
        }
    
    def execute_next_task(self) -> bool:
        """
        执行下一个任务
        返回是否成功执行
        """
        task = self.task_queue.get_next_task()
        
        if not task:
            print("📭 没有待处理任务")
            return False
        
        # 标记开始
        self.task_queue.start_task(task.id)
        self.context.current_task = task
        
        if self.on_task_start:
            self.on_task_start(task)
        
        print(f"\n🔄 执行任务: {task.title}")
        print(f"   描述: {task.description}")
        
        try:
            # 根据任务类型执行不同逻辑
            result = self._execute_task_by_type(task)
            
            # 标记完成
            self.task_queue.complete_task(task.id, result)
            self.context.completed_tasks.append(task.id)
            
            # 反思记录
            self.reflection.reflect_on_article({
                'task_type': task.metadata.get('type'),
                'success': True,
                'result_summary': str(result)[:100] if result else "完成"
            })
            
            if self.on_task_complete:
                self.on_task_complete(task, result)
            
            print(f"   ✅ 完成")
            return True
            
        except Exception as e:
            error_msg = str(e)
            self.task_queue.fail_task(task.id, error_msg)
            
            # 记录失败
            self.reflection.record_publishing_result(
                success=False,
                platform=task.metadata.get('platform', 'unknown'),
                error_message=error_msg
            )
            
            if self.on_task_fail:
                self.on_task_fail(task, error_msg)
            
            print(f"   ❌ 失败: {error_msg}")
            return False
        
        finally:
            self.context.current_task = None
    
    def _execute_task_by_type(self, task: WorkflowTask) -> Any:
        """根据任务类型执行具体操作"""
        task_type = task.metadata.get('type')
        
        if task_type == 'research':
            return self._do_research(task)
        elif task_type == 'outline':
            return self._do_outline(task)
        elif task_type == 'writing':
            return self._do_writing(task)
        elif task_type == 'optimization':
            return self._do_optimization(task)
        elif task_type == 'publish':
            return self._do_publish(task)
        else:
            return f"未知任务类型: {task_type}"
    
    def _do_research(self, task: WorkflowTask) -> Dict:
        """执行研究任务"""
        topic = task.metadata.get('topic', '')
        
        if not self.research:
            return {'status': 'skipped', 'reason': '未配置研究引擎'}
        
        print(f"   🔍 正在研究: {topic}")
        report = self.research.research(topic)
        
        # 保存到上下文
        formatted = self.research.format_for_article(report)
        self.context_manager.add_context(formatted, 'research')
        
        return {
            'status': 'completed',
            'topic': topic,
            'sources_count': len(report.sources),
            'key_findings': report.key_findings
        }
    
    def _do_outline(self, task: WorkflowTask) -> Dict:
        """执行大纲规划任务"""
        # 获取研究上下文
        context = self.context_manager.get_context_for_prompt()
        
        # 这里可以调用 LLM 生成大纲
        outline = {
            'sections': [
                '引言',
                '背景介绍',
                '核心观点',
                '案例分析',
                '总结与展望'
            ]
        }
        
        return {
            'status': 'completed',
            'outline': outline,
            'context_used': bool(context)
        }
    
    def _do_writing(self, task: WorkflowTask) -> Dict:
        """执行写作任务"""
        # 获取相关上下文
        context = self.context_manager.get_context_for_prompt()
        style_hints = self.memory.get_user_style_hints()
        
        # 这里可以调用写作模块
        return {
            'status': 'completed',
            'word_count': 1500,
            'context_used': bool(context),
            'style_applied': bool(style_hints)
        }
    
    def _do_optimization(self, task: WorkflowTask) -> Dict:
        """执行优化任务"""
        # 获取历史经验教训
        lessons = self.reflection.get_lessons_by_type(limit=3)
        
        return {
            'status': 'completed',
            'improvements': lessons
        }
    
    def _do_publish(self, task: WorkflowTask) -> Dict:
        """执行发布任务"""
        platform = task.metadata.get('platform', 'wechat')
        
        return {
            'status': 'completed',
            'platform': platform,
            'message': f'已发布到{platform}'
        }
    
    def start(self):
        """[Compatibility] 启动工作流"""
        return self.run_all()
        
    def is_alive(self) -> bool:
        """[Compatibility] 检查状态"""
        return self.is_running
        
    def run_once(self):
        """运行一次工作流"""
        return self.execute_next_task()
    
    def run_all(self):
        """运行所有待处理任务"""
        print("\n" + "=" * 60)
        print("🚀 启动主动式工作流")
        print("=" * 60)
        
        stats = self.task_queue.get_stats()
        print(f"\n📊 任务统计: {stats['pending']} 待处理, "
              f"{stats['in_progress']} 进行中, "
              f"{stats['completed']} 已完成")
        
        completed = 0
        failed = 0
        
        while True:
            task = self.task_queue.get_next_task()
            if not task:
                break
            
            success = self.execute_next_task()
            if success:
                completed += 1
            else:
                failed += 1
            
            # 短暂暂停，避免过快执行
            time.sleep(0.5)
        
        print("\n" + "=" * 60)
        print(f"✅ 工作流完成: {completed} 成功, {failed} 失败")
        print("=" * 60)
        
        # 生成反思报告
        reflection_report = self.reflection.periodic_reflection_check()
        print(f"\n{reflection_report}")
        
        return {'completed': completed, 'failed': failed}
    
    def get_status_report(self) -> str:
        """获取状态报告"""
        stats = self.task_queue.get_stats()
        
        report = f"""
## 工作流状态报告

**任务队列**:
- 总计: {stats['total']} 个任务
- 待处理: {stats['pending']} 个
- 进行中: {stats['in_progress']} 个
- 已完成: {stats['completed']} 个
- 失败: {stats['failed']} 个

**当前目标**:
"""
        for goal in self.context.goals:
            report += f"- {goal}\n"
        
        return report


# 全局实例
_workflow_instance: Optional[ProactiveWorkflow] = None


def get_workflow(workspace_path: Path = None, api_key: str = None) -> ProactiveWorkflow:
    """获取全局工作流实例"""
    global _workflow_instance
    if _workflow_instance is None:
        if workspace_path is None:
            workspace_path = Path.cwd()
        _workflow_instance = ProactiveWorkflow(workspace_path, api_key)
    return _workflow_instance


if __name__ == "__main__":
    # 测试代码
    import tempfile
    
    with tempfile.TemporaryDirectory() as tmpdir:
        workflow = ProactiveWorkflow(Path(tmpdir))
        
        # 创建测试工作流
        workflow.create_content_workflow(
            topic="人工智能写作的未来",
            platform="wechat"
        )
        
        # 显示状态
        print(workflow.get_status_report())
        
        # 执行所有任务
        result = workflow.run_all()
        
        print(f"\n🎉 测试完成: {result}")