#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Seven Stage Workflow Orchestrator
Modular implementation using extracted stage classes.
"""

import time
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from .logger import get_logger
from .config import get_config
from .exceptions import StageExecutionError, PublishingError, handle_exception
from .content_memory import get_content_memory
from .progress_monitor import (get_progress_monitor, log_workflow_start, 
                                log_workflow_end, log_stage_start, log_stage_end)
from .stages import WorkflowContext, WorkflowStage
from .stages.init_stage import InitStage
from .stages.creative_stage import CreativeStage
from .stages.writing_stage import WritingStage
from .stages.review_stage import ReviewStage
from .stages.visual_stage import VisualStage
from .stages.audit_stage import AuditStage
from .stages.persistence_stage import PersistenceStage

logger = get_logger(__name__)

class SevenStageWorkflow:
    """The complete 7-stage content generation pipeline"""
    
    def __init__(self):
        self.stages = [
            InitStage(),
            CreativeStage(),
            WritingStage(),
            ReviewStage(),
            VisualStage(),
            AuditStage(),
            PersistenceStage()
        ]
        self.memory = get_content_memory()

    @handle_exception
    def execute(self, topic: str, platform: str = 'wechat', **kwargs) -> Dict[str, Any]:
        """Execute the full 7-stage workflow"""
        # 初始化进度监控
        monitor = get_progress_monitor()
        log_workflow_start(topic)
        
        logger.info(f"💎 [Workflow] Starting Seven-Stage Pipeline for: {topic}")
        
        context = WorkflowContext(
            topic=topic,
            platform=platform,
            reference_content=kwargs.get('reference_content', ''),
            min_length=kwargs.get('min_length', 800),
            max_length=kwargs.get('max_length', 3000),
            metadata=kwargs.get('metadata', {})
        )
        
        # Inject additional kwargs into metadata
        context.metadata.update({k: v for k, v in kwargs.items() if k not in ['reference_content', 'min_length', 'max_length', 'metadata']})

        for i, stage in enumerate(self.stages, 1):
            try:
                # 记录阶段开始
                log_stage_start(i, stage.name)
                
                # 执行阶段
                context = stage.execute(context)
                
                # 记录阶段完成
                stage_message = f"Stage {i} completed successfully"
                if hasattr(context, 'metadata'):
                    if 'stage_output' in context.metadata:
                        stage_message = context.metadata.get('stage_output', stage_message)
                
                log_stage_end(i, success=True, message=stage_message)
                
            except Exception as e:
                logger.error(f"❌ [Workflow] Pipeline failed at stage {stage.name}: {e}")
                log_stage_end(i, success=False, message=str(e))
                log_workflow_end(success=False)
                return {
                    "success": False,
                    "error": str(e),
                    "stage": stage.name
                }

        total_time = sum(context.stage_times.values())
        logger.info(f"✨ [Workflow] Pipeline Successfully Completed in {total_time:.1f}s")
        
        # 记录工作流完成
        output_path = context.metadata.get('output_path')
        log_workflow_end(success=True, output_path=output_path)
        
        # 输出进度摘要
        monitor = get_progress_monitor()
        summary = monitor.get_summary()
        logger.info(f"📊 进度摘要: {summary['completed']}/{summary['total_stages']} 阶段完成")
        logger.info(f"   {monitor.format_progress_bar()}")
        
        return {
            "success": True,
            "title": context.title,
            "content": context.final_content,
            "content_html": context.html_content,
            "output_path": output_path,
            "visuals": context.visual_evidence,
            "timings": context.stage_times,
            "total_time": total_time,
            "progress_summary": summary
        }

    def execute_stage(self, stage_num: int, context: WorkflowContext) -> Dict[str, Any]:
        """Execute a single stage by number (1-7)"""
        if not (1 <= stage_num <= len(self.stages)):
            raise ValueError(f"Invalid stage number: {stage_num}")
        
        stage = self.stages[stage_num - 1]
        logger.info(f"🎯 [Workflow] Executing single stage {stage_num}: {stage.name}")
        
        context = stage.execute(context)
        
        return {
            "success": True,
            "stage": stage.name,
            "content": context.final_content or context.draft_content or context.reference_content,
            "context": context
        }

    def save_execution_record(self, record: Dict[str, Any]):
        """Save execution metadata to history"""
        try:
            from database.manager import get_db_manager
            db = get_db_manager()
            db.save_execution_log(record)
            logger.info(f"📊 Execution record saved for topic: {record.get('topic')}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to save execution record: {e}")

    def ai_select_trend(self, trends: List[Dict]) -> Optional[Dict]:
        """[V31] Let AI pick the best trend for creation"""
        if not trends: return None
        logger.info(f"🧠 AI is selecting best trend from {len(trends)} candidates...")
        
        from .llm_client import create_llm_client
        client = create_llm_client()
        
        trend_list_str = "\n".join([f"{i}. [{t.get('source')}] {t.get('title')}" for i, t in enumerate(trends, 1)])
        prompt = f"Select the best topic index (1-N) for a long-form viral article from these trends:\n{trend_list_str}\n\nIndex:"
        
        try:
            response = client.chat([{"role": "user", "content": prompt}])
            import re
            match = re.search(r'(\d+)', response)
            if match:
                idx = int(match.group(1)) - 1
                if 0 <= idx < len(trends):
                    return trends[idx]
        except: pass
        return trends[0] if trends else None

class WorkflowWithScraper(SevenStageWorkflow):
    """Workflow with integrated scraping capabilities"""
    
    def __init__(self):
        super().__init__()
        self._spider_manager = None

    @property
    def spider_manager(self):
        if self._spider_manager is None:
            from tools.spider_adapter import get_spider_adapter
            self._spider_manager = get_spider_adapter()
        return self._spider_manager
    
    def fetch_trending_topics(self, limit: int = 20) -> List[Dict]:
        """Fetch trending topics using spider manager"""
        logger.info(f"🔥 Fetching hot trends (Top {limit})...")
        import asyncio
        try:
            topics = asyncio.run(self.spider_manager.get_hot_trends(limit))
            return topics
        except Exception as e:
            logger.error(f"❌ Failed to fetch trends: {e}")
            return []

    def generate_from_trend(self, trend: Dict, platform: str = 'wechat', **kwargs) -> Dict:
        """Generate article based on a trend item"""
        topic = trend.get('title', 'Hot Topic')
        reference = trend.get('content', '')
        logger.info(f"📝 Generating from trend: {topic}")
        return self.execute(topic=topic, platform=platform, reference_content=reference, **kwargs)

class WorkflowWithPublisher(WorkflowWithScraper):
    """Workflow with publishing functionality"""
    
    def publish(self, title: str, content: str, platform: str, **kwargs) -> Dict:
        """Publish content to target platform"""
        from publishers import get_publisher
        from database.manager import get_db_manager
        from database.models import Article, PublishLog
        
        logger.info(f"📤 Publishing to {platform}: {title}")
        publisher_class = get_publisher(platform)
        if not publisher_class:
            return {'success': False, 'error': f"Unsupported platform: {platform}"}
            
        config = get_config().config
        # Simple config mapping
        platform_config = {}
        if platform == 'wechat':
            platform_config = {'appid': config.get('WECHAT_APPID'), 'appsecret': config.get('WECHAT_SECRET')}
        
        publisher = publisher_class(platform_config)
        try:
            import asyncio
            result = asyncio.run(publisher.save_draft(title, content, **kwargs))
            
            # DB Persistence
            try:
                db = get_db_manager()
                article_id = db.save_article(Article(title=title, content=content, platform=platform, status='draft'))
                db.save_publish_log(PublishLog(article_id=article_id, platform=platform, status='success' if result.success else 'failed'))
            except: pass
            
            return {'success': result.success, 'url': getattr(result, 'url', None)}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def generate_and_publish(self, topic: str, platform: str = 'wechat', **kwargs) -> Dict:
        """One-stop generate and publish"""
        gen_result = self.execute(topic=topic, platform=platform, **kwargs)
        if not gen_result['success']:
            return gen_result
            
        pub_result = self.publish(title=gen_result['title'], content=gen_result['content_html'], platform=platform, **kwargs)
        return {**gen_result, 'publishing': pub_result}

# Factory function
def create_workflow(with_scraper: bool = True, with_publisher: bool = True) -> SevenStageWorkflow:
    if with_publisher: return WorkflowWithPublisher()
    if with_scraper: return WorkflowWithScraper()
    return SevenStageWorkflow()
