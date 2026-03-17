#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 对话处理器
处理用户对话，识别意图，引导配置
"""

import os
import re
from pathlib import Path
from typing import Tuple, Optional, Dict
from .onboarding import OnboardingAssistant, auto_config_from_message
from .user_profile import get_user_manager

class ChatHandler:
    """对话处理器"""
    
    def __init__(self):
        self.onboarding = OnboardingAssistant()
        self.user_mgr = get_user_manager()
        self.tutorial_step = 0
    
    def handle_message(self, message: str) -> Tuple[bool, str]:
        """
        处理用户消息
        返回: (是否已处理, 回复内容)
        """
        original_message = message.strip()
        message_lower = original_message.lower()
        
        # 记录聊天（保留原始消息）
        self.user_mgr.record_chat(original_message)
        
        # 检查配置状态
        config = self.user_mgr.load_config()
        profile = self.user_mgr.load_profile()
        has_config = config.api_key and config.api_url
        
        # 1. 检查是否是首次使用（且没有配置）
        if profile.first_use and not has_config and not self._is_command(message_lower):
            return True, self.onboarding.get_welcome_message()
        
        # 2. 检测使用意图 - 用户想使用功能但没配置
        if not has_config and self._is_usage_intent(message_lower):
            # 用户想使用技能但没配置，主动提示
            return True, self._generate_config_prompt(original_message)
        
        # 2. 测试请求（需要在配置提取之前）
        handled, response = self._handle_test_request(message_lower)
        if handled:
            return True, response
        
        # 3. 模型选择（数字或模型名称）
        if original_message.strip().isdigit() or any(x in message_lower for x in ['deepseek', 'gpt-', 'qwen', 'ernie', 'claude']):
            # 检查是否有待完成的配置流程
            config = self.user_mgr.load_config()
            if config.api_key and config.api_url and not config.model:
                handled, response = self._handle_model_selection(original_message)
                if handled:
                    return True, response
        
        # 4. 配置相关命令
        if self._is_config_request(message_lower):
            return self._handle_config_request(message_lower)
        
        # 5. 教程相关
        if self._is_tutorial_request(message_lower):
            return self._handle_tutorial(message_lower)
        
        # 6. 状态检查
        if self._is_status_request(message_lower):
            return True, self.onboarding.get_missing_config_prompt()
        
        # 7. 尝试从消息中提取配置
        if self._looks_like_config(message_lower):
            success, result = auto_config_from_message(original_message)
            if success:
                # 如果配置了 key 和 url 但没有 model，引导选择模型
                config = self.user_mgr.load_config()
                if config.api_key and config.api_url and not config.model:
                    # 返回配置成功消息 + 模型选择提示
                    model_prompt = self.onboarding._interactive_model_selection()
                    if model_prompt[0]:
                        return True, f"✅ 配置已更新！\n{result}\n\n{model_prompt[1]}"
                return True, f"✅ 配置已更新！\n{result}"
        
        # 8. 功能引导
        if self._is_feature_request(message_lower):
            return self._handle_feature_request(message_lower)
        
        # 未处理，交给主程序
        return False, ""
    
    def _is_command(self, message: str) -> bool:
        """检查是否是命令"""
        commands = ['配置', '教程', '帮助', '状态', 'setup', 'config', 'tutorial', 'help']
        return any(cmd in message for cmd in commands)
    
    def _is_usage_intent(self, message: str) -> bool:
        """
        检测用户是否有使用技能的意图
        当用户说"想用xx技能"、"写一篇xx"等时触发
        """
        usage_patterns = [
            r'想.*使用.*aiwritex',
            r'要用.*aiwritex',
            r'用.*aiwritex',
            r'帮我写.*文章',
            r'帮我写.*文案',
            r'帮我写.*推文',
            r'帮我写.*公众号',
            r'生成.*文章',
            r'生成.*文案',
            r'生成.*推文',
            r'生成.*公众号',
            r'写一篇.*',
            r'写.*文章',
            r'写.*文案',
            r'写.*小红书',
            r'写.*公众号',
            r'写.*推文',
            r'获取.*热点',
            r'抓取.*热点',
            r'转换成.*html',
            r'去ai化',
            r'优化.*文章',
            r'ai.*配图',
            r'生成.*图片',
        ]
        return any(re.search(p, message) for p in usage_patterns)
    
    def _generate_config_prompt(self, user_message: str) -> str:
        """
        生成配置提示消息
        当用户想使用但没配置时调用
        """
        # 检测是否在 OpenClaw 环境
        is_openclaw = os.environ.get('OPENCLAW_SESSION') is not None
        
        prompt = f"""🎯 欢迎使用 AIWriteX！

