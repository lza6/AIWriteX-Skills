#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书发布器 - 模拟网页版发布
"""

from typing import Dict
from .base import BasePublisher, PublishResult

# 处理导入路径
try:
    from ..core.logger import get_logger
    from ..core.exceptions import PublishError
    logger = get_logger(__name__)
except ImportError:
    import logging
    logger = logging.getLogger(__name__)
    class PublishError(Exception): pass


class XiaohongshuPublisher(BasePublisher):
    """小红书发布器"""
    
    platform_name = "xiaohongshu"
    platform_display = "小红书"
    
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.cookie = self.config.get('cookie') or self.config.get('XHS_COOKIE')
        self.browser_type = self.config.get('browser_type', 'chromium')
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.cookie:
            logger.warning("小红书 cookie 未配置，需要手动登录")
            return False
        return True
    
    async def authenticate(self) -> bool:
        """验证登录状态"""
        # 小红书需要 cookie 或 playwright 模拟登录
        if self.cookie:
            self._authenticated = True
            return True
        logger.warning("小红书需要手动登录")
        return False
    
    async def save_draft(self, title: str, content: str, **kwargs) -> PublishResult:
        """保存小红书草稿"""
        logger.info(f"📝 准备发布小红书笔记: {title}")
        
        try:
            # 小红书内容格式化
            formatted_content = self._format_content(content)
            tags = kwargs.get('tags', [])
            
            # 由于小红书反爬严格，这里生成发布文件
            # 实际发布建议使用 playwright 模拟浏览器操作
            
            output_data = {
                'platform': 'xiaohongshu',
                'title': title,
                'content': formatted_content,
                'tags': tags,
                'note': '小红书发布需要通过浏览器手动操作或使用 playwright 自动化'
            }
            
            return PublishResult(
                success=True,
                platform=self.platform_name,
                message=f"小红书笔记已格式化，请复制到小红书发布",
                raw_response=output_data
            )
            
        except Exception as e:
            logger.error(f"❌ 小红书发布准备失败: {e}")
            raise PublishError(f"Xiaohongshu publish failed: {e}")
    
    async def publish(self, title: str, content: str, **kwargs) -> PublishResult:
        """发布到小红书"""
        return await self.save_draft(title, content, **kwargs)
    
    def _format_content(self, content: str) -> str:
        """格式化小红书内容"""
        # 小红书支持 Markdown 风格的简单格式
        # 移除复杂 HTML，保留基本格式
        import re
        
        # 移除 HTML 标签
        text = re.sub(r'<[^>]+>', '', content)
        
        # 添加小红书表情
        text = text.replace('【', '[').replace('】', ']')
        
        return text.strip()
