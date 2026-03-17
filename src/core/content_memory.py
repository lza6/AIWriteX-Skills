#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 内容创作记忆系统
基于三层记忆架构：Episodic（事件）/ Semantic（知识）/ Procedural（流程）

灵感来源：memory-manager + elite-longterm-memory + agent-memory
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict, field
import hashlib
import re
from .memory_system import get_memory_manager, MemoryManager

from .logger import get_logger

logger = get_logger(__name__)


@dataclass
class EvolutionLog:
    """[V30] 记录 AI 的自主进化建议"""
    timestamp: str
    target_param: str
    old_value: Any
    new_value: Any
    reason: str
    evidence_score: float
    status: str = "pending" # pending | applied | rejected

@dataclass
class WritingPreference:
    """写作偏好（Semantic Memory）"""
    platform: str
    min_length: int
    max_length: int
    style: str
    common_topics: List[str]
    updated_at: str


@dataclass
class ArticleRecord:
    """文章记录（Episodic Memory）"""
    topic: str
    platform: str
    word_count: int
    quality_score: float
    created_at: str
    file_path: Optional[str] = None
    tags: List[str] = None
    quality_details: Dict[str, Any] = field(default_factory=dict) # [V31]


@dataclass
class WritingPattern:
    """写作模式（Procedural Memory）"""
    pattern_type: str  # 'opening', 'transition', 'ending', 'style'
    content: str
    usage_count: int = 0
    effectiveness: float = 0.5
    context: str = ""
    platform: str = "all"
    tags: List[str] = field(default_factory=list)
    content_hash: str = ""
    promoted: bool = False  # 是否已晋升为专家规则

@dataclass
class Entity:
    """实体记录（Semantic Memory - structured）"""
    name: str
    entity_type: str # persona | platform | project | tool | context
    attributes: Dict[str, Any]
    last_updated: str
    mentions: int = 1
    related_lessons: List[str] = field(default_factory=list) # [V31] 关联的教训ID

@dataclass
class Lesson:
    """[V31] 经验教训 (Failure-based Learning)"""
    id: str
    action: str
    outcome: str
    insight: str
    category: str  # e.g., 'quality', 'api', 'formatting'
    importance: float
    timestamp: str
    context: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)


