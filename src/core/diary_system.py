#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 日记系统
参考: crayfish-diary
自动按年月日组织，支持标签和每日摘要
"""

import re
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict

from .logger import get_logger

logger = get_logger(__name__)


@dataclass
class DiaryEntry:
    """日记条目"""
    id: str
    title: str
    content: str
    tags: List[str]
    created_at: str
    updated_at: str
    file_path: str


class DiarySystem:
    """
    日记系统
    
    功能:
    - 自动按年月日目录组织
    - 智能标题提取
    - 标签支持
    - 每日README摘要
    """
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.diary_dir = self.base_path / "data" / "diary"
        self.diary_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"📔 DiarySystem initialized at {self.diary_dir}")
    
    def _get_today_dir(self) -> Path:
        """获取今天的目录"""
        now = datetime.now()
        today_dir = self.diary_dir / str(now.year) / f"{now.month:02d}" / f"{now.day:02d}"
        today_dir.mkdir(parents=True, exist_ok=True)
        return today_dir
    
    def _generate_filename(self, title: str = None) -> str:
        """生成文件名"""
        now = datetime.now()
        timestamp = now.strftime("%H-%M")
        
        if title:
            # 清理标题，用作文件名
            clean_title = re.sub(r'[^\w\u4e00-\u9fff\-]', '_', title[:30])
            return f"{timestamp}-{clean_title}.md"
        else:
            return f"{timestamp}-笔记.md"
    
    def _extract_title(self, content: str) -> str:
        """从内容中提取标题"""
        lines = content.strip().split('\n')
        
        # 尝试找到第一个非空行作为标题
        for line in lines:
            line = line.strip()
            if line and len(line) < 100:
                # 移除常见前缀
                for prefix in ['#', '##', '###', '-', '*', '1.', '2.', '3.']:
                    if line.startswith(prefix):
                        line = line[len(prefix):].strip()
                return line[:50]  # 限制长度
        
        return "未命名笔记"
    
    def _extract_tags(self, content: str) -> List[str]:
        """从内容中提取标签"""
        # 查找 #标签 格式
        tags = re.findall(r'#(\w+[\u4e00-\u9fff\w]*)', content)
        
        # 查找关键词
        keywords = {
            '会议': ['会议', '讨论', '决策'],
            '想法': ['想法', '思考', '灵感'],
            '任务': ['任务', 'TODO', '待办'],
            '学习': ['学习', '笔记', '总结'],
            '项目': ['项目', '开发', '代码'],
        }
        
        for tag, keywords_list in keywords.items():
            if any(kw in content for kw in keywords_list) and tag not in tags:
                tags.append(tag)
        
        return list(set(tags))[:5]  # 最多5个标签
    
    def create_entry(self, content: str, title: str = None, 
                    tags: List[str] = None) -> DiaryEntry:
        """
        创建日记条目
        
        Args:
            content: 日记内容
            title: 标题 (可选，自动提取)
            tags: 标签列表 (可选，自动提取)
        """
        # 提取标题
        if not title:
            title = self._extract_title(content)
        
        # 提取标签
        if tags is None:
            tags = self._extract_tags(content)
        
        # 生成文件名
        filename = self._generate_filename(title)
        today_dir = self._get_today_dir()
        file_path = today_dir / filename
        
        # 构建日记内容
        now = datetime.now()
        diary_content = f"""# {title}

**时间**: {now.strftime('%Y-%m-%d %H:%M')}  
**标签**: {', '.join([f'#{tag}' for tag in tags]) if tags else '无'}

---

{content}

---

