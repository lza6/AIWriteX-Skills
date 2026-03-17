#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 提醒系统
参考: ping-me
支持自然语言设置提醒，自动检测时区
"""

import os
import re
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict

from .logger import get_logger

logger = get_logger(__name__)


@dataclass
class Reminder:
    """提醒项"""
    id: str
    message: str
    remind_at: str
    created_at: str
    channel: str  # auto, wechat, email, etc.
    timezone: str
    status: str  # pending, triggered, cancelled
    language: str = "zh"


class ReminderSystem:
    """
    提醒系统
    
    功能:
    - 自然语言解析提醒时间
    - 多语言支持
    - 自动时区检测
    - 多种提醒渠道
    """
    
    # 时间关键词映射
    TIME_PATTERNS = {
        'zh': {
            r'(\d+)分钟后?': 'minutes',
            r'(\d+)小时后?': 'hours',
            r'(\d+)天后?': 'days',
            r'明天': 'tomorrow',
            r'后天': 'day_after_tomorrow',
            r'下周': 'next_week',
            r'今天': 'today',
            r'晚上': 'evening',
            r'早上': 'morning',
            r'下午': 'afternoon',
        },
        'en': {
            r'in (\d+) minutes?': 'minutes',
            r'in (\d+) hours?': 'hours',
            r'in (\d+) days?': 'days',
            r'tomorrow': 'tomorrow',
            r'next week': 'next_week',
            r'tonight': 'evening',
            r'this morning': 'morning',
            r'this afternoon': 'afternoon',
        }
    }
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.reminders_dir = self.base_path / "data" / "reminders"
        self.reminders_dir.mkdir(parents=True, exist_ok=True)
        
        self.reminders_file = self.reminders_dir / "reminders.json"
        self.config_file = self.reminders_dir / "config.json"
        
        # 初始化配置
        self._init_config()
        
        logger.info(f"⏰ ReminderSystem initialized at {self.reminders_dir}")
    
    def _init_config(self):
        """初始化配置"""
        if not self.config_file.exists():
            config = {
                "timezone": self._detect_timezone(),
                "default_channel": "auto",
                "language": "auto",
                "emoji": "⏰"
            }
            self._save_config(config)
    
    def _load_config(self) -> Dict:
        """加载配置"""
        with open(self.config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_config(self, config: Dict):
        """保存配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def _detect_timezone(self) -> str:
        """自动检测时区"""
        # 尝试从系统环境获取
        tz = os.environ.get('TZ', '')
        if tz:
            return tz
        
        # 默认时区
        return 'Asia/Shanghai'
    
    def _generate_id(self) -> str:
        """生成提醒ID"""
        import hashlib
        timestamp = str(time.time())
        return hashlib.md5(timestamp.encode()).hexdigest()[:8]
    
    def parse_natural_language(self, text: str, language: str = 'zh') -> Optional[datetime]:
        """
        解析自然语言时间
        
        支持:
        - "30分钟后"
        - "明天下午3点"
        - "下周二"
        - "in 30 minutes"
        """
        text_lower = text.lower()
        now = datetime.now()
        
        patterns = self.TIME_PATTERNS.get(language, self.TIME_PATTERNS['zh'])
        
        # 检查数字+单位模式
        for pattern, unit in patterns.items():
            match = re.search(pattern, text_lower)
            if match:
                if unit in ['minutes', 'hours', 'days']:
                    value = int(match.group(1))
                    if unit == 'minutes':
                        return now + timedelta(minutes=value)
                    elif unit == 'hours':
                        return now + timedelta(hours=value)
                    elif unit == 'days':
                        return now + timedelta(days=value)
                
                elif unit == 'tomorrow':
                    return now + timedelta(days=1)
                
                elif unit == 'day_after_tomorrow':
                    return now + timedelta(days=2)
                
                elif unit == 'next_week':
                    return now + timedelta(days=7)
                
                elif unit == 'today':
                    return now
                
                elif unit == 'evening':
                    return now.replace(hour=20, minute=0, second=0)
                
                elif unit == 'morning':
                    return now.replace(hour=9, minute=0, second=0)
                
                elif unit == 'afternoon':
                    return now.replace(hour=14, minute=0, second=0)
        
        # 尝试解析具体时间 (如 "15:30", "3:30pm")
        time_match = re.search(r'(\d{1,2}):(\d{2})', text)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
            
            # 检查是否是pm
            if 'pm' in text_lower or '下午' in text:
                if hour < 12:
                    hour += 12
            
            scheduled = now.replace(hour=hour, minute=minute, second=0)
            
            # 如果时间已过，设置为明天
            if scheduled < now:
                scheduled += timedelta(days=1)
            
            return scheduled
        
        return None
    
    def add(self, message: str, time_text: str = None, 
            channel: str = 'auto', language: str = 'auto') -> Optional[Reminder]:
        """
        添加提醒
        
        Args:
            message: 提醒内容
            time_text: 时间描述 (自然语言)
            channel: 提醒渠道
            language: 语言
        """
        config = self._load_config()
        
        if language == 'auto':
            # 简单检测语言
            if any('\u4e00' <= char <= '\u9fff' for char in message):
                language = 'zh'
            else:
                language = 'en'
        
        # 解析时间
        if time_text:
            remind_at = self.parse_natural_language(time_text, language)
        else:
            # 尝试从消息中解析时间
            remind_at = self.parse_natural_language(message, language)
        
        if not remind_at:
            logger.warning(f"⚠️ 无法解析时间: {time_text or message}")
            return None
        
        reminder = Reminder(
            id=self._generate_id(),
            message=message,
            remind_at=remind_at.isoformat(),
            created_at=datetime.now().isoformat(),
            channel=channel or config.get('default_channel', 'auto'),
            timezone=config.get('timezone', 'Asia/Shanghai'),
            status='pending',
            language=language
        )
        
        # 保存
        reminders = self._load_reminders()
        reminders.append(asdict(reminder))
        self._save_reminders(reminders)
        
        logger.info(f"✅ 提醒已设置: {message} @ {remind_at.strftime('%Y-%m-%d %H:%M')}")
        return reminder
    
    def list_reminders(self, status: str = 'pending') -> List[Reminder]:
        """列出提醒"""
        reminders = self._load_reminders()
        result = []
        
        for r in reminders:
            if status == 'all' or r.get('status') == status:
                result.append(Reminder(**r))
        
        # 按时间排序
        result.sort(key=lambda x: x.remind_at)
        return result
    
    def cancel(self, reminder_id: str) -> bool:
        """取消提醒"""
        reminders = self._load_reminders()
        
        for r in reminders:
            if r['id'] == reminder_id:
                r['status'] = 'cancelled'
                self._save_reminders(reminders)
                logger.info(f"✅ 提醒已取消: {reminder_id}")
                return True
        
        logger.warning(f"⚠️ 未找到提醒: {reminder_id}")
        return False
    
    def check_due(self) -> List[Reminder]:
        """检查到期的提醒"""
        reminders = self._load_reminders()
        now = datetime.now()
        due = []
        
        for r in reminders:
            if r['status'] == 'pending':
                remind_at = datetime.fromisoformat(r['remind_at'])
                if remind_at <= now:
                    due.append(Reminder(**r))
                    # 标记为已触发
                    r['status'] = 'triggered'
        
        if due:
            self._save_reminders(reminders)
        
        return due
    
    def _load_reminders(self) -> List[Dict]:
        """加载提醒列表"""
        if not self.reminders_file.exists():
            return []
        with open(self.reminders_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_reminders(self, reminders: List[Dict]):
        """保存提醒列表"""
        with open(self.reminders_file, 'w', encoding='utf-8') as f:
            json.dump(reminders, f, ensure_ascii=False, indent=2)
    
    def set_config(self, **kwargs):
        """设置配置"""
        config = self._load_config()
        config.update(kwargs)
        self._save_config(config)
        logger.info(f"✅ 配置已更新: {kwargs}")
    
    def get_config(self) -> Dict:
        """获取配置"""
        return self._load_config()


# 便捷函数
_reminder_system = None

def get_reminder_system(base_path: str = None) -> ReminderSystem:
    """获取提醒系统单例"""
    global _reminder_system
    if _reminder_system is None:
        _reminder_system = ReminderSystem(base_path)
    return _reminder_system
