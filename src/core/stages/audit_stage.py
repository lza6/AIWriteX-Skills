#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 6: Audit & Optimize
"""

import time
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..quality_engine import get_quality_engine, CheckStatus
from ..exceptions import handle_exception

class AuditStage(WorkflowStage):
    """Stage 6: Simulation Audit & Title Optimization"""
    
    def __init__(self):
        super().__init__("Audit & Optimize", 6)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute audit stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            actions=["Title Optimization", "Content Quality Audit"]
        )
        
        start_time = time.time()
        
        # 1. Title Optimization
        self.logger.info("🎯 优化标题...")
        
        title_prompt = f"""
为以下文章生成3个优化的标题选项：

原标题：{context.title}

文章开头：
{context.final_content[:500]}

平台：{context.platform}

要求：
1. 有吸引力、有悬念或情感共鸣
2. 适合{context.platform}平台风格
3. 长度适中（10-25字）

输出格式（只输出3个标题，每行一个）：
标题1
标题2
标题3
"""
        
        try:
            response = self.client.chat([{"role": "user", "content": title_prompt}])
            titles = [line.strip() for line in response.split('\n') if line.strip() and not line.startswith('标题')][:3]
            
            if titles:
                self.logger.info("📋 标题选项:")
                for i, t in enumerate(titles, 1):
                    marker = " ✓" if i == 1 else ""
                    self.logger.info(f"   {i}. {t}{marker}")
                
                context.title = titles[0]
                self.logger.info(f"✨ 标题已优化: {context.title}")
        except Exception as e:
            self.logger.warning(f"标题优化失败: {e}")
        
        # 2. Quality audit (CORE-EEAT)
        try:
            engine = get_quality_engine()
            report = engine.analyze(
                content=context.final_content,
                platform=context.platform,
                title=context.title,
                topic=context.topic
            )
            
            # Log results
            self.logger.info(engine.format_report(report))
            
            # Inject score into context for downstream consumption
            context.metadata['quality_report'] = report
            context.metadata['overall_score'] = report.overall_score
            
            if report.overall_score < 70:
                self.logger.warning("📍 SEO Score below threshold. Consider refining in review iterations.")
                
        except Exception as e:
            self.logger.warning(f"质量审计失败: {e}")
            
        return context
