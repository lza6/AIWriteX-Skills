#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 2: Creative Blueprint
"""

import time
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..config import get_config
from ..aesthetic_manager import get_aesthetic_manager
from ..exceptions import handle_exception

class CreativeStage(WorkflowStage):
    """Stage 2: Aesthetic DNA & Creative Blueprint"""
    
    def __init__(self):
        super().__init__("Creative Blueprint", 2)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute creative stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            actions=["Aesthetic DNA Injection", "Creative Angle Generation"]
        )
        
        start_time = time.time()
        
        # 1. Build dynamic aesthetic blueprint
        try:
            # 兼容性处理: context 可能是 dict 或 对象
            platform = context.get('platform', 'wechat') if isinstance(context, dict) else getattr(context, 'platform', 'wechat')
            topic = context.get('topic', '') if isinstance(context, dict) else getattr(context, 'topic', '')
            
            mood = "professional" if platform == "zhihu" else "enthusiastic"
            
            # 记录日志
            self.logger.info(f"🎨 Generating creative blueprint for {platform}...")

            am = get_aesthetic_manager()
            context.visual_blueprint = am.generate_blueprint(topic, platform, mood)
        except Exception as e:
            self.logger.warning(f"🎨 动态审美生成失败: {e}, 使用默认方案")
            context.visual_blueprint = {
                'primary_color': '#d97758',
                'accent_color': '#c06b4d',
                'bg_color': '#faf9f5',
                'font_family': 'sans-serif',
                'style_type': 'warm',
                'glassmorphism': True,
                'border_radius': '18px',
                'shadow_style': 'soft',
                'pattern_type': 'grid',
                'layout_mode': 'magazine'
            }

        context.aesthetic_context = f"""
【V31.8 智能审美 DNA 注入】：
- 平台风格：{context.metadata.get('platform_hint', '通用')}
- 视觉风格：{context.visual_blueprint.get('style_type')}
- 文字调性：犀利专业，通透亲和
- 排版偏好：呼吸感强，错落有致
"""
        
        self.logger.info("🎨 创意蓝图已构建")
        
        # 2. Generate creative anchors using LLM and centralized prompt
        try:
            from ..prompts import get_prompt
            anchor_prompt = get_prompt(
                "creative", "anchor",
                topic=context.topic,
                platform=context.platform,
                min_length=context.min_length,
                max_length=context.max_length
            )
            # Use unified chat interface from HybridLLMClient
            response = self.client.chat([{"role": "user", "content": anchor_prompt}])
            angles = [line.strip() for line in response.split('\n') if line.strip()][:3]
            context.metadata['creative_angles'] = angles
            self.logger.info(f"💡 生成{len(angles)}个创意角度")
            for i, angle in enumerate(angles, 1):
                self.logger.info(f"   {i}. {angle}")
        except Exception as e:
            self.logger.warning(f"创意角度生成失败: {e}")
            context.metadata['creative_angles'] = [context.topic]
            
        return context
