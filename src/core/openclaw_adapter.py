#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - OpenClaw AI Adapter
适配OpenClaw内置AI，当没有外部API时直接使用当前对话的AI
"""
import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from .logger import get_logger

logger = get_logger(__name__)


@dataclass
class OpenClawResponse:
    """OpenClaw AI响应结构"""
    content: str
    usage: Dict[str, int]
    model: str = "openclaw-ai"
    finish_reason: str = "stop"


class OpenClawAdapter:
    """
    OpenClaw AI适配器
    
    当没有配置外部API时，直接使用OpenClaw当前对话的AI
    通过stdout/stdin或文件与OpenClaw通信
    """
    
    def __init__(self):
        self.use_openclaw_ai = True
        logger.info("✅ OpenClaw适配器初始化完成，将使用OpenClaw内置AI")
    
    def is_available(self) -> bool:
        """检查是否在OpenClaw环境中"""
        # 检查OpenClaw环境变量
        openclaw_indicators = [
            'OPENCLAW_SESSION',
            'OPENCLAW_CONTEXT',
            'OPENCLAW_WORKSPACE',
            'CLAWDBOT_HOME',
            'MOLTBOT_HOME'
        ]
        
        for indicator in openclaw_indicators:
            if os.environ.get(indicator):
                logger.debug(f"检测到OpenClaw环境: {indicator}")
                return True
        
        # 检查是否在skills目录下运行
        cwd = Path.cwd()
        if 'skills' in str(cwd) or '.openclaw' in str(cwd):
            return True
            
        return True  # 默认假设在OpenClaw环境中
    
    def chat_completion(self, 
                       messages: List[Dict[str, str]],
                       temperature: float = 0.7,
                       max_tokens: int = 4000) -> OpenClawResponse:
        """
        调用OpenClaw AI
        
        实现方式：通过输出特殊格式的请求，让OpenClaw捕获并响应
        """
        # 构建用户提示
        user_prompt = self._build_prompt(messages)
        
        logger.info("🤖 调用OpenClaw内置AI...")
        logger.debug(f"Prompt长度: {len(user_prompt)} 字符")
        
        # 输出OpenClaw可识别的请求格式
        # OpenClaw会捕获这个输出并使用AI响应
        request = {
            "type": "openclaw_ai_request",
            "prompt": user_prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "system": "你是一个专业的内容创作助手，擅长撰写高质量的文章。"
        }
        
        # 输出到stderr，这样OpenClaw可以捕获
        print(f"\n[OPENCLAW_AI_REQUEST]{json.dumps(request, ensure_ascii=False)}[/OPENCLAW_AI_REQUEST]\n", 
              file=sys.stderr, flush=True)
        
        # 同时输出到stdout，让用户看到
        print("\n" + "="*60)
        print("📝 AI写作请求")
        print("="*60)
        print(f"\n{user_prompt[:500]}...")
        print("\n" + "="*60)
        
        # 返回一个占位响应
        # 实际响应将由OpenClaw提供
        return OpenClawResponse(
            content="[等待OpenClaw AI响应...]",
            usage={"prompt_tokens": len(user_prompt), "completion_tokens": 0, "total_tokens": len(user_prompt)},
            model="openclaw-ai",
            finish_reason="waiting"
        )
    
    def _build_prompt(self, messages: List[Dict[str, str]]) -> str:
        """从消息列表构建提示词"""
        prompt_parts = []
        
        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            
            if role == 'system':
                prompt_parts.append(f"【系统指令】\n{content}\n")
            elif role == 'user':
                prompt_parts.append(f"【用户】\n{content}\n")
            elif role == 'assistant':
                prompt_parts.append(f"【助手】\n{content}\n")
        
        return "\n".join(prompt_parts)


class HybridLLMClient:
    """
    混合LLM客户端
    
    优先级：
    1. 外部API（如果配置了有效的API key）
    2. OpenClaw内置AI（如果在OpenClaw环境中）
    3. 模拟模式（用于测试）
    """
    
    def __init__(self, api_key: str = None, api_url: str = None, model: str = None):
        self.api_key = api_key
        self.api_url = api_url
        self.model = model
        
        # Only load from config if not provided
        if not self.api_key or not self.api_url:
            from .config import get_config
            config = get_config()
            ai_config = config.get_ai_config() if hasattr(config, 'get_ai_config') else config.get('ai', {})
            
            if not self.api_key:
                self.api_key = ai_config.get('api_key', '') if isinstance(ai_config, dict) else getattr(ai_config, 'api_key', '')
            if not self.api_url:
                self.api_url = ai_config.get('api_url', '') if isinstance(ai_config, dict) else getattr(ai_config, 'api_url', '')
            if not self.model:
                self.model = ai_config.get('model', '') if isinstance(ai_config, dict) else getattr(ai_config, 'model', '')
        
        # 检查是否强制使用 OpenClaw（优先级最高）
        if os.environ.get('AIWRITE_FORCE_OPENCLAW') == 'true':
            self.use_external_api = False
        elif self.api_key and self.api_url and 'sk-' in self.api_key and 'http' in self.api_url:
            self.use_external_api = True
        else:
            # 决定是否使用外部API
            self.use_external_api = self._check_external_api()
        
        if self.use_external_api:
            logger.info(f"✅ 使用外部API: {self.api_url}")
            self.external_client = None  # 延迟初始化
        else:
            logger.info("🤖 未配置外部API，将使用OpenClaw内置AI")
            self.openclaw_adapter = OpenClawAdapter()
    
    def _check_external_api(self) -> bool:
        """检查是否有有效的外部API配置"""
        # 只要不是默认的 placeholder 且长度足够，就认为是有效配置
        if not self.api_key or len(self.api_key) < 5 or self.api_key == 'your-api-key':
            return False
            
        # 检查API URL是否有效
        if not self.api_url or 'example.com' in self.api_url:
            return False
            
        # 如果强制使用 OpenClaw
        if os.environ.get('AIWRITE_FORCE_OPENCLAW') == 'true':
            return False
            
        return True
    
    def chat(self, messages: List[Dict[str, str]], 
             temperature: float = 0.7,
             max_tokens: int = 4000) -> str:
        """
        统一的聊天接口
        
        根据配置自动选择使用外部API或OpenClaw AI
        """
        if self.use_external_api:
            return self._call_external_api(messages, temperature, max_tokens)
        else:
            return self._call_openclaw_ai(messages, temperature, max_tokens)
    
    def _call_external_api(self, messages: List[Dict[str, str]], 
                          temperature: float,
                          max_tokens: int) -> str:
        """调用外部API"""
        try:
            from .llm_client import LLMClient, Message
            
            if self.external_client is None:
                self.external_client = LLMClient(
                    api_key=self.api_key,
                    api_url=self.api_url,
                    model=self.model
                )
            
            # Convert dict messages to Message objects
            msg_objects = [Message(role=m['role'], content=m['content']) for m in messages]
            
            response = self.external_client.chat(
                messages=msg_objects,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.content
            
        except Exception as e:
            logger.error(f"❌ 外部API调用失败 ({type(e).__name__}): {e}")
            import traceback
            logger.debug(traceback.format_exc())
            logger.info("🔄 切换到OpenClaw内置AI...")
            # 失败后切换到OpenClaw AI
            self.use_external_api = False
            self.openclaw_adapter = OpenClawAdapter()
            return self._call_openclaw_ai(messages, temperature, max_tokens)
    
    def _call_openclaw_ai(self, messages: List[Dict[str, str]],
                         temperature: float,
                         max_tokens: int) -> str:
        """调用OpenClaw内置AI"""
        response = self.openclaw_adapter.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # 在OpenClaw环境中，这里会输出请求并等待响应
        # 返回占位符表示等待OpenClaw处理
        return response.content


# 便捷函数
def create_llm_client(api_key: str = None, api_url: str = None, model: str = None):
    """创建LLM客户端（自动适配）"""
    # 强制尝试从环境变量或配置中获取，以防调用方未传递
    if not api_key or not api_url:
        from .config import get_config
        config = get_config()
        ai_config = config.get_ai_config() if hasattr(config, 'get_ai_config') else config.get('ai', {}) or {}
        
        api_key = api_key or getattr(ai_config, 'api_key', None)
        api_url = api_url or getattr(ai_config, 'api_url', None)
        model = model or getattr(ai_config, 'model', None)
        
        # fallback to dict-style if getattr fails or returns None
        if not api_key and hasattr(ai_config, 'get'):
            api_key = ai_config.get('api_key')
        if not api_url and hasattr(ai_config, 'get'):
            api_url = ai_config.get('api_url')
        if not model and hasattr(ai_config, 'get'):
            model = ai_config.get('model')
        
    return HybridLLMClient(api_key=api_key, api_url=api_url, model=model)