class ContentMemory:
    """
    内容创作记忆管理器
    
    三层架构：
    1. Episodic: 记录每次创作事件（时间、主题、质量）
    2. Semantic: 存储知识（用户偏好、常用话题、风格）
    3. Procedural: 保存流程（成功开头/过渡/结尾模板）
    """
    
    def __init__(self, memory_dir: Optional[str] = None):
        if memory_dir is None:
            memory_dir = "data/memory"
        
        self.memory_dir = Path(memory_dir)
        self.episodic_dir = self.memory_dir / "episodic"
        self.semantic_dir = self.memory_dir / "semantic"
        self.procedural_dir = self.memory_dir / "procedural"
        self.entities_dir = self.memory_dir / "entities" # [V31]
        self.evolution_dir = self.memory_dir / "evolution" # [V30]
        self.lessons_dir = self.memory_dir / "lessons" # [V31]
        self.session_state_path = self.memory_dir / "SESSION-STATE.md"
        self.working_buffer_path = self.memory_dir / "working_buffer.md" # [V31]
        self.wal_dir = self.memory_dir / "wal"
        
        # [V31] 桥接到高级记忆管理器
        self.manager: MemoryManager = get_memory_manager(self.memory_dir.parent.parent)
        self.hot_ram = self.manager.hot_ram  # 暴露 Hot RAM 引用以供直接调用
        
        # 初始化目录结构
        self._init_directories()
        self._init_session_state()
        
        logger.info(f"✅ 内容记忆系统初始化完成: {memory_dir}")
    
    def _init_directories(self):
        """初始化记忆目录结构"""
        for dir_path in [self.episodic_dir, self.semantic_dir, self.procedural_dir, self.wal_dir, self.evolution_dir, self.lessons_dir, self.entities_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        self._init_working_buffer()

    def _init_session_state(self):
        """初始化 SESSION-STATE.md (HOT RAM)"""
        if not self.session_state_path.exists():
            content = """# SESSION-STATE.md — Active Working Memory

This file is the agent's "RAM" — survives compaction, restarts, distractions.

## Current Task
[None]

## Key Context
[None yet]

## Pending Actions
- [ ] None

## Recent Decisions
[None yet]

---
*Last updated: [timestamp]*
"""
            self.session_state_path.write_text(content.replace("[timestamp]", datetime.now().isoformat()), encoding='utf-8')

    def _init_working_buffer(self):
        """[V31] 初始化工作缓冲区 (Working Buffer)"""
        if not self.working_buffer_path.exists():
            content = f"""# Working Buffer (Danger Zone Log)
**Status:** ACTIVE
**Started:** {datetime.now().isoformat()}

---
"""
            self.working_buffer_path.write_text(content, encoding='utf-8')

    def log_to_buffer(self, role: str, message: str):
        """[V31] 记录到工作缓冲区 - 使用集成的 MemoryManager"""
        self.manager.hot_ram.append_to_buffer(role, message)

    def wal_record(self, trigger_type: str, detail: str):
        """[V31] 增强版 WAL 记录，支持更正、决策和偏好"""
        self.manager.hot_ram.wal_record(trigger_type, detail)

    def wal_log(self, type: str, data: Any):
        """Compatibility shim for wal_log"""
        self.manager.hot_ram.wal_record(type, str(data))

    def clear_working_buffer(self):
        """[V31] 清空缓冲区"""
        self.working_buffer_path.unlink(missing_ok=True)
        self._init_working_buffer()
    
    # ═══════════════════════════════════════════════════════════════
    # Episodic Memory - 记录创作事件
    # ═══════════════════════════════════════════════════════════════
    
    def record_article(self, topic: str, platform: str, word_count: int,
                      quality_score: float = 0.0, file_path: str = None, 
                      tags: List[str] = None, quality_details: Dict[str, Any] = None):
        """记录一次文章创作"""
        record = ArticleRecord(
            topic=topic,
            platform=platform,
            word_count=word_count,
            quality_score=quality_score,
            created_at=datetime.now().isoformat(),
            file_path=file_path,
            tags=tags or [],
            quality_details=quality_details or {}
        )
        
        # 按日期存储
        date_str = datetime.now().strftime("%Y-%m-%d")
        daily_file = self.episodic_dir / f"{date_str}.json"
        
        articles = []
        if daily_file.exists():
            with open(daily_file, 'r', encoding='utf-8') as f:
                articles = json.load(f)
        
        articles.append(asdict(record))
        
        with open(daily_file, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)
        
        logger.info(f"📝 已记录文章创作: {topic[:30]}...")
    
    def store_content(self, content: str, content_type: str = "article", metadata: dict = None) -> str:
        """存储内容（通用接口）
        
        Args:
            content: 内容文本
            content_type: 内容类型 (article/note/idea)
            metadata: 元数据字典
            
        Returns:
            存储ID
        """
        import hashlib
        content_id = hashlib.md5(f"{content}{datetime.now()}".encode()).hexdigest()[:16]
        
        # 根据类型存储到不同位置
        if content_type == "article":
            topic = metadata.get('topic', '未命名') if metadata else '未命名'
            platform = metadata.get('platform', 'wechat') if metadata else 'wechat'
            word_count = len(content)
            self.record_article(topic, platform, word_count)
        
        # 同时写入语义记忆
        self.semantic_file = self.semantic_dir / f"{content_type}_{content_id[:8]}.md"
        self.semantic_file.write_text(content, encoding='utf-8')
        
        return content_id
    
    def get_recent_articles(self, days: int = 7, limit: int = 10) -> List[ArticleRecord]:
        """获取近期文章记录"""
        articles = []
        
        for i in range(days):
            date_str = (datetime.now() - __import__('datetime').timedelta(days=i)).strftime("%Y-%m-%d")
            daily_file = self.episodic_dir / f"{date_str}.json"
            
            if daily_file.exists():
                with open(daily_file, 'r', encoding='utf-8') as f:
                    day_articles = json.load(f)
                    articles.extend([ArticleRecord(**a) for a in day_articles])
        
        # 按时间排序并限制数量
        articles.sort(key=lambda x: x.created_at, reverse=True)
        return articles[:limit]
    
    def get_topic_history(self, topic: Optional[str] = None, platform: Optional[str] = None) -> List[ArticleRecord]:
        """获取历史记录，支持按主题和平台过滤"""
        all_articles = []
        
        for daily_file in self.episodic_dir.glob("*.json"):
            try:
                with open(daily_file, 'r', encoding='utf-8') as f:
                    articles = json.load(f)
                    for article in articles:
                        # 过滤主题
                        if topic and topic.lower() not in article.get('topic', '').lower():
                            continue
                        # 过滤平台
                        if platform and platform.lower() != article.get('platform', '').lower():
                            continue
                            
                        # 处理 V31 之前的旧数据
                        if 'quality_details' not in article:
                            article['quality_details'] = {}
                            
                        all_articles.append(ArticleRecord(**article))
            except Exception: continue
        
        return sorted(all_articles, key=lambda x: x.created_at, reverse=True)

    def search_content(self, query: str) -> List[ArticleRecord]:
        """Compatibility shim: search articles by topic or platform"""
        return self.get_topic_history(topic=query)

    def get_top_performing_articles(self, dimension: str = "quality_score", limit: int = 5) -> List[ArticleRecord]:
        """[V31] 获取表现最好的文章"""
        all_history = self.get_topic_history()
        
        # 如果是按总分排
        if dimension == "quality_score":
            return sorted(all_history, key=lambda x: x.quality_score, reverse=True)[:limit]
        
        # 如果是按具体维度排（例如 'engagement'）
        def score_func(article):
            return article.quality_details.get(dimension, 0)
            
        return sorted(all_history, key=score_func, reverse=True)[:limit]
    
    # ═══════════════════════════════════════════════════════════════
    # Semantic Memory - 存储知识
    # ═══════════════════════════════════════════════════════════════
    
    def update_preferences(self, platform: str = None, min_length: int = None,
                          max_length: int = None, style: str = None,
                          common_topic: str = None):
        """更新写作偏好"""
        pref_file = self.semantic_dir / "preferences.json"
        
        # 加载现有偏好
        if pref_file.exists():
            with open(pref_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                pref = WritingPreference(**data)
        else:
            pref = WritingPreference(
                platform="wechat",
                min_length=800,
                max_length=3000,
                style="professional",
                common_topics=[],
                updated_at=datetime.now().isoformat()
            )
        
        # 更新字段
        if platform:
            pref.platform = platform
        if min_length:
            pref.min_length = min_length
        if max_length:
            pref.max_length = max_length
        if style:
            pref.style = style
        if common_topic and common_topic not in pref.common_topics:
            pref.common_topics.append(common_topic)
            pref.common_topics = pref.common_topics[-20:]  # 只保留最近20个
        
        pref.updated_at = datetime.now().isoformat()
        
        # 保存
        with open(pref_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(pref), f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 已更新写作偏好")
    
    def get_preferences(self) -> WritingPreference:
        """获取写作偏好"""
        pref_file = self.semantic_dir / "preferences.json"
        
        if pref_file.exists():
            with open(pref_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return WritingPreference(**data)
        
        return WritingPreference(
            platform="wechat",
            min_length=800,
            max_length=3000,
            style="professional",
            common_topics=[],
            updated_at=datetime.now().isoformat()
        )
    
    def learn_topic(self, topic: str, category: str, related_topics: List[str] = None):
        """学习话题知识"""
        topic_file = self.semantic_dir / "topics.json"
        
        topics = {}
        if topic_file.exists():
            with open(topic_file, 'r', encoding='utf-8') as f:
                topics = json.load(f)
        
        topic_hash = hashlib.md5(topic.encode()).hexdigest()[:8]
        
        if topic_hash not in topics:
            topics[topic_hash] = {
                "topic": topic,
                "category": category,
                "related_topics": related_topics or [],
                "article_count": 0,
                "first_seen": datetime.now().isoformat(),
                "last_used": datetime.now().isoformat()
            }
        
        topics[topic_hash]["article_count"] += 1
        topics[topic_hash]["last_used"] = datetime.now().isoformat()
        
        with open(topic_file, 'w', encoding='utf-8') as f:
            json.dump(topics, f, ensure_ascii=False, indent=2)

    def track_entity(self, name: str, entity_type: str, attributes: Dict[str, Any], lesson_id: str = None):
        """[V31] 跟踪特定实体的动态属性 - 使用底层 MemoryManager"""
        # 同步到新的 SQL 存储
        self.manager.track_entity(name, entity_type, description=str(attributes), metadata=attributes)
        
        # 保持旧的 JSON 文件存储以保证兼容性
        entity_file = self.entities_dir / f"{name.lower()}.json"
        entity_data = {
            "name": name,
            "type": entity_type,
            "first_seen": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "mentions": 1,
            "attributes": attributes,
            "related_lessons": []
        }
        
        if entity_file.exists():
            try:
                with open(entity_file, 'r', encoding='utf-8') as f:
                    old_data = json.load(f)
                entity_data["first_seen"] = old_data.get("first_seen", entity_data["first_seen"])
                entity_data["mentions"] = old_data.get("mentions", 0) + 1
                entity_data["related_lessons"] = old_data.get("related_lessons", [])
                current_attr = old_data.get("attributes", {})
                current_attr.update(attributes)
                entity_data["attributes"] = current_attr
            except Exception: pass
        
        if lesson_id and lesson_id not in entity_data["related_lessons"]:
            entity_data["related_lessons"].append(lesson_id)
            
        with open(entity_file, 'w', encoding='utf-8') as f:
            json.dump(entity_data, f, ensure_ascii=False, indent=2)

    def get_entity(self, name: str) -> Optional[Dict]:
        """[V31] 获取实体信息"""
        # 优先从 SQL 搜索 (更强)
        results = self.manager.warm_store.get_entities(limit=10)
        for e in results:
            if e.name.lower() == name.lower():
                return asdict(e)
        
        # 回退到 JSON
        entity_file = self.entities_dir / f"{name.lower()}.json"
        if entity_file.exists():
            try:
                with open(entity_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception: return None
        return None

    def search_entities(self, query: str) -> List[Dict]:
        """[V31] 搜索相关实体 - 使用高级检索"""
        # 从新 SQL 存储中检索
        results = self.manager.get_common_entities(limit=20)
        matched = []
        for e in results:
            if query.lower() in e.name.lower() or query.lower() in e.description.lower():
                matched.append(asdict(e))
        return matched
    
    def get_wal_statistics(self) -> Dict[str, int]:
        """[V31] 获取 WAL 原始数据统计"""
        stats = {"pending_logs": 0, "learning_logs": 0}
        if self.wal_dir.exists():
            learning_files = list(self.wal_dir.glob("learning_*.log"))
            stats["learning_logs"] = len(learning_files)
            stats["pending_logs"] = len(learning_files) # 简化：目前 pending 就是 learning
        return stats

    def get_top_topics(self, limit: int = 5) -> List[Dict]:
        """获取最常用的话题"""
        topic_file = self.semantic_dir / "topics.json"
        if not topic_file.exists(): return []
        
        with open(topic_file, 'r', encoding='utf-8') as f:
            topics = json.load(f)
            
        sorted_topics = sorted(topics.values(), key=lambda x: x['article_count'], reverse=True)
        return sorted_topics[:limit]
    
    # ═══════════════════════════════════════════════════════════════
    # Procedural Memory - 保存成功模式
    # ═══════════════════════════════════════════════════════════════
    
    def save_pattern(self, pattern_type: str, content: str, context: str,
                    platform: str = "all", effectiveness: float = 0.5, 
                    tags: List[str] = None, promoted: bool = False):
        """保存成功的写作模式"""
        pattern_file = self.procedural_dir / f"{pattern_type}s.json"
        
        patterns = []
        if pattern_file.exists():
            with open(pattern_file, 'r', encoding='utf-8') as f:
                patterns = json.load(f)
        
        # 检查是否已存在相似模式
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        
        existing = False
        for p in patterns:
            if p.get("content_hash") == content_hash:
                p["usage_count"] += 1
                p["effectiveness"] = (p["effectiveness"] + effectiveness) / 2
                if platform != "all": p["platform"] = platform
                if promoted: p["promoted"] = True
                existing = True
                
                # 自动晋升机制：如果使用次数多且效果好，标记为晋升
                if p["usage_count"] >= 5 and p["effectiveness"] >= 0.8:
                    if not p.get("promoted"):
                        p["promoted"] = True
                        logger.info(f"🏆 写作模式晋升为专家规则: {content_hash}")
                break
        
        if not existing:
            patterns.append({
                "content_hash": content_hash,
                "content": content,
                "context": context,
                "platform": platform,
                "usage_count": 1,
                "effectiveness": effectiveness,
                "tags": tags or [],
                "promoted": promoted,
                "created_at": datetime.now().isoformat()
            })
        
        # [V30] 情感共鸣专项路径：如果包含特定标签，同步更新到专项索引
        if tags and any(t in tags for t in ["humor", "literary", "joke", "prose"]):
            self._update_resonance_index(pattern_type, content_hash, tags)

        with open(pattern_file, 'w', encoding='utf-8') as f:
            json.dump(patterns, f, ensure_ascii=False, indent=2)
    
    def get_patterns(self, pattern_type: str, platform: str = None, 
                    context: str = None, min_effectiveness: float = 0.6,
                    only_promoted: bool = False) -> List[Dict]:
        """获取成功的写作模式"""
        pattern_file = self.procedural_dir / f"{pattern_type}s.json"
        
        if not pattern_file.exists():
            return []
        
        with open(pattern_file, 'r', encoding='utf-8') as f:
            patterns = json.load(f)
        
        # 过滤
        filtered = [p for p in patterns if p["effectiveness"] >= min_effectiveness]
        
        if only_promoted:
            filtered = [p for p in filtered if p.get("promoted")]
            
        if platform and platform != "all":
            filtered = [p for p in filtered if p.get("platform") in [platform, "all"]]
        
        if context:
            # 简单文本相关性过滤
            filtered = [p for p in filtered if context.lower() in p.get("context", "").lower()]
        
        return sorted(filtered, key=lambda x: x["effectiveness"], reverse=True)

    def _update_resonance_index(self, pattern_type: str, content_hash: str, tags: List[str]):
        """[V30] 更新情感共鸣索引档案"""
        index_file = self.procedural_dir / "resonance_index.json"
        index = {}
        if index_file.exists():
            try:
                with open(index_file, 'r', encoding='utf-8') as f:
                    index = json.load(f)
            except: pass
            
        for tag in tags:
            if tag in ["humor", "literary", "joke", "prose"]:
                if tag not in index: index[tag] = []
                if content_hash not in [item['hash'] for item in index[tag]]:
                    index[tag].append({
                        "hash": content_hash,
                        "type": pattern_type,
                        "added_at": datetime.now().isoformat()
                    })
        
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)

    def log_evolution(self, evolution: EvolutionLog):
        """[V30] 记录进化建议"""
        evo_file = self.evolution_dir / f"evo_{datetime.now().strftime('%Y%m%d')}.jsonl"
        with open(evo_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(asdict(evolution), ensure_ascii=False) + '\n')
            
    def get_pending_evolutions(self) -> List[EvolutionLog]:
        """[V30] 获取所有待审阅的进化建议"""
        evos = []
        for f in self.evolution_dir.glob("evo_*.jsonl"):
            with open(f, 'r', encoding='utf-8') as reader:
                for line in reader:
                    try:
                        data = json.loads(line)
                        if data.get("status") == "pending":
                            evos.append(EvolutionLog(**data))
                    except: continue
        return evos

    def get_resonance_patterns(self, resonance_type: str) -> List[Dict]:
        """[V30] 获取指定情感类型的模式内容"""
        index_file = self.procedural_dir / "resonance_index.json"
        if not index_file.exists(): return []
        
        with open(index_file, 'r', encoding='utf-8') as f:
            index = json.load(f)
            
        hashes = [item['hash'] for item in index.get(resonance_type, [])]
        if not hashes: return []
        
        all_patterns = []
        # 合并所有类型的模式进行查找
        for p_file in self.procedural_dir.glob("*s.json"):
            with open(p_file, 'r', encoding='utf-8') as f:
                patterns = json.load(f)
                all_patterns.extend([p for p in patterns if p.get('content_hash') in hashes])
        
        return all_patterns
    
    # ═══════════════════════════════════════════════════════════════
    # 智能推荐
    # ═══════════════════════════════════════════════════════════════
    
    def suggest_topic(self) -> Optional[str]:
        """基于历史推荐话题"""
        pref = self.get_preferences()
        
        if pref.common_topics:
            return pref.common_topics[-1]  # 返回最近的话题
        
        return None
    
    def suggest_platform(self, topic: str) -> str:
        """基于主题推荐平台"""
        # 查看该主题历史使用的平台
        history = self.get_topic_history(topic)
        
        if history:
            # 返回最常用的平台
            platforms = {}
            for article in history:
                platforms[article.platform] = platforms.get(article.platform, 0) + 1
            return max(platforms, key=platforms.get)
        
        # 否则返回用户偏好
        return self.get_preferences().platform
    
    def record_lesson(self, action: str, outcome: str, insight: str, 
                      category: str = "general", importance: float = 0.5, 
                      tags: List[str] = None, context: Dict[str, Any] = None):
        """[V31] 记录经验教训 (Failure-based Learning) - 集成到新架构"""
        lesson_id = hashlib.md5(f"{action}{outcome}{datetime.now()}".encode()).hexdigest()[:12]
        lesson = Lesson(
            id=lesson_id,
            action=action,
            outcome=outcome,
            insight=insight,
            category=category,
            importance=importance,
            timestamp=datetime.now().isoformat(),
            context=context or {},
            tags=tags or []
        )
        
        # 1. 写入 SQL Warm Store
        content = f"[{category.upper()}] 行为: {action} | 结果: {outcome} | 洞察: {insight}"
        self.manager.warm_store.store(content, category="lesson", importance=importance, context=asdict(lesson))
        
        # 2. 写入 Cold Store (持久化 Markdown)
        self.manager.cold_store.record_lesson(action, outcome, insight)
        
        # 3. 写入本地 JSON 存储 (兼容性)
        lesson_file = self.lessons_dir / f"{lesson_id}.json"
        with open(lesson_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(lesson), f, ensure_ascii=False, indent=2)
            
        logger.info(f"💡 [V31] 已记录经验教训: {insight[:30]}...")
        return lesson_id

    def get_lessons(self, category: str = None, outcome: str = None, limit: int = 5) -> List[Lesson]:
        """[V31] 获取经验教训"""
        lessons = []
        for f in self.lessons_dir.glob("*.json"):
            try:
                with open(f, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    if category and data.get('category') != category: continue
                    if outcome and outcome.lower() not in data.get('outcome', '').lower(): continue
                    lessons.append(Lesson(**data))
            except Exception: continue
        
        # 按重要性和时间排序
        lessons.sort(key=lambda x: (x.importance, x.timestamp), reverse=True)
        return lessons[:limit]

    def get_statistics(self) -> Dict:
        """获取创作统计"""
        stats = {
            "total_articles": 0,
            "total_words": 0,
            "avg_quality": 0.0,
            "platform_distribution": {},
            "recent_topics": []
        }
        
        all_articles = []
        for daily_file in self.episodic_dir.glob("*.json"):
            with open(daily_file, 'r', encoding='utf-8') as f:
                articles = json.load(f)
                all_articles.extend(articles)
        
        if all_articles:
            stats["total_articles"] = len(all_articles)
            stats["total_words"] = sum(a["word_count"] for a in all_articles)
            stats["avg_quality"] = sum(a["quality_score"] for a in all_articles) / len(all_articles)
            
            # 平台分布
            for article in all_articles:
                platform = article["platform"]
                stats["platform_distribution"][platform] = \
                    stats["platform_distribution"].get(platform, 0) + 1
        
        # 近期话题
        recent = self.get_recent_articles(days=30, limit=10)
        stats["recent_topics"] = [a.topic for a in recent]
        
        return stats

    # ═══════════════════════════════════════════════════════════════
    # HOT RAM & WAL - 实时状态与可靠性
    # ═══════════════════════════════════════════════════════════════

    def update_session_state(self, task: str = None, context: str = None, 
                             actions: List[str] = None, decisions: List[str] = None):
        """更新 HOT RAM (SESSION-STATE.md) - 遵循 WAL 协议：先写状态后响应"""
        try:
            # 读取当前状态
            content = ""
            if self.session_state_path.exists():
                content = self.session_state_path.read_text(encoding='utf-8')
            
            if not content:
                self._init_session_state()
                content = self.session_state_path.read_text(encoding='utf-8')

            # 解析现有部分
            
            def get_section(name, text):
                pattern = rf"## {name}\n(.*?)(?=\n##|---|$)"
                match = re.search(pattern, text, re.DOTALL)
                return match.group(1).strip() if match else ""

            current_task = task if task else get_section("Current Task", content)
            current_context = context if context else get_section("Key Context", content)
            
            # 处理待办事项
            if actions:
                current_actions = "\n".join([f"- [ ] {a}" for a in actions])
            else:
                current_actions = get_section("Pending Actions", content)
                if not current_actions: current_actions = "- [ ] None"

            # 处理决策
            if decisions:
                new_decisions = "\n".join([f"- {d}" for d in decisions])
                old_decisions = get_section("Recent Decisions", content)
                if old_decisions and old_decisions != "[None yet]":
                    current_decisions = new_decisions + "\n" + old_decisions
                else:
                    current_decisions = new_decisions
            else:
                current_decisions = get_section("Recent Decisions", content)
                if not current_decisions: current_decisions = "[None yet]"

            # 限制决策历史长度
            decision_lines = current_decisions.split('\n')
            if len(decision_lines) > 20:
                current_decisions = "\n".join(decision_lines[:20])

            # 重构 Markdown
            new_content = f"""# SESSION-STATE.md — Active Working Memory

This file is the agent's "RAM" — survives compaction, restarts, distractions.

## Current Task
{current_task if current_task else '[None]'}

## Key Context
{current_context if current_context else '[None yet]'}

## Pending Actions
{current_actions}

## Recent Decisions
{current_decisions}

---
*Last updated: {datetime.now().isoformat()}*
"""
            # 原子化写入：先写临时文件再重命名 (Windows 下需处理原有文件)
            temp_path = self.session_state_path.with_suffix('.tmp')
            temp_path.write_text(new_content, encoding='utf-8')
            
            if self.session_state_path.exists():
                self.session_state_path.unlink()
            temp_path.rename(self.session_state_path)
            
            logger.debug(f"⚡ HOT RAM 已原子化更新: {task[:20] if task else 'context'}")
        except Exception as e:
            logger.error(f"❌ 更新 SESSION-STATE 失败: {e}")

    def wal_log(self, data_type: str, data: Any):
        """写入 WAL 日志 (原子化)"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            log_file = self.wal_dir / f"{data_type}_{timestamp}.log"
            temp_log = log_file.with_suffix('.tmp')
            
            with open(temp_log, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)
            
            temp_log.rename(log_file)
            logger.debug(f"💾 WAL 日志已原子化写入: {data_type}")
        except Exception as e:
            logger.error(f"❌ 写入 WAL 日志失败: {e}")

    def wal_checkpoint(self):
        """检查点：将 WAL 日志同步到持久化存储"""
        log_files = sorted(self.wal_dir.glob("*.log"))
        if not log_files:
            return
            
        logger.info(f"🔄 正在处理 {len(log_files)} 条 WAL 日志...")
        for log_file in log_files:
            try:
                name_parts = log_file.stem.split('_')
                data_type = name_parts[0]
                
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if data_type == "article":
                    self.record_article(**data)
                elif data_type == "pattern":
                    self.save_pattern(**data)
                elif data_type == "pref":
                    self.update_preferences(**data)
                
                log_file.unlink() # 处理完删除
            except Exception as e:
                logger.error(f"❌ 处理 WAL 日志 {log_file.name} 失败: {e}")
        logger.info("✅ WAL 检查点完成")


# 全局内容记忆实例
_content_memory: Optional[ContentMemory] = None

def get_content_memory(memory_dir: Path = None) -> ContentMemory:
    """获取全局内容记忆实例"""
    global _content_memory
    if _content_memory is None:
        if memory_dir is None:
            from .config import get_config
            memory_dir = get_config().workspace / "data" / "memory"
        _content_memory = ContentMemory(memory_dir)
    return _content_memory

def reset_content_memory():
    """重置全局内容记忆实例（用于测试）"""
    global _content_memory
    _content_memory = None
