#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - Configuration Management
Handles all configuration loading, validation, and management
"""
import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field, asdict

from .logger import get_logger

logger = get_logger(__name__)

# Default configuration
DEFAULT_CONFIG = {
    'ai': {
        'api_key': '',
        'api_url': 'https://gpt.qt.cool/v1/chat/completions',
        'model': 'deepseek-v3',
        'timeout': 120,
        'max_retries': 3,
        'retry_delay': 1.0,
    },
    'wechat': {
        'appid': '',
        'secret': '',
        'token_refresh_interval': 7200,
    },
    'image': {
        'provider': 'modelscope',
        'api_key': '',
        'api_base': '',
        'model': '',
        'timeout': 120,
    },
    'content': {
        'min_length': 800,
        'max_length': 3000,
        'default_platform': 'wechat',
        'auto_publish': False,
        'save_source': True,
    },
    'stages': {
        'init': {
            'enable_swarm': True,
            'swarm_agents': 4,
        },
        'writing': {
            'persona_framework': """设定：你是一位拥有10年经验的资深主编。你擅长创作极具深度、高信息密度的专业长文。
语气：专业、通透、且具亲和力。采用错落有致的长短句，利用拟人化转折词，确保内容具备'呼吸感'。""",
            'golden_opening': """前100字必须具'核爆级'钩子。强制选择一种切入：
(A) 颠覆性反常识真相；(B) 极致共鸣瞬间；(C) 无法拒绝的悬念。""",
            'value_rules': """1. 绝对去水印：严禁使用'总而言之'、'综上所述'、'让人不禁思考'等AI常用套话。
