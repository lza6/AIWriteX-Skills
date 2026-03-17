#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库管理器 - 提供数据 CRUD 操作
"""

import sqlite3
import json
from typing import Optional, List, Dict, Any
from datetime import datetime
from .models import Article, SpiderData, PublishLog, DB_PATH, create_tables


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = None):
        self.db_path = str(db_path) if db_path else str(DB_PATH)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        create_tables()
    
    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    # 文章相关操作
    def save_article(self, article: Article) -> int:
        """保存文章"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO articles (title, content, content_html, platform, topic, 
                                status, tags, created_at, updated_at, word_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (article.title, article.content, article.content_html, article.platform,
              article.topic, article.status, article.tags, article.created_at,
              article.updated_at, article.word_count))
        
        article_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return article_id
    
    def get_article(self, article_id: int) -> Optional[Article]:
        """获取文章"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM articles WHERE id = ?', (article_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Article(**dict(row))
        return None
    
    def list_articles(self, limit: int = 10, status: str = None) -> List[Article]:
        """列出文章"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if status:
            cursor.execute('''
                SELECT * FROM articles WHERE status = ? ORDER BY created_at DESC LIMIT ?
            ''', (status, limit))
        else:
            cursor.execute('''
                SELECT * FROM articles ORDER BY created_at DESC LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [Article(**dict(row)) for row in rows]
    
    def update_article_status(self, article_id: int, status: str):
        """更新文章状态"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE articles SET status = ?, updated_at = ? WHERE id = ?
        ''', (status, datetime.now().isoformat(), article_id))
        
        conn.commit()
        conn.close()
    
    # 爬虫数据相关操作
    def save_spider_data(self, data: SpiderData) -> int:
        """保存爬虫数据"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO spider_data (source, title, content, url, heat, category, raw_data, crawled_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data.source, data.title, data.content, data.url, data.heat,
              data.category, data.raw_data, data.crawled_at))
        
        data_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return data_id
    
    def get_spider_data_by_source(self, source: str, limit: int = 20) -> List[SpiderData]:
        """按来源获取爬虫数据"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM spider_data WHERE source = ? ORDER BY crawled_at DESC LIMIT ?
        ''', (source, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [SpiderData(**dict(row)) for row in rows]
    
    def get_hot_spider_data(self, limit: int = 50) -> List[SpiderData]:
        """获取热门数据"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM spider_data ORDER BY heat DESC LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [SpiderData(**dict(row)) for row in rows]
    
    # 发布记录相关操作
    def save_publish_log(self, log: PublishLog) -> int:
        """保存发布记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO publish_logs (article_id, platform, status, message, 
                                    content_id, publish_url, raw_response, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (log.article_id, log.platform, log.status, log.message,
              log.content_id, log.publish_url, log.raw_response, log.created_at))
        
        log_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return log_id
    
    def get_publish_logs(self, article_id: int = None) -> List[PublishLog]:
        """获取发布记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if article_id:
            cursor.execute('''
                SELECT * FROM publish_logs WHERE article_id = ? ORDER BY created_at DESC
            ''', (article_id,))
        else:
            cursor.execute('SELECT * FROM publish_logs ORDER BY created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [PublishLog(**dict(row)) for row in rows]
    
    # 统计
    def get_stats(self) -> Dict:
        """获取数据库统计信息"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 文章统计
        cursor.execute('SELECT COUNT(*) FROM articles')
        article_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM articles WHERE status = "published"')
        published_count = cursor.fetchone()[0]
        
        # 爬虫数据统计
        cursor.execute('SELECT COUNT(*) FROM spider_data')
        spider_count = cursor.fetchone()[0]
        
        # 发布记录统计
        cursor.execute('SELECT COUNT(*) FROM publish_logs')
        publish_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_articles': article_count,
            'published_articles': published_count,
            'spider_data_count': spider_count,
            'publish_logs_count': publish_count,
        }

    def save_execution_log(self, record: Any) -> int:
        """保存工作流执行记录 (兼容性方法)"""
        # 如果 record 是字典，转换一下
        if isinstance(record, dict):
            article_id = record.get('article_id')
            status = record.get('status', 'success')
            message = f"Workflow execution: {record.get('topic', 'unknown')}"
        else:
            # 假设 record 有相关属性
            article_id = getattr(record, 'article_id', None)
            status = getattr(record, 'status', 'success')
            message = f"Workflow execution for {getattr(record, 'topic', 'unknown')}"

        # 记录到 publish_logs 作为执行追踪
        from .models import PublishLog
        log = PublishLog(
            article_id=article_id or 0,
            platform='system',
            status=status,
            message=message,
            content_id='',
            publish_url='',
            raw_response=json.dumps(record, default=str) if not isinstance(record, (str, bytes)) else str(record),
            created_at=datetime.now().isoformat()
        )
        return self.save_publish_log(log)


# 全局数据库管理器实例
_db_manager = None

def get_db_manager() -> DatabaseManager:
    """获取数据库管理器单例"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager
