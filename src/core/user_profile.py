#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 用户配置与引导系统
管理用户配置、使用记录、新手教程状态
"""

import os
import json
import time
from pathlib import Path
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class UserConfig:
    """用户配置"""
    api_key: str = ""
    api_url: str = ""
    model: str = ""
    image_api_key: str = ""
    image_provider: str = "modelscope"
    wechat_appid: str = ""
    wechat_secret: str = ""
    
@dataclass
class FeatureStatus:
    """功能状态"""
    text_generation: bool = False  # 文本生成
    image_generation: bool = False  # 图片生成
    wechat_publish: bool = False  # 微信发布
    trend_scraping: bool = True  # 热点爬取（本地功能）
    
@dataclass
class UserProfile:
    """用户档案"""
    first_use: bool = True
    tutorial_completed: bool = False
    config_completed: bool = False
    created_at: str = ""
    last_chat: str = ""
    chat_count: int = 0
    articles_generated: int = 0
    
class UserProfileManager:
    """用户档案管理器"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent.parent / "data" / "user"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        self.config_file = self.base_dir / "config.json"
        self.profile_file = self.base_dir / "profile.json"
        self.history_file = self.base_dir / "chat_history.jsonl"
        self.features_file = self.base_dir / "features.json"
        
        self._config: Optional[UserConfig] = None
        self._profile: Optional[UserProfile] = None
        
    def load_config(self) -> UserConfig:
        """加载用户配置（支持热重载）"""
        if self.config_file.exists():
            try:
                data = json.loads(self.config_file.read_text(encoding='utf-8'))
                self._config = UserConfig(**data)
            except Exception:
                self._config = UserConfig()
        else:
            self._config = UserConfig()
            # 尝试从环境变量加载
            self._load_from_env()
            
        return self._config
    
    def _load_from_env(self):
        """从环境变量加载配置"""
        if not self._config:
            self._config = UserConfig()
            
        self._config.api_key = os.environ.get('AIWRITE_API_KEY', '')
        self._config.api_url = os.environ.get('AIWRITE_API_URL', '')
        self._config.model = os.environ.get('AIWRITE_MODEL', '')
        self._config.image_api_key = os.environ.get('IMAGE_API_KEY', '')
        self._config.wechat_appid = os.environ.get('WECHAT_APPID', '')
        self._config.wechat_secret = os.environ.get('WECHAT_SECRET', '')
    
    def save_config(self, config: UserConfig = None) -> bool:
        """保存用户配置（热保存，立即生效）"""
        if config:
            self._config = config
        elif not self._config:
            return False
            
        try:
            self.config_file.write_text(
                json.dumps(asdict(self._config), indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            # 同时更新环境变量（热重载）
            self._sync_to_env()
            return True
        except Exception as e:
            print(f"❌ 保存配置失败: {e}")
            return False
    
    def _sync_to_env(self):
        """同步配置到环境变量（热重载关键）"""
        if self._config:
            os.environ['AIWRITE_API_KEY'] = self._config.api_key
            os.environ['AIWRITE_API_URL'] = self._config.api_url
            os.environ['AIWRITE_MODEL'] = self._config.model
            os.environ['IMAGE_API_KEY'] = self._config.image_api_key
            os.environ['IMAGE_PROVIDER'] = self._config.image_provider
            os.environ['WECHAT_APPID'] = self._config.wechat_appid
            os.environ['WECHAT_SECRET'] = self._config.wechat_secret
    
    def load_profile(self) -> UserProfile:
        """加载用户档案"""
        if self.profile_file.exists():
            try:
                data = json.loads(self.profile_file.read_text(encoding='utf-8'))
                self._profile = UserProfile(**data)
            except Exception:
                self._profile = self._create_default_profile()
        else:
            self._profile = self._create_default_profile()
            
        return self._profile
    
    def _create_default_profile(self) -> UserProfile:
        """创建默认档案"""
        return UserProfile(
            first_use=True,
            tutorial_completed=False,
            config_completed=False,
            created_at=datetime.now().isoformat(),
            chat_count=0
        )
    
    def save_profile(self, profile: UserProfile = None) -> bool:
        """保存用户档案"""
        if profile:
            self._profile = profile
        elif not self._profile:
            return False
            
        try:
            self.profile_file.write_text(
                json.dumps(asdict(self._profile), indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            return True
        except Exception as e:
            print(f"❌ 保存档案失败: {e}")
            return False
    
    def record_chat(self, user_message: str, ai_response: str = ""):
        """记录聊天记录"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user": user_message,
            "ai": ai_response
        }
        
        try:
            with open(self.history_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        except Exception as e:
            print(f"⚠️ 记录聊天失败: {e}")
        
        # 更新档案
        if self._profile:
            self._profile.chat_count += 1
            self._profile.last_chat = datetime.now().isoformat()
            self.save_profile()
    
    def get_chat_history(self, limit: int = 10) -> List[Dict]:
        """获取最近聊天记录"""
        if not self.history_file.exists():
            return []
            
        try:
            lines = self.history_file.read_text(encoding='utf-8').strip().split('\n')
            history = [json.loads(line) for line in lines if line]
            return history[-limit:]
        except Exception:
            return []
    
    def check_feature_status(self) -> FeatureStatus:
        """检查功能状态"""
        config = self.load_config()
        
        status = FeatureStatus()
        
        # 文本生成：需要 API Key
        status.text_generation = bool(config.api_key and config.api_url)
        
        # 图片生成：需要图片 API Key
        status.image_generation = bool(config.image_api_key)
        
        # 微信发布：需要微信配置
        status.wechat_publish = bool(config.wechat_appid and config.wechat_secret)
        
        # 热点爬取：本地功能，总是可用
        status.trend_scraping = True
        
        return status
    
    def get_feature_report(self) -> str:
        """生成功能状态报告"""
        config = self.load_config()
        status = self.check_feature_status()
        profile = self.load_profile()
        
        lines = [
            "\n📊 AIWriteX 功能状态报告",
            "=" * 50,
            "",
            "✅ 已配置功能：",
        ]
        
        if status.text_generation:
            lines.append(f"  ✓ 文章生成 (模型: {config.model or 'default'})")
        if status.image_generation:
            lines.append(f"  ✓ AI配图 (提供商: {config.image_provider})")
        if status.wechat_publish:
            lines.append("  ✓ 微信发布")
        if status.trend_scraping:
            lines.append("  ✓ 热点爬取")
            
        lines.extend([
            "",
            "⚠️  未配置功能（可选）：",
        ])
        
        if not status.text_generation:
            lines.append("  • 文章生成 - 需要配置 API Key")
        if not status.image_generation:
            lines.append("  • AI配图 - 需要配置图片生成 API")
        if not status.wechat_publish:
            lines.append("  • 微信发布 - 需要配置微信公众号")
            
        lines.extend([
            "",
            f"📈 使用统计：",
            f"  • 总对话次数: {profile.chat_count}",
            f"  • 生成文章数: {profile.articles_generated}",
            f"  • 首次使用: {'是' if profile.first_use else '否'}",
            f"  • 配置完成: {'是' if profile.config_completed else '否'}",
            "=" * 50,
        ])
        
        return '\n'.join(lines)
    
    def is_first_use(self) -> bool:
        """检查是否首次使用"""
        profile = self.load_profile()
        return profile.first_use
    
    def mark_tutorial_completed(self):
        """标记教程完成"""
        if self._profile:
            self._profile.tutorial_completed = True
            self._profile.first_use = False
            self.save_profile()
    
    def mark_config_completed(self):
        """标记配置完成"""
        if self._profile:
            self._profile.config_completed = True
            self.save_profile()
    
    def increment_article_count(self):
        """增加文章计数"""
        if self._profile:
            self._profile.articles_generated += 1
            self.save_profile()


# 全局实例
_user_manager = None

def get_user_manager() -> UserProfileManager:
    """获取全局用户管理器"""
    global _user_manager
    if _user_manager is None:
        _user_manager = UserProfileManager()
    return _user_manager
