#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 1: Logic Deep Dive
"""

import time
from datetime import datetime
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..config import get_config
from ..learning_engine import get_learning_engine
from ..deep_research import DeepResearchEngine
from ..exceptions import handle_exception

class InitStage(WorkflowStage):
    """Stage 1: Logic Deep Dive & Task Decomposition"""
    
    def __init__(self):
        super().__init__("Logic Deep Dive", 1)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute initialization stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            context=f"Topic: {context.topic} | Platform: {context.platform}",
            actions=["Time-Anchor Injection", "Memory Recall", "Reference Analysis"]
        )
        
        start_time = time.time()
        
        from ..prompts import get_prompt
        
        # 1. Time-Anchor Injection (Zero Time-Hallucination)
        current_date_str = datetime.now().strftime('%Y年%m月%d日 %H:%M')
        context.date_context = get_prompt(
            "init", "time_anchor",
            current_date_str=current_date_str
        )
        
        self.logger.info(f"🕐 时间锚点已注入: {current_date_str}")
        
        # 2. Get Memory Enhancement (Autonomous Learning)
        learning_engine = get_learning_engine()
        memory_context = learning_engine.get_context_enhancement(context.topic, context.platform)
        
        # [V31] Fetch related entity facts
        entity_facts = []
        related_entities = self.memory.search_entities(context.topic)
        if related_entities:
            entity_facts.append("【相关实体背景（已学习）】：")
            for e in related_entities[:3]:
                entity_facts.append(f"  - {e['name']} ({e['type']}): {e['description']}")
        
        if memory_context or entity_facts:
            self.logger.info("🧠 注入历史创作记忆与实体背景增强...")
            injection = "\n【记忆注入（来自历史自学习）】:\n" + memory_context
            if entity_facts:
                injection += "\n" + "\n".join(entity_facts)
            context.date_context += injection
        # 3. Enhance reference content with research [Phase 8: Swarm Research]
        if not context.reference_content or len(context.topic) > 10:
            self.logger.info("🔍 触发深度集群研究 (Swarm Research)...")
            try:
                # Use general AI API key if NVIDIA-specific key isn't set
                config = get_config()
                api_key = config.get('NVIDIA_API_KEY') or config.get_ai_config().api_key
                research_engine = DeepResearchEngine(api_key=api_key)
                report = research_engine.research(context.topic, depth=2)
                
                research_text = research_engine.format_for_article(report)
                context.reference_content = (context.reference_content + "\n\n" + research_text).strip()
                context.metadata['research_findings'] = report.key_findings
                self.logger.info(f"✅ 研究完成，注入 {len(report.key_findings)} 条关键发现")
            except Exception as e:
                self.logger.warning(f"⚠️ 深度研究异常: {e}")
        
        elif context.reference_content:
            self.logger.info("🔍 分析已有参考素材...")
        
        # 4. Add platform-specific context using centralized hints
        platform_hint = get_prompt("platform", context.platform)
        context.metadata['platform_hint'] = platform_hint
        self.logger.info(f"📱 平台适配: {platform_hint}")
        
        return context
