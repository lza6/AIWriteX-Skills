#!/usr/bin/python
# -*- coding: UTF-8 -*-
import asyncio
from typing import List, Dict, Optional
from .base import BaseSpider

class DouyinSpider(BaseSpider):
    source_name = "抖音"
    category = "热搜"

    async def get_news_list(self, code=None) -> List[Dict]:
        """获取抖音热搜列表（简化版）"""
        self.logger.info("获取抖音热搜...")
        # 简化实现，返回空列表
        # 可通过外部API获取
        return []

    async def get_hot_topics(self) -> List[Dict]:
        """获取抖音热门话题"""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                # 使用第三方API获取抖音热搜
                url = "https://www.iesdouyin.com/web/api/v2/hotsearch/billboard/word/"
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        topics = []
                        for item in data.get('word_list', [])[:20]:
                            topics.append({
                                'title': item.get('word', ''),
                                'url': f"https://www.douyin.com/search/{item.get('word', '')}",
                                'hot': item.get('hot_value', 0)
                            })
                        return topics
        except Exception as e:
            self.logger.warning(f"获取抖音热搜失败: {e}")
        return []

    async def get_news_info(self, item: Dict, category=None) -> Optional[Dict]:
        """抖音热搜通常只有标题，直接返回"""
        return {
            "title": item["title"],
            "article_url": item["article_url"],
            "content": item["title"], # 热搜话题本身就是内容
            "article_info": item["title"],
            "source": "抖音",
            "category": category or self.category,
            "date_str": __import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
