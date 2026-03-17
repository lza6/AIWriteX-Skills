#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - LLM Client
Unified interface for LLM API calls with retry, streaming, and error handling
"""
import json
import time
import requests
from typing import Iterator, Dict, Any, List, Optional
from dataclasses import dataclass

from .logger import get_logger
from .config import get_config
from .exceptions import APIError, RateLimitError, TimeoutError

logger = get_logger(__name__)


@dataclass
class Message:
    """Chat message structure"""
    role: str  # system, user, assistant
    content: str
    
    def to_dict(self) -> Dict[str, str]:
        return {'role': self.role, 'content': self.content}


@dataclass
class LLMResponse:
    """LLM response structure"""
    content: str
    usage: Dict[str, int]
    model: str
    finish_reason: str
    raw_response: Dict[str, Any]


class LLMClient:
    """Unified LLM client for AIWriteX"""
    
    def __init__(self, api_key: str = None, api_url: str = None, model: str = None):
        config = get_config().get_ai_config()
        
        self.api_key = api_key or config.api_key
        self.api_url = api_url or config.api_url
        self.model = model or config.model
        self.timeout = config.timeout
        self.max_retries = config.max_retries
        self.retry_delay = config.retry_delay
        
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        })
        
        logger.debug(f"LLMClient initialized with model: {self.model}")
    
    def _make_request(self, messages: List[Dict[str, str]], 
                     stream: bool = False,
                     temperature: float = 0.7,
                     max_tokens: int = 4000) -> Dict[str, Any]:
        """Make API request with retry logic"""
        
        payload = {
            'model': self.model,
            'messages': messages,
            'stream': stream,
            'temperature': temperature,
            'max_tokens': max_tokens
        }
        
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"API request attempt {attempt + 1}/{self.max_retries}")
                
                response = self.session.post(
                    self.api_url,
                    json=payload,
                    timeout=self.timeout,
                    stream=stream
                )
                
                # Handle rate limiting
                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    logger.warning(f"Rate limited. Retry after {retry_after}s")
                    raise RateLimitError(retry_after=retry_after)
                
                # Handle other HTTP errors
                if response.status_code != 200:
                    error_msg = f"API request failed: {response.status_code}"
                    try:
                        error_data = response.json()
                        if 'error' in error_data:
                            error_msg = f"{error_msg} - {error_data['error']}"
                    except:
                        error_msg = f"{error_msg} - {response.text[:200]}"
                    
                    raise APIError(error_msg, response.status_code, response.text)
                
                if stream:
                    return response
                else:
                    data = response.json()
                    # IFlow specific error codes (200 OK but error in body)
                    if isinstance(data, dict) and data.get('status') in ['449', 449]:
                        msg = data.get('msg', 'Rate limit exceeded')
                        logger.warning(f"IFlow Rate Limit (449): {msg}")
                        raise RateLimitError(retry_after=5, message=msg)
                    return data
                
            except RateLimitError:
                raise
            except requests.exceptions.Timeout:
                last_error = TimeoutError(f"Request timeout after {self.timeout}s")
                logger.warning(f"Attempt {attempt + 1} timed out")
            except requests.exceptions.RequestException as e:
                last_error = APIError(f"Request failed: {str(e)}")
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
            except Exception as e:
                last_error = APIError(f"Unexpected error: {str(e)}")
                logger.warning(f"Attempt {attempt + 1} unexpected error: {e}")
            
            # Wait before retry
            if attempt < self.max_retries - 1:
                delay = self.retry_delay * (2 ** attempt)  # Exponential backoff
                logger.info(f"Retrying in {delay}s...")
                time.sleep(delay)
        
        # All retries failed
        raise last_error or APIError("All retry attempts failed")
    
    def chat(self, messages, **kwargs) -> LLMResponse:
        """
        Non-streaming chat completion
        
        Args:
            messages: List of Message objects or a single string prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            LLMResponse object
        """
        # Handle string input
        if isinstance(messages, str):
            messages = [Message(role='user', content=messages)]
        
        # Handle dict input (for compatibility)
        if isinstance(messages, dict):
            messages = [Message(role=messages.get('role', 'user'), 
                               content=messages.get('content', ''))]
        
        # Handle list of dicts
        if messages and isinstance(messages[0], dict):
            message_dicts = messages
        else:
            message_dicts = [m.to_dict() for m in messages]
        
        logger.debug(f"Sending {len(messages)} messages to API")
        
        response_data = self._make_request(message_dicts, stream=False, **kwargs)
        
        # Parse response
        try:
            choice = response_data['choices'][0]
            content = choice['message']['content']
            usage = response_data.get('usage', {})
            model = response_data.get('model', self.model)
            finish_reason = choice.get('finish_reason', 'unknown')
            
            logger.debug(f"Received response: {len(content)} chars, finish_reason: {finish_reason}")
            
            return LLMResponse(
                content=content,
                usage=usage,
                model=model,
                finish_reason=finish_reason,
                raw_response=response_data
            )
            
        except (KeyError, IndexError) as e:
            logger.error(f"Failed to parse API response: {e}")
            raise APIError(f"Invalid API response format: {e}", response=str(response_data)[:500])
    
    def stream_chat(self, messages: List[Message], **kwargs) -> Iterator[str]:
        """
        Streaming chat completion
        
        Args:
            messages: List of Message objects
            **kwargs: Additional parameters
        
        Yields:
            Chunks of response content
        """
        message_dicts = [m.to_dict() for m in messages]
        
        logger.debug(f"Starting streaming request with {len(messages)} messages")
        
        response = self._make_request(message_dicts, stream=True, **kwargs)
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                
                # Skip SSE format prefix
                if line.startswith('data: '):
                    line = line[6:]
                
                # Skip [DONE]
                if line.strip() == '[DONE]':
                    break
                
                try:
                    data = json.loads(line)
                    if 'choices' in data and len(data['choices']) > 0:
                        delta = data['choices'][0].get('delta', {})
                        if 'content' in delta:
                            yield delta['content']
                except json.JSONDecodeError:
                    logger.debug(f"Failed to parse streaming line: {line[:100]}")
                    continue
    
    def simple_chat(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        """
        Simple chat interface with single prompt
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            **kwargs: Additional parameters
        
        Returns:
            Response content string
        """
        messages = []
        
        if system_prompt:
            messages.append(Message(role='system', content=system_prompt))
        
        messages.append(Message(role='user', content=prompt))
        
        response = self.chat(messages, **kwargs)
        return response.content
    
    def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7, **kwargs) -> str:
        """
        生成文本（简化接口）
        
        Args:
            prompt: 提示词
            max_tokens: 最大token数
            temperature: 温度
            **kwargs: 其他参数
            
        Returns:
            生成的文本
        """
        messages = [Message(role="user", content=prompt)]
        response = self.chat(messages, **kwargs)
        
        if response and hasattr(response, 'content'):
            return response.content
        return str(response) if response else ""


# Import hybrid client for OpenClaw compatibility
try:
    from .openclaw_adapter import HybridLLMClient
    HAS_HYBRID = True
except ImportError:
    HAS_HYBRID = False


# Convenience functions for quick usage
def quick_chat(prompt: str, system_prompt: str = None, use_hybrid: bool = True, **kwargs) -> str:
    """Quick chat without setting up client
    
    Args:
        prompt: 用户提示
        system_prompt: 系统提示
        use_hybrid: 是否使用混合客户端（支持OpenClaw内置AI）
        **kwargs: 额外参数
    """
    if use_hybrid and HAS_HYBRID:
        client = HybridLLMClient()
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': prompt})
        return client.chat(messages, **kwargs)
    else:
        client = LLMClient()
        return client.simple_chat(prompt, system_prompt, **kwargs)


def stream_chat(prompt: str, system_prompt: str = None) -> Iterator[str]:
    """Quick streaming chat"""
    client = LLMClient()
    messages = []
    
    if system_prompt:
        messages.append(Message(role='system', content=system_prompt))
    
    messages.append(Message(role='user', content=prompt))
    
    return client.stream_chat(messages)


_llm_client = None

def get_llm_client() -> LLMClient:
    """获取 LLM 客户端单例"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


