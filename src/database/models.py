#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库模型 - 定义数据表结构
"""

import sqlite3
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List, Dict
from pathlib import Path
import json

# 数据库路径
DB_DIR = Path(__file__).parent.parent.parent / 'data'
DB_PATH = DB_DIR / 'aiwritex.db'


def ensure_db_dir():
    """确保数据库目录存在"""
    DB_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class Article:
    """文章模型"""
    id: Optional[int] = None
    title: str = ""
    content: str = ""
    content_html: str = ""
    platform: str = ""
    topic: str = ""
    status: str = "draft"  # draft, published, archived
    tags: str = ""  # JSON 字符串
    created_at: str = ""
    updated_at: str = ""
    published_at: Optional[str] = None
    publish_url: Optional[str] = None
    word_count: int = 0
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SpiderData:
    """爬虫数据模型"""
    id: Optional[int] = None
    source: str = ""  # 来源：weibo, zhihu, etc.
    title: str = ""
    content: str = ""
    url: str = ""
    heat: int = 0  # 热度
    category: str = ""
    raw_data: str = ""  # 原始数据 JSON
    crawled_at: str = ""
    
    def __post_init__(self):
        if not self.crawled_at:
            self.crawled_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class PublishLog:
    """发布记录模型"""
    id: Optional[int] = None
    article_id: Optional[int] = None
    platform: str = ""
    status: str = ""  # success, failed
    message: str = ""
    content_id: Optional[str] = None
    publish_url: Optional[str] = None
    raw_response: str = ""  # JSON
    created_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return asdict(self)


def create_tables():
    """创建数据库表"""
    ensure_db_dir()
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # 文章表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            content_html TEXT,
            platform TEXT,
            topic TEXT,
            status TEXT DEFAULT 'draft',
            tags TEXT,
            created_at TEXT,
            updated_at TEXT,
            published_at TEXT,
            publish_url TEXT,
            word_count INTEGER DEFAULT 0
        )
    ''')
    
    # 爬虫数据表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS spider_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            title TEXT,
            content TEXT,
            url TEXT,
            heat INTEGER DEFAULT 0,
            category TEXT,
            raw_data TEXT,
            crawled_at TEXT
        )
    ''')
    
    # 发布记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS publish_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER,
            platform TEXT,
            status TEXT,
            message TEXT,
            content_id TEXT,
            publish_url TEXT,
            raw_response TEXT,
            created_at TEXT,
            FOREIGN KEY (article_id) REFERENCES articles (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ 数据库表创建完成: {DB_PATH}")


if __name__ == '__main__':
    create_tables()
