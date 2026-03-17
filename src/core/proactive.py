#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Proactive Assistant
负责主动建议、趋势洞察和全自动反向提示 (Reverse Prompting)
"""

from datetime import datetime
from typing import List, Dict, Any
from .logger import get_logger
from .content_memory import get_content_memory
from .learning_engine import get_learning_engine
from .evolution_patcher import get_evolution_patcher
from .hygiene_subagent import get_hygiene_subagent

logger = get_logger(__name__)

class ProactiveAssistant:
    """
    主动助手
    分析记忆和趋势，向用户提供“预料之外”的建议
    """
    
    def __init__(self):
        self.memory = get_content_memory()
        self.engine = get_learning_engine()
        self.patcher = get_evolution_patcher()
        self.hygiene = get_hygiene_subagent()
        
        # [V31] 启动时尝试同步 context
        self._recover_context_if_needed()

    def _recover_context_if_needed(self):
        """[V31] 核心：Context 恢复协议 (Compaction Recovery)"""
        if self.memory.hot_ram.should_trigger_recovery():
            logger.info("🔧 [Recovery] 检测到 context 丢失风险，正在从 Working Buffer 重构核心状态...")
            self.memory.hot_ram.recover_from_buffer()
        
    def generate_suggestions(self) -> List[Dict[str, Any]]:
        """分析现状并生成主动建议"""
        suggestions = []
        
        # 1. 风格漂移建议
        stats = self.memory.get_statistics()
        if stats['avg_quality'] < 70 and stats['total_articles'] > 3:
            suggestions.append({
                "type": "improvement",
                "priority": "high",
                "message": "检测到近期文章质量评分有所波动。建议执行 `aiwritex learn promote` 晋升专家规则，并尝试切换至 'Logic Deep Dive' 强化模式。",
                "action": "aiwritex learn promote"
            })
            
        # 2. 趋势契合建议 (模拟逻辑)
        # 实际应从 trend_scraper 获取最新热点并与用户常用主题比对
        top_topics = self.memory.get_top_topics(limit=1)
        if top_topics:
            topic = top_topics[0]['topic']
            suggestions.append({
                "type": "content",
                "priority": "medium",
                "message": f"基于你的热门创作主题「{topic}」，我发现了 3 个相关的全网爆火切入点。是否需要我为你预先生成创意蓝图？",
                "action": f"aiwritex trend --generate --topic {topic}"
            })
            
        # 3. 记忆清理建议
        wal_stats = self.memory.get_wal_statistics()
        if wal_stats.get('pending_logs', 0) > 20:
            suggestions.append({
                "type": "hygiene",
                "priority": "low",
                "message": "工作缓冲区累积了较多原始数据。执行 `aiwritex learn score` 可以将其转化为结构化经验。",
                "action": "aiwritex learn score"
            })
            
        return suggestions

    def heartbeat(self):
        """
        每小时执行一次的后台『心跳』检查
        借鉴 Proactive Agent 的 Heartbeat System
        """
        logger.info("💓 Proactive Heartbeat initiated...")
        
        # 1. 资源状态检查 (Working Buffer 检测)
        context_usage = self.memory.hot_ram.session_file.stat().st_size if self.memory.hot_ram.session_file.exists() else 0
        if context_usage > 8192: # > 8KB 进入预警
            logger.warning(f"⚠️ Context usage high ({context_usage} bytes), ensuring Working Buffer is active.")
            self.memory.hot_ram.check_danger_zone()
            
        # 2. 执行静默演化分析 (ADL/VFM 协议) 并应用补丁
        evolution_suggestions = self.engine.analyze_evolution_trends()
        if evolution_suggestions:
            logger.info(f"🧬 [Evolution] 分析完毕，发现 {len(evolution_suggestions)} 条演化建议")
            patch_count = self.patcher.apply_suggestions(evolution_suggestions)
            if patch_count > 0:
                logger.info(f"✨ [Evolution] 自动应用了 {patch_count} 条系统优化补丁")
            
        # 3. 模式晋升检查
        scored_count = self.engine.score_learnings()
        if scored_count > 0:
            promoted_count = self.engine.promote_learnings()
            if promoted_count > 0:
                logger.info(f"🏆 [Promotion] 自动晋升了 {promoted_count} 条专家规则")
        
        # 4. 执行系统卫生清理
        self.hygiene.run_cleaning_cycle()
        
        # 5. [V31] 惊喜生成与自主执行 (Silent Drafting)
        self._autonomous_background_work()
        
        logger.info("✅ Heartbeat check complete.")

    def _autonomous_background_work(self):
        """
        [V31] 自主执行：从队列中拉取低优先级任务或生成惊喜草稿
        """
        from .task_queue import get_task_queue
        queue = get_task_queue()
        
        # 1. 尝试从任务队列拉取待处理任务
        ready_tasks = queue.get_ready_tasks(limit=1)
        if ready_tasks:
            task = ready_tasks[0]
            logger.info(f"🤖 [Autonomy] 心跳触发自主执行任务: {task.topic}")
            # 这里应触发一个异步执行，为简化 demo，我们记入 Buffer
            self.memory.log_to_buffer("AUTONOMY", f"Starting background work on task: {task.topic}")
        else:
            # 2. 如果空闲，生成『惊喜』：主动扫描热点并预制草稿
            self._generate_proactive_surprises()

    def _generate_proactive_surprises(self):
        """
        生成『惊喜』：主动扫描热点并预制草稿（仅在后台，不打扰用户）
        """
        # 如果最近没有新文章，主动抓取一次
        stats = self.memory.get_statistics()
        last_article_days = (datetime.now() - datetime.fromisoformat(stats.get('last_update', datetime.now().isoformat()))).days
        
        if last_article_days >= 1:
            logger.info("🎁 [Surprise] 发现一段时间未创作，正在预研今日潜在热点...")
            # 这里可以触发一个自主任务
            try:
                from .cron_system import get_cron_system
                get_cron_system()._default_trend_scrape()
            except Exception as e:
                logger.error(f"Failed to generate surprise: {e}")

_assistant = None

def get_proactive_assistant() -> ProactiveAssistant:
    global _assistant
    if _assistant is None:
        _assistant = ProactiveAssistant()
    return _assistant
