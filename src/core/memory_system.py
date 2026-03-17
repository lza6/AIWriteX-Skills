#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 智能记忆系统
整合 Elite Longterm Memory + ClawMem + Agent Memory 的优秀实践
三层架构：Hot RAM -> Warm Store -> Cold Store
"""

import json
import sqlite3
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Union, Type, TypeVar
import re
import os
import numpy as np
from dataclasses import dataclass, field, asdict


from enum import Enum

class MemoryType(Enum):
    """记忆类型"""
    FACT = "fact"
    LESSON = "lesson"
    PREFERENCE = "preference"
    DECISION = "decision"
    ENTITY = "entity"

@dataclass
class MemoryEntry:
    """记忆条目"""
    id: str
    content: str
    category: str  # 'preference', 'lesson', 'decision', 'fact', 'entity'
    importance: float  # 0.0 - 1.0
    timestamp: str
    context: Dict[str, Any]
    access_count: int = 0
    last_accessed: str = None
    
    def __post_init__(self):
        if self.last_accessed is None:
            self.last_accessed = self.timestamp

@dataclass
class EntityEntry:
    """实体条目 (如品牌、人名、主题)"""
    name: str
    category: str  # 'brand', 'person', 'topic', 'platform'
    description: str
    mention_count: int = 1
    last_seen: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)


class HotRAM:
    """
    热内存 - 活跃工作记忆 (借鉴 elite-longterm-memory)
    存储当前会话的上下文， survives compaction
    """
    
    def __init__(self, workspace_path):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.session_file = self.workspace / "SESSION_STATE.md"
        self.buffer_file = self.workspace / "data" / "memory" / "working-buffer.md"
        self.buffer_file.parent.mkdir(parents=True, exist_ok=True)
        self.state: Dict[str, Any] = {}
        self._load()
    
    def _load(self):
        """加载会话状态并触发可能的恢复"""
        if self.session_file.exists():
            content = self.session_file.read_text(encoding='utf-8')
            self._parse_markdown(content)
        
        # 检查是否需要从 Working Buffer 恢复 (Compaction Recovery)
        if self.should_trigger_recovery():
            self.recover_from_buffer()
            
    def should_trigger_recovery(self) -> bool:
        """判断是否需要触发恢复流程"""
        # 如果 SESSION_STATE 几乎为空但 Buffer 有内容，可能发生了压缩
        if len(self.state.get('Recent Context', [])) < 2 and self.buffer_file.exists():
            return True
        return False
    
    def recover_from_buffer(self):
        """从 Working Buffer 恢复关键信息"""
        if not self.buffer_file.exists():
            return
            
        print("[Recovery] Potential context loss detected, recovering from Working Buffer...")
        content = self.buffer_file.read_text(encoding='utf-8')
        
        # 提取更正和决策 (支持中英文关键字，多行匹配)
        corrections = re.findall(r"(?:更正|correction)[:：]\s*(.*)", content, re.IGNORECASE | re.MULTILINE)
        decisions = re.findall(r"(?:决策|decision)[:：]\s*(.*)", content, re.IGNORECASE | re.MULTILINE)
        
        if corrections:
            # 去重并恢复
            for c in set(corrections):
                self.remember("Recent Context", f"RecoveredCorrection_{hashlib.md5(c.encode()).hexdigest()[:6]}", c)
        if decisions:
            for d in set(decisions):
                self.remember("Recent Context", f"RecoveredDecision_{hashlib.md5(d.encode()).hexdigest()[:6]}", d)
            
        print(f"[Recovery] Extracted {len(set(corrections))} corrections and {len(set(decisions))} decisions from Buffer.")
    
    def _parse_markdown(self, content: str):
        """解析 Markdown 格式的会话状态"""
        current_section = None
        for line in content.split('\n'):
            if line.startswith('## '):
                current_section = line[3:].strip()
                self.state[current_section] = []
            elif current_section and line.strip():
                self.state[current_section].append(line.strip())
    
    def save(self):
        """WAL协议：先写状态再响应"""
        lines = ["# SESSION_STATE.md - AIWriteX 活跃工作记忆", ""]
        lines.append(f"> Last Updated: {datetime.now().isoformat()}")
        lines.append("")
        
        for section, items in self.state.items():
            lines.append(f"## {section}")
            for item in items:
                lines.append(item)
            lines.append("")
        
        self.session_file.write_text('\n'.join(lines), encoding='utf-8')
        
        # 检查是否进入 Danger Zone (根据文件大小或条目数)
        self.check_danger_zone()
        
    def check_danger_zone(self):
        """工作缓冲区协议：在危险区记录所有交互"""
        # 这里简化判断：如果 SESSION_STATE 超过 10KB 认为进入 Danger Zone
        if self.session_file.exists() and self.session_file.stat().st_size > 10240:
            self.append_to_buffer("SYSTEM", "Context usage high, enabling detailed buffering.")
            
    def append_to_buffer(self, role: str, message: str):
        """追加到 Working Buffer"""
        timestamp = datetime.now().isoformat()
        entry = f"\n## [{timestamp}] {role}\n{message}\n"
        
        with open(self.buffer_file, 'a', encoding='utf-8') as f:
            f.write(entry)
            
    def wal_record(self, trigger_type: str, detail: str):
        """增强版 WAL 记录，专门处理更正、偏好和决策"""
        section = "Recent Context"
        if trigger_type == "correction":
            self.remember(section, f"Correction_{datetime.now().strftime('%H%M%S')}", detail)
        elif trigger_type == "decision":
            self.remember(section, f"Decision_{datetime.now().strftime('%H%M%S')}", detail)
        elif trigger_type == "preference":
            self.remember("User Preferences", f"Pref_{datetime.now().strftime('%H%M%S')}", detail)
        
        self.append_to_buffer("WAL", f"{trigger_type}: {detail}")
    
    def update(self, section: str, content: str):
        """更新工作记忆区块（简化接口）"""
        if section not in self.state:
            self.state[section] = []
        self.state[section] = [content]
        self.save()
    
    def set_temp(self, key: str, value: Any):
        """设置临时变量"""
        self.remember('Temp Variables', key, value)
    
    def get_temp(self, key: str) -> Any:
        """获取临时变量"""
        return self.recall('Temp Variables', key)
    
    def get_current_task(self) -> str:
        """获取当前任务"""
        tasks = self.state.get('Current Task', [])
        return tasks[0] if tasks else ""
    
    def remember(self, section: str, key: str, value: Any):
        """记录到工作记忆"""
        if section not in self.state:
            self.state[section] = []
        
        # 查找是否已存在相同的 key
        existing_idx = None
        for idx, item in enumerate(self.state[section]):
            if item.startswith(f"- {key}:"):
                existing_idx = idx
                break
        
        entry = f"- {key}: {json.dumps(value, ensure_ascii=False)}"
        
        if existing_idx is not None:
            self.state[section][existing_idx] = entry
        else:
            self.state[section].append(entry)
        
        # 立即保存（WAL协议）
        self.save()
    
    def recall(self, section: str, key: str = None) -> Any:
        """从工作记忆回忆"""
        if section not in self.state:
            return None
        
        if key is None:
            return self.state[section]
        
        for item in self.state[section]:
            if item.startswith(f"- {key}:"):
                try:
                    return json.loads(item.split(':', 1)[1].strip())
                except:
                    return item.split(':', 1)[1].strip()
        return None
    
    def get_current_task(self) -> str:
        """获取当前任务"""
        tasks = self.state.get('Current Task', [])
        return tasks[0] if tasks else ""
    
    def set_current_task(self, task: str):
        """设置当前任务"""
        self.state['Current Task'] = [task]
        self.save()


class WarmStore:
    """
    温存储 - 语义搜索记忆 (借鉴 claw-mem 3层检索)
    使用 SQLite + 简单向量相似度
    """
    
    def __init__(self, db_path):
        self.db_path = Path(db_path) if isinstance(db_path, str) else db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    category TEXT NOT NULL,
                    importance REAL DEFAULT 0.5,
                    timestamp TEXT NOT NULL,
                    context TEXT,
                    access_count INTEGER DEFAULT 0,
                    last_accessed TEXT
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_category ON memories(category)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_importance ON memories(importance DESC)
            """)
            
            # 实体表
            conn.execute("""
                CREATE TABLE IF NOT EXISTS entities (
                    name TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    description TEXT,
                    mention_count INTEGER DEFAULT 1,
                    last_seen TEXT,
                    metadata TEXT
                )
            """)
    
    def store(self, content: str, category: str = "fact", 
              importance: float = 0.5, context: Dict = None) -> str:
        """存储记忆"""
        memory_id = hashlib.md5(f"{content}{datetime.now()}".encode()).hexdigest()[:16]
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        try:
            # Ensure category is a string if it's an Enum
            cat_str = category.value if isinstance(category, MemoryType) else str(category)
            conn.execute(
                """INSERT INTO memories 
                   (id, content, category, importance, timestamp, context, last_accessed)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (memory_id, content, cat_str, importance, timestamp,
                 json.dumps(context or {}, ensure_ascii=False), timestamp)
            )
            conn.commit()
        finally:
            conn.close()
        
        return memory_id
    
    def record(self, content: str, category: str = "fact",
               importance: float = 0.5, context: Dict = None) -> str:
        """存储记忆（store的别名，保持API一致性）"""
        return self.store(content, category, importance, context)
    
    def retrieve_by_category(self, category: str) -> List[MemoryEntry]:
        """按分类检索记忆"""
        conn = sqlite3.connect(self.db_path)
        try:
            # Handle Enum or string
            cat_str = category.value if isinstance(category, MemoryType) else str(category)
            cursor = conn.execute(
                "SELECT * FROM memories WHERE category = ? ORDER BY timestamp DESC",
                (cat_str,)
            )
            
            results = []
            for row in cursor.fetchall():
                entry = MemoryEntry(
                    id=row[0],
                    content=row[1],
                    category=row[2],
                    importance=row[3],
                    timestamp=row[4],
                    context=json.loads(row[5]) if row[5] else {},
                    access_count=row[6],
                    last_accessed=row[7]
                )
                results.append(entry)
            
            return results
        finally:
            conn.close()
    
    def search(self, query: str, category: str = None, 
               limit: int = 5) -> List[MemoryEntry]:
        """
        增强语义搜索记忆 (结合重要性、时间衰减和关键词匹配)
        """
        query_lower = query.lower() if query else ""
        query_keywords = set(query_lower.split())
        
        conn = sqlite3.connect(self.db_path)
        try:
            if category:
                cursor = conn.execute(
                    "SELECT * FROM memories WHERE category = ?", (category,)
                )
            else:
                cursor = conn.execute("SELECT * FROM memories")
            
            results = []
            now = datetime.now()
            
            for row in cursor.fetchall():
                content = row[1]
                content_lower = content.lower()
                importance = row[3]
                timestamp = datetime.fromisoformat(row[4])
                
                # 1. 关键词得分 (Keyword Match Score)
                match_score = 0.0
                if query_lower:
                    if query_lower in content_lower:
                        match_score = 1.0
                    else:
                        content_keywords = set(content_lower.split())
                        if query_keywords:
                            overlap = len(query_keywords & content_keywords)
                            match_score = overlap / len(query_keywords)
                else:
                    match_score = 0.5 # 无查询时给个基础分
                
                # 2. 时间衰减 (Time Decay)
                # 假设记忆半衰期为 30 天
                days_old = (now - timestamp).days
                decay_factor = np.exp(-days_old / 30.0)
                
                # 3. 综合评分
                final_score = (match_score * 0.6 + importance * 0.3 + decay_factor * 0.1)
                
                if final_score > 0.1 or not query:
                    entry = MemoryEntry(
                        id=row[0],
                        content=content,
                        category=row[2],
                        importance=final_score, # 借用 importance 字段存储 final_score
                        timestamp=row[4],
                        context=json.loads(row[5]) if row[5] else {},
                        access_count=row[6],
                        last_accessed=row[7]
                    )
                    results.append(entry)
            
            # 按综合分数排序
            results.sort(key=lambda x: x.importance, reverse=True)
            
            # 更新访问计数
            for entry in results[:limit]:
                conn.execute(
                    "UPDATE memories SET access_count = access_count + 1, last_accessed = ? WHERE id = ?",
                    (datetime.now().isoformat(), entry.id)
                )
            conn.commit()
            
            return results[:limit]
        finally:
            conn.close()

    def store_entity(self, entity: EntityEntry):
        """存储或更新实体"""
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("""
                INSERT INTO entities (name, category, description, mention_count, last_seen, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    mention_count = mention_count + 1,
                    last_seen = EXCLUDED.last_seen,
                    description = COALESCE(EXCLUDED.description, description),
                    metadata = EXCLUDED.metadata
            """, (entity.name, entity.category, entity.description, 
                  entity.mention_count, entity.last_seen, json.dumps(entity.metadata, ensure_ascii=False)))
            conn.commit()
        finally:
            conn.close()

    def get_entities(self, category: str = None, limit: int = 10) -> List[EntityEntry]:
        """获取常见实体"""
        conn = sqlite3.connect(self.db_path)
        try:
            if category:
                cursor = conn.execute(
                    "SELECT * FROM entities WHERE category = ? ORDER BY mention_count DESC LIMIT ?",
                    (category, limit)
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM entities ORDER BY mention_count DESC LIMIT ?",
                    (limit,)
                )
            
            results = []
            for row in cursor.fetchall():
                results.append(EntityEntry(
                    name=row[0],
                    category=row[1],
                    description=row[2],
                    mention_count=row[3],
                    last_seen=row[4],
                    metadata=json.loads(row[5]) if row[5] else {}
                ))
            return results
        finally:
            conn.close()
    
    def get_lessons(self, outcome: str = None, limit: int = 5) -> List[MemoryEntry]:
        """获取经验教训（借鉴 agent-memory）"""
        with sqlite3.connect(self.db_path) as conn:
            if outcome:
                cursor = conn.execute(
                    """SELECT * FROM memories 
                       WHERE category = 'lesson' AND context LIKE ? 
                       ORDER BY timestamp DESC""",
                    (f'%"outcome": "{outcome}"%',)
                )
            else:
                cursor = conn.execute(
                    """SELECT * FROM memories 
                       WHERE category = 'lesson' 
                       ORDER BY timestamp DESC""",
                )
            
            results = []
            for row in cursor.fetchall()[:limit]:
                entry = MemoryEntry(
                    id=row[0],
                    content=row[1],
                    category=row[2],
                    importance=row[3],
                    timestamp=row[4],
                    context=json.loads(row[5]) if row[5] else {},
                    access_count=row[6],
                    last_accessed=row[7]
                )
                results.append(entry)
            
            return results


class ColdStore:
    """
    冷存储 - 持久化知识库 (借鉴 elite-longterm-memory)
    Markdown格式，人类可读
    """
    
    def __init__(self, workspace_path):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.memory_dir = self.workspace / "data" / "memory"
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # 主记忆文件
        self.memory_file = self.memory_dir / "MEMORY.md"
        
        # 每日日志目录
        self.daily_dir = self.memory_dir / "daily"
        self.daily_dir.mkdir(exist_ok=True)
    
    def archive(self, content: str, category: str = "general"):
        """归档长期记忆"""
        # 更新主记忆文件
        if not self.memory_file.exists():
            self.memory_file.write_text("# AIWriteX 长期记忆库\n\n", encoding='utf-8')
        
        # 追加到主记忆
        with open(self.memory_file, 'a', encoding='utf-8') as f:
            f.write(f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write(f"**类别**: {category}\n\n")
            f.write(content)
            f.write("\n---\n")
        
        # 同时保存到每日文件
        date_str = datetime.now().strftime('%Y-%m-%d')
        daily_file = self.daily_dir / f"{date_str}.md"
        
        with open(daily_file, 'a', encoding='utf-8') as f:
            f.write(f"\n## {datetime.now().strftime('%H:%M')}\n")
            f.write(content)
            f.write("\n\n")
    
    def record_decision(self, decision: str, rationale: str, context: Dict = None):
        """记录决策（借鉴 elite-longterm-memory 的 git-notes）"""
        content = f"""### 决策记录

**决策**: {decision}

**理由**: {rationale}

**上下文**: {json.dumps(context or {}, ensure_ascii=False, indent=2)}
"""
        self.archive(content, category="decision")
    
    def record_lesson(self, action: str, outcome: str, insight: str):
        """记录经验教训（借鉴 self-reflection）"""
        content = f"""### 经验教训

**行为**: {action}

**结果**: {outcome}

**洞察**: {insight}
"""
        self.archive(content, category="lesson")
    
    def archive_session(self, session_data: Dict):
        """归档会话数据（兼容接口）"""
        content = f"""### 会话归档

**主题**: {session_data.get('topic', 'N/A')}

**完成阶段**: {', '.join(session_data.get('stages_completed', []))}

**数据**: {json.dumps(session_data, ensure_ascii=False, indent=2)}
"""
        self.archive(content, category="session")
    
    def get_history(self, days: int = 7, limit: int = None) -> List[Dict]:
        """获取最近的历史记录"""
        history = []
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # 读取每日日志文件
        for daily_file in sorted(self.daily_dir.glob("*.md")):
            try:
                # 从文件名解析日期
                date_str = daily_file.stem
                file_date = datetime.strptime(date_str, "%Y-%m-%d")
                
                if file_date >= cutoff_date:
                    content = daily_file.read_text(encoding='utf-8')
                    history.append({
                        'date': date_str,
                        'content': content
                    })
            except:
                continue
        
        # 应用limit
        if limit and len(history) > limit:
            history = history[-limit:]
        
        return history
    
    def get_stats(self) -> Dict:
        """获取存储统计"""
        stats = {
            'total_entries': 0,
            'categories': {},
            'daily_files': len(list(self.daily_dir.glob("*.md")))
        }
        
        # 统计主记忆文件中的条目
        if self.memory_file.exists():
            content = self.memory_file.read_text(encoding='utf-8')
            stats['total_entries'] = content.count("## ")
        
        return stats


class MemoryManager:
    """
    记忆管理器 - 整合三层记忆系统
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace = workspace_path
        
        # 初始化三层存储
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.hot_ram = HotRAM(self.workspace)
        self.warm_store = WarmStore(self.workspace / "data" / "memory.db")
        self.cold_store = ColdStore(self.workspace)
    
    # ============ 快捷方法 ============
    
    def remember_preference(self, key: str, value: Any, importance: float = 0.8):
        """记录用户偏好"""
        # 写入 Hot RAM
        self.hot_ram.remember("User Preferences", key, value)
        
        # 同时写入 Warm Store
        content = f"用户偏好: {key} = {value}"
        self.warm_store.store(content, category="preference", importance=importance)
    
    def recall_preference(self, key: str) -> Any:
        """回忆用户偏好"""
        # 先查 Hot RAM
        value = self.hot_ram.recall("User Preferences", key)
        if value:
            return value
        
        # 再查 Warm Store
        results = self.warm_store.search(f"用户偏好: {key}", category="preference", limit=1)
        if results:
            return results[0].content
        
        return None
    
    def record_lesson(self, action: str, outcome: str, insight: str):
        """记录经验教训"""
        # 写入 Warm Store
        content = f"行为: {action}\n结果: {outcome}\n洞察: {insight}"
        context = {"action": action, "outcome": outcome, "insight": insight}
        self.warm_store.store(content, category="lesson", importance=0.9, context=context)
        
        # 归档到 Cold Store
        self.cold_store.record_lesson(action, outcome, insight)
    
    def get_lessons(self, outcome: str = None, limit: int = 5) -> List[str]:
        """获取经验教训"""
        entries = self.warm_store.get_lessons(outcome=outcome, limit=limit)
        return [e.content for e in entries]
    
    def record_decision(self, decision: str, rationale: str, context: Dict = None):
        """记录决策"""
        # 写入 Hot RAM
        self.hot_ram.remember("Decisions", decision, rationale)
        
        # 归档到 Cold Store
        self.cold_store.record_decision(decision, rationale, context)
    
    def get_relevant_context(self, query: str, limit: int = 3) -> str:
        """获取相关上下文（用于增强提示）"""
        # 从 Warm Store 搜索相关记忆
        memories = self.warm_store.search(query, limit=limit)
        
        if not memories:
            return ""
        
        context_parts = ["\n### 相关历史记忆\n"]
        for mem in memories:
            context_parts.append(f"- [{mem.category}] {mem.content[:100]}...")
        
        return "\n".join(context_parts)
    
    def get_user_style_hints(self) -> str:
        """获取用户写作风格提示"""
        # 从 Hot RAM 获取当前风格设置
        style = self.hot_ram.recall("Writing Style", "current")
        
        # 从 Warm Store 获取历史风格偏好
        preferences = self.warm_store.search("写作风格", category="preference", limit=3)
        
        hints = []
        if style:
            hints.append(f"当前风格: {style}")
        
        for pref in preferences:
            hints.append(f"- {pref.content}")
        
        return "\n".join(hints) if hints else ""
    
    def store(self, content: str, category: str = "fact",
              importance: float = 0.5, tags: List[str] = None, **kwargs) -> str:
        """存储记忆（快捷方法）
        
        Args:
            content: 记忆内容
            category: 类别 (fact/lesson/decision/preference/entity)
            importance: 重要性 0.0-1.0
            tags: 标签列表
            
        Returns:
            记忆ID
        """
        context = kwargs.get('context', {})
        if tags:
            context['tags'] = tags
        
        # 如果是实体，同步存储到实体表
        if category == "entity":
            entity_name = kwargs.get('entity_name')
            entity_type = kwargs.get('entity_type', 'topic')
    def store(self, content: str, category: Union[str, MemoryType], importance: float = 0.5, **kwargs):
        """[V31] 存储核心入口"""
        return self.warm_store.store(
            content=content,
            category=category,
            importance=importance,
            context=kwargs.get('context')
        )
        
    def retrieve(self, query: str, limit: int = 5, **kwargs) -> List[Dict]:
        """[Compatibility] 检索记忆"""
        # 兼容旧代码调用
        category = kwargs.get('category', MemoryType.FACT)
        return self.warm_store.retrieve(category=category)

    def track_entity(self, name: str, category: str, description: str = "", metadata: Dict = None):
        """跟踪实体"""
        entity = EntityEntry(
            name=name,
            category=category,
            description=description,
            metadata=metadata or {}
        )
        self.warm_store.store_entity(entity)

    def get_common_entities(self, category: str = None, limit: int = 10) -> List[EntityEntry]:
        """获取常用实体"""
        return self.warm_store.get_entities(category, limit)
    
    def retrieve(self, query: str = None, limit: int = 5, **kwargs) -> List[Dict]:
        """检索记忆（快捷方法）
        
        Args:
            query: 搜索关键词
            limit: 返回数量限制
            category: 可选的类别过滤
            
        Returns:
            记忆条目列表
        """
        category = kwargs.get('category')
        
        if query:
            results = self.warm_store.search(query, category=category, limit=limit)
        else:
            # 获取最近的记忆
            conn = sqlite3.connect(self.warm_store.db_path)
            try:
                cursor = conn.execute(
                    """SELECT id, content, category, importance, timestamp, context 
                       FROM memories 
                       WHERE category = ? OR ? IS NULL
                       ORDER BY timestamp DESC LIMIT ?""",
                    (category, category, limit)
                )
                results = []
                for row in cursor.fetchall():
                    results.append({
                        'id': row[0],
                        'content': row[1],
                        'category': row[2],
                        'importance': row[3],
                        'timestamp': row[4],
                        'context': json.loads(row[5]) if row[5] else {}
                    })
            finally:
                conn.close()
        
        return results


# 全局记忆管理器实例
_memory_manager: Optional[MemoryManager] = None


def get_memory_manager(workspace_path: Path = None) -> MemoryManager:
    """获取全局记忆管理器实例"""
    global _memory_manager
    if _memory_manager is None:
        if workspace_path is None:
            from .config import get_config
            workspace_path = get_config().workspace
        _memory_manager = MemoryManager(workspace_path)
    return _memory_manager

def reset_memory_system():
    """重置全局记忆管理器实例（用于测试）"""
    global _memory_manager
    _memory_manager = None



# 别名，保持兼容性
def get_memory_system(workspace_path: Path = None):
    """获取记忆系统（别名）"""
    return get_memory_manager(workspace_path)


if __name__ == "__main__":
    # 测试代码
    import shutil
    
    # 使用固定测试目录
    test_dir = Path(__file__).parent.parent.parent / "data" / ".test_memory"
    if test_dir.exists():
        shutil.rmtree(test_dir, ignore_errors=True)
    test_dir.mkdir(exist_ok=True)
    
    try:
        mm = MemoryManager(test_dir)
        
        # 测试偏好记忆
        mm.remember_preference("platform", "wechat", 0.9)
        print("✅ 记录偏好: platform = wechat")
        
        pref = mm.recall_preference("platform")
        print(f"✅ 回忆偏好: {pref}")
        
        # 测试经验教训
        mm.record_lesson(
            action="使用长标题发布",
            outcome="失败",
            insight="微信API标题限制64字节，需要截断"
        )
        print("✅ 记录经验教训")
        
        lessons = mm.get_lessons(limit=1)
        print(f"✅ 获取经验教训: {len(lessons)} 条")
        
        # 测试上下文检索
        context = mm.get_relevant_context("微信标题")
        print(f"✅ 检索相关上下文: {context[:100]}...")
        
        print("\n🎉 所有测试通过！")
        
    finally:
        # 延迟清理，确保SQLite连接已关闭
        import time
        time.sleep(0.5)
        try:
            shutil.rmtree(test_dir, ignore_errors=True)
        except:
            print(f"⚠️ 测试目录未完全清理: {test_dir}")