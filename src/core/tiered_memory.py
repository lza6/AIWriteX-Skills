#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Tiered Memory System - 5层记忆架构
灵感来源: Elite Longterm Memory + Agent Memory

Architecture:
┌─────────────────────────────────────────────────────┐
│  HOT RAM (L0)    →   SESSION-STATE.md              │
│  会话状态          →   当前任务上下文                │
│  容量: ~100KB      →    survives compaction        │
├─────────────────────────────────────────────────────┤
│  WARM STORE (L1) →   SQLite (semantic search)      │
│  语义存储          →   文章记录、实体、模式          │
│  容量: ~500MB      →   快速检索                     │
├─────────────────────────────────────────────────────┤
│  COLD STORE (L2) →   Markdown Files                │
│  冷存储            →   历史文章、每日日志            │
│  容量: ~1GB        →   人类可读                     │
├─────────────────────────────────────────────────────┤
│  ARCHIVE (L3)    →   MEMORY.md + daily/            │
│  归档              →   精选记忆、经验教训            │
│  容量: ~2GB        →   永久保存                     │
├─────────────────────────────────────────────────────┤
│  KNOWLEDGE (L4)  →   Git-Notes / Expert Rules      │
│  知识图谱          →   结构化决策、专家规则          │
│  容量: 无限        →   版本控制                     │
└─────────────────────────────────────────────────────┘
"""

import os
import json
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict, field
import threading

from .logger import get_logger

logger = get_logger(__name__)


@dataclass
class MemoryEntry:
    """通用记忆条目"""
    id: str
    content: str
    memory_type: str  # 'episodic' | 'semantic' | 'procedural'
    layer: str        # 'L0' | 'L1' | 'L2' | 'L3' | 'L4'
    timestamp: str
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    access_count: int = 0
    last_accessed: Optional[str] = None


class TieredMemoryManager:
    """
    5层记忆管理器
    实现 WAL (Write-Ahead Logging) 协议确保数据持久性
    """
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path or os.getcwd())
        self.data_dir = self.base_path / "data" / "memory"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # L0: Hot RAM - SESSION-STATE.md
        self.session_state_path = self.base_path / "SESSION-STATE.md"
        
        # L1: Warm Store - SQLite
        self.db_path = self.data_dir / "tiered_memory.db"
        self._init_sqlite()
        
        # L2: Cold Store - Markdown files
        self.cold_dir = self.data_dir / "cold"
        self.cold_dir.mkdir(exist_ok=True)
        
        # L3: Archive - MEMORY.md + daily/
        self.memory_md_path = self.base_path / "MEMORY.md"
        self.daily_dir = self.data_dir / "daily"
        self.daily_dir.mkdir(exist_ok=True)
        
        # L4: Knowledge - Git-Notes style
        self.knowledge_dir = self.data_dir / "knowledge"
        self.knowledge_dir.mkdir(exist_ok=True)
        
        self._lock = threading.RLock()
        
        logger.info(f"🧠 TieredMemoryManager initialized at {self.data_dir}")
    
    def _init_sqlite(self):
        """初始化 SQLite 数据库 (L1)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memory_entries (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    memory_type TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    tags TEXT,
                    metadata TEXT,
                    access_count INTEGER DEFAULT 0,
                    last_accessed TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS entities (
                    name TEXT PRIMARY KEY,
                    entity_type TEXT NOT NULL,
                    attributes TEXT,
                    mentions INTEGER DEFAULT 1,
                    last_updated TEXT
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_type ON memory_entries(memory_type)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp ON memory_entries(timestamp)
            """)
            
            conn.commit()
    
    # ==================== L0: Hot RAM ====================
    
    def update_session_state(self, state: Dict[str, Any], operation: str = "update"):
        """
        更新 L0 会话状态 (SESSION-STATE.md)
        WAL Protocol: 先写入状态，再响应用户
        """
        with self._lock:
            timestamp = datetime.now().isoformat()
            
            content = f"""# Session State

**Last Updated**: {timestamp}
**Operation**: {operation}

## Current Context

```json
{json.dumps(state, ensure_ascii=False, indent=2)}
```

## Active Decisions

"""
            # 添加决策记录
            decisions = state.get('decisions', [])
            if decisions:
                for d in decisions:
                    content += f"- **{d.get('type', 'Decision')}**: {d.get('content', '')}\n"
            else:
                content += "- No active decisions\n"
            
            content += f"\n## Working Buffer\n\n{state.get('working_buffer', 'Empty')}\n"
            
            # WAL: 原子写入
            temp_path = self.session_state_path.with_suffix('.tmp')
            temp_path.write_text(content, encoding='utf-8')
            temp_path.replace(self.session_state_path)
            
            logger.debug(f"💾 L0 Session state updated: {operation}")
    
    def read_session_state(self) -> Optional[Dict[str, Any]]:
        """读取当前会话状态"""
        if not self.session_state_path.exists():
            return None
        
        try:
            content = self.session_state_path.read_text(encoding='utf-8')
            # 提取 JSON 部分
            if '```json' in content:
                json_start = content.find('```json') + 7
                json_end = content.find('```', json_start)
                json_str = content[json_start:json_end].strip()
                return json.loads(json_str)
            return None
        except Exception as e:
            logger.error(f"Error reading session state: {e}")
            return None
    
    # ==================== L1: Warm Store ====================
    
    def store_warm(self, entry: MemoryEntry) -> str:
        """存储到 L1 (SQLite)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT OR REPLACE INTO memory_entries 
                   (id, content, memory_type, timestamp, tags, metadata)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    entry.id,
                    entry.content,
                    entry.memory_type,
                    entry.timestamp,
                    json.dumps(entry.tags, ensure_ascii=False),
                    json.dumps(entry.metadata, ensure_ascii=False)
                )
            )
            conn.commit()
        
        logger.debug(f"🔥 L1 Stored: {entry.id[:8]}... ({entry.memory_type})")
        return entry.id
    
    def search_warm(self, query: str, memory_type: str = None, 
                    limit: int = 10) -> List[MemoryEntry]:
        """语义搜索 L1 (简化实现，可接向量数据库)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            if memory_type:
                rows = conn.execute(
                    """SELECT * FROM memory_entries 
                       WHERE memory_type = ? AND content LIKE ?
                       ORDER BY timestamp DESC LIMIT ?""",
                    (memory_type, f"%{query}%", limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT * FROM memory_entries 
                       WHERE content LIKE ?
                       ORDER BY timestamp DESC LIMIT ?""",
                    (f"%{query}%", limit)
                ).fetchall()
            
            entries = []
            for row in rows:
                entries.append(MemoryEntry(
                    id=row['id'],
                    content=row['content'],
                    memory_type=row['memory_type'],
                    layer='L1',
                    timestamp=row['timestamp'],
                    tags=json.loads(row['tags'] or '[]'),
                    metadata=json.loads(row['metadata'] or '{}'),
                    access_count=row['access_count']
                ))
                
                # 更新访问计数
                conn.execute(
                    """UPDATE memory_entries 
                       SET access_count = access_count + 1, last_accessed = ?
                       WHERE id = ?""",
                    (datetime.now().isoformat(), row['id'])
                )
            
            conn.commit()
            return entries
    
    # ==================== L2: Cold Store ====================
    
    def store_cold(self, entry: MemoryEntry, filename: str = None) -> str:
        """存储到 L2 (Markdown 文件)"""
        if filename is None:
            date_str = datetime.now().strftime('%Y%m%d')
            filename = f"{date_str}_{entry.id[:8]}.md"
        
        file_path = self.cold_dir / filename
        
        content = f"""# {entry.memory_type.title()} - {entry.timestamp}

**ID**: {entry.id}
**Type**: {entry.memory_type}
**Tags**: {', '.join(entry.tags)}

## Content

{entry.content}

## Metadata

```json
{json.dumps(entry.metadata, ensure_ascii=False, indent=2)}
```

---
*Stored in Cold Store (L2)*
"""
        
        file_path.write_text(content, encoding='utf-8')
        logger.debug(f"❄️ L2 Stored: {filename}")
        return str(file_path)
    
    # ==================== L3: Archive ====================
    
    def add_to_archive(self, content: str, category: str = "general"):
        """添加到 L3 归档 (MEMORY.md)"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        entry = f"""\n## [{category}] {timestamp}

