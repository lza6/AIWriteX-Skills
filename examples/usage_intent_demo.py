#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.7 使用意图检测演示
展示当用户想使用技能但未配置时的智能引导
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.chat_handler import get_chat_handler
from core.user_profile import get_user_manager

def demo_usage_intent():
    """演示使用意图检测"""
    print("=" * 70)
    print("AIWriteX V31.7 - 使用意图检测演示")
    print("=" * 70)
    print()
    
    # 清理配置模拟未配置状态
    user_mgr = get_user_manager()
    config = user_mgr.load_config()
    profile = user_mgr.load_profile()
    
    # 保存原始状态以便恢复
    original_config = {
        'api_key': config.api_key,
        'api_url': config.api_url,
        'model': config.model
    }
    original_first_use = profile.first_use
    
    try:
        # 清除配置
        config.api_key = ""
        config.api_url = ""
        user_mgr.save_config(config)
        profile.first_use = False  # 设置为非首次使用
        user_mgr.save_profile(profile)
        
        handler = get_chat_handler()
        
        # 场景1: 用户说想使用技能
        print("【场景 1】用户首次表达使用意向")
        print("-" * 70)
        message1 = "你好，我想使用aiwritex这个技能"
        print(f"用户: {message1}")
        print()
        
        handled, response1 = handler.handle_message(message1)
        print("AI 回复:")
        print(response1)
        print()
        
        input("按回车继续...")
        print()
        
        # 场景2: 用户直接说想写文章
        print("【场景 2】用户直接请求写文章")
        print("-" * 70)
        message2 = "帮我写一篇关于人工智能的文章"
        print(f"用户: {message2}")
        print()
        
        handled, response2 = handler.handle_message(message2)
        print("AI 回复:")
        print(response2[:1000])
        print("...")
        print()
        
        input("按回车继续...")
        print()
        
        # 场景3: 用户想生成小红书文案
        print("【场景 3】用户想生成小红书文案")
        print("-" * 70)
        message3 = "帮我写个小红书风格的穿搭分享"
        print(f"用户: {message3}")
        print()
        
        handled, response3 = handler.handle_message(message3)
        print("AI 回复:")
        print(response3[:800])
        print("...")
        print()
        
        input("按回车继续...")
        print()
        
        # 场景4: 用户提供了配置
        print("【场景 4】用户提供 API 配置")
        print("-" * 70)
        message4 = "我的 API Key 是 sk-test123，URL 是 https://api.iflow.cn/v1"
        print(f"用户: {message4}")
        print()
        
        handled, response4 = handler.handle_message(message4)
        print("AI 回复:")
        print(response4)
        print()
        
        input("按回车继续...")
        print()
        
        # 场景5: 用户选择模型
        print("【场景 5】用户选择模型")
        print("-" * 70)
        message5 = "1"
        print(f"用户: {message5}")
        print()
        
        handled, response5 = handler.handle_message(message5)
        print("AI 回复:")
        print(response5[:1500])
        print()
        
        print("=" * 70)
        print("演示完成！")
        print("=" * 70)
        print()
        print("💡 关键改进:")
        print("  • 主动检测用户使用意图")
        print("  • 未配置时自动提示配置方法")
        print("  • 提供3种配置方式（对话/环境变量/配置文件）")
        print("  • 支持热重载，配置后立即生效")
        print()
        
    finally:
        # 恢复原始配置
        config.api_key = original_config['api_key']
        config.api_url = original_config['api_url']
        config.model = original_config['model']
        user_mgr.save_config(config)
        
        profile.first_use = original_first_use
        user_mgr.save_profile(profile)
        
        print("✅ 已恢复原始配置")

if __name__ == "__main__":
    try:
        demo_usage_intent()
    except KeyboardInterrupt:
        print("\n\n演示已中断")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
