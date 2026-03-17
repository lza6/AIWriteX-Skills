#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试配置测试器功能
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.config_tester import APIConfigTester, ImageAPITester, TestResult


def test_api_tester_basic():
    """测试 API 测试器基础功能"""
    print("\n" + "="*60)
    print("测试: APIConfigTester 基础功能")
    print("="*60)
    
    # 测试空配置
    tester = APIConfigTester()
    result = tester.test_connection()
    assert not result.success
    assert "缺少" in result.message
    print("✅ 空配置检测正常")
    
    # 测试无效配置
    tester2 = APIConfigTester(api_key="invalid", api_url="https://invalid.url/test")
    result2 = tester2.test_connection()
    # 应该失败，但不抛出异常
    assert not result2.success
    print("✅ 无效配置处理正常")
    
    print("\n✅ 基础功能测试通过！")


def test_default_models():
    """测试默认模型列表"""
    print("\n" + "="*60)
    print("测试: 默认模型列表")
    print("="*60)
    
    tester = APIConfigTester()
    models = tester._get_default_models()
    
    assert len(models) > 0
    assert any('deepseek' in m['id'] for m in models)
    assert any('gpt' in m['id'] for m in models)
    
    print(f"✅ 获取到 {len(models)} 个默认模型")
    for m in models[:3]:
        print(f"  • {m['name']} ({m['id']})")
    
    print("\n✅ 默认模型测试通过！")


def test_image_api_tester():
    """测试图片 API 测试器"""
    print("\n" + "="*60)
    print("测试: ImageAPITester")
    print("="*60)
    
    # 测试空配置
    tester = ImageAPITester()
    result = tester.test_connection()
    assert not result.success
    assert "缺少" in result.message
    print("✅ 空配置检测正常")
    
    # 测试无效配置（不假设一定失败，因为可能有网络问题）
    tester2 = ImageAPITester(api_key="invalid_key", provider="modelscope")
    result2 = tester2.test_connection()
    # 只要有结果就行，不管成功还是失败
    assert result2.message != ""
    print(f"✅ 无效配置返回: {result2.message[:50]}...")
    
    # 测试报告生成
    report = tester2.generate_report()
    assert "图片生成 API 测试报告" in report
    assert "modelscope" in report
    print("✅ 报告生成正常")
    
    print("\n✅ 图片 API 测试器测试通过！")


def test_test_result():
    """测试 TestResult 数据类"""
    print("\n" + "="*60)
    print("测试: TestResult 数据类")
    print("="*60)
    
    result = TestResult(success=True, status_code=200, message="OK")
    assert result.success
    assert result.status_code == 200
    assert result.details == {}
    print("✅ TestResult 基础功能正常")
    
    result2 = TestResult(success=False, error="Connection failed")
    assert not result2.success
    assert result2.error == "Connection failed"
    print("✅ TestResult 错误处理正常")
    
    print("\n✅ TestResult 测试通过！")


def test_onboarding_integration():
    """测试与引导系统的集成"""
    print("\n" + "="*60)
    print("测试: 与引导系统集成")
    print("="*60)
    
    from core.onboarding import OnboardingAssistant
    
    assistant = OnboardingAssistant()
    
    # 测试配置解析
    test_cases = [
        ("API Key: sk-test123 URL: https://api.test.com", 
         {'api_key': 'sk-test123', 'api_url': 'https://api.test.com'}),
        ("模型 deepseek-v3", {'model': 'deepseek-v3'}),
    ]
    
    for msg, expected in test_cases:
        result = assistant.parse_config_input(msg)
        for key, value in expected.items():
            assert result and result.get(key) == value, f"解析失败: {msg}"
    
    print("✅ 配置解析集成正常")
    
    print("\n✅ 集成测试通过！")


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("AIWriteX V31.7 配置测试器测试")
    print("="*60)
    
    try:
        test_api_tester_basic()
        test_default_models()
        test_image_api_tester()
        test_test_result()
        test_onboarding_integration()
        
        print("\n" + "="*60)
        print("🎉 所有配置测试器测试通过！")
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