2. 叙事呼吸感：段落控制在60-150字，禁止过度碎片化。""",
            'style_wechat': '资深公众号主笔，擅长情绪钩子与深度长文。多用设问，引导共鸣。',
            'style_xiaohongshu': '生活方式博主。句式短促，大量Emoji，亲切语气清单化排版。',
            'style_zhihu': '专业领域答主。逻辑严密，多引用理论模型，稳健中立。',
            'style_douyin': '爆梗大师。黄金3秒开头，节奏快，多反转，口语化。',
            'style_toutiao': '资讯主编。客观中立，信息密度高，时效性强。',
            'style_baijiahao': 'SEO专家。结构清晰，关键词丰富，百度友好。',
        },
        'review': {
            'max_iterations': 3,
            'entropy_threshold': 60,
            'enable_anti_ai': True,
        },
        'visual': {
            'html_theme': 'modern',
            'image_placeholder': '[[IMAGE]]',
            'enable_compression': True,
            'max_image_width': 1920,
        },
    },
    'logging': {
        'level': 'INFO',
        'max_file_size': '10MB',
        'backup_count': 5,
    },
    'advanced': {
        'debug_mode': False,
        'save_intermediate': False,
        'parallel_stages': False,
    }
}


@dataclass
class AIConfig:
    """AI API configuration"""
    api_key: str = os.environ.get('AIWRITE_API_KEY', '')
    api_url: str = os.environ.get('AIWRITE_API_URL', 'https://gpt.qt.cool/v1/chat/completions')
    model: str = os.environ.get('AIWRITE_MODEL', 'deepseek-v3')
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 120
    max_retries: int = 3
    retry_delay: float = 1.0


@dataclass
class WeChatConfig:
    """WeChat configuration"""
    appid: str = ''
    secret: str = ''
    token_refresh_interval: int = 7200


@dataclass
class ContentConfig:
    """Content generation configuration"""
    min_length: int = 800
    max_length: int = 3000
    default_platform: str = 'wechat'
    auto_publish: bool = False
    save_source: bool = True


class Config:
    """Configuration manager singleton"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls, workspace_path: Path = None, silent: bool = False):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, workspace_path: Path = None, silent: bool = False):
        if hasattr(self, '_initialized') and self._initialized:
            return
            
        self.workspace = workspace_path or Path.cwd()
        self.workspace_path = self.workspace
        self.config = {}
        self.silent = silent
        
        # 配置文件路径
        self.local_config_path = self.workspace_path / 'config.yaml'
        self.home_config_path = Path.home() / '.aiwritex' / 'config.yaml'
        
        # 实际使用的配置文件路径（优先使用本地配置）
        if self.local_config_path.exists():
            self.config_path = self.local_config_path
        elif self.home_config_path.exists():
            self.config_path = self.home_config_path
        else:
            self.config_path = self.local_config_path  # 默认指向本地路径
        
        self._load_config()
        self._initialized = True
    
    def _load_config(self):
        """加载多级配置"""
        # 0. 先加载.env文件中的环境变量
        self._load_env_file()
        
        # 1. 默认配置
        self.config = {
            "ai": {
                "api_url": "https://api.openai.com/v1",
                "api_key": "",
                "model": "gpt-4-turbo",
                "temperature": 0.7,
                "max_tokens": 4096
            },
            "workspace": {
                "base_dir": str(self.workspace_path),
                "output_dir": "outputs"
            },
            "system": {
                "log_level": "INFO",
                "debug_mode": False
            },
            'wechat': {
                'appid': '',
                'secret': '',
                'token_refresh_interval': 7200,
            },
            'image': {
                'provider': 'modelscope',
                'api_key': '',
                'api_base': '',
                'model': '',
                'timeout': 120,
            },
            'content': {
                'min_length': 800,
                'max_length': 3000,
                'default_platform': 'wechat',
                'auto_publish': False,
                'save_source': True,
            },
            'stages': {
                'init': {
                    'enable_swarm': True,
                    'swarm_agents': 4,
                },
                'writing': {
                    'persona_framework': """设定：你是一位拥有10年经验的资深主编。你擅长创作极具深度、高信息密度的专业长文。
语气：专业、通透、且具亲和力。采用错落有致的长短句，利用拟人化转折词，确保内容具备'呼吸感'。""",
                    'golden_opening': """前100字必须具'核爆级'钩子。强制选择一种切入：
(A) 颠覆性反常识真相；(B) 极致共鸣瞬间；(C) 无法拒绝的悬念。""",
                    'value_rules': """1. 绝对去水印：严禁使用'总而言之'、'综上所述'、'让人不禁思考'等AI常用套话。
2. 叙事呼吸感：段落控制在60-150字，禁止过度碎片化。""",
                    'style_wechat': '资深公众号主笔，擅长情绪钩子与深度长文。多用设问，引导共鸣。',
                    'style_xiaohongshu': '生活方式博主。句式短促，大量Emoji，亲切语气清单化排版。',
                    'style_zhihu': '专业领域答主。逻辑严密，多引用理论模型，稳健中立。',
                    'style_douyin': '爆梗大师。黄金3秒开头，节奏快，多反转，口语化。',
                    'style_toutiao': '资讯主编。客观中立，信息密度高，时效性强。',
                    'style_baijiahao': 'SEO专家。结构清晰，关键词丰富，百度友好。',
                },
                'review': {
                    'max_iterations': 3,
                    'entropy_threshold': 60,
                    'enable_anti_ai': True,
                },
                'visual': {
                    'html_theme': 'modern',
                    'image_placeholder': '[[IMAGE]]',
                    'enable_compression': True,
                    'max_image_width': 1920,
                },
            },
            'logging': {
                'level': 'INFO',
                'max_file_size': '10MB',
                'backup_count': 5,
            },
            'advanced': {
                'debug_mode': False,
                'save_intermediate': False,
                'parallel_stages': False,
            }
        }
        
        # 2. 优先级: 环境变量 > 项目配置文件 > 默认
        # 修改点: 减少重复日志
        config_msg = []
        
        # 加载项目 config.yaml
        local_config = self.workspace_path / "config.yaml"
        if local_config.exists():
            try:
                with open(local_config, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data:
                        self._deep_update(self.config, data)
                        config_msg.append(f"Loaded config from {local_config}")
            except yaml.YAMLError as e:
                logger.warning(f"Error loading local config file: {e}")
        
        self._load_from_env()
        
        return self.config
    
    def _load_env_file(self):
        """Load environment variables from .env file"""
        # Try multiple locations for .env file
        env_paths = [
            self.workspace_path / ".env",
            Path(__file__).parent.parent.parent / ".env",  # project root
            Path.cwd() / ".env",
        ]
        
        for env_path in env_paths:
            if env_path.exists():
                try:
                    with open(env_path, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            # Skip comments and empty lines
                            if not line or line.startswith("#"):
                                continue
                            # Parse KEY=VALUE
                            if "=" in line:
                                key, _, value = line.partition("=")
                                key = key.strip()
                                value = value.strip()
                                # Remove quotes if present
                                if value.startswith('"') and value.endswith('"'):
                                    value = value[1:-1]
                                elif value.startswith("'") and value.endswith("'"):
                                    value = value[1:-1]
                                # Set environment variable if not already set
                                if key and not os.environ.get(key):
                                    os.environ[key] = value
                        logger.debug(f"Loaded environment from {env_path}")
                        break
                except Exception as e:
                    logger.warning(f"Error loading .env file: {e}")
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        env_mappings = {
            'AIWRITE_API_KEY': ['ai', 'api_key'],
            'AIWRITE_API_URL': ['ai', 'api_url'],
            'AIWRITE_MODEL': ['ai', 'model'],
            'WECHAT_APPID': ['wechat', 'appid'],
            'WECHAT_SECRET': ['wechat', 'secret'],
            'IMAGE_API_KEY': ['image', 'api_key'],
            'IMAGE_API_BASE': ['image', 'api_base'],
            'IMAGE_PROVIDER': ['image', 'provider'],
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.environ.get(env_var)
            if value:
                self._set_nested_value(self.config, config_path, value)
                logger.debug(f"Loaded {env_var} from environment")
    
    def _get_nested_value(self, config: dict, path: list) -> Any:
        """Get a nested value from config dict"""
        current = config
        for key in path:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        return current
    
    def _set_nested_value(self, config: dict, path: list, value: Any):
        """Set a nested value in config dict"""
        current = config
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[path[-1]] = value
    
    def _deep_update(self, base: dict, override: dict):
        """Deep merge override into base"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value

    def _merge_config(self, base: dict, override: dict):
        self._deep_update(base, override)
    
    def _deep_copy(self, obj: Any) -> Any:
        """Deep copy an object"""
        if isinstance(obj, dict):
            return {k: self._deep_copy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._deep_copy(item) for item in obj]
        else:
            return obj
    
    def save_config(self):
        """Save current configuration to file"""
        # Always save to local if it exists, otherwise to home
        save_path = self.local_config_path if self.local_config_path.exists() else self.home_config_path
        
        # Ensure parent directory exists
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
            logger.debug(f"Saved config to {save_path}")
        except IOError as e:
            logger.error(f"Error saving config: {e}")
            raise
    
    def load_config(self) -> Dict[str, Any]:
        """Load and return current configuration"""
        return self.config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key"""
        keys = key.split('.')
        return self._get_nested_value(self.config, keys) or default
    
    def set(self, key: str, value: Any):
        """Set configuration value by dot-notation key"""
        keys = key.split('.')
        self._set_nested_value(self.config, keys, value)
        self.save_config()
    
    def get_ai_config(self) -> AIConfig:
        """Get AI configuration as dataclass"""
        ai_config = self.config.get('ai', {})
        return AIConfig(**ai_config)
    
    def get_wechat_config(self) -> WeChatConfig:
        """Get WeChat configuration as dataclass"""
        wechat_config = self.config.get('wechat', {})
        return WeChatConfig(**wechat_config)
    
    def get_content_config(self) -> ContentConfig:
        """Get content configuration as dataclass"""
        content_config = self.config.get('content', {})
        return ContentConfig(**content_config)
    
    def get_stage_config(self, stage_name: str) -> Dict[str, Any]:
        """Get stage-specific configuration"""
        return self.config.get('stages', {}).get(stage_name, {})
    
    def init_config(self):
        """Initialize configuration with user input"""
        logger.info("🛠️  AIWriteX 配置初始化")
        logger.info("请提供以下配置信息（按Enter跳过使用默认值）：\n")
        
        # AI Configuration
        logger.info("📡 AI API 配置:")
        api_key = input(f"API Key [{self.get('ai.api_key', '')[:10]}...]: ").strip()
        if api_key:
            self.set('ai.api_key', api_key)
        
        api_url = input(f"API URL [{self.get('ai.api_url')}]: ").strip()
        if api_url:
            self.set('ai.api_url', api_url)
        
        model = input(f"Model [{self.get('ai.model')}]: ").strip()
        if model:
            self.set('ai.model', model)
        
        # WeChat Configuration
        logger.info("\n📱 微信公众号配置（可选）:")
        appid = input(f"AppID [{self.get('wechat.appid', '')[:10] if self.get('wechat.appid') else '未设置'}...]: ").strip()
        if appid:
            self.set('wechat.appid', appid)
        
        secret = input(f"Secret [{'已设置' if self.get('wechat.secret') else '未设置'}]: ").strip()
        if secret:
            self.set('wechat.secret', secret)
        
        # Content Configuration
        logger.info("\n📝 内容生成配置:")
        min_len = input(f"最小字数 [{self.get('content.min_length')}]: ").strip()
        if min_len:
            self.set('content.min_length', int(min_len))
        
        max_len = input(f"最大字数 [{self.get('content.max_length')}]: ").strip()
        if max_len:
            self.set('content.max_length', int(max_len))
        
        logger.info(f"\n✅ 配置已保存到: {self.local_config_path if self.local_config_path.exists() else self.home_config_path}")
    
    def validate(self) -> tuple[bool, list[str]]:
        """Validate configuration and return errors
        
        Note: AIWRITE_API_KEY is optional in OpenClaw mode,
        will use built-in AI when not configured.
        """
        errors = []
        warnings = []
        
        # Check AI API key (optional in OpenClaw mode)
        if not self.get('ai.api_key'):
            # In OpenClaw, this is OK - will use built-in AI
            if os.environ.get('OPENCLAW_SESSION'):
                logger.info("✅ OpenClaw detected - will use built-in AI (no API key needed)")
            else:
                warnings.append("AIWRITE_API_KEY not set - will prompt for configuration or use interactive mode")
        
        # Check WeChat config if publishing
        if self.get('content.auto_publish'):
            if not self.get('wechat.appid'):
                warnings.append("WECHAT_APPID not set (required for publishing)")
            if not self.get('wechat.secret'):
                warnings.append("WECHAT_SECRET not set (required for publishing)")
        
        # Log warnings but don't block
        for warning in warnings:
            logger.warning(f"⚠️  {warning}")
        
        return len(errors) == 0, errors


# Global config instance
_config = None

def get_config() -> Config:
    """Get global config instance"""
    global _config
    if _config is None:
        _config = Config()
    return _config


def reset_config():
    """Reset the global config and singleton instance (for testing)"""
    global _config
    _config = None
    Config._instance = None
    Config._initialized = False


if __name__ == '__main__':
    # Test configuration
    config = Config()
    
    print("Current Configuration:")
    print(json.dumps(config.config, indent=2, ensure_ascii=False))
    
    print("\nAI Config:")
    ai = config.get_ai_config()
    print(f"  Model: {ai.model}")
    print(f"  URL: {ai.api_url}")
    print(f"  Timeout: {ai.timeout}")
