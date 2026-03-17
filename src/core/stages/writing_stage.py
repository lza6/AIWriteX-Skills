#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 3: Master Drafting
"""

import time
import json
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..config import get_config
from ..exceptions import handle_exception, StageExecutionError

class WritingStage(WorkflowStage):
    """Stage 3: Master Drafting with Golden Opening"""
    
    def __init__(self):
        super().__init__("Master Drafting", 3)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute writing stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            actions=["Master Prompt Construction", "LLM Content Generation"]
        )
        
        start_time = time.time()
        config = get_config()
        stage_config = config.get_stage_config('writing')
        
        # 加载品牌 DNA (V31 Phase 11)
        from ..brand_engine import get_brand_engine
        brand_dna = get_brand_engine().load_dna()
        dna_context = f"\n【品牌声纹 DNA】:\n{json.dumps(brand_dna, ensure_ascii=False)}" if brand_dna else ""
        
        # 1. Build master prompt from centralized templates
        from ..prompts import get_prompt
        
        persona = stage_config.get('persona_framework', '')
        golden_opening = stage_config.get('golden_opening', '')
        value_rules = stage_config.get('value_rules', '')
        
        # Get platform style
        style_key = f"style_{context.platform}"
        style_migration = stage_config.get(style_key, stage_config.get('style_wechat', ''))
        
        # 2. Construct full prompt using centralized engine
        system_prompt = get_prompt(
            "writing", "system",
            persona=persona,
            aesthetic_context=context.aesthetic_context,
            dna_context=dna_context,
            style_migration=style_migration,
            value_rules=value_rules,
            golden_opening=golden_opening,
            min_length=context.min_length,
            max_length=context.max_length
        )
        
        user_prompt = get_prompt(
            "writing", "user",
            topic=context.topic,
            date_context=context.date_context,
            reference_content=context.reference_content or '无特定参考素材，请基于话题创作',
            creative_angles=chr(10).join(f"- {angle}" for angle in context.metadata.get('creative_angles', [context.topic]))
        )
        
        self.logger.info("✍️ 启动主笔撰写引擎...")
        
        # 3. Generate content with LLM
        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt}
        ]
        
        if hasattr(self.memory, 'log_to_buffer'):
            self.memory.log_to_buffer("USER", user_prompt)
        
        try:
            # Use unified chat interface
            response_content = self.client.chat(messages, temperature=0.7, max_tokens=6000)
            context.draft_content = response_content
            
            if hasattr(self.memory, 'log_to_buffer'):
                self.memory.log_to_buffer("ASSISTANT", context.draft_content)
            
            # Extract title (first line if it's a heading)
            lines = context.draft_content.split('\n')
            if lines:
                for line in lines[:3]: # Look at first few lines for title
                    if line.startswith('# '):
                        context.title = line.replace('# ', '').strip()
                        break
            
            if not context.title:
                context.title = context.topic
            
            self.logger.info(f"📝 初稿完成: {len(context.draft_content)} 字符")
            self.logger.info(f"📌 标题: {context.title[:50]}...")
            
        except Exception as e:
            self.logger.error(f"内容生成失败: {e}")
            raise StageExecutionError(f"Writing failed: {e}", self.name)
        
        return context
