#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.7 使用意图检测测试
测试当用户想使用技能但未配置时的引导提示
"""

import sys
import os
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.chat_handler import ChatHandler, get_chat_handler
from core.user_profile import get_user_manager

def test_usage_intent_detection():
    """测试使用意图检测"""
    print("=" * 60)
    print("测试: 使用意图检测")
    print("=" * 60)
    
    handler = ChatHandler()
    
    # 测试用例
    test_cases = [
        ("你好，我想使用aiwritex这个技能", True),
        ("帮我写一篇文章", True),
        ("写一篇关于人工智能的文章", True),
        ("帮我写个小红书文案", True),
        ("生成一篇公众号推文", True),  # 已在正则中添加
        ("获取今天的热点", True),
        ("转换成HTML格式", True),
        ("去AI化这篇文章", True),
        ("AI配图", True),
        ("怎么用？", False),  # 这是询问，不是使用意图
        ("帮助", False),  # 这是命令
        ("配置向导", False),  # 这是命令
    ]
    
    passed = 0
    failed = 0
    
    for message, expected in test_cases:
        result = handler._is_usage_intent(message.lower())
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        else:
            failed += 1
        print(f"{status} '{message[:30]}...' -> {'意图检测通过' if result else '无意图'} (期望: {'有意图' if expected else '无意图'})")
    
    print(f"\n结果: {passed}/{len(test_cases)} 通过")
    assert failed == 0, f"{failed} 个测试失败"

def test_config_prompt_generation():
    """测试配置提示生成"""
    print("\n" + "=" * 60)
    print("测试: 配置提示生成")
    print("=" * 60)
    
    handler = ChatHandler()
    
    # 测试提示生成
    prompt = handler._generate_config_prompt("我想写一篇关于AI的文章")
    
    # 检查关键元素
    checks = [
        ("欢迎使用 AIWriteX" in prompt, "包含欢迎语"),
        ("API Key" in prompt, "包含 API Key 提示"),
        ("对话配置" in prompt, "包含对话配置方式"),
        ("config.json" in prompt, "包含配置文件路径"),
        ("无需重启" in prompt, "包含热重载说明"),
    ]
    
    passed = 0
    for check, desc in checks:
        status = "✅" if check else "❌"
        if check:
            passed += 1
        print(f"{status} {desc}")
    
    print(f"\n结果: {passed}/{len(checks)} 通过")
    
    # 显示生成的提示（部分）
    print("\n生成的提示预览（前500字符）:")
    print("-" * 60)
    print(prompt[:500])
    print("-" * 60)
    
    assert passed == len(checks), f"{len(checks) - passed} 个检查失败"

def test_full_flow():
    """测试完整流程：用户想使用 -> 提示配置"""
    print("\n" + "=" * 60)
    print("测试: 完整流程")
    print("=" * 60)
    
    # 清理配置模拟未配置状态
    user_mgr = get_user_manager()
    config = user_mgr.load_config()
    profile = user_mgr.load_profile()
    
    # 保存原始状态
    original_config = {
        'api_key': config.api_key,
        'api_url': config.api_url,
        'model': config.model
    }
    original_first_use = profile.first_use
    
    try:
        # 清除配置并设置为非首次使用（测试使用意图检测）
        config.api_key = ""
        config.api_url = ""
        user_mgr.save_config(config)
        
        # 设置为非首次使用，这样才会触发使用意图检测而不是欢迎消息
        profile.first_use = False
        user_mgr.save_profile(profile)
        
        handler = get_chat_handler()
        
        # 用户说想使用技能
        message = "你好，我想使用aiwritex这个技能"
        handled, response = handler.handle_message(message)
        
        print(f"用户: {message}")
        print(f"\n系统回复（前800字符）:")
        print("-" * 60)
        print(response[:800])
        print("-" * 60)
        
        # 验证 - 应该显示配置提示
        checks = [
            (handled, "消息被正确处理"),
            ("欢迎使用" in response or "🎯" in response, "包含欢迎语或提示"),
            ("尚未配置" in response or "需要配置" in response, "提示需要配置"),
            ("API Key" in response, "提到 API Key"),
            ("对话配置" in response or "方式" in response, "提供配置方式"),
        ]
        
        passed = 0
        for check, desc in checks:
            status = "✅" if check else "❌"
            if check:
                passed += 1
            print(f"{status} {desc}")
        
        print(f"\n结果: {passed}/{len(checks)} 通过")
        assert passed == len(checks), f"{len(checks) - passed} 个检查失败"
        
    finally:
        # 恢复原始状态
        config.api_key = original_config['api_key']
        config.api_url = original_config['api_url']
        config.model = original_config['model']
        user_mgr.save_config(config)
        
        profile.first_use = original_first_use
        user_mgr.save_profile(profile)

def main():
    """运行所有测试"""
    print("\n" + "=" * 70)
    print("AIWriteX V31.7 使用意图检测测试")
    print("=" * 70)
    
    results = []
    
    results.append(("使用意图检测", test_usage_intent_detection()))
    results.append(("配置提示生成", test_config_prompt_generation()))
    results.append(("完整流程测试", test_full_flow()))
    
    print("\n" + "=" * 70)
    print("测试总结")
    print("=" * 70)
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status} - {name}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\n总计: {total_passed}/{total_tests} 测试通过")
    
    if total_passed == total_tests:
        print("\n🎉 所有测试通过！")
        return 0
    else:
        print("\n⚠️ 部分测试失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