*记录于 AIWriteX 日记系统*
"""
        
        # 保存文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(diary_content)
        
        # 创建条目对象
        entry = DiaryEntry(
            id=f"{now.strftime('%Y%m%d%H%M%S')}",
            title=title,
            content=content,
            tags=tags,
            created_at=now.isoformat(),
            updated_at=now.isoformat(),
            file_path=str(file_path)
        )
        
        # 更新每日摘要
        self._update_daily_summary(today_dir)
        
        logger.info(f"✅ 日记已保存: {file_path}")
        return entry
    
    def _update_daily_summary(self, day_dir: Path):
        """更新每日摘要 README"""
        readme_path = day_dir / "README.md"
        
        # 获取该目录下的所有日记文件
        entries = []
        for f in day_dir.glob("*.md"):
            if f.name != "README.md":
                stat = f.stat()
                entries.append({
                    'name': f.name,
                    'title': self._extract_title_from_file(f),
                    'time': datetime.fromtimestamp(stat.st_mtime).strftime("%H:%M"),
                    'path': str(f)
                })
        
        # 按时间排序
        entries.sort(key=lambda x: x['time'])
        
        # 生成摘要
        date_str = day_dir.parent.parent.name + "-" + day_dir.parent.name + "-" + day_dir.name
        
        lines = [
            f"# 📅 {date_str} 日记摘要",
            "",
            "## 记录列表",
            "",
        ]
        
        for i, entry in enumerate(entries, 1):
            lines.append(f"{i}. **{entry['time']}** [{entry['title']}]({entry['name']})")
        
        lines.extend([
            "",
            "---",
            f"*共 {len(entries)} 条记录*",
        ])
        
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
    
    def _extract_title_from_file(self, file_path: Path) -> str:
        """从文件中提取标题"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                first_line = f.readline().strip()
                if first_line.startswith('#'):
                    return first_line.lstrip('#').strip()
                return first_line[:30]
        except:
            return file_path.stem
    
    def get_entries(self, year: int = None, month: int = None, 
                   day: int = None, tag: str = None) -> List[DiaryEntry]:
        """获取日记条目"""
        entries = []
        
        # 确定搜索范围
        if year:
            search_dir = self.diary_dir / str(year)
            if month:
                search_dir = search_dir / f"{month:02d}"
                if day:
                    search_dir = search_dir / f"{day:02d}"
        else:
            search_dir = self.diary_dir
        
        if not search_dir.exists():
            return entries
        
        # 遍历查找所有日记文件
        for md_file in search_dir.rglob("*.md"):
            if md_file.name == "README.md":
                continue
            
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 解析内容
                title = self._extract_title_from_file(md_file)
                tags = self._extract_tags(content)
                
                # 如果指定了标签，过滤
                if tag and tag not in tags:
                    continue
                
                stat = md_file.stat()
                entry = DiaryEntry(
                    id=md_file.stem,
                    title=title,
                    content=content,
                    tags=tags,
                    created_at=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    updated_at=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    file_path=str(md_file)
                )
                entries.append(entry)
            except Exception as e:
                logger.warning(f"⚠️ 读取日记失败 {md_file}: {e}")
        
        # 按时间排序
        entries.sort(key=lambda x: x.created_at, reverse=True)
        return entries
    
    def search(self, keyword: str) -> List[DiaryEntry]:
        """搜索日记"""
        entries = []
        
        for md_file in self.diary_dir.rglob("*.md"):
            if md_file.name == "README.md":
                continue
            
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if keyword in content:
                    title = self._extract_title_from_file(md_file)
                    tags = self._extract_tags(content)
                    stat = md_file.stat()
                    
                    entry = DiaryEntry(
                        id=md_file.stem,
                        title=title,
                        content=content,
                        tags=tags,
                        created_at=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        updated_at=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        file_path=str(md_file)
                    )
                    entries.append(entry)
            except Exception as e:
                logger.warning(f"⚠️ 搜索日记失败 {md_file}: {e}")
        
        return entries
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_entries = 0
        total_words = 0
        by_year = {}
        by_tag = {}
        
        for md_file in self.diary_dir.rglob("*.md"):
            if md_file.name == "README.md":
                continue
            
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                total_entries += 1
                total_words += len(content)
                
                # 按年统计
                year = md_file.parent.parent.parent.name
                by_year[year] = by_year.get(year, 0) + 1
                
                # 按标签统计
                tags = self._extract_tags(content)
                for tag in tags:
                    by_tag[tag] = by_tag.get(tag, 0) + 1
            except:
                pass
        
        return {
            "total_entries": total_entries,
            "total_words": total_words,
            "by_year": by_year,
            "by_tag": by_tag,
            "avg_words_per_entry": total_words // total_entries if total_entries > 0 else 0
        }


# 便捷函数
_diary_system = None

def get_diary_system(base_path: str = None) -> DiarySystem:
    """获取日记系统单例"""
    global _diary_system
    if _diary_system is None:
        _diary_system = DiarySystem(base_path)
    return _diary_system