# 新的混合模式便捷函数
def hybrid_chat(prompt: str, system_prompt: str = None, **kwargs) -> str:
    """
    混合模式聊天 - 自动选择最佳AI
    
    优先级：
    1. 外部API（如果配置了）
    2. OpenClaw内置AI（如果在OpenClaw环境中且无API）
    3. 模拟模式（用于测试）
    """
    if HAS_HYBRID:
        client = HybridLLMClient()
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': prompt})
        return client.chat(messages, **kwargs)
    else:
        # 回退到普通客户端
        return quick_chat(prompt, system_prompt, use_hybrid=False, **kwargs)


def hybrid_chat_with_messages(messages: List[Dict[str, str]], 
                              temperature: float = 0.7,
                              max_tokens: int = 4000) -> str:
    """
    混合模式聊天 - 使用消息列表格式
    
    Args:
        messages: 消息列表，格式 [{'role': 'system'|'user'|'assistant', 'content': str}, ...]
        temperature: 温度参数
        max_tokens: 最大token数
    """
    if HAS_HYBRID:
        client = HybridLLMClient()
        return client.chat(messages, temperature=temperature, max_tokens=max_tokens)
    else:
        # 回退到普通客户端
        client = LLMClient()
        msg_objects = [Message(role=m['role'], content=m['content']) for m in messages]
        response = client.chat_completion(messages=msg_objects, temperature=temperature, max_tokens=max_tokens)
        return response.content


if __name__ == '__main__':
    # Test client
    logger.info("Testing LLM Client...")
    
    # Test hybrid client
    if HAS_HYBRID:
        logger.info("✅ 混合客户端可用，支持OpenClaw内置AI")
        response = hybrid_chat(
            "Hello, how are you?",
            system_prompt="You are a helpful assistant."
        )
        print(f"Hybrid Response: {response}")
    else:
        logger.info("⚠️ 混合客户端不可用，使用普通客户端")
        client = LLMClient()
        
        # Test simple chat
        response = client.simple_chat(
            "Hello, how are you?",
            system_prompt="You are a helpful assistant."
        )
        print(f"Response: {response}")
