#!/usr/bin/python
# -*- coding: UTF-8 -*-
import asyncio
from typing import List, Dict, Optional
from .base import BaseSpider

class WeiboSpider(BaseSpider):
    source_name = "微博"
    category = "热搜"

    async def get_news_list(self, code=None) -> List[Dict]:
        """获取微博热搜列表（简化版）"""
        self.logger.info("获取微博热搜...")
        # 简化实现，直接返回空列表
        # 实际使用时可通过其他方式获取
        return []

    async def get_hot_topics(self) -> List[Dict]:
        """获取微博热门话题"""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                # 使用微博API获取热搜
                url = "https://weibo.com/ajax/side/hotSearch"
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        topics = []
                        for item in data.get('data', {}).get('realtime', [])[:20]:
                            topics.append({
                                'title': item.get('note', ''),
                                'url': f"https://s.weibo.com/weibo?q={item.get('note', '')}",
                                'hot': item.get('num', 0)
                            })
                        return topics
        except Exception as e:
            self.logger.warning(f"获取微博热搜失败: {e}")
        return []

    async def get_news_info(self, item: Dict, category=None) -> Optional[Dict]:
        """微博热搜通常只有标题，直接返回"""
        return {
            "title": item["title"],
            "article_url": item["article_url"],
            "content": item["title"],
            "article_info": item["title"],
            "source": "微博",
            "category": category or self.category,
            "date_str": __import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
