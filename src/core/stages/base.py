#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Base Workflow Stage
Refined and fully compatible with original WorkflowContext.
"""

from abc import ABC, abstractmethod
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

from ..logger import get_logger, log_stage_start, log_stage_end
from ..openclaw_adapter import create_llm_client
from ..exceptions import handle_exception, StageExecutionError
from ..content_memory import get_content_memory

logger = get_logger(__name__)

@dataclass
class WorkflowContext:
    """Context object passed through all stages"""
    topic: str
    platform: str = 'wechat'
    reference_content: str = ''
    min_length: int = 800
    max_length: int = 3000
    
    # Stage outputs
    date_context: str = ''
    creative_engine: Any = None
    aesthetic_context: str = ''
    draft_content: str = ''
    final_content: str = ''
    title: str = ''
    html_content: str = ''
    visual_evidence: List[str] = field(default_factory=list)
    cover_image: str = '' # [V31] 封面图片路径
    
    # Metadata
    visual_blueprint: Dict[str, Any] = field(default_factory=dict) # [Phase 8] Dynamic Themes
    stage_times: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

class WorkflowStage(ABC):
    """Abstract base class for all workflow stages."""
    
    def __init__(self, name: str, stage_num: int):
        self.name = name
        self.stage_num = stage_num
        self.logger = get_logger(f"stage.{name.lower().replace(' ', '_')}")
        self.memory = get_content_memory()
        self.client = create_llm_client()

    def execute(self, context: WorkflowContext) -> WorkflowContext:
        """Standard execution wrapper with logging and timing."""
        log_stage_start(self.logger, self.name, self.stage_num)
        start_time = time.time()
        
        try:
            context = self._execute_implementation(context)
        except Exception as e:
            self.logger.error(f"❌ [Stage] Error in {self.name}: {e}")
            raise StageExecutionError(str(e), self.name)
            
        duration = time.time() - start_time
        context.stage_times[self.name.lower().replace(' ', '_')] = duration
        log_stage_end(self.logger, self.name, duration)
        return context

    @abstractmethod
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Core logic to be implemented by subclasses."""
        pass