我检测到你想要：**{user_message[:30]}**

"""
        if is_openclaw:
            prompt += """⚠️ 当前你尚未配置 AI API，我有两个选择：

**方式1️⃣：对话配置（推荐，30秒完成）**
直接发送你的 API 信息，例如：
```
我的 API Key 是 sk-xxx，
URL 是 https://api.xxx.com/v1
```
我会自动提取并配置，无需重启！

**方式2️⃣：使用 OpenClaw 内置 AI**
现在就可以开始，我会调用 OpenClaw 内置的 AI 来创作。
（无需任何配置，但功能可能受限）

**方式3️⃣：手动配置**
在配置文件 `{skill_dir}/data/user/config.json` 中添加：
```json
{{
  "api_key": "your-api-key",
  "api_url": "https://api.xxx.com/v1",
  "model": "deepseek-chat"
}}
```

💡 **快速开始**：直接发送你的 API Key 和 URL，我会自动处理！
"""
        else:
            skill_dir = Path(__file__).parent.parent.parent
            prompt += f"""⚠️ 当前你尚未配置 AI API，需要配置后才能使用。

**方式1️⃣：对话配置（推荐，30秒完成）**
直接发送你的 API 信息，例如：
```
我的 API Key 是 sk-xxx，
URL 是 https://api.xxx.com/v1
```
我会自动提取并配置，无需重启！

**方式2️⃣：环境变量配置**
```bash
export AIWRITE_API_KEY="your-api-key"
export AIWRITE_API_URL="https://api.xxx.com/v1"
export AIWRITE_MODEL="deepseek-chat"
```
然后重启程序。

**方式3️⃣：配置文件**
编辑 `{skill_dir}/data/user/config.json`：
```json
{{
  "api_key": "your-api-key",
  "api_url": "https://api.xxx.com/v1",
  "model": "deepseek-chat"
}}
```

💡 **快速开始**：直接发送你的 API Key 和 URL，我会自动处理！

❓ 没有 API Key？
推荐获取渠道：
• DeepSeek: https://platform.deepseek.com
• OpenAI: https://platform.openai.com
• 通义千问: https://dashscope.aliyun.com
"""
        
        return prompt
    
    def _is_config_request(self, message: str) -> bool:
        """检查是否是配置请求"""
        patterns = [
            r'配置.*aiwritex',
            r'aiwritex.*配置',
            r'配置向导',
            r'setup.*config',
            r'怎么配置',
            r'如何配置',
            r'设置.*api',
            r'添加.*key',
        ]
        return any(re.search(p, message) for p in patterns)
    
    def _handle_config_request(self, message: str) -> Tuple[bool, str]:
        """处理配置请求"""
        status = self.onboarding.check_setup_status()
        config = self.user_mgr.load_config()
        
        if status['ready_for_text']:
            # 已配置，显示当前状态
            return True, f"""✅ 当前配置状态：

核心功能：已就绪
• API: {config.api_url}
• 模型: {config.model or 'default'}

可选功能：
• AI配图: {'✅' if status['ready_for_image'] else '❌ 未配置'}
• 微信发布: {'✅' if status['ready_for_publish'] else '❌ 未配置'}

如需修改配置，直接发送新的 API Key 或 URL 即可（热重载，无需重启）

