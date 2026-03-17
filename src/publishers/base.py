#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布器基类 - 定义多平台发布的标准接口
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class PublishResult:
    """发布结果"""
    success: bool
    platform: str
    content_id: Optional[str] = None
    url: Optional[str] = None
    message: str = ""
    timestamp: datetime = None
    raw_response: Dict = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def __str__(self):
        status = "✅" if self.success else "❌"
        return f"{status} [{self.platform}] {self.message}"


class BasePublisher(ABC):
    """发布器基类"""
    
    platform_name: str = "base"
    platform_display: str = "基础平台"
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self._authenticated = False
    
    @abstractmethod
    async def authenticate(self) -> bool:
        """认证并初始化"""
        pass
    
    @abstractmethod
    async def publish(self, title: str, content: str, **kwargs) -> PublishResult:
        """
        发布内容
        
        Args:
            title: 标题
            content: 内容（HTML或Markdown）
            **kwargs: 平台特定参数
        
        Returns:
            PublishResult: 发布结果
        """
        pass
    
    @abstractmethod
    async def save_draft(self, title: str, content: str, **kwargs) -> PublishResult:
        """保存草稿"""
        pass
    
    async def upload_image(self, image_path: str) -> Optional[str]:
        """上传图片（可选实现）"""
        return None
    
    def is_authenticated(self) -> bool:
        """检查是否已认证"""
        return self._authenticated
    
    def validate_config(self) -> bool:
        """验证配置是否完整"""
        return True
