#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 发布系统 - 多平台一键发布
支持：微信公众号、小红书、知乎、抖音、今日头条、百家号
"""

from .base import BasePublisher, PublishResult
from .wechat import WechatPublisher
from .xiaohongshu import XiaohongshuPublisher
from .zhihu import ZhihuPublisher

__all__ = [
    'BasePublisher',
    'PublishResult',
    'WechatPublisher',
    'XiaohongshuPublisher',
    'ZhihuPublisher',
]

# 发布器注册表
PUBLISHER_REGISTRY = {
    'wechat': WechatPublisher,
    'xiaohongshu': XiaohongshuPublisher,
    'zhihu': ZhihuPublisher,
}

def get_publisher(platform: str):
    """获取指定平台的发布器"""
    return PUBLISHER_REGISTRY.get(platform)

def list_platforms():
    """列出所有支持的平台"""
    return list(PUBLISHER_REGISTRY.keys())
