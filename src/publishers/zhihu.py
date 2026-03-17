#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知乎发布器 - 支持回答和文章发布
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


class ZhihuPublisher(BasePublisher):
    """知乎发布器"""
    
    platform_name = "zhihu"
    platform_display = "知乎"
    
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.cookie = self.config.get('cookie') or self.config.get('ZHIHU_COOKIE')
        self.token = self.config.get('token') or self.config.get('ZHIHU_TOKEN')
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.cookie:
            logger.warning("知乎 cookie 未配置，需要手动登录")
            return False
        return True
    
    async def authenticate(self) -> bool:
        """验证登录状态"""
        if self.cookie:
            self._authenticated = True
            return True
        return False
    
    async def save_draft(self, title: str, content: str, **kwargs) -> PublishResult:
        """保存知乎草稿"""
        logger.info(f"📝 准备发布知乎文章: {title}")
        
        try:
            # 知乎支持 HTML 格式
            article_type = kwargs.get('type', 'article')  # article 或 answer
            
            output_data = {
                'platform': 'zhihu',
                'type': article_type,
                'title': title,
                'content': content,
                'note': '知乎发布需要通过浏览器或使用 API（需登录）'
            }
            
            return PublishResult(
                success=True,
                platform=self.platform_name,
                message=f"知乎文章已格式化，请复制到知乎发布",
                raw_response=output_data
            )
            
        except Exception as e:
            logger.error(f"❌ 知乎发布准备失败: {e}")
            raise PublishError(f"Zhihu publish failed: {e}")
    
    async def publish(self, title: str, content: str, **kwargs) -> PublishResult:
        """发布到知乎"""
        return await self.save_draft(title, content, **kwargs)
