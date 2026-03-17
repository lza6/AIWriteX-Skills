#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 4: Reflexion & Polish
"""

import time
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..config import get_config
from ..exceptions import handle_exception, StageExecutionError

class ReviewStage(WorkflowStage):
    """Stage 4: Reflexion & Polish with Anti-AI"""
    
    def __init__(self):
        super().__init__("Reflexion & Polish", 4)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute review stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            actions=["Self-reflection", "Polish & Viral optimization", "Emotional resonance"]
        )
        
        start_time = time.time()
        config = get_config()
        stage_config = config.get_stage_config('review')
        max_iterations = stage_config.get('max_iterations', 3)
        
        current_content = context.draft_content
        
        # Helper for LLM chat
        def get_llm_response(prompt, temperature=0.7):
            return self.client.chat([{"role": "user", "content": prompt}], temperature=temperature)
        
        from ..prompts import get_prompt
        
        # 1. Self-reflection and improvement
        for iteration in range(max_iterations):
            self.logger.info(f"🔍 反思迭代 {iteration + 1}/{max_iterations}")
            
            review_prompt = get_prompt(
                "review", "check",
                current_content=current_content[:2000]
            )
            
            try:
                feedback = get_llm_response(review_prompt)
                
                if "无需改进" in feedback or len(feedback.strip()) < 20:
                    self.logger.info("✅ 质量检查通过")
                    break
                
                self.logger.info(f"📝 改进建议:\n{feedback[:200]}")
                
                # [V31] Record reflection
                from ..reflection_system import get_reflection_system, ReflectionType
                rs = get_reflection_system()
                entry = rs.record_reflection(
                    reflection_type=ReflectionType.QUALITY,
                    trigger=f"文章初稿优化",
                    observation=f"AI痕迹或逻辑问题",
                    analysis=feedback[:200],
                    action="执行 LLM 自动改进"
                )
                rs.apply_reflection(entry.id)
                
                improve_prompt = get_prompt(
                    "review", "improve",
                    feedback=feedback,
                    current_content=current_content
                )
                
                response = get_llm_response(improve_prompt, temperature=0.5)
                if response:
                    current_content = response
                    self.logger.info(f"✨ 优化完成: 第{iteration + 1}轮")
                
            except Exception as e:
                self.logger.warning(f"反思迭代失败: {e}")
                break

        # 2. Viral Hook Optimization
        self.logger.info("🔥 执行爆款钩子 (Hook) 优化...")
        try:
            from ..optimization import get_hook_optimizer
            optimizer = get_hook_optimizer()
            original_opening = current_content[:300]
            mode = optimizer.select_best_mode(context.topic, context.platform)
            hook_prompt = optimizer.get_hook_prompt(original_opening, mode, context.platform)
            hook_prompt += "\n**注意：请确保输出中包含原文中可能存在的 [[V-SCENE: ...]] 标签。**"
            
            self.logger.info(f"⚡ 使用模式: {mode}")
            optimized_opening = get_llm_response(hook_prompt, temperature=0.8)
            
            if optimized_opening:
                current_content = optimized_opening.strip() + "\n\n" + current_content[300:]
                self.logger.info("✅ 爆款开场优化完成")
                self.memory.wal_record("decision", f"Hook optimized using mode: {mode}")
        except Exception as e:
            self.logger.warning(f"⚠️ 钩子优化失败: {e}")
        
        # 3. Anti-AI Pulverization + Emotional Resonance
        self.logger.info("🖊️ 执行去AI化处理并注入情感共鸣...")
        resonance_context = ""
        try:
            literary_patterns = []
            if context.platform in ['wechat', 'zhihu']:
                literary_patterns = self.memory.get_resonance_patterns("literary")
            if literary_patterns:
                resonance_context += "\n【文学笔触参考】:\n" + "\n".join([f"- {p['content']}" for p in literary_patterns[:2]])
        except Exception as e:
            self.logger.warning(f"加载情感共鸣失败: {e}")

        anti_ai_prompt = get_prompt(
            "review", "anti_ai",
            current_content=current_content,
            resonance_context=resonance_context
        )
        
        try:
            response = get_llm_response(anti_ai_prompt, temperature=0.8)
            current_content = response
            self.logger.info(f"🔥 情感化/去AI化完成: {len(current_content)} 字符")
        except Exception as e:
            self.logger.warning(f"去AI化处理失败: {e}, 使用原始内容")
        
        # 4. Final Swarm Critique
        self.logger.info("🧐 执行集群专家会诊 (Critique Swarm)...")
        try:
            from ..critique_swarm import get_critique_swarm
            from ..learning_engine import get_learning_engine
            
            swarm = get_critique_swarm()
            report = swarm.conduct_critique(current_content, platform=context.platform, topic=context.topic)
            self.logger.info(f"📊 集群共识评分: {report.consensus_score}/100")
            
            if report.needs_revision:
                self.logger.info(f"⚠️ 评分 {report.consensus_score} 未达标，触发集群集体细化...")
                expert_feedback = "\n".join(report.consolidated_plan)
                self.memory.wal_record("correction", f"Swarm Critique Low ({report.consensus_score}). Refinement plan: {expert_feedback[:200]}")
                
                refinement_prompt = get_prompt(
                    "review", "swarm",
                    expert_feedback=expert_feedback,
                    current_content=current_content
                )
                final_polish = get_llm_response(refinement_prompt, temperature=0.6)
                if final_polish:
                    current_content = final_polish
                    self.logger.info("✨ 集体细化重构完成")
        except Exception as e:
            self.logger.warning(f"⚠️ 集群审核失败: {e}")

        context.final_content = current_content
        return context
