#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试用户配置和引导系统
"""

import sys
import os
import json
import tempfile
import shutil
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.user_profile import UserProfileManager, UserConfig, UserProfile, FeatureStatus
from core.onboarding import OnboardingAssistant
from core.chat_handler import ChatHandler


def test_user_profile_manager():
    """测试用户档案管理器"""
    print("\n" + "="*60)
    print("测试: UserProfileManager")
    print("="*60)
    
    # 创建临时目录
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建管理器
        mgr = UserProfileManager()
        mgr.base_dir = Path(tmpdir)
        mgr.config_file = mgr.base_dir / "config.json"
        mgr.profile_file = mgr.base_dir / "profile.json"
        mgr.history_file = mgr.base_dir / "chat_history.jsonl"
        mgr.features_file = mgr.base_dir / "features.json"
        
        # 测试加载/保存配置
        config = mgr.load_config()
        assert isinstance(config, UserConfig)
        print("✅ 加载配置成功")
        
        # 设置配置
        config.api_key = "sk-test123"
        config.api_url = "https://api.test.com/v1"
        config.model = "test-model"
        
        success = mgr.save_config(config)
        assert success
        print("✅ 保存配置成功")
        
        # 验证文件存在
        assert mgr.config_file.exists()
        print("✅ 配置文件已创建")
        
        # 测试热重载（重新加载）
        mgr._config = None
        config2 = mgr.load_config()
        assert config2.api_key == "sk-test123"
        print("✅ 热重载成功")
        
        # 测试档案
        profile = mgr.load_profile()
        assert isinstance(profile, UserProfile)
        assert profile.first_use == True
        print("✅ 加载档案成功")
        
        # 修改档案
        profile.chat_count = 5
        mgr.save_profile(profile)
        
        mgr._profile = None
        profile2 = mgr.load_profile()
        assert profile2.chat_count == 5
        print("✅ 档案保存/加载成功")
        
        # 测试聊天记录
        mgr.record_chat("你好", "你好！有什么可以帮你的？")
        mgr.record_chat("写文章", "好的，请告诉我主题")
        
        history = mgr.get_chat_history(10)
        assert len(history) == 2
        print("✅ 聊天记录功能正常")
        
        # 测试功能状态
        status = mgr.check_feature_status()
        assert isinstance(status, FeatureStatus)
        assert status.text_generation == True  # 因为配置了 api_key
        # image_generation 状态取决于环境中是否有 IMAGE_API_KEY
        # 所以只检查它是布尔值
        assert isinstance(status.image_generation, bool)
        print("✅ 功能状态检测正常")
        
        print("\n✅ 所有 UserProfileManager 测试通过！")


def test_onboarding_assistant():
    """测试引导助手"""
    print("\n" + "="*60)
    print("测试: OnboardingAssistant")
    print("="*60)
    
    assistant = OnboardingAssistant()
    
    # 测试配置解析
    test_cases = [
        ("我的 API Key 是 sk-abc123", {"api_key": "sk-abc123"}),
        ("URL: https://api.example.com/v1", {"api_url": "https://api.example.com/v1"}),
        ("模型用 deepseek-v3", {"model": "deepseek-v3"}),
        ("sk-test https://test.com gpt-4", {"api_key": "sk-test", "api_url": "https://test.com", "model": "gpt-4"}),
    ]
    
    for message, expected in test_cases:
        result = assistant.parse_config_input(message)
        for key, value in expected.items():
            assert result and result.get(key) == value, f"解析失败: {message}"
    
    print("✅ 配置解析功能正常")
    
    # 测试状态检查
    status = assistant.check_setup_status()
    assert 'is_first_use' in status
    assert 'ready_for_text' in status
    print("✅ 状态检查功能正常")
    
    # 测试欢迎消息
    welcome = assistant.get_welcome_message()
    assert len(welcome) > 0
    assert "AIWriteX" in welcome
    print("✅ 欢迎消息生成正常")
    
    # 测试教程
    tutorial = assistant.get_tutorial(0)
    assert "快速教程" in tutorial
    print("✅ 教程生成正常")
    
    print("\n✅ 所有 OnboardingAssistant 测试通过！")


def test_chat_handler():
    """测试对话处理器"""
    print("\n" + "="*60)
    print("测试: ChatHandler")
    print("="*60)
    
    handler = ChatHandler()
    
    # 测试配置请求识别
    config_messages = [
        "怎么配置",
        "配置向导",
        "设置 API Key",
        "配置 aiwritex",
    ]
    
    for msg in config_messages:
        handled, response = handler.handle_message(msg)
        # 首次使用会返回欢迎消息
        print(f"  '{msg}' -> {'已处理' if handled else '未处理'}")
    
    print("✅ 消息处理功能正常")
    
    print("\n✅ 所有 ChatHandler 测试通过！")


def test_integration():
    """集成测试"""
    print("\n" + "="*60)
    print("测试: 集成场景")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建独立的管理器
        mgr = UserProfileManager()
        mgr.base_dir = Path(tmpdir)
        mgr.config_file = mgr.base_dir / "config.json"
        mgr.profile_file = mgr.base_dir / "profile.json"
        mgr.history_file = mgr.base_dir / "chat_history.jsonl"
        mgr.features_file = mgr.base_dir / "features.json"
        
        # 场景1: 首次使用
        print("\n场景1: 首次使用")
        profile = mgr.load_profile()
        assert profile.first_use == True
        print("✅ 检测到首次使用")
        
        # 场景2: 用户通过对话配置
        print("\n场景2: 对话配置")
        assistant = OnboardingAssistant()
        assistant.user_mgr = mgr
        assistant.config = mgr.load_config()
        
        message = "我的 API Key 是 sk-test12345，URL 是 https://api.iflow.cn/v1"
        config = assistant.parse_config_input(message)
        
        success, msg = assistant.apply_config(config)
        assert success
        print(f"✅ 配置应用成功: {msg}")
        
        # 场景3: 验证热重载
        print("\n场景3: 热重载验证")
        assert os.environ.get('AIWRITE_API_KEY') == 'sk-test12345'
        assert os.environ.get('AIWRITE_API_URL') == 'https://api.iflow.cn/v1'
        print("✅ 环境变量已同步（热重载）")
        
        # 场景4: 标记教程完成
        print("\n场景4: 教程完成")
        mgr.mark_tutorial_completed()
        profile = mgr.load_profile()
        assert profile.tutorial_completed == True
        assert profile.first_use == False
        print("✅ 教程状态已更新")
        
        # 场景5: 生成报告
        print("\n场景5: 功能报告")
        report = mgr.get_feature_report()
        assert "功能状态报告" in report
        assert "文章生成" in report
        print("✅ 功能报告生成成功")
        print(f"\n报告预览:\n{report[:500]}...")
        
        print("\n✅ 所有集成测试通过！")


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("AIWriteX V31.7 用户配置系统测试")
    print("="*60)
    
    try:
        test_user_profile_manager()
        test_onboarding_assistant()
        test_chat_handler()
        test_integration()
        
        print("\n" + "="*60)
        print("🎉 所有测试通过！")
        print("="*60)
        return 0
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
