#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 新手引导和配置助手
自动检测配置状态，引导用户完成设置
"""

import os
import re
from typing import Dict, Optional, Tuple, List
from .user_profile import get_user_manager, UserConfig
from .config_tester import APIConfigTester, ImageAPITester, interactive_model_selection

class OnboardingAssistant:
    """新手引导助手"""
    
    def __init__(self):
        self.user_mgr = get_user_manager()
        self.config = self.user_mgr.load_config()
        self.profile = self.user_mgr.load_profile()
    
    def check_setup_status(self) -> Dict:
        """检查设置状态"""
        status = {
            'is_first_use': self.profile.first_use,
            'config_completed': self.profile.config_completed,
            'has_api_key': bool(self.config.api_key),
            'has_api_url': bool(self.config.api_url),
            'has_model': bool(self.config.model),
            'has_image_api': bool(self.config.image_api_key),
            'has_wechat': bool(self.config.wechat_appid and self.config.wechat_secret),
            'openclaw_mode': bool(os.environ.get('OPENCLAW_SESSION')),
        }
        
        # 判断是否完全配置
        status['ready_for_text'] = status['has_api_key'] or status['openclaw_mode']
        status['ready_for_image'] = status['has_image_api']
        status['ready_for_publish'] = status['has_wechat']
        
        return status
    
    def get_welcome_message(self) -> str:
        """获取欢迎消息（首次使用）"""
        status = self.check_setup_status()
        
        if status['openclaw_mode']:
            # OpenClaw 零配置模式
            return """🎉 欢迎使用 AIWriteX！

✨ 检测到你在 OpenClaw 环境中，已启用**零配置模式**！

我可以直接帮你：
• ✍️ 写文章（使用 OpenClaw 内置 AI）
• 📊 获取热点
• 📅 管理内容日历
• 📝 记录日记
• ⏰ 设置提醒

**可用功能：**
✅ 文章生成（无需配置）
✅ 热点爬取
✅ 内容日历
✅ 日记系统
✅ 提醒系统
⚠️  AI 配图（可选配置）
⚠️  微信发布（可选配置）

试试说："帮我写一篇关于人工智能的文章"

需要配置更多功能？输入：**"配置 AIWriteX"**
"""
        else:
            # 需要配置模式
            return """🎉 欢迎使用 AIWriteX！

我是你的智能内容创作助手。为了获得最佳体验，建议完成以下配置：

**必需配置（用于文章生成）：**
1. API Key - 用于调用 AI 模型
2. API URL - AI 服务地址
3. Model - 模型名称

**可选配置：**
• 图片生成 API - 自动生成配图
• 微信公众号 - 一键发布文章

**快速开始：**
输入：**"帮我配置"** 或 **"配置向导"**

或者直接说："帮我写一篇关于 XXX 的文章"
（我会使用默认配置或 OpenClaw 内置 AI）
"""
    
    def parse_config_input(self, message: str) -> Optional[Dict]:
        """解析用户输入的配置信息"""
        result = {}
        
        # 检测 API Key (通常以 sk- 开头)
        api_key_match = re.search(r'(sk-[a-zA-Z0-9]+)', message)
        if api_key_match:
            result['api_key'] = api_key_match.group(1)
        
        # 检测 URL
        url_match = re.search(r'(https?://[^\s]+)', message)
        if url_match:
            result['api_url'] = url_match.group(1)
        
        # 检测模型名称
        models = ['deepseek', 'gpt-4', 'gpt-3.5', 'claude', 'qwen', 'ernie', 'gemini']
        for model in models:
            if model in message.lower():
                # 提取完整模型名
                model_match = re.search(rf'{model}[-_]?[a-z0-9]*', message, re.I)
                if model_match:
                    result['model'] = model_match.group(0)
                    break
        
        # 检测图片 API Key
        img_key_match = re.search(r'(img[_-]?key[:,\s]*)([a-zA-Z0-9]+)', message, re.I)
        if img_key_match:
            result['image_api_key'] = img_key_match.group(2)
        
        return result if result else None
    
    def apply_config(self, config_dict: Dict, test_connection: bool = True) -> Tuple[bool, str]:
        """应用配置（热重载），可选测试连接"""
        try:
            # 更新配置
            if 'api_key' in config_dict:
                self.config.api_key = config_dict['api_key']
            if 'api_url' in config_dict:
                self.config.api_url = config_dict['api_url']
            if 'model' in config_dict:
                self.config.model = config_dict['model']
            if 'image_api_key' in config_dict:
                self.config.image_api_key = config_dict['image_api_key']
            if 'image_provider' in config_dict:
                self.config.image_provider = config_dict['image_provider']
            
            # 保存并热重载
            success = self.user_mgr.save_config(self.config)
            
            if not success:
                return False, "❌ 保存配置失败"
            
            # 如果需要，测试连接
            if test_connection and (self.config.api_key and self.config.api_url):
                return self._test_and_confirm_config()
            
            self.user_mgr.mark_config_completed()
            return True, self._format_config_success(config_dict)
                
        except Exception as e:
            return False, f"❌ 配置应用失败: {e}"
    
    def _format_config_success(self, config_dict: Dict) -> str:
        """格式化配置成功消息"""
        updates = []
        if 'api_key' in config_dict:
            updates.append("✅ API Key 已配置")
        if 'api_url' in config_dict:
            updates.append(f"✅ API URL: {config_dict['api_url']}")
        if 'model' in config_dict:
            updates.append(f"✅ 模型: {config_dict['model']}")
        if 'image_api_key' in config_dict:
            updates.append("✅ 图片生成 API 已配置")
        
        return "\n".join(updates) + "\n\n💡 配置已立即生效，无需重启！"
    
    def _test_and_confirm_config(self) -> Tuple[bool, str]:
        """测试配置并返回结果"""
        # 如果没有模型，先获取模型列表
        if not self.config.model:
            return self._interactive_model_selection()
        
        # 测试连接
        return self._run_config_test()
    
    def _interactive_model_selection(self) -> Tuple[bool, str]:
        """交互式选择模型"""
        print("\n🔍 正在获取可用模型列表...")
        
        tester = APIConfigTester(
            api_key=self.config.api_key,
            api_url=self.config.api_url
        )
        models = tester.get_available_models()
        
        if not models:
            self.config.model = "deepseek-chat"
            self.user_mgr.save_config(self.config)
            return self._run_config_test()
        
        # 返回模型列表供选择
        model_list = "\n".join([
            f"{idx}. {m['name']}" + (f" - {m['description']}" if m['description'] else "")
            for idx, m in enumerate(models[:10], 1)
        ])
        
        return True, f"""📚 检测到以下可用模型：