{content}

---
"""
        
        # 追加模式写入 MEMORY.md
        with open(self.memory_md_path, 'a', encoding='utf-8') as f:
            f.write(entry)
        
        logger.debug(f"📦 L3 Archived to MEMORY.md: {category}")
    
    def create_daily_log(self, entries: List[Dict[str, Any]]):
        """创建每日日志"""
        date_str = datetime.now().strftime('%Y-%m-%d')
        log_path = self.daily_dir / f"{date_str}.md"
        
        content = f"# Daily Log - {date_str}\n\n"
        
        for entry in entries:
            content += f"## {entry.get('time', 'Unknown')}\n\n"
            content += f"{entry.get('content', '')}\n\n"
        
        log_path.write_text(content, encoding='utf-8')
        logger.info(f"📝 Daily log created: {log_path}")
    
    # ==================== L4: Knowledge ====================
    
    def store_knowledge(self, name: str, knowledge_type: str, 
                        content: str, attributes: Dict[str, Any] = None):
        """存储到 L4 知识库 (专家规则等)"""
        type_dir = self.knowledge_dir / knowledge_type
        type_dir.mkdir(exist_ok=True)
        
        file_path = type_dir / f"{name}.md"
        
        timestamp = datetime.now().isoformat()
        
        md_content = f"""# {name}

