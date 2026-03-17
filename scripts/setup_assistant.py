#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 设置助手
检查配置状态，提供引导
"""

import sys
import os
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.user_profile import get_user_manager
from core.onboarding import OnboardingAssistant

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def main():
    print_header("AIWriteX 设置助手")
    
    # 初始化
    user_mgr = get_user_manager()
    onboarding = OnboardingAssistant()
    
    # 检查 OpenClaw 模式
    is_openclaw = bool(os.environ.get('OPENCLAW_SESSION'))
    
    # 获取状态
    status = onboarding.check_setup_status()
    profile = user_mgr.load_profile()
    config = user_mgr.load_config()
    
    print("📊 环境检测:")
    print(f"  • OpenClaw 模式: {'✅ 是' if is_openclaw else '❌ 否'}")
    print(f"  • 首次使用: {'✅ 是' if profile.first_use else '❌ 否'}")
    print()
    
    print("⚙️  配置状态:")
    print(f"  • API Key: {'✅ 已配置' if status['has_api_key'] else '❌ 未配置'}")
    print(f"  • API URL: {'✅ 已配置' if status['has_api_url'] else '❌ 未配置'}")
    print(f"  • Model: {'✅ ' + config.model if status['has_model'] else '⚠️  使用默认'}")
    print(f"  • 图片 API: {'✅ 已配置' if status['has_image_api'] else '⚠️  未配置（可选）'}")
    print(f"  • 微信配置: {'✅ 已配置' if status['has_wechat'] else '⚠️  未配置（可选）'}")
    print()
    
    print("✨ 功能可用性:")
    if status['ready_for_text'] or is_openclaw:
        print("  ✅ 文章生成 - 已就绪")
    else:
        print("  ❌ 文章生成 - 需要配置 API")
    
    print(f"  {'✅' if status['ready_for_image'] else '⚠️ '} AI配图 - {'已就绪' if status['ready_for_image'] else '需要配置图片API'}")
    print(f"  {'✅' if status['ready_for_publish'] else '⚠️ '} 微信发布 - {'已就绪' if status['ready_for_publish'] else '需要配置微信'}")
    print("  ✅ 热点爬取 - 已就绪")
    print("  ✅ 内容日历 - 已就绪")
    print("  ✅ 日记系统 - 已就绪")
    print()
    
    if is_openclaw and not status['has_api_key']:
        print("🎉 你在 OpenClaw 环境中，可以直接使用内置 AI 创作！")
        print("   无需配置即可开始写作。")
        print()
    
    if profile.first_use:
        print("📚 新手提示:")
        print("  • 输入 '配置向导' 进行详细配置")
        print("  • 输入 '教程' 查看使用指南")
        print("  • 直接说 '帮我写文章' 开始创作")
        print()
    
    if not status['ready_for_text'] and not is_openclaw:
        print("⚠️  需要配置:")
        print("  你尚未配置 AI API，有两种方式：")
        print()
        print("  方式1 - 对话配置（推荐）:")
        print("    直接告诉我：'我的 API Key 是 sk-xxx'")
        print()
        print("  方式2 - 环境变量:")
        print("    export AIWRITE_API_KEY=sk-xxx")
        print("    export AIWRITE_API_URL=https://api.xxx.com/v1")
        print()
    
    print("💡 快速开始:")
    print("  python src/main.py generate \"你的文章主题\" --platform wechat")
    print()
    print("📖 更多帮助:")
    print("  python src/main.py --help")
    print()

if __name__ == '__main__':
    main()
