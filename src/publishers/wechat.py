#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号发布器 - 支持草稿箱和群发接口
"""

import json
import time
from typing import Optional, Dict
import requests
from .base import BasePublisher, PublishResult

# 处理导入路径
try:
    from ..core.logger import get_logger
    from ..core.exceptions import PublishError, AuthenticationError
    logger = get_logger(__name__)
except ImportError:
    import logging
    logger = logging.getLogger(__name__)
    class PublishError(Exception): pass
    class AuthenticationError(Exception): pass


class WechatPublisher(BasePublisher):
    """微信公众号发布器"""
    
    platform_name = "wechat"
    platform_display = "微信公众号"
    
    API_BASE = "https://api.weixin.qq.com/cgi-bin"
    
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.appid = self.config.get('appid') or self.config.get('WECHAT_APPID')
        self.appsecret = self.config.get('appsecret') or self.config.get('WECHAT_SECRET')
        self.access_token: Optional[str] = None
        self.token_expire_time: float = 0
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.appid or not self.appsecret:
            logger.error("微信公众号配置不完整: 缺少 appid 或 appsecret")
            return False
        return True
    
    async def authenticate(self) -> bool:
        """获取 Access Token"""
        if not self.validate_config():
            return False
        
        # 检查 token 是否过期
        if self.access_token and time.time() < self.token_expire_time:
            return True
        
        try:
            url = f"{self.API_BASE}/token"
            params = {
                "grant_type": "client_credential",
                "appid": self.appid,
                "secret": self.appsecret
            }
            
            response = requests.get(url, params=params, timeout=30)
            data = response.json()
            
            if 'access_token' in data:
                self.access_token = data['access_token']
                # token 有效期 7200 秒，预留 300 秒缓冲
                self.token_expire_time = time.time() + data.get('expires_in', 7200) - 300
                self._authenticated = True
                logger.info("✅ 微信公众号认证成功")
                return True
            else:
                error_msg = data.get('errmsg', '未知错误')
                logger.error(f"❌ 微信公众号认证失败: {error_msg}")
                raise AuthenticationError(f"WeChat auth failed: {error_msg}")
                
        except Exception as e:
            logger.error(f"❌ 认证请求异常: {e}")
            raise AuthenticationError(f"WeChat auth error: {e}")
    
    async def upload_image(self, image_path: str) -> Optional[str]:
        """上传图片到微信素材库"""
        await self.authenticate()
        
        try:
            url = f"{self.API_BASE}/media/uploadimg?access_token={self.access_token}"
            
            with open(image_path, 'rb') as f:
                files = {'media': f}
                response = requests.post(url, files=files, timeout=60)
            
            data = response.json()
            if 'url' in data:
                logger.info(f"✅ 图片上传成功: {data['url']}")
                return data['url']
            else:
                logger.error(f"❌ 图片上传失败: {data}")
                return None
                
        except Exception as e:
            logger.error(f"❌ 图片上传异常: {e}")
            return None
    
    async def save_draft(self, title: str, content: str, **kwargs) -> PublishResult:
        """保存草稿到微信"""
        try:
            await self.authenticate()
            
            # 构造文章数据
            thumb_media_id = kwargs.get('thumb_media_id', '')
            author = kwargs.get('author', 'AIWriteX')
            digest = kwargs.get('digest', '')  # 摘要
            
            articles = [{
                "title": title,
                "author": author,
                "digest": digest,
                "content": content,
                "thumb_media_id": thumb_media_id,
                "need_open_comment": kwargs.get('need_open_comment', 1),
                "only_fans_can_comment": kwargs.get('only_fans_can_comment', 0)
            }]
            
            url = f"{self.API_BASE}/draft/add?access_token={self.access_token}"
            payload = {"articles": articles}
            
            # 修复乱码：使用 ensure_ascii=False 保持中文原样，并指定 charset=utf-8
            json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            response = requests.post(
                url,
                data=json_data,
                headers={'Content-Type': 'application/json; charset=utf-8'},
                timeout=60
            )
            
            data = response.json()
            
            if data.get('errcode') == 0 or 'media_id' in data:
                media_id = data.get('media_id')
                logger.info(f"✅ 草稿保存成功: {media_id}")
                return PublishResult(
                    success=True,
                    platform=self.platform_name,
                    content_id=media_id,
                    message=f"草稿已保存到微信公众号",
                    raw_response=data
                )
            else:
                error_msg = data.get('errmsg', '未知错误')
                logger.error(f"❌ 草稿保存失败: {error_msg}")
                return PublishResult(
                    success=False,
                    platform=self.platform_name,
                    message=f"保存失败: {error_msg}",
                    raw_response=data
                )
                
        except Exception as e:
            logger.error(f"❌ 保存草稿异常: {e}")
            raise PublishError(f"Save draft failed: {e}")
    
    async def publish(self, title: str, content: str, **kwargs) -> PublishResult:
        """
        发布文章（保存为草稿）
        注意：微信公众号个人账号无法直接群发，需要先保存草稿再手动发布
        """
        logger.info(f"📝 正在发布到微信公众号: {title}")
        
        # 先保存草稿
        result = await self.save_draft(title, content, **kwargs)
        
        if result.success:
            result.message = f"草稿已保存，请在微信公众平台手动发布"
            result.url = "https://mp.weixin.qq.com"
        
        return result
