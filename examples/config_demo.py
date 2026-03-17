#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.7 智能配置引导演示
展示新的交互式配置流程
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.onboarding import OnboardingAssistant
from core.chat_handler import handle_user_message


def demo_config_flow():
    """演示配置流程"""
    print("\n" + "="*70)
    print("🎯 AIWriteX V31.7 智能配置引导演示")
    print("="*70)
    
    assistant = OnboardingAssistant()
    
    # 1. 首次使用欢迎
    print("\n【场景 1】首次使用")
    print("-"*70)
    welcome = assistant.get_welcome_message()
    print(welcome)
    
    # 2. 用户输入配置信息
    print("\n【场景 2】用户提供配置信息")
    print("-"*70)
    user_input = "我的 API Key 是 sk-1df10e72ec86d26d7a603957da34229f，URL 是 https://apis.iflow.cn/v1/chat/completions"
    print(f"用户: {user_input}")
    
    config = assistant.parse_config_input(user_input)
    print(f"\n系统解析结果:")
    for key, value in config.items():
        masked = value[:8] + "..." if len(value) > 12 else value
        print(f"  • {key}: {masked}")
    
    # 3. 应用配置并检测模型
    print("\n【场景 3】应用配置")
    print("-"*70)
    success, msg = assistant.apply_config(config, test_connection=False)
    print(msg)
    
    # 4. 显示模型选择
    print("\n【场景 4】模型选择")
    print("-"*70)
    success, model_prompt = assistant._interactive_model_selection()
    print(model_prompt)
    
    # 5. 用户选择模型
    print("\n【场景 5】用户选择模型")
    print("-"*70)
    user_choice = "1"  # 模拟用户输入 1
    print(f"用户输入: {user_choice}")
    
    success, result = assistant.select_model(user_choice)
    print(f"\n{result}")
    
    # 6. 测试配置
    print("\n【场景 6】测试配置")
    print("-"*70)
    # 这里会实际测试 API，但在演示中跳过
    print("💡 实际使用时会测试 API 连接...")
    print("   - 发送测试请求")
    print("   - 检查响应状态码")
    print("   - 测量响应时间")
    print("   - 显示测试结果")
    
    # 7. 完成配置
    print("\n【场景 7】配置完成")
    print("-"*70)
    status = assistant.check_setup_status()
    print(f"配置状态:")
    print(f"  • API Key: {'✅' if status['has_api_key'] else '❌'}")
    print(f"  • API URL: {'✅' if status['has_api_url'] else '❌'}")
    print(f"  • Model: {'✅' if status['has_model'] else '❌'}")
    print(f"  • 文本生成就绪: {'✅' if status['ready_for_text'] else '❌'}")
    
    print("\n" + "="*70)
    print("✅ 配置流程演示完成！")
    print("="*70)


def demo_chat_handler():
    """演示对话处理器"""
    print("\n" + "="*70)
    print("💬 对话处理器演示")
    print("="*70)
    
    test_messages = [
        "怎么配置",
        "API Key: sk-test URL: https://api.example.com",
        "1",  # 选择模型
        "测试 API",
        "教程",
        "配置图片 API，Key 是 ms-xxxx",
    ]
    
    for msg in test_messages:
        print(f"\n用户: {msg}")
        print("-"*70)
        handled, response = handle_user_message(msg)
        if handled:
            print(f"AI:\n{response[:300]}...")
        else:
            print("AI: (未处理，交给主程序)")


def demo_image_config():
    """演示图片配置测试"""
    print("\n" + "="*70)
    print("🎨 图片配置测试演示")
    print("="*70)
    
    assistant = OnboardingAssistant()
    
    # 配置图片 API
    print("\n用户提供图片 API Key:")
    img_config = {'image_api_key': 'ms-demo-key-123', 'image_provider': 'modelscope'}
    assistant.apply_config(img_config, test_connection=False)
    print("✅ 图片 API 已配置")
    
    # 测试图片 API（演示中跳过实际测试）
    print("\n测试图片 API 配置...")
    print("💡 实际使用时会:")
    print("  1. 测试 ModelScope/OpenAI 连接")
    print("  2. 获取可用模型列表")
    print("  3. 显示测试结果")
    print("  4. 如成功，展示示例图片")


def main():
    """主函数"""
    print("\n" + "🚀"*35)
    print("\n  AIWriteX V31.7 智能配置系统演示\n")
    print("  新特性:")
    print("  • 自动检测模型列表")
    print("  • 交互式模型选择")
    print("  • 配置自动测试")
    print("  • 详细状态报告")
    print("  • 图片 API 测试")
    print("\n" + "🚀"*35)
    
    try:
        demo_config_flow()
        demo_chat_handler()
        demo_image_config()
        
        print("\n" + "="*70)
        print("🎉 所有演示完成！")
        print("="*70)
        print("\n使用说明:")
        print("  1. 运行: python src/main.py setup")
        print("  2. 或对话中输入: '帮我配置'")
        print("  3. 提供 API Key 和 URL")
        print("  4. 选择模型（自动获取列表）")
        print("  5. 自动测试配置")
        print("  6. 开始使用！")
        print("\n" + "="*70)
        
    except KeyboardInterrupt:
        print("\n\n演示已取消")
    except Exception as e:
        print(f"\n❌ 演示出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
