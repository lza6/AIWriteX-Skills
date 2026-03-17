from typing import Dict, Optional, List

import random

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
