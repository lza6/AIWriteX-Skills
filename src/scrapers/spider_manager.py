#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬虫管理器 - 统一管理所有爬虫任务
"""

import asyncio
from typing import List, Dict, Optional
from datetime import datetime
from . import SPIDER_REGISTRY, HotRankAggregator

# 处理导入路径
try:
    from ..core.logger import get_logger
    logger = get_logger(__name__)
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

class SpiderManager:
    """爬虫管理器 - 调度和执行爬虫任务"""
    
    def __init__(self):
        self.results_cache = {}
        self.last_run_time = {}
        
    async def run_spider(self, spider_name: str, **kwargs) -> List[Dict]:
        """运行指定爬虫"""
        spider_class = SPIDER_REGISTRY.get(spider_name)
        if not spider_class:
            logger.error(f"未找到爬虫: {spider_name}")
            return []
        
        try:
            spider = spider_class()
            logger.info(f"🕷️ 启动爬虫: {spider_name}")
            
            # 检查是否有 crawl_and_save 方法
            if hasattr(spider, 'crawl_and_save'):
                results = await spider.crawl_and_save(**kwargs)
            else:
                # 使用基类的 request 方法获取数据
                results = await spider.get_news_list()
            
            self.results_cache[spider_name] = results
            self.last_run_time[spider_name] = datetime.now()
            
            logger.info(f"✅ 爬虫 {spider_name} 完成，获取 {len(results)} 条数据")
            return results
            
        except Exception as e:
            logger.error(f"❌ 爬虫 {spider_name} 执行失败: {e}")
            return []
    
    async def run_multiple(self, spider_names: List[str], **kwargs) -> Dict[str, List[Dict]]:
        """并发运行多个爬虫"""
        tasks = {name: self.run_spider(name, **kwargs) for name in spider_names}
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        
        return {
            name: result if not isinstance(result, Exception) else []
            for name, result in zip(tasks.keys(), results)
        }
    
    async def get_hot_trends(self, limit: int = 50) -> List[Dict]:
        """获取全网热点聚合"""
        aggregator = HotRankAggregator()
        try:
            items = await aggregator.get_news_list()
            # 按热度排序并限制数量
            items.sort(key=lambda x: x.get('heat', 0), reverse=True)
            return items[:limit]
        except Exception as e:
            logger.error(f"获取热点失败: {e}")
            return []
    
    def get_cache(self, spider_name: str) -> Optional[List[Dict]]:
        """获取缓存的爬虫结果"""
        return self.results_cache.get(spider_name)
    
    def clear_cache(self):
        """清空缓存"""
        self.results_cache.clear()
        logger.info("爬虫缓存已清空")

# 全局爬虫管理器实例
_spider_manager = None

def get_spider_manager() -> SpiderManager:
    """获取爬虫管理器单例"""
    global _spider_manager
    if _spider_manager is None:
        _spider_manager = SpiderManager()
    return _spider_manager
