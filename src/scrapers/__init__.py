from typing import Dict, Optional, List

import random

# 导入所有爬虫类
from .base import BaseSpider
from .weibo import WeiboSpider
from .wangyi import WangYi
from .tengxunxinwen import TenXuNews
from .souhu import SouHu
from .pengpai import PengPai
from .ithome import ITHome
from .xinlang import XinLangGuoJi
from .google_news import GoogleNewsRSS
from .douyin import DouyinSpider
from .bbc import BBCChinese
from .hotrank_api import HotRankAggregator, HotRankSpider

# 爬虫注册表
SPIDER_REGISTRY: Dict[str, type] = {
    "weibo": WeiboSpider,
    "wangyi": WangYi,
    "tengxun": TenXuNews,
    "souhu": SouHu,
    "pengpai": PengPai,
    "ithome": ITHome,
    "xinlang": XinLangGuoJi,
    "google": GoogleNewsRSS,
    "douyin": DouyinSpider,
    "bbc": BBCChinese,
    "hotrank": HotRankAggregator,
}

# 兼容旧版
SPIDER_REGISTRY_ALIAS = {
    "微博": "weibo",
    "网易": "wangyi",
    "腾讯": "tengxun",
    "搜狐": "souhu",
    "澎湃": "pengpai",
    "IT之家": "ithome",
    "新浪": "xinlang",
    "谷歌": "google",
    "抖音": "douyin",
    "bbc": "bbc",
    "热点聚合": "hotrank",
}


class BasicScraper:
    """A basic scraper for testing logic flow"""
    def __init__(self, source: str):
        self.source = source
        
    async def get_hot_topics(self, limit: int = 10) -> List[Dict]:
        """Returns dummy hot topics for logic verification"""
        topics = [
            {"title": "AI医疗新突破：早期癌症筛查准确率达99%", "source": self.source, "url": "https://example.com/ai-health"},
            {"title": "DeepSeek-V3发布：国产大模型性能比肩GPT-4o", "source": self.source, "url": "https://example.com/deepseek"},
            {"title": "2026年远程办公调研：超70%企业支持混合办公", "source": self.source, "url": "https://example.com/remote-work"},
            {"title": "量子计算机商用化元年：首台1000量子比特机型交付", "source": self.source, "url": "https://example.com/quantum"},
            {"title": "低代码平台重塑企业数字转型：开发效率提升5倍", "source": self.source, "url": "https://example.com/low-code"}
        ]
        return topics[:limit]


def get_scraper(source: str = "general"):
    """Factory to get a scraper instance"""
    return BasicScraper(source)


def get_spider(name: str) -> Optional[type]:
    """Get spider class by name"""
    # 尝试直接获取
    if name in SPIDER_REGISTRY:
        return SPIDER_REGISTRY[name]
    # 尝试通过别名获取
    if name in SPIDER_REGISTRY_ALIAS:
        alias = SPIDER_REGISTRY_ALIAS[name]
        return SPIDER_REGISTRY.get(alias)
    return None