**Type**: {knowledge_type}
**Created**: {timestamp}
**Version**: {attributes.get('version', '1.0') if attributes else '1.0'}

{content}

## Attributes

```json
{json.dumps(attributes or {}, ensure_ascii=False, indent=2)}
```
"""
        
        file_path.write_text(md_content, encoding='utf-8')
        logger.info(f"🎓 L4 Knowledge stored: {knowledge_type}/{name}")
        return str(file_path)
    
    # ==================== Cross-Layer Operations ====================
    
    def promote(self, entry_id: str, from_layer: str, to_layer: str):
        """跨层晋升记忆"""
        logger.info(f"⬆️ Promoting {entry_id} from {from_layer} to {to_layer}")
        
        # 根据源层和目标层执行相应操作
        if from_layer == 'L1' and to_layer == 'L3':
            # L1 -> L3: 重要记忆归档
            entries = self.search_warm("", limit=100)
            for e in entries:
                if e.id == entry_id:
                    self.add_to_archive(e.content, e.memory_type)
                    break
    
    def cleanup_old_memories(self, days: int = 30):
        """清理旧记忆，执行遗忘策略"""
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            # 删除旧且访问次数少的记忆
            conn.execute(
                """DELETE FROM memory_entries 
                   WHERE timestamp < ? AND access_count < 3""",
                (cutoff,)
            )
            conn.commit()
        
        logger.info(f"🧹 Cleaned up memories older than {days} days")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取记忆统计信息"""
        stats = {
            'L0_hot': self.session_state_path.exists(),
            'L1_warm': 0,
            'L2_cold': len(list(self.cold_dir.glob('*.md'))),
            'L3_archive': self.memory_md_path.exists(),
            'L4_knowledge': sum(1 for _ in self.knowledge_dir.rglob('*.md'))
        }
        
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM memory_entries"
            ).fetchone()
            stats['L1_warm'] = row[0] if row else 0
        
        return stats


# Singleton instance
_tiered_memory: Optional[TieredMemoryManager] = None


def get_tiered_memory(base_path: str = None) -> TieredMemoryManager:
    """获取 TieredMemoryManager 单例"""
    global _tiered_memory
    if _tiered_memory is None:
        _tiered_memory = TieredMemoryManager(base_path)
    return _tiered_memory