{model_list}

请回复数字选择模型（例如：输入 1 选择第一个模型）
或直接输入模型名称（如：deepseek-chat）"""
    
    def select_model(self, model_input: str, available_models: List[Dict] = None) -> Tuple[bool, str]:
        """根据用户输入选择模型"""
        try:
            # 尝试解析数字
            if model_input.strip().isdigit():
                idx = int(model_input.strip()) - 1
                if available_models and 0 <= idx < len(available_models):
                    self.config.model = available_models[idx]['id']
                else:
                    # 使用默认模型列表
                    default_models = [
                        "deepseek-chat", "deepseek-coder", "gpt-4", 
                        "gpt-3.5-turbo", "qwen-turbo", "ernie-bot"
                    ]
                    if 0 <= idx < len(default_models):
                        self.config.model = default_models[idx]
                    else:
                        return False, "❌ 无效的选择"
            else:
                # 直接使用输入的模型名称
                self.config.model = model_input.strip()
            
            # 保存配置
            self.user_mgr.save_config(self.config)
            
            # 运行测试
            return self._run_config_test()
            
        except Exception as e:
            return False, f"❌ 选择模型失败: {e}"
    
    def _run_config_test(self) -> Tuple[bool, str]:
        """运行配置测试"""
        print(f"\n🔍 正在测试 API 配置...")
        
        tester = APIConfigTester(
            api_key=self.config.api_key,
            api_url=self.config.api_url,
            model=self.config.model
        )
        
        result = tester.test_connection()
        
        if result.success:
            self.user_mgr.mark_config_completed()
            
            report_lines = [
                f"✅ 配置测试通过！",
                f"",
                f"📊 测试详情：",
                f"  • 响应时间: {result.response_time:.2f} 秒",
                f"  • 状态码: {result.status_code}",
                f"  • 测试方法: {result.details.get('method', 'unknown')}",
                f"",
                f"📝 配置信息：",
                f"  • API URL: {self.config.api_url}",
                f"  • 模型: {self.config.model or 'default'}",
                f"",
                f"💡 配置已生效，可以开始创作了！"
            ]
            
            return True, "\n".join(report_lines)
        else:
            error_lines = [
                f"❌ 配置测试失败",
                f"",
                f"📋 错误信息: {result.message}",
            ]
            
            if result.error:
                error_lines.append(f"❌ 详情: {result.error}")
            
            if result.status_code == 401:
                error_lines.extend([
                    f"",
                    f"💡 提示: API Key 认证失败，请检查：",
                    f"  1. API Key 是否正确",
                    f"  2. Key 是否已过期",
                    f"  3. 是否有足够的额度"
                ])
            elif result.status_code == 0:
                error_lines.extend([
                    f"",
                    f"💡 提示: 无法连接到服务器，请检查：",
                    f"  1. URL 是否正确",
                    f"  2. 网络连接是否正常",
                    f"  3. 是否有防火墙限制"
                ])
            
            return False, "\n".join(error_lines)
    
    def test_image_config(self) -> Tuple[bool, str]:
        """测试图片生成配置"""
        if not self.config.image_api_key:
            return False, "❌ 未配置图片 API Key"
        
        print(f"\n🎨 正在测试图片生成 API...")
        
        tester = ImageAPITester(
            api_key=self.config.image_api_key,
            provider=self.config.image_provider
        )
        
        result = tester.test_connection()
        
        if result.success:
            lines = [
                f"✅ 图片 API 测试通过！",
                f"",
                f"📊 测试详情：",
                f"  • 响应时间: {result.response_time:.2f} 秒",
                f"  • 状态码: {result.status_code}",
                f"  • 提供商: {self.config.image_provider}",
            ]
            
            if result.details and 'models' in result.details:
                lines.extend([
                    f"",
                    f"📚 可用模型:",
                ])
                for model in result.details['models']:
                    lines.append(f"  • {model}")
            
            lines.extend([
                f"",
                f"💡 现在可以使用 AI 配图功能了！",
                f"   示例: aiwritex image \"一只可爱的猫咪\""
            ])
            
            return True, "\n".join(lines)
        else:
            return False, tester.generate_report()
    
    def get_missing_config_prompt(self) -> str:
        """获取缺失配置的提示"""
        missing = []
        
        if not self.config.api_key:
            missing.append("• API Key (必需): 用于 AI 写作")
        if not self.config.api_url:
            missing.append("• API URL (必需): AI 服务地址")
        if not self.config.model:
            missing.append("• Model (可选): 模型名称")
        if not self.config.image_api_key:
            missing.append("• 图片 API Key (可选): 用于 AI 配图")
        
        if not missing:
            return "✅ 所有核心配置已完成！"
        
        return f"""⚙️ 当前缺失的配置：

