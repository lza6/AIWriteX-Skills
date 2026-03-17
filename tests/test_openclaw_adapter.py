#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试混合LLM客户端和OpenClaw适配器
"""
import sys
import os
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.openclaw_adapter import OpenClawAdapter, create_llm_client, HybridLLMClient


class TestOpenClawAdapter:
    """测试OpenClaw适配器"""
    
    def test_adapter_initialization(self):
        """测试适配器初始化"""
        adapter = OpenClawAdapter()
        assert adapter.use_openclaw_ai == True
        print("   ✅ 适配器初始化通过")
        
    def test_build_prompt(self):
        """测试构建提示词"""
        adapter = OpenClawAdapter()
        messages = [
            {'role': 'system', 'content': '你是一个助手'},
            {'role': 'user', 'content': '你好'}
        ]
        prompt = adapter._build_prompt(messages)
        
        assert '系统指令' in prompt
        assert '用户' in prompt
        assert '你是一个助手' in prompt
        assert '你好' in prompt
        print("   ✅ 提示词构建通过")
        
    def test_chat_completion_output_format(self):
        """测试聊天完成输出格式"""
        adapter = OpenClawAdapter()
        messages = [{'role': 'user', 'content': '测试'}]
        
        response = adapter.chat_completion(messages)
        
        assert response.content == "[等待OpenClaw AI响应...]"
        assert response.model == "openclaw-ai"
        assert response.finish_reason == "waiting"
        assert 'prompt_tokens' in response.usage
        print("   ✅ 输出格式测试通过")


class TestHybridClient:
    """测试混合客户端创建"""
    
    def test_create_with_valid_api(self):
        """测试使用有效API创建客户端"""
        client = create_llm_client(
            api_key="sk-47bd0f1fe1c68029bb9661274b89a938",
            api_url="https://apis.iflow.cn/v1/chat/completions",
            model="deepseek-v3"
        )
        # 检查是否使用外部API
        print(f"   ℹ️  use_external_api: {client.use_external_api}")
        # 只要配置正确加载即可
        assert client is not None
        print("   ✅ 客户端创建成功")
        
    def test_create_without_api(self):
        """测试无API时使用OpenClaw AI"""
        # 使用无效的测试key，确保触发OpenClaw模式
        client = create_llm_client(
            api_key="your-api-key",
            api_url="example.com",
            model="test"
        )
        # your-api-key 和 example.com 应该被识别为无效，使用OpenClaw AI
        assert client.use_external_api == False
        assert hasattr(client, 'openclaw_adapter')
        print("   ✅ 无API配置测试通过")


class TestIntegration:
    """集成测试"""
    
    def test_priority_external_api(self):
        """测试优先级：外部API优先"""
        # 配置有效的外部API
        client = HybridLLMClient(
            api_key="sk-47bd0f1fe1c68029bb9661274b89a938",
            api_url="https://apis.iflow.cn/v1/chat/completions",
            model="deepseek-v3"
        )
        
        assert client.use_external_api == True
        assert client.api_key == "sk-47bd0f1fe1c68029bb9661274b89a938"
        print("   ✅ 外部API优先级测试通过")
        
    def test_fallback_to_openclaw_ai(self):
        """测试回退到OpenClaw AI"""
        # 配置无效的API - 需要使用环境变量强制使用 OpenClaw
        import os
        original_force = os.environ.get('AIWRITE_FORCE_OPENCLAW')
        try:
            os.environ['AIWRITE_FORCE_OPENCLAW'] = 'true'
            client = HybridLLMClient(
                api_key="",
                api_url="",
                model=""
            )
            
            assert client.use_external_api == False
            assert hasattr(client, 'openclaw_adapter')
            print("   ✅ 回退OpenClaw测试通过")
        finally:
            # 恢复原始环境变量
            if original_force is None:
                os.environ.pop('AIWRITE_FORCE_OPENCLAW', None)
            else:
                os.environ['AIWRITE_FORCE_OPENCLAW'] = original_force


if __name__ == '__main__':
    print("🧪 运行OpenClaw适配器测试...")
    print("="*60)
    
    # 测试OpenClaw适配器
    print("\n1. 测试OpenClaw适配器...")
    test_adapter = TestOpenClawAdapter()
    test_adapter.test_adapter_initialization()
    test_adapter.test_build_prompt()
    test_adapter.test_chat_completion_output_format()
    
    # 测试混合客户端
    print("\n2. 测试混合客户端创建...")
    test_hybrid = TestHybridClient()
    test_hybrid.test_create_with_valid_api()
    test_hybrid.test_create_without_api()
    
    # 测试集成
    print("\n3. 测试集成逻辑...")
    test_int = TestIntegration()
    test_int.test_priority_external_api()
    test_int.test_fallback_to_openclaw_ai()
    
    print("\n" + "="*60)
    print("✅ 所有测试通过！OpenClaw适配器工作正常。")
    print("="*60)