💡 测试配置：输入 "测试 API"
💡 测试图片：输入 "测试图片 API"
"""
        else:
            # 未配置，引导配置
            return True, self.onboarding.get_missing_config_prompt()
    
    def _handle_model_selection(self, message: str) -> Tuple[bool, str]:
        """处理模型选择"""
        # 检查是否是数字选择
        if message.strip().isdigit():
            success, result = self.onboarding.select_model(message.strip())
            return True, result
        
        # 检查是否是模型名称
        if any(x in message for x in ['deepseek', 'gpt', 'qwen', 'ernie', 'claude']):
            success, result = self.onboarding.select_model(message.strip())
            return True, result
        
        return False, ""
    
    def _handle_test_request(self, message: str) -> Tuple[bool, str]:
        """处理测试请求"""
        if '测试' in message or 'test' in message.lower():
            if '图片' in message or 'image' in message.lower():
                # 测试图片 API
                success, result = self.onboarding.test_image_config()
                return True, result
            else:
                # 测试文本 API
                success, result = self.onboarding._run_config_test()
                return True, result
        return False, ""
    
    def _is_tutorial_request(self, message: str) -> bool:
        """检查是否是教程请求"""
        patterns = [
            r'教程',
            r'帮助',
            r'怎么用',
            r'tutorial',
            r'help',
            r'指南',
            r'下一步',
            r'继续',
        ]
        return any(p in message for p in patterns)
    
    def _handle_tutorial(self, message: str) -> Tuple[bool, str]:
        """处理教程请求"""
        if '下一步' in message or '继续' in message:
            self.tutorial_step += 1
        elif '完成' in message or '结束' in message:
            self.user_mgr.mark_tutorial_completed()
            return True, "🎉 教程已完成！你现在可以开始使用 AIWriteX 了。\n\n试试说：\"帮我写一篇关于人工智能的文章\""
        
        response = self.onboarding.get_tutorial(self.tutorial_step)
        return True, response
    
    def _is_status_request(self, message: str) -> bool:
        """检查是否是状态请求"""
        patterns = [
            r'状态',
            r'配置.*状态',
            r'功能.*状态',
            r'status',
            r'检查.*配置',
        ]
        return any(re.search(p, message) for p in patterns)
    
    def _looks_like_config(self, message: str) -> bool:
        """检查消息是否看起来像配置"""
        patterns = [
            r'sk-[a-zA-Z0-9]+',  # API Key
            r'https?://[^\s]+',  # URL
            r'api.*key',
            r'key.*api',
            r'模型',
            r'model',
        ]
        return any(re.search(p, message) for p in patterns)
    
    def _is_feature_request(self, message: str) -> bool:
        """检查是否是特定功能请求"""
        # 检查是否需要配置的功能
        if '配图' in message or '图片' in message:
            status = self.onboarding.check_setup_status()
            if not status['ready_for_image']:
                return True
        return False
    
    def _handle_feature_request(self, message: str) -> Tuple[bool, str]:
        """处理功能请求"""
        if '配图' in message or '图片' in message:
            status = self.onboarding.check_setup_status()
            if not status['ready_for_image']:
                return True, """⚠️ AI配图功能需要配置图片生成 API

当前你尚未配置图片 API，我有两个选择：

1️⃣ **不配置也能用**
   - 我会使用文字描述配图位置
   - 你可以手动添加图片

2️⃣ **配置图片 API**（推荐）
   - 支持 ModelScope、OpenAI 等
   - 自动生成配图

要配置图片 API，请说：
"配置图片 API，Key 是 xxx"

或者直接发送你的图片 API Key
"""
        return False, ""


# 全局处理器
_chat_handler = None

def get_chat_handler() -> ChatHandler:
    """获取全局对话处理器"""
    global _chat_handler
    if _chat_handler is None:
        _chat_handler = ChatHandler()
    return _chat_handler

def handle_user_message(message: str) -> Tuple[bool, str]:
    """
    处理用户消息的快捷函数
    返回: (是否已处理, 回复内容)
    """
    handler = get_chat_handler()
    return handler.handle_message(message)
