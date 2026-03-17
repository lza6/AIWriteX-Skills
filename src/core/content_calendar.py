#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 内容日历系统
参考: social-media-scheduler + crayfish-diary
自动规划和管理内容发布日历
"""

import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

from .logger import get_logger
from .tiered_memory import get_tiered_memory

logger = get_logger(__name__)


class ContentPillar(Enum):
    """内容支柱类型"""
    EDUCATION = "教育"           # 知识分享
    BEHIND_SCENES = "幕后"       # 幕后花絮
    CUSTOMER_STORY = "客户故事"  # 用户案例
    INDUSTRY_NEWS = "行业动态"   # 行业资讯
    TREND_ANALYSIS = "趋势分析"  # 趋势解读
    TIPS_TRICKS = "技巧干货"     # 实用技巧
    ENTERTAINMENT = "轻松娱乐"   # 轻松内容


class Platform(Enum):
    """支持的平台"""
    WECHAT = "wechat"
    XIAOHONGSHU = "xiaohongshu"
    ZHIHU = "zhihu"
    DOUYIN = "douyin"
    TOUTIAO = "toutiao"
    BAIJIAHAO = "baijiahao"


@dataclass
class ContentItem:
    """内容项"""
    id: str
    title: str
    topic: str
    platform: str
    pillar: str
    scheduled_date: str
    status: str  # planned, writing, review, ready, published
    created_at: str
    tags: List[str]
    notes: str = ""
    actual_publish_date: Optional[str] = None
    performance_score: Optional[float] = None


class ContentCalendar:
    """
    内容日历管理器
    
    功能:
    - 创建周/月内容计划
    - 内容支柱轮换
    - 自动排期
    - 发布跟踪
    """
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.calendar_dir = self.base_path / "data" / "calendar"
        self.calendar_dir.mkdir(parents=True, exist_ok=True)
        
        self.calendar_file = self.calendar_dir / "content_calendar.json"
        self.pillars_file = self.calendar_dir / "content_pillars.json"
        
        self.tiered_memory = get_tiered_memory()
        
        # 加载或初始化
        self._init_pillars()
        
        logger.info(f"📅 ContentCalendar initialized at {self.calendar_dir}")
    
    def _init_pillars(self):
        """初始化内容支柱配置"""
        if not self.pillars_file.exists():
            default_pillars = {
                "pillars": [
                    {"name": "教育", "weight": 0.3, "description": "知识分享和教程"},
                    {"name": "幕后", "weight": 0.15, "description": "创作过程和幕后花絮"},
                    {"name": "客户故事", "weight": 0.15, "description": "用户案例和成功故事"},
                    {"name": "行业动态", "weight": 0.15, "description": "行业新闻和资讯"},
                    {"name": "趋势分析", "weight": 0.15, "description": "深度分析和趋势解读"},
                    {"name": "轻松娱乐", "weight": 0.1, "description": "轻松有趣的内容"}
                ],
                "rotation_strategy": "weighted_random",
                "platform_preferences": {
                    "wechat": ["教育", "趋势分析", "客户故事"],
                    "xiaohongshu": ["幕后", "轻松娱乐", "客户故事"],
                    "zhihu": ["教育", "趋势分析", "行业动态"],
                    "douyin": ["轻松娱乐", "幕后", "教育"]
                }
            }
            self._save_pillars(default_pillars)
    
    def _save_pillars(self, pillars: Dict):
        """保存内容支柱配置"""
        with open(self.pillars_file, 'w', encoding='utf-8') as f:
            json.dump(pillars, f, ensure_ascii=False, indent=2)
    
    def _load_pillars(self) -> Dict:
        """加载内容支柱配置"""
        with open(self.pillars_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_calendar(self) -> List[Dict]:
        """加载日历"""
        if not self.calendar_file.exists():
            return []
        with open(self.calendar_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_calendar(self, items: List[Dict]):
        """保存日历"""
        with open(self.calendar_file, 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
    
    def create_weekly_plan(self, week_start: str = None, 
                          posts_per_week: int = 5,
                          platforms: List[str] = None) -> List[ContentItem]:
        """
        创建周计划
        
        Args:
            week_start: 周开始日期 (YYYY-MM-DD)，默认下周一
            posts_per_week: 每周发布数量
            platforms: 目标平台列表
        """
        if week_start is None:
            # 默认下周一
            today = datetime.now()
            days_until_monday = (7 - today.weekday()) % 7
            if days_until_monday == 0:
                days_until_monday = 7
            week_start_date = today + timedelta(days=days_until_monday)
            week_start = week_start_date.strftime("%Y-%m-%d")
        
        if platforms is None:
            platforms = ["wechat", "xiaohongshu"]
        
        pillars_config = self._load_pillars()
        pillars = [p["name"] for p in pillars_config["pillars"]]
        
        items = []
        start_date = datetime.strptime(week_start, "%Y-%m-%d")
        
        for i in range(posts_per_week):
            # 分散到一周的不同天 (周一到周五)
            scheduled = start_date + timedelta(days=i)
            
            # 根据平台偏好选择支柱
            platform = platforms[i % len(platforms)]
            platform_prefs = pillars_config.get("platform_preferences", {}).get(platform, pillars)
            pillar = platform_prefs[i % len(platform_prefs)]
            
            item = ContentItem(
                id=f"plan_{scheduled.strftime('%Y%m%d')}_{i}",
                title=f"{pillar}内容 - {scheduled.strftime('%m/%d')}",
                topic="待确定",
                platform=platform,
                pillar=pillar,
                scheduled_date=scheduled.strftime("%Y-%m-%d"),
                status="planned",
                created_at=datetime.now().isoformat(),
                tags=[pillar, platform],
                notes=""
            )
            items.append(item)
        
        # 保存到日历
        calendar = self._load_calendar()
        calendar.extend([asdict(item) for item in items])
        self._save_calendar(calendar)
        
        logger.info(f"✅ 创建了 {len(items)} 条周计划")
        return items
    
    def create_monthly_plan(self, year: int = None, month: int = None,
                           posts_per_week: int = 5) -> List[ContentItem]:
        """创建月计划"""
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
        
        items = []
        
        # 获取该月的所有周
        first_day = datetime(year, month, 1)
        if month == 12:
            last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1) - timedelta(days=1)
        
        # 找到第一个周一
        days_until_monday = (7 - first_day.weekday()) % 7
        first_monday = first_day + timedelta(days=days_until_monday)
        
        # 为每周创建计划
        current_monday = first_monday
        while current_monday <= last_day:
            week_items = self.create_weekly_plan(
                week_start=current_monday.strftime("%Y-%m-%d"),
                posts_per_week=posts_per_week
            )
            items.extend(week_items)
            current_monday += timedelta(days=7)
        
        logger.info(f"✅ 创建了 {len(items)} 条月计划 ({year}年{month}月)")
        return items
    
    def get_upcoming(self, days: int = 7) -> List[ContentItem]:
        """获取未来几天的计划"""
        calendar = self._load_calendar()
        today = datetime.now()
        upcoming = []
        
        for item in calendar:
            scheduled = datetime.strptime(item["scheduled_date"], "%Y-%m-%d")
            if 0 <= (scheduled - today).days <= days:
                upcoming.append(ContentItem(**item))
        
        return sorted(upcoming, key=lambda x: x.scheduled_date)
    
    def update_item(self, item_id: str, **updates) -> bool:
        """更新内容项"""
        calendar = self._load_calendar()
        
        for item in calendar:
            if item["id"] == item_id:
                item.update(updates)
                item["updated_at"] = datetime.now().isoformat()
                self._save_calendar(calendar)
                logger.info(f"✅ 更新了内容项: {item_id}")
                return True
        
        logger.warning(f"⚠️ 未找到内容项: {item_id}")
        return False
    
    def mark_published(self, item_id: str, performance_score: float = None):
        """标记为已发布"""
        updates = {
            "status": "published",
            "actual_publish_date": datetime.now().isoformat()
        }
        if performance_score:
            updates["performance_score"] = performance_score
        
        return self.update_item(item_id, **updates)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        calendar = self._load_calendar()
        
        total = len(calendar)
        published = sum(1 for item in calendar if item.get("status") == "published")
        planned = sum(1 for item in calendar if item.get("status") == "planned")
        writing = sum(1 for item in calendar if item.get("status") == "writing")
        ready = sum(1 for item in calendar if item.get("status") == "ready")
        
        # 按平台统计
        by_platform = {}
        for item in calendar:
            platform = item.get("platform", "unknown")
            by_platform[platform] = by_platform.get(platform, 0) + 1
        
        # 按支柱统计
        by_pillar = {}
        for item in calendar:
            pillar = item.get("pillar", "unknown")
            by_pillar[pillar] = by_pillar.get(pillar, 0) + 1
        
        return {
            "total": total,
            "published": published,
            "planned": planned,
            "writing": writing,
            "ready": ready,
            "by_platform": by_platform,
            "by_pillar": by_pillar,
            "completion_rate": published / total if total > 0 else 0
        }
    
    def export_to_markdown(self, output_path: str = None) -> str:
        """导出为Markdown格式"""
        if output_path is None:
            output_path = self.calendar_dir / "content_calendar.md"
        
        calendar = self._load_calendar()
        upcoming = self.get_upcoming(days=30)
        stats = self.get_stats()
        
        lines = [
            "# 📅 AIWriteX 内容日历",
            "",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            "## 📊 统计概览",
            "",
            f"- **总计划数**: {stats['total']}",
            f"- **已发布**: {stats['published']}",
            f"- **进行中**: {stats['writing']}",
            f"- **待发布**: {stats['ready']}",
            f"- **计划中的**: {stats['planned']}",
            f"- **完成率**: {stats['completion_rate']:.1%}",
            "",
            "## 📈 按平台分布",
            "",
        ]
        
        for platform, count in stats['by_platform'].items():
            lines.append(f"- {platform}: {count}")
        
        lines.extend([
            "",
            "## 🎯 按内容支柱分布",
            "",
        ])
        
        for pillar, count in stats['by_pillar'].items():
            lines.append(f"- {pillar}: {count}")
        
        lines.extend([
            "",
            "## 📅 未来30天计划",
            "",
            "| 日期 | 平台 | 支柱 | 主题 | 状态 |",
            "|------|------|------|------|------|",
        ])
        
        for item in upcoming:
            lines.append(
                f"| {item.scheduled_date} | {item.platform} | "
                f"{item.pillar} | {item.topic} | {item.status} |"
            )
        
        lines.extend([
            "",
            "---",
            "*由 AIWriteX 内容日历系统自动生成*",
        ])
        
        content = "\n".join(lines)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"✅ 日历已导出: {output_path}")
        return content


# 便捷函数
_content_calendar = None

def get_content_calendar(base_path: str = None) -> ContentCalendar:
    """获取内容日历管理器单例"""
    global _content_calendar
    if _content_calendar is None:
        _content_calendar = ContentCalendar(base_path)
    return _content_calendar
