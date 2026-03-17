#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布系统适配器 - 集成原项目发布功能
支持微信公众号、小红书、知乎、抖音、头条、百家号
"""

import sys
import os
from pathlib import Path
from typing import Dict, Optional, Any

# 添加原项目路径
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class PublisherAdapter:
    """
    发布系统适配器
    封装各平台发布功能
    """
    
    def __init__(self):
        self.platforms = {
            'wechat': {
                'name': '微信公众号',
                'enabled': True,
                'config_required': ['appid', 'secret'],
            },
            'xiaohongshu': {
                'name': '小红书',
                'enabled': False,  # 需要实现
                'config_required': [],
            },
            'zhihu': {
                'name': '知乎',
                'enabled': False,
                'config_required': [],
            },
            'douyin': {
                'name': '抖音',
                'enabled': False,
                'config_required': [],
            },
            'toutiao': {
                'name': '今日头条',
                'enabled': False,
                'config_required': [],
            },
            'baijiahao': {
                'name': '百家号',
                'enabled': False,
                'config_required': [],
            },
        }
    
    def get_platform_info(self, platform: str) -> Dict[str, Any]:
        """获取平台信息"""
        return self.platforms.get(platform, {
            'name': '未知平台',
            'enabled': False,
            'config_required': []
        })

    async def _publish_xiaohongshu(self, article: Dict, config: Dict) -> Dict:
        """Save to Xiaohongshu (Draft Template)"""
        # XHS typically requires mobile automation or unofficial APIs
        # We provide a structured template output for manual upload or upcoming automated tools
        return {
            "success": True,
            "platform": "xiaohongshu",
            "is_draft": True,
            "template": {
                "title": article.get("title", ""),
                "content": article.get("content", "") + "\n\n#AI写作 #自媒体 #内容创作",
                "images": article.get("images", [])
            },
            "message": "Draft template generated. Ready for portal upload."
        }

    async def _publish_zhihu(self, article: Dict, config: Dict) -> Dict:
        """Save to Zhihu (Draft Template)"""
        return {
            "success": True,
            "platform": "zhihu",
            "is_draft": True,
            "data": {
                "title": article.get("title", ""),
                "content": article.get("content", ""),
                "topics": article.get("tags", ["AI", "Writing"])
            },
            "message": "Zhihu draft data prepared."
        }
    
    def list_platforms(self) -> Dict[str, Dict]:
        """列出所有平台"""
        return self.platforms
    
    async def publish(self, file_path: str, platform: str, **kwargs) -> Dict[str, Any]:
        """
        发布文章到指定平台
        
        Args:
            file_path: 文章文件路径
            platform: 目标平台
            **kwargs: 额外参数 (包含文章内容、标题、摘要等，以及平台配置)
            
        Returns:
            发布结果
        """
        platform_info = self.get_platform_info(platform)
        
        if not platform_info['enabled']:
            return {
                'success': False,
                'error': f"平台 {platform_info['name']} 发布功能尚未实现",
                'platform': platform,
            }
        
        # 读取文章文件，并尝试解析为article字典
        article = kwargs.get('article', {})
        if not article.get('content'): # If content not provided in kwargs, read from file
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    article['content'] = f.read()
            except Exception as e:
                return {
                    'success': False,
                    'error': f"读取文件失败: {e}",
                    'platform': platform,
                }
        
        # 提取平台配置
        config = kwargs.get('config', {})
        
        # 尝试调用原项目发布功能
        try:
            if platform == 'wechat':
                return await self._publish_wechat(article, config)
            elif platform == 'xiaohongshu':
                return await self._publish_xiaohongshu(article, config)
            elif platform == 'zhihu':
                return await self._publish_zhihu(article, config)
            else:
                return {
                    'success': False,
                    'error': f"平台 {platform} 发布功能开发中",
                    'platform': platform,
                }
        except Exception as e:
            return {
                'success': False,
                'error': f"发布失败: {e}",
                'platform': platform,
            }
    
    async def _publish_wechat(self, article: Dict, config: Dict) -> Dict:
        """Publish to WeChat Official Account via API"""
        appid = config.get("appid") or os.environ.get("WECHAT_APPID")
        secret = config.get("secret") or os.environ.get("WECHAT_SECRET")
        
        if not appid or not secret:
            return {"success": False, "error": "Missing WECHAT_APPID or WECHAT_SECRET", "platform": "wechat"}

        token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={secret}"
        
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(token_url) as resp:
                    token_data = await resp.json()
                    token = token_data.get("access_token")
                    if not token:
                        return {"success": False, "error": f"Failed to get token: {token_data.get('errmsg')}", "platform": "wechat"}

                draft_url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"
                payload = {
                    "articles": [{
                        "title": article.get("title", "Untitled"),
                        "author": config.get("author", "AIWriteX"),
                        "digest": article.get("summary", "")[:120],
                        "content": article.get("content", ""),
                        "content_source_url": config.get("source_url", ""),
                        "need_open_comment": 1
                    }]
                }
                
                async with session.post(draft_url, json=payload) as resp:
                    result = await resp.json()
                    if "media_id" in result:
                        return {
                            "success": True, 
                            "platform": "wechat",
                            "media_id": result["media_id"],
                            "message": "Draft created successfully"
                        }
                    else:
                        return {"success": False, "error": result.get("errmsg", "Unknown WeChat error"), "platform": "wechat"}
        except ImportError:
            return {"success": False, "error": "aiohttp not installed", "platform": "wechat"}
        except Exception as e:
            return {"success": False, "error": str(e), "platform": "wechat"}

    async def _publish_xiaohongshu(self, article: Dict, config: Dict) -> Dict:
        """Save to Xiaohongshu (Draft Template)"""
        return {
            "success": True,
            "platform": "xiaohongshu",
            "is_draft": True,
            "template": {
                "title": article.get("title", ""),
                "content": article.get("content", "") + "\n\n#AI写作 #自媒体 #内容创作",
                "images": article.get("images", [])
            },
            "message": "Draft template generated. Ready for portal upload."
        }

    async def _publish_zhihu(self, article: Dict, config: Dict) -> Dict:
        """Save to Zhihu (Draft Template)"""
        return {
            "success": True,
            "platform": "zhihu",
            "is_draft": True,
            "data": {
                "title": article.get("title", ""),
                "content": article.get("content", ""),
                "topics": article.get("tags", ["AI", "Writing"])
            },
            "message": "Zhihu draft data prepared."
        }
    
    def check_config(self, platform: str) -> Dict[str, Any]:
        """检查平台配置状态"""
        platform_info = self.get_platform_info(platform)
        required = platform_info.get('config_required', [])
        
        missing = []
        for key in required:
            env_key = f"WECHAT_{key.upper()}" if platform == 'wechat' else f"{platform.upper()}_{key.upper()}"
            if not os.environ.get(env_key):
                missing.append(key)
        
        return {
            'platform': platform,
            'name': platform_info['name'],
            'enabled': platform_info['enabled'],
            'configured': len(missing) == 0,
            'missing_config': missing,
        }


# 全局适配器实例
_publisher_adapter = None

def get_publisher_adapter() -> PublisherAdapter:
    """获取发布适配器单例"""
    global _publisher_adapter
    if _publisher_adapter is None:
        _publisher_adapter = PublisherAdapter()
    return _publisher_adapter
