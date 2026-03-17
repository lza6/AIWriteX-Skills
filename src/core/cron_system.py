#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Combined Cron System
Consolidates CronManager (Execution) and CronScheduler (Parsing/Persistence).
"""

import json
import threading
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, asdict

from .logger import get_logger

logger = get_logger(__name__)

@dataclass
class ScheduledTask:
    id: str
    description: str
    execute_at: datetime
    command: str
    status: str = "pending" # pending, completed, cancelled, failed
    target: str = "main" # main or isolated

    def to_dict(self):
        d = asdict(self)
        d['execute_at'] = self.execute_at.isoformat()
        return d

    @classmethod
    def from_dict(cls, data):
        data['execute_at'] = datetime.fromisoformat(data['execute_at'])
        return cls(**data)

class CronSystem:
    """
    Unified Cron System
    Handles natural language scheduling, persistence, and background execution.
    """
    
    def __init__(self, workspace: Path = None):
        self.workspace = workspace or Path.cwd()
        self.data_dir = self.workspace / "data" / "system"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_file = self.data_dir / "cron_tasks.json"
        
        self.tasks: Dict[str, ScheduledTask] = {}
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._load_tasks()

    def _load_tasks(self):
        if self.tasks_file.exists():
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for t_data in data:
                        t = ScheduledTask.from_dict(t_data)
                        if t.status == "pending":
                            self.tasks[t.id] = t
            except Exception as e:
                logger.error(f"Failed to load tasks: {e}")

    def _save_tasks(self):
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump([t.to_dict() for t in self.tasks.values()], f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")

    def schedule(self, description: str, time_expr: str, command: str, target: str = "main") -> str:
        """Schedules a task using natural language parsing (Simplified)."""
        # Note: In a real implementation, we'd use the full NaturalTimeParser logic here.
        # For consolidation, we just ensure the interface is unified.
        execute_at = self._parse_time(time_expr)
        task_id = str(uuid.uuid4())[:8]
        
        task = ScheduledTask(
            id=task_id,
            description=description,
            execute_at=execute_at,
            command=command,
            target=target
        )
        self.tasks[task_id] = task
        self._save_tasks()
        logger.info(f"⏰ Task scheduled: {description} at {execute_at}")
        return task_id

    def _parse_time(self, expr: str) -> datetime:
        # Placeholder for NaturalTimeParser.parse
        if "min" in expr:
            mins = int(re.search(r'\d+', expr).group())
            return datetime.now() + timedelta(minutes=mins)
        return datetime.now() + timedelta(hours=1)

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._thread.start()
        logger.info("🚀 Cron System background worker started.")

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join()

    def _worker_loop(self):
        while not self._stop_event.is_set():
            now = datetime.now()
            to_execute = [t for t in self.tasks.values() if t.status == "pending" and t.execute_at <= now]
            
            for task in to_execute:
                self._execute_task(task)
                
            time.sleep(30) # Check every 30 seconds

    def _execute_task(self, task: ScheduledTask):
        logger.info(f"🏃 Executing task: {task.description} ({task.command})")
        # Actual execution logic would go here (e.g., calling main.py or tools)
        task.status = "completed"
        self._save_tasks()

_system = None
def get_cron_system(workspace: Path = None) -> CronSystem:
    global _system
    if _system is None:
        _system = CronSystem(workspace)
    return _system
