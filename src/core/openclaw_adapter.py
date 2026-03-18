#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V34 - OpenClaw AI Adapter
适配OpenClaw内置AI，当没有外部API时直接使用当前对话的AI

功能:
- 自动检测OpenClaw环境
- 混合调用外部API或OpenClaw内置AI
- 支持A2A协议通信（Agent-to-Agent）
- 完整的生命周期管理
- 任务队列支持
- 技能间调用
"""

import json
import os
import sys
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional, Union, Callable
from dataclasses import dataclass, field
from enum import Enum
import time
import hashlib

from .logger import get_logger

logger = get_logger(__name__)


class OpenClawEnv(Enum):
    """OpenClaw环境类型"""
    CLAWDBOT = "clawdbot"
    MOLTBOT = "moltbot"
    OPENCLAW = "openclaw"
    UNKNOWN = "unknown"


class TaskType(Enum):
    """任务类型枚举"""
    CHAT = "chat"
    TASK = "task"
    RESEARCH = "research"
    GENERATE = "generate"
    PUBLISH = "publish"
    ANALYZE = "analyze"


@dataclass
class OpenClawResponse:
    """OpenClaw AI响应结构"""
    content: str
    usage: Dict[str, int]
    model: str = "openclaw-ai"
    finish_reason: str = "stop"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OpenClawContext:
    """OpenClaw 上下文信息"""
    session_id: Optional[str] = None
    workspace: Optional[str] = None
    user_id: Optional[str] = None
    env_type: OpenClawEnv = OpenClawEnv.UNKNOWN
    skills_dir: Optional[str] = None
    data_dir: Optional[str] = None
    node_id: Optional[str] = None


@dataclass
class A2AMessage:
    """A2A 协议消息结构"""
    role: str
    content: str
    name: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class A2ATask:
    """A2A 任务结构"""
    id: str
    session_id: str
    message: A2AMessage
    task_type: TaskType = TaskType.CHAT
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: str = "pending"
    result: Optional[Any] = None


class OpenClawAdapter:
    """
    OpenClaw AI适配器
    
    当没有配置外部API时，直接使用OpenClaw当前对话的AI
    通过stdout/stdin或文件与OpenClaw通信
    支持A2A协议（Agent-to-Agent）
    """
    
    VERSION = "34.0.0"
    
    def __init__(self):
        self.use_openclaw_ai = True
        self.context = self._detect_environment()
        self._setup_paths()
        self._init_a2a_protocol()
        logger.info(f"✅ OpenClaw适配器初始化完成 (v{self.VERSION})")
        logger.info(f"   环境类型: {self.context.env_type.value}")
        logger.info(f"   工作目录: {self.context.workspace}")
    
    def _detect_environment(self) -> OpenClawContext:
        """检测OpenClaw环境"""
        context = OpenClawContext()
        
        # 检测环境类型
        if os.environ.get('CLAWDBOT_HOME'):
            context.env_type = OpenClawEnv.CLAWDBOT
        elif os.environ.get('MOLTBOT_HOME'):
            context.env_type = OpenClawEnv.MOLTBOT
        elif os.environ.get('OPENCLAW_WORKSPACE'):
            context.env_type = OpenClawEnv.OPENCLAW
        
        # 获取会话ID
        context.session_id = os.environ.get('OPENCLAW_SESSION') or os.environ.get('CLAWDBOT_SESSION')
        
        # 获取工作目录
        context.workspace = (
            os.environ.get('OPENCLAW_WORKSPACE') or
            os.environ.get('CLAWDBOT_HOME') or
            os.environ.get('MOLTBOT_HOME') or
            str(Path.cwd())
        )
        
        # 获取用户ID
        context.user_id = os.environ.get('CLAWDBOT_USER_ID') or os.environ.get('OPENCLAW_USER_ID')
        
        # 设置目录路径
        cwd = Path.cwd()
        if 'skills' in str(cwd):
            context.skills_dir = str(cwd)
        
        context.data_dir = os.environ.get('CLAWDBOT_DATA') or os.environ.get('OPENCLAW_DATA')
        
        # 获取节点ID（用于A2A协议）
        context.node_id = os.environ.get('A2A_NODE_ID')
        
        return context
    
    def _setup_paths(self):
        """设置必要的目录路径"""
        # 确保数据目录存在
        if self.context.data_dir:
            data_path = Path(self.context.data_dir)
        else:
            data_path = Path(self.context.workspace) / 'data' if self.context.workspace else Path.cwd() / 'data'
        
        data_path.mkdir(parents=True, exist_ok=True)
        self.data_dir = data_path
        
        # 设置临时文件目录
        self.temp_dir = data_path / 'temp'
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 设置A2A协议目录
        self.a2a_dir = data_path / 'a2a'
        self.a2a_dir.mkdir(parents=True, exist_ok=True)
    
    def _init_a2a_protocol(self):
        """初始化A2A协议支持"""
        self.a2a_config = {
            "version": "1.0",
            "protocol": "a2a",
            "capabilities": {
                "streaming": True,
                "push": False,
                "tasks": True,
                "events": False
            },
            "skills": {
                "aiwritex": {
                    "version": self.VERSION,
                    "capabilities": [
                        "content-generation",
                        "trend-analysis",
                        "quality-audit",
                        "multi-platform-publish"
                    ]
                }
            }
        }
    
    def is_available(self) -> bool:
        """检查是否在OpenClaw环境中"""
        # 检查OpenClaw环境变量
        openclaw_indicators = [
            'OPENCLAW_SESSION',
            'OPENCLAW_CONTEXT',
            'OPENCLAW_WORKSPACE',
            'CLAWDBOT_HOME',
            'MOLTBOT_HOME',
            'CLAWDBOT_SESSION'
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

    # ==================== A2A 协议支持 ====================
    
    def get_a2a_protocol_request(self, messages: List[Dict[str, str]], 
                                   task_type: str = "chat") -> Dict[str, Any]:
        """
        生成A2A协议格式的请求
        
        Args:
            messages: 消息列表
            task_type: 任务类型 (chat/task/research/generate/publish/analyze)
        
        Returns:
            A2A协议格式的请求字典
        """
        task_id = f"aiwritex_{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}"
        
        return {
            "jsonrpc": "2.0",
            "id": task_id,
            "method": "tasks/send",
            "params": {
                "id": f"session_{self.context.session_id or 'default'}",
                "message": {
                    "role": "user",
                    "parts": [
                        {
                            "type": "text",
                            "text": self._build_prompt(messages)
                        }
                    ]
                },
                "metadata": {
                    "skill": "aiwritex",
                    "version": self.VERSION,
                    "task_type": task_type,
                    "session_id": self.context.session_id,
                    "node_id": self.context.node_id
                }
            }
        }
    
    def create_a2a_task(self, message: str, task_type: TaskType = TaskType.CHAT,
                        metadata: Dict = None) -> A2ATask:
        """
        创建A2A任务
        
        Args:
            message: 任务消息
            task_type: 任务类型
            metadata: 额外元数据
        
        Returns:
            A2ATask对象
        """
        task_id = f"task_{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}"
        
        a2a_message = A2AMessage(
            role="user",
            content=message,
            name="aiwritex",
            metadata=metadata or {}
        )
        
        return A2ATask(
            id=task_id,
            session_id=self.context.session_id or "default",
            message=a2a_message,
            task_type=task_type,
            metadata=metadata or {},
            status="pending"
        )
    
    def serialize_task(self, task: A2ATask) -> Dict[str, Any]:
        """序列化A2A任务为JSON"""
        return {
            "id": task.id,
            "session_id": task.session_id,
            "message": {
                "role": task.message.role,
                "content": task.message.content,
                "name": task.message.name,
                "metadata": task.message.metadata
            },
            "task_type": task.task_type.value,
            "metadata": task.metadata,
            "status": task.status,
            "result": task.result
        }
    
    def save_task_to_file(self, task: A2ATask, filepath: Path = None) -> str:
        """保存任务到文件（用于A2A通信）"""
        if filepath is None:
            filepath = self.a2a_dir / f"{task.id}.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.serialize_task(task), f, ensure_ascii=False, indent=2)
        
        return str(filepath)
    
    def load_task_from_file(self, task_id: str) -> Optional[A2ATask]:
        """从文件加载任务"""
        filepath = self.a2a_dir / f"{task_id}.json"
        
        if not filepath.exists():
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return A2ATask(
            id=data['id'],
            session_id=data['session_id'],
            message=A2AMessage(**data['message']),
            task_type=TaskType(data.get('task_type', 'chat')),
            metadata=data.get('metadata', {}),
            status=data.get('status', 'pending'),
            result=data.get('result')
        )
    
    def generate_a2a_response(self, content: str, task_id: str = None) -> Dict[str, Any]:
        """
        生成A2A协议响应
        
        Args:
            content: 响应内容
            task_id: 任务ID
        
        Returns:
            A2A格式响应
        """
        return {
            "jsonrpc": "2.0",
            "id": task_id or f"resp_{int(time.time() * 1000)}",
            "result": {
                "status": "completed",
                "message": {
                    "role": "assistant",
                    "parts": [
                        {
                            "type": "text",
                            "text": content
                        }
                    ]
                },
                "metadata": {
                    "skill": "aiwritex",
                    "version": self.VERSION,
                    "timestamp": time.time()
                }
            }
        }
    
    def broadcast_event(self, event_type: str, data: Dict) -> Dict[str, Any]:
        """
        广播事件（用于技能间通信）
        
        Args:
            event_type: 事件类型
            data: 事件数据
        
        Returns:
            事件广播结果
        """
        event = {
            "jsonrpc": "2.0",
            "method": "events/subscribe",
            "params": {
                "event": event_type,
                "data": data,
                "source": "aiwritex",
                "timestamp": time.time()
            }
        }
        
        # 输出到stderr，让OpenClaw捕获
        print(f"\n[OPENCLAW_EVENT]{json.dumps(event, ensure_ascii=False)}[/OPENCLAW_EVENT]\n", 
              file=sys.stderr, flush=True)
        
        return event
    
    # ==================== LLM 调用 ====================
    
    def chat_completion(self, 
                       messages: List[Dict[str, str]],
                       temperature: float = 0.7,
                       max_tokens: int = 4000) -> OpenClawResponse:
        """
        调用OpenClaw AI
        
        实现方式：通过输出特殊格式的请求，让OpenClaw捕获并响应
        支持A2A协议
        """
        # 构建用户提示
        user_prompt = self._build_prompt(messages)
        
        logger.info("🤖 调用OpenClaw内置AI...")
        logger.debug(f"Prompt长度: {len(user_prompt)} 字符")
        
        # 生成A2A协议请求
        a2a_request = self.get_a2a_protocol_request(messages, "chat")
        
        # 输出OpenClaw可识别的请求格式
        # OpenClaw会捕获这个输出并使用AI响应
        request = {
            "type": "openclaw_ai_request",
            "prompt": user_prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "system": "你是一个专业的内容创作助手，擅长撰写高质量的文章。",
            "a2a_protocol": a2a_request,
            "version": self.VERSION,
            "context": {
                "session_id": self.context.session_id,
                "workspace": self.context.workspace,
                "env_type": self.context.env_type.value
            }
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
            finish_reason="waiting",
            metadata={"a2a_request_id": a2a_request['id']}
        )
    
    def _build_prompt(self, messages: List[Dict[str, str]]) -> str:
        """从消息列表构建提示词"""
        prompt_parts = []
        
        # 添加上下文信息
        if self.context.env_type != OpenClawEnv.UNKNOWN:
            prompt_parts.append(f"【环境信息】\n你是AIWriteX，在{self.context.env_type.value}环境中运行\n")
        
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
    
    # ==================== 技能间调用 ====================
    
    def call_skill(self, skill_name: str, action: str, params: Dict = None) -> Dict[str, Any]:
        """
        调用其他技能（Agent-to-Agent）
        
        Args:
            skill_name: 技能名称
            action: 操作名称
            params: 参数
        
        Returns:
            调用结果
        """
        call_request = {
            "type": "skill_call",
            "skill": skill_name,
            "action": action,
            "params": params or {},
            "source": "aiwritex",
            "session_id": self.context.session_id,
            "a2a": {
                "id": f"call_{int(time.time() * 1000)}",
                "method": "skills/invoke"
            }
        }
        
        logger.info(f"📞 调用技能: {skill_name}.{action}")
        
        # 输出调用请求
        print(f"\n[SKILL_CALL]{json.dumps(call_request, ensure_ascii=False)}[/SKILL_CALL]\n", 
              file=sys.stderr, flush=True)
        
        return call_request
    
    def register_capabilities(self) -> Dict[str, Any]:
        """注册AIWriteX的能力到OpenClaw"""
        return {
            "type": "capability_register",
            "skill": "aiwritex",
            "version": self.VERSION,
            "capabilities": {
                "generate": {
                    "description": "生成文章内容",
                    "params": ["topic", "platform", "min_length", "max_length"]
                },
                "trend": {
                    "description": "获取热点话题",
                    "params": ["limit", "source"]
                },
                "audit": {
                    "description": "质量审计",
                    "params": ["content"]
                },
                "humanize": {
                    "description": "去AI化处理",
                    "params": ["content"]
                },
                "publish": {
                    "description": "发布到平台",
                    "params": ["title", "content", "platform"]
                }
            },
            "a2a_protocol": self.a2a_config
        }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """获取OpenClaw能力信息"""
        return {
            "version": self.VERSION,
            "env_type": self.context.env_type.value,
            "session_id": self.context.session_id,
            "workspace": self.context.workspace,
            "features": {
                "a2a_protocol": True,
                "task_queue": True,
                "memory": True,
                "heartbeat": True,
                "file_transfer": True,
                "skill_call": True
            },
            "available_tools": [
                "browser_use",
                "desktop_control",
                "file_search",
                "deep_research"
            ]
        }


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


# A2A 协议便捷函数
def create_a2a_task(message: str, task_type: str = "chat") -> Dict[str, Any]:
    """创建A2A任务（便捷函数）"""
    adapter = OpenClawAdapter()
    task = adapter.create_a2a_task(message, TaskType(task_type))
    return adapter.serialize_task(task)


def broadcast_skill_event(event_type: str, data: Dict) -> Dict[str, Any]:
    """广播技能事件（便捷函数）"""
    adapter = OpenClawAdapter()
    return adapter.broadcast_event(event_type, data)
