#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
话题去重器 — 防止重复热点生成
参考: aiwritex-python/src/ai_write_x/utils/topic_deduplicator.py

使用 JSON 文件存储已使用的话题，3 天滑动窗口去重。
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from ..core.content_memory import get_content_memory

logger = logging.getLogger("aiwritex.dedup")


class TopicDeduplicator:
    """话题去重器 - JSON文件版"""
    
    def __init__(self, dedup_days: int = 3):
        self.dedup_days = dedup_days
        self.memory = get_content_memory()
    
    
    def is_duplicate(self, topic: str) -> bool:
        """
        检查话题是否在近 N 天内已使用过
        
        Args:
            topic: 话题标题
            
        Returns:
            True 表示重复，应跳过
        """
        topic = topic.strip()
        if not topic:
            return False
            
        history = self.memory.get_topic_history(topic)
        
        # 只要找到了匹配的历史记录，就检查其时间
        for record in history:
            try:
                # 兼容不同格式
                created_at = record.created_at if hasattr(record, 'created_at') else record.get('created_at')
                last_used = datetime.fromisoformat(created_at)
                cutoff = datetime.now() - timedelta(days=self.dedup_days)
                if last_used > cutoff:
                    logger.info(f"🔄 话题已在 {self.dedup_days} 天内使用过: {topic}")
                    return True
            except (ValueError, TypeError):
                continue
        
        return False
    
    def add_topic(self, topic: str):
        """将话题标记为已使用 - 直接委托给 ContentMemory"""
        # 注意：ContentMemory.record_article 通常在发布阶段调用
        # 这里只是作为一个占位确保一致性，如果手动添加则使用 record_article
        self.memory.record_article(topic, platform="unknown", word_count=0)
        logger.info(f"📌 话题已在记忆系统中记录: {topic}")
    
    def filter_topics(self, topics: list) -> list:
        """
        从候选话题列表中过滤掉已使用的
        
        Args:
            topics: 候选话题列表 (字符串列表或带有 'title' 键的字典列表)
            
        Returns:
            去重后的话题列表
        """
        result = []
        skipped = 0
        for item in topics:
            title = item if isinstance(item, str) else item.get('title', str(item))
            if not self.is_duplicate(title):
                result.append(item)
            else:
                skipped += 1
        
        if skipped > 0:
            print(f"  🔄 已过滤 {skipped} 个近期已用话题 (窗口: {self.dedup_days} 天)")
        
        return result
