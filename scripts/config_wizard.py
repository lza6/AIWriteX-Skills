#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 交互式配置向导
通过对话一问一答完成配置，智能识别输入内容类型

用法:
    python config_wizard.py              # 启动交互式配置向导
    python config_wizard.py --auto       # 自动检测并推荐配置
    python config_wizard.py --status     # 查看当前配置状态
    python config_wizard.py --reset      # 重置配置
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from typing import Dict, Optional, Tuple, List

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.config import Config
from core.logger import get_logger

logger = get_logger(__name__)


class ConfigWizard:
    """交互式配置向导"""
    
    # 预置的模型列表
    POPULAR_MODELS = [
        ("deepseek-v3", "DeepSeek V3 - 强大且经济", "https://api.deepseek.com/v1"),
        ("gpt-4", "GPT-4 - OpenAI最强模型", "https://api.openai.com/v1"),
        ("gpt-3.5-turbo", "GPT-3.5 Turbo - 快速响应", "https://api.openai.com/v1"),
        ("claude-3-opus", "Claude 3 Opus - Anthropic旗舰", "https://api.anthropic.com/v1"),
        ("claude-3-sonnet", "Claude 3 Sonnet - 平衡选择", "https://api.anthropic.com/v1"),
        ("qwen-max", "通义千问 Max - 阿里云", "https://dashscope.aliyuncs.com/api/v1"),
        ("ernie-bot-4", "文心一言 4.0 - 百度", "https://aip.baidubce.com/rpc/2.0"),
        ("gemini-pro", "Gemini Pro - Google", "https://generativelanguage.googleapis.com/v1"),
    ]
    
    # API URL 模式识别
    API_PATTERNS = [
        (r'https?://[^\s/]+\.deepseek\.com.*', 'deepseek'),
        (r'https?://[^\s/]+\.openai\.com.*', 'openai'),
        (r'https?://[^\s/]+\.anthropic\.com.*', 'anthropic'),
        (r'https?://[^\s/]+\.aliyun\.com.*', 'aliyun'),
        (r'https?://[^\s/]+\.baidu\.com.*', 'baidu'),
        (r'https?://api\.iflow\.cn.*', 'iflow'),
    ]
    
    # API Key 模式识别
    KEY_PATTERNS = [
        (r'^sk-[a-zA-Z0-9]{20,}$', 'OpenAI风格'),
        (r'^sk-[a-zA-Z0-9]{32,}$', 'DeepSeek风格'),
        (r'^sk-ant-[a-zA-Z0-9]{20,}$', 'Anthropic风格'),
        (r'^sk-[a-zA-Z0-9]{48,}$', '通义千问风格'),
    ]
    
    def __init__(self):
        self.config = Config()
        self.base_dir = Path(__file__).parent.parent
        
    def detect_input_type(self, user_input: str) -> Tuple[str, str]:
        """
        智能识别用户输入类型
        
        Returns:
            (类型, 识别到的值)
            类型: 'api_url', 'api_key', 'model', 'unknown'
        """
        user_input = user_input.strip()
        
        # 检查是否是URL
        if user_input.startswith(('http://', 'https://')):
            return ('api_url', user_input)
        
        # 检查是否是API Key
        for pattern, key_type in self.KEY_PATTERNS:
            if re.match(pattern, user_input):
                return ('api_key', user_input)
        
        # 检查是否是模型名称
        for model_id, model_name, _ in self.POPULAR_MODELS:
            if user_input.lower() in [model_id.lower(), model_name.lower()]:
                return ('model', model_id)
        
        # 检查是否包含常见模型关键词
        model_keywords = ['gpt', 'claude', 'deepseek', 'qwen', 'ernie', 'gemini', 'llama']
        for keyword in model_keywords:
            if keyword in user_input.lower():
                # 提取可能的模型名称
                return ('model_hint', user_input)
        
        return ('unknown', user_input)
    
    def detect_api_provider(self, url: str) -> str:
        """从URL检测API提供商"""
        for pattern, provider in self.API_PATTERNS:
            if re.match(pattern, url):
                return provider
        return 'unknown'
    
    def suggest_model(self, api_url: str) -> List[Tuple[str, str]]:
        """根据API URL推荐模型"""
        provider = self.detect_api_provider(api_url)
        
        suggestions = []
        for model_id, model_name, url_pattern in self.POPULAR_MODELS:
            if provider in url_pattern.lower() or provider in model_id.lower():
                suggestions.append((model_id, model_name))
        
        return suggestions if suggestions else self.POPULAR_MODELS[:3]
    
    def print_welcome(self):
        """打印欢迎信息"""
        print("""
╔══════════════════════════════════════════════════════════════╗
║                  🤖 AIWriteX 配置向导                        ║
║                                                              ║
║  通过简单的对话完成配置，无需手动编辑配置文件                  ║
╚══════════════════════════════════════════════════════════════╝

我将通过几个简单的问题帮您完成配置。您可以：
• 直接粘贴 API Key、URL 或模型名称
• 我会自动识别您输入的内容类型
• 不确定的地方可以直接问我

让我们开始吧！
""")
    
    def step_api_config(self) -> bool:
        """配置API步骤"""
        print("\n📌 步骤 1: API 配置")
        print("-" * 50)
        print("AIWriteX 支持两种方式：")
        print("  1️⃣  使用外部 API（更快更稳定）")
        print("  2️⃣  使用 OpenClaw 内置 AI（零配置）")
        print()
        
        # 询问用户选择
        while True:
            choice = input("请选择 (1/2/跳过): ").strip()
            
            if choice in ['2', '跳过', 'skip']:
                print("\n✅ 已选择：使用 OpenClaw 内置 AI（无需配置）")
                self.config.set('ai.api_key', '')
                self.config.set('ai.api_url', '')
                return True
            
            if choice in ['1', '']:
                break
        
        print("\n好的，让我们配置外部 API。")
        print("💡 提示：您可以随时粘贴 API Key 或 URL，我会自动识别")
        
        # 收集API配置
        api_url = None
        api_key = None
        model = None
        
        # 第一步：获取API URL或Key
        print("\n请提供以下任一项（我会自动识别）：")
        print("  • API Key（如：sk-...）")
        print("  • API URL（如：https://api.xxx.com/v1）")
        print("  • 模型名称（如：deepseek-v3）")
        
        first_input = input("\n📝 请粘贴: ").strip()
        
        if not first_input:
            print("\n⏭️  跳过API配置，将使用 OpenClaw 内置 AI")
            return True
        
        input_type, value = self.detect_input_type(first_input)
        
        if input_type == 'api_url':
            api_url = value
            print(f"  ✅ 识别到 API URL: {api_url}")
            
            # 推荐模型
            suggestions = self.suggest_model(api_url)
            if suggestions:
                print(f"\n🤖 根据URL推荐以下模型:")
                for i, (model_id, model_name) in enumerate(suggestions[:3], 1):
                    print(f"  {i}. {model_name}")
                
                model_choice = input(f"\n请选择 (1-{len(suggestions[:3])}/输入其他模型名): ").strip()
                try:
                    idx = int(model_choice) - 1
                    model = suggestions[idx][0]
                except (ValueError, IndexError):
                    model = model_choice if model_choice else suggestions[0][0]
            else:
                model = input("请输入模型名称: ").strip()
        
        elif input_type == 'api_key':
            api_key = value
            print(f"  ✅ 识别到 API Key")
            
            # 询问URL
            print("\n请输入 API URL（或直接回车使用默认）:")
            print("常见选项:")
            print("  1. https://api.deepseek.com/v1")
            print("  2. https://api.openai.com/v1")
            print("  3. https://apis.iflow.cn/v1")
            
            url_input = input("📝 URL (或选择1/2/3): ").strip()
            
            if url_input in ['1']:
                api_url = "https://api.deepseek.com/v1"
            elif url_input in ['2']:
                api_url = "https://api.openai.com/v1"
            elif url_input in ['3']:
                api_url = "https://apis.iflow.cn/v1"
            elif url_input.startswith('http'):
                api_url = url_input
            else:
                api_url = "https://api.deepseek.com/v1"
                print(f"  使用默认: {api_url}")
            
            # 推荐模型
            suggestions = self.suggest_model(api_url)
            print(f"\n🤖 推荐模型:")
            for i, (model_id, model_name) in enumerate(suggestions[:3], 1):
                print(f"  {i}. {model_name}")
            
            model_choice = input(f"请选择 (1-3/输入模型名): ").strip()
            try:
                idx = int(model_choice) - 1
                model = suggestions[idx][0]
            except (ValueError, IndexError):
                model = model_choice if model_choice else suggestions[0][0]
        
        elif input_type == 'model':
            model = value
            print(f"  ✅ 选择模型: {model}")
            
            # 查找推荐的URL
            for model_id, model_name, url in self.POPULAR_MODELS:
                if model_id == model:
                    print(f"\n🌐 该模型默认 URL: {url}")
                    use_default = input("使用此URL? (Y/n): ").strip().lower()
                    if use_default != 'n':
                        api_url = url
                    break
            
            if not api_url:
                api_url = input("请输入 API URL: ").strip()
            
            # 询问Key
            api_key = input("请输入 API Key: ").strip()
        
        else:
            print(f"\n🤔 未能识别输入类型，将按顺序询问:")
            api_url = input("API URL: ").strip()
            api_key = input("API Key: ").strip()
            model = input("模型名称 (默认: deepseek-v3): ").strip() or "deepseek-v3"
        
        # 保存配置
        if api_url:
            self.config.set('ai.api_url', api_url)
            print(f"\n✅ API URL 已设置")
        
        if api_key:
            # 隐藏显示
            masked_key = api_key[:10] + "..." + api_key[-4:] if len(api_key) > 14 else "***"
            self.config.set('ai.api_key', api_key)
            print(f"✅ API Key 已设置: {masked_key}")
        
        if model:
            self.config.set('ai.model', model)
            print(f"✅ 模型已设置: {model}")
        
        return True
    
    def step_content_preferences(self) -> bool:
        """配置内容偏好"""
        print("\n📌 步骤 2: 内容偏好设置")
        print("-" * 50)
        
        # 默认平台
        print("\n默认发布平台:")
        platforms = [
            ('wechat', '微信公众号'),
            ('xiaohongshu', '小红书'),
            ('zhihu', '知乎'),
            ('douyin', '抖音'),
            ('toutiao', '头条'),
            ('baijiahao', '百家号'),
        ]
        
        for i, (key, name) in enumerate(platforms, 1):
            print(f"  {i}. {name}")
        
        platform_choice = input("\n请选择默认平台 (1-6/跳过): ").strip()
        try:
            idx = int(platform_choice) - 1
            if 0 <= idx < len(platforms):
                self.config.set('content.default_platform', platforms[idx][0])
                print(f"✅ 默认平台: {platforms[idx][1]}")
        except ValueError:
            pass
        
        # 字数范围
        print("\n默认字数范围:")
        min_length = input("  最小字数 (默认800): ").strip()
        max_length = input("  最大字数 (默认3000): ").strip()
        
        if min_length.isdigit():
            self.config.set('content.min_length', int(min_length))
        if max_length.isdigit():
            self.config.set('content.max_length', int(max_length))
        
        print("✅ 字数范围已设置")
        
        return True
    
    def step_advanced_options(self) -> bool:
        """高级选项"""
        print("\n📌 步骤 3: 高级选项（可选）")
        print("-" * 50)
        
        print("\n是否配置高级选项? (y/N)")
        print("  包括：日志级别、超时时间、代理设置等")
        
        choice = input("您的选择: ").strip().lower()
        
        if choice != 'y':
            print("⏭️  跳过高级选项")
            return True
        
        # 日志级别
        print("\n日志级别:")
        print("  1. DEBUG - 详细调试信息")
        print("  2. INFO - 一般信息（推荐）")
        print("  3. WARNING - 仅警告和错误")
        
        log_choice = input("请选择 (1-3，默认2): ").strip()
        log_levels = {'1': 'DEBUG', '2': 'INFO', '3': 'WARNING'}
        if log_choice in log_levels:
            self.config.set('logging.level', log_levels[log_choice])
        
        # 超时时间
        timeout = input("\nAPI超时时间(秒，默认120): ").strip()
        if timeout.isdigit():
            self.config.set('ai.timeout', int(timeout))
        
        print("✅ 高级选项已设置")
        
        return True
    
    def verify_and_save(self) -> bool:
        """验证并保存配置"""
        print("\n" + "=" * 50)
        print("📋 配置摘要")
        print("=" * 50)
        
        # 读取当前配置
        config_data = {
            'api_url': self.config.get('ai.api_url', ''),
            'api_key': self.config.get('ai.api_key', ''),
            'model': self.config.get('ai.model', ''),
            'platform': self.config.get('content.default_platform', ''),
            'min_length': self.config.get('content.min_length', ''),
            'max_length': self.config.get('content.max_length', ''),
            'log_level': self.config.get('logging.level', ''),
        }
        
        # 显示配置
        if config_data['api_url']:
            print(f"🌐 API URL: {config_data['api_url']}")
        if config_data['api_key']:
            masked = config_data['api_key'][:10] + "..." + config_data['api_key'][-4:]
            print(f"🔑 API Key: {masked}")
        if config_data['model']:
            print(f"🤖 模型: {config_data['model']}")
        
        if not config_data['api_url'] and not config_data['api_key']:
            print("✨ 模式: OpenClaw 内置 AI（零配置）")
        else:
            print("⚡ 模式: 外部 API")
        
        if config_data['platform']:
            print(f"📝 默认平台: {config_data['platform']}")
        if config_data['min_length'] and config_data['max_length']:
            print(f"📏 字数范围: {config_data['min_length']} - {config_data['max_length']}")
        
        print("\n" + "=" * 50)
        confirm = input("确认保存配置? (Y/n): ").strip().lower()
        
        if confirm == 'n':
            print("\n❌ 配置已取消")
            return False
        
        # 保存配置
        try:
            self.config.save()
            print("\n✅ 配置已保存到 config.yaml")
            return True
        except Exception as e:
            print(f"\n❌ 保存失败: {e}")
            return False
    
    def run(self):
        """运行配置向导"""
        self.print_welcome()
        
        try:
            # 步骤1: API配置
            if not self.step_api_config():
                return False
            
            # 步骤2: 内容偏好
            if not self.step_content_preferences():
                return False
            
            # 步骤3: 高级选项
            if not self.step_advanced_options():
                return False
            
            # 验证并保存
            if not self.verify_and_save():
                return False
            
            # 完成
            print("\n" + "=" * 50)
            print("🎉 配置完成！")
            print("=" * 50)
            print("\n您可以：")
            print("  • 运行 'run.sh generate \"主题\"' 开始创作")
            print("  • 运行 'run.sh trend' 获取热点")
            print("  • 直接对话：'帮我写一篇关于XX的文章'")
            print("\n如需重新配置，运行: python scripts/config_wizard.py")
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n⚠️  配置已中断")
            return False
        except Exception as e:
            print(f"\n\n❌ 发生错误: {e}")
            return False
    
    def show_status(self):
        """显示当前配置状态"""
        print("\n" + "=" * 50)
        print("📊 当前配置状态")
        print("=" * 50)
        
        api_url = self.config.get('ai.api_url', '')
        api_key = self.config.get('ai.api_key', '')
        model = self.config.get('ai.model', '')
        platform = self.config.get('content.default_platform', 'wechat')
        
        if api_url or api_key:
            print("\n⚡ 工作模式: 外部 API")
            if api_url:
                print(f"  API URL: {api_url}")
            if api_key:
                masked = api_key[:10] + "..." + api_key[-4:] if len(api_key) > 14 else "***"
                print(f"  API Key: {masked}")
            if model:
                print(f"  模型: {model}")
        else:
            print("\n✨ 工作模式: OpenClaw 内置 AI")
        
        print(f"\n📝 默认平台: {platform}")
        print(f"📏 字数范围: {self.config.get('content.min_length', 800)} - {self.config.get('content.max_length', 3000)}")
        print(f"📊 日志级别: {self.config.get('logging.level', 'INFO')}")
        
        print("\n" + "=" * 50)
    
    def reset_config(self):
        """重置配置"""
        print("\n⚠️  这将重置所有配置到默认值！")
        confirm = input("确认重置? (输入 'reset' 确认): ").strip()
        
        if confirm == 'reset':
            try:
                # 创建默认配置
                default_config = {
                    'ai': {
                        'api_key': '',
                        'api_url': '',
                        'model': 'deepseek-v3',
                        'timeout': 120,
                    },
                    'content': {
                        'default_platform': 'wechat',
                        'min_length': 800,
                        'max_length': 3000,
                    },
                    'logging': {
                        'level': 'INFO',
                        'console_output': True,
                        'file_output': True,
                    }
                }
                
                config_path = self.base_dir / 'config.yaml'
                with open(config_path, 'w', encoding='utf-8') as f:
                    import yaml
                    yaml.dump(default_config, f, default_flow_style=False, allow_unicode=True)
                
                print("\n✅ 配置已重置为默认值")
            except Exception as e:
                print(f"\n❌ 重置失败: {e}")
        else:
            print("\n❌ 重置已取消")


def main():
    parser = argparse.ArgumentParser(
        description='AIWriteX 交互式配置向导',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    python config_wizard.py              # 启动交互式配置向导
    python config_wizard.py --status     # 查看当前配置状态
    python config_wizard.py --reset      # 重置配置到默认值
        """
    )
    
    parser.add_argument('--status', action='store_true', help='查看当前配置状态')
    parser.add_argument('--reset', action='store_true', help='重置配置到默认值')
    
    args = parser.parse_args()
    
    wizard = ConfigWizard()
    
    if args.status:
        wizard.show_status()
    elif args.reset:
        wizard.reset_config()
    else:
        wizard.run()


if __name__ == '__main__':
    main()
