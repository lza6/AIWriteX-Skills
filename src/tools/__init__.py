#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - Tools Package
"""

from .spider_adapter import get_spider_adapter, SpiderAdapter
from .publisher_adapter import get_publisher_adapter, PublisherAdapter
from .html_packager import package_article
from .humanizer import humanize_article
from .image_generator import generate_images, generate_cover_prompt
from .auditor import audit_article, quick_audit

__all__ = [
    # 爬虫相关
    'get_spider_adapter',
    'SpiderAdapter',
    
    # 发布相关
    'get_publisher_adapter',
    'PublisherAdapter',
    
    # HTML封装
    'package_article',
    
    # 去AI化
    'humanize_article',
    
    # 图片生成
    'generate_images',
    'generate_cover_prompt',
    
    # 质量审计
    'audit_article',
    'quick_audit',
]