{chr(10).join(missing)}

**你可以这样提供：**
"我的 API Key 是 sk-xxx，URL 是 https://api.example.com/v1"

或者分开说：
"API Key: sk-xxx"
"API URL: https://api.example.com/v1"
"模型: deepseek-v3"
"""
    
    def get_tutorial(self, step: int = 0) -> str:
        """获取教程步骤"""
        tutorials = [
            """📚 AIWriteX 快速教程 (1/5)

**基本用法 - 生成文章：**

直接告诉我你想写什么：
• "帮我写一篇关于人工智能的文章"
• "生成一篇小红书风格的穿搭分享"
• "写一篇微信公众号的科普文章"

我会自动完成：
1. 调研热点
2. 创作内容
3. 美化排版
4. 质量检查

继续输入 **"下一步"** 查看更多功能""",
            
            """📚 AIWriteX 快速教程 (2/5)

**获取热点：**

• "获取今天微博热点"
• "知乎热榜 Top 10"
• "抖音热门话题"

**基于热点创作：**
• "用今天微博热点写一篇公众号文章"

继续输入 **"下一步"**""",
            
            """📚 AIWriteX 快速教程 (3/5)

**平台适配：**

支持多个平台格式：
• 微信公众号 (wechat)
• 小红书 (xiaohongshu)
• 知乎 (zhihu)
• 抖音 (douyin)
• 今日头条 (toutiao)

示例：
• "写一篇小红书风格的旅游攻略"
• "生成知乎问答：如何学习编程？"

继续输入 **"下一步"**""",
            
            """📚 AIWriteX 快速教程 (4/5)

**高级功能：**

• "创建本周内容日历"
• "帮我决定：这篇文章发哪个平台好？"
• "30分钟后提醒我发布文章"
• "记录今天的创作心得"

**质量优化：**
• "优化这篇文章的标题"
• "去 AI 化这篇文章"

继续输入 **"下一步"** 完成教程""",
            
            """📚 AIWriteX 快速教程 (5/5)

**配置管理：**

• "查看我的配置" - 显示当前设置
• "配置向导" - 重新配置
• "功能状态" - 查看可用功能

**需要帮助？**
随时说 "帮助" 或 "教程" 查看本指南。

🎉 教程完成！开始创作吧！
输入 **"完成教程"** 结束引导。"""
        ]
        
        if 0 <= step < len(tutorials):
            return tutorials[step]
        return "教程已完成！"


# 快捷函数
def check_first_use() -> bool:
    """检查是否首次使用"""
    return get_user_manager().is_first_use()

def get_setup_status() -> Dict:
    """获取设置状态"""
    assistant = OnboardingAssistant()
    return assistant.check_setup_status()

def auto_config_from_message(message: str) -> Tuple[bool, str]:
    """从消息自动提取并应用配置"""
    assistant = OnboardingAssistant()
    config = assistant.parse_config_input(message)
    
    if config:
        return assistant.apply_config(config)
    else:
        return False, "未检测到配置信息"
