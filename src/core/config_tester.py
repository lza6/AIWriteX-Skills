#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 配置测试器
自动测试 API 配置是否有效，获取可用模型列表
"""

import re
import json
import time
import requests
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass


@dataclass
class TestResult:
    """测试结果"""
    success: bool
    status_code: int = 0
    response_time: float = 0.0
    message: str = ""
    details: Dict = None
    error: str = ""
    
    def __post_init__(self):
        if self.details is None:
            self.details = {}


class APIConfigTester:
    """API 配置测试器"""
    
    def __init__(self, api_key: str = "", api_url: str = "", model: str = ""):
        self.api_key = api_key
        self.api_url = api_url
        self.model = model
        self.timeout = 30
        
    def test_connection(self) -> TestResult:
        """测试 API 连接"""
        if not self.api_key or not self.api_url:
            return TestResult(
                success=False,
                message="❌ 缺少 API Key 或 URL"
            )
        
        start_time = time.time()
        
        try:
            # 构建测试请求
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # 尝试不同的测试方式
            test_methods = [
                self._test_with_models_endpoint,
                self._test_with_chat_completion,
                self._test_with_simple_get
            ]
            
            for test_method in test_methods:
                result = test_method(headers)
                if result.success:
                    result.response_time = time.time() - start_time
                    return result
            
            # 所有方法都失败
            return TestResult(
                success=False,
                response_time=time.time() - start_time,
                message="❌ 所有测试方法均失败",
                error="无法连接到 API 或认证失败"
            )
            
        except requests.exceptions.Timeout:
            return TestResult(
                success=False,
                response_time=time.time() - start_time,
                status_code=0,
                message="❌ 连接超时",
                error="请求超过 30 秒未响应，请检查网络或 URL 是否正确"
            )
        except requests.exceptions.ConnectionError as e:
            return TestResult(
                success=False,
                response_time=time.time() - start_time,
                status_code=0,
                message="❌ 连接失败",
                error=f"无法连接到服务器: {str(e)}"
            )
        except Exception as e:
            return TestResult(
                success=False,
                response_time=time.time() - start_time,
                status_code=0,
                message="❌ 测试异常",
                error=str(e)
            )
    
    def _test_with_models_endpoint(self, headers: Dict) -> TestResult:
        """通过 /models 端点测试"""
        try:
            models_url = self.api_url.replace('/chat/completions', '/models')
            models_url = models_url.replace('/v1/', '/v1/models')
            
            if '/models' not in models_url:
                models_url = models_url.rstrip('/') + '/models'
            
            response = requests.get(
                models_url,
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                models = self._extract_models(data)
                return TestResult(
                    success=True,
                    status_code=200,
                    message="✅ 连接成功！通过 /models 端点",
                    details={
                        'available_models': models,
                        'method': 'models_endpoint'
                    }
                )
            elif response.status_code == 401:
                return TestResult(
                    success=False,
                    status_code=401,
                    message="❌ 认证失败 (401)",
                    error="API Key 无效或已过期"
                )
            else:
                return TestResult(
                    success=False,
                    status_code=response.status_code,
                    message=f"⚠️  非预期响应 ({response.status_code})"
                )
        except Exception as e:
            return TestResult(
                success=False,
                message="models 端点测试失败",
                error=str(e)
            )
    
    def _test_with_chat_completion(self, headers: Dict) -> TestResult:
        """通过轻量级 chat completion 测试"""
        try:
            test_payload = {
                "model": self.model or "default",
                "messages": [{"role": "user", "content": "hi"}],
                "max_tokens": 5
            }
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json=test_payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return TestResult(
                    success=True,
                    status_code=200,
                    message="✅ 连接成功！通过 Chat Completion",
                    details={
                        'response_preview': str(data)[:200],
                        'method': 'chat_completion'
                    }
                )
            elif response.status_code == 401:
                return TestResult(
                    success=False,
                    status_code=401,
                    message="❌ 认证失败 (401)",
                    error="API Key 无效"
                )
            else:
                error_data = response.json() if response.text else {}
                return TestResult(
                    success=False,
                    status_code=response.status_code,
                    message=f"⚠️  请求返回 {response.status_code}",
                    error=error_data.get('error', {}).get('message', response.text[:200])
                )
        except Exception as e:
            return TestResult(
                success=False,
                message="chat completion 测试失败",
                error=str(e)
            )
    
    def _test_with_simple_get(self, headers: Dict) -> TestResult:
        """简单的 GET 请求测试"""
        try:
            base_url = self.api_url.replace('/chat/completions', '')
            response = requests.get(
                base_url,
                headers={"Authorization": headers["Authorization"]},
                timeout=self.timeout
            )
            
            if response.status_code in [200, 404]:
                # 404 也可能是正常的（说明端点不存在但服务在运行）
                return TestResult(
                    success=True,
                    status_code=response.status_code,
                    message=f"✅ 服务可连接 (HTTP {response.status_code})",
                    details={'method': 'simple_get'}
                )
            else:
                return TestResult(
                    success=False,
                    status_code=response.status_code
                )
        except:
            return TestResult(success=False)
    
    def get_available_models(self) -> List[Dict]:
        """获取可用模型列表"""
        if not self.api_key or not self.api_url:
            return []
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            models_url = self.api_url.replace('/chat/completions', '/models')
            models_url = models_url.replace('/v1/', '/v1/models')
            if '/models' not in models_url:
                models_url = models_url.rstrip('/') + '/models'
            
            response = requests.get(
                models_url,
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return self._extract_models(data)
            
        except Exception as e:
            print(f"⚠️  获取模型列表失败: {e}")
        
        # 返回常见模型作为备选
        return self._get_default_models()
    
    def _extract_models(self, data: Dict) -> List[Dict]:
        """从响应中提取模型列表"""
        models = []
        
        if isinstance(data, dict):
            model_list = data.get('data', data.get('models', []))
        elif isinstance(data, list):
            model_list = data
        else:
            model_list = []
        
        for idx, model in enumerate(model_list[:20]):  # 最多取20个
            if isinstance(model, dict):
                model_id = model.get('id') or model.get('name') or model.get('model', '')
                if model_id:
                    models.append({
                        'id': model_id,
                        'name': model.get('name', model_id),
                        'description': model.get('description', '')[:50]
                    })
        
        return models if models else self._get_default_models()
    
    def _get_default_models(self) -> List[Dict]:
        """获取默认模型列表"""
        return [
            {'id': 'deepseek-chat', 'name': 'DeepSeek Chat', 'description': '通用对话模型'},
            {'id': 'deepseek-coder', 'name': 'DeepSeek Coder', 'description': '代码生成模型'},
            {'id': 'gpt-4', 'name': 'GPT-4', 'description': 'OpenAI GPT-4'},
            {'id': 'gpt-3.5-turbo', 'name': 'GPT-3.5 Turbo', 'description': '快速经济模型'},
            {'id': 'qwen-turbo', 'name': '通义千问 Turbo', 'description': '阿里通义千问'},
            {'id': 'ernie-bot', 'name': '文心一言', 'description': '百度文心一言'},
        ]
    
    def generate_detailed_report(self) -> str:
        """生成详细测试报告"""
        result = self.test_connection()
        
        lines = [
            "\n" + "=" * 60,
            "🔍 API 配置测试报告",
            "=" * 60,
            "",
            f"📍 测试 URL: {self.api_url}",
            f"🔑 API Key: {self.api_key[:8]}...{self.api_key[-4:] if len(self.api_key) > 12 else ''}",
            f"🤖 模型: {self.model or '未指定'}",
            "",
            f"⏱️  响应时间: {result.response_time:.2f} 秒",
            f"📊 状态码: {result.status_code}",
            "",
            f"📋 结果: {result.message}",
        ]
        
        if result.error:
            lines.extend([
                "",
                f"❌ 错误详情: {result.error}"
            ])
        
        if result.details and 'available_models' in result.details:
            lines.extend([
                "",
                "📚 可用模型列表:",
            ])
            for idx, model in enumerate(result.details['available_models'][:10], 1):
                lines.append(f"   {idx}. {model['name']} ({model['id']})")
        
        lines.extend([
            "",
            "=" * 60
        ])
        
        return '\n'.join(lines)


class ImageAPITester:
    """图片 API 测试器"""
    
    def __init__(self, api_key: str = "", provider: str = "modelscope"):
        self.api_key = api_key
        self.provider = provider
        self.timeout = 60
    
    def test_connection(self) -> TestResult:
        """测试图片生成 API"""
        if not self.api_key:
            return TestResult(
                success=False,
                message="❌ 缺少图片 API Key"
            )
        
        start_time = time.time()
        
        try:
            if self.provider == 'modelscope':
                return self._test_modelscope(start_time)
            elif self.provider == 'openai':
                return self._test_openai(start_time)
            else:
                return TestResult(
                    success=False,
                    message=f"⚠️  未知提供商: {self.provider}"
                )
        except Exception as e:
            return TestResult(
                success=False,
                response_time=time.time() - start_time,
                message="❌ 测试异常",
                error=str(e)
            )
    
    def _test_modelscope(self, start_time: float) -> TestResult:
        """测试 ModelScope API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # 先测试获取模型列表
            response = requests.get(
                "https://api-inference.modelscope.cn/v1/models",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return TestResult(
                    success=True,
                    status_code=200,
                    response_time=time.time() - start_time,
                    message="✅ ModelScope API 连接成功！",
                    details={
                        'provider': 'modelscope',
                        'models': ['Tongyi-MAI/Z-Image-Turbo']
                    }
                )
            elif response.status_code == 401:
                return TestResult(
                    success=False,
                    status_code=401,
                    response_time=time.time() - start_time,
                    message="❌ ModelScope 认证失败 (401)",
                    error="API Key 无效，请检查 ModelScope Access Token"
                )
            else:
                return TestResult(
                    success=False,
                    status_code=response.status_code,
                    response_time=time.time() - start_time,
                    message=f"⚠️  ModelScope 返回 {response.status_code}"
                )
                
        except Exception as e:
            return TestResult(
                success=False,
                message="ModelScope 测试失败",
                error=str(e)
            )
    
    def _test_openai(self, start_time: float) -> TestResult:
        """测试 OpenAI DALL-E API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # 测试模型列表
            response = requests.get(
                "https://api.openai.com/v1/models",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return TestResult(
                    success=True,
                    status_code=200,
                    response_time=time.time() - start_time,
                    message="✅ OpenAI API 连接成功！",
                    details={
                        'provider': 'openai',
                        'models': ['dall-e-3', 'dall-e-2']
                    }
                )
            elif response.status_code == 401:
                return TestResult(
                    success=False,
                    status_code=401,
                    response_time=time.time() - start_time,
                    message="❌ OpenAI 认证失败 (401)",
                    error="API Key 无效"
                )
            else:
                return TestResult(
                    success=False,
                    status_code=response.status_code,
                    message=f"⚠️  OpenAI 返回 {response.status_code}"
                )
                
        except Exception as e:
            return TestResult(
                success=False,
                message="OpenAI 测试失败",
                error=str(e)
            )
    
    def test_generate_image(self, prompt: str = "a beautiful sunset") -> Tuple[TestResult, Optional[str]]:
        """
        测试生成图片
        返回: (测试结果, 图片URL或路径)
        """
        result = self.test_connection()
        if not result.success:
            return result, None
        
        # 这里只返回模拟结果，实际生成需要异步处理
        return TestResult(
            success=True,
            message="✅ 图片 API 配置有效！可以生成图片",
            details={
                'test_prompt': prompt,
                'note': '实际图片生成会在使用时进行'
            }
        ), None
    
    def generate_report(self) -> str:
        """生成图片 API 测试报告"""
        result = self.test_connection()
        
        lines = [
            "\n" + "=" * 60,
            "🎨 图片生成 API 测试报告",
            "=" * 60,
            "",
            f"📍 提供商: {self.provider}",
            f"🔑 API Key: {self.api_key[:8]}...{self.api_key[-4:] if len(self.api_key) > 12 else ''}",
            "",
            f"⏱️  响应时间: {result.response_time:.2f} 秒",
            f"📊 状态码: {result.status_code}",
            "",
            f"📋 结果: {result.message}",
        ]
        
        if result.error:
            lines.extend([
                "",
                f"❌ 错误详情: {result.error}"
            ])
        
        if result.details and 'models' in result.details:
            lines.extend([
                "",
                "📚 可用模型:",
            ])
            for model in result.details['models']:
                lines.append(f"   • {model}")
        
        lines.extend([
            "",
            "💡 使用示例:",
            f'   aiwritex image "一只可爱的猫咪"',
            "",
            "=" * 60
        ])
        
        return '\n'.join(lines)


def interactive_model_selection(api_key: str, api_url: str) -> Optional[str]:
    """
    交互式模型选择
    返回选中的模型 ID，或 None 如果失败
    """
    print("\n🔍 正在获取可用模型列表...")
    
    tester = APIConfigTester(api_key=api_key, api_url=api_url)
    models = tester.get_available_models()
    
    if not models:
        print("⚠️  无法获取模型列表，使用默认模型")
        return "deepseek-chat"
    
    print("\n📚 可用模型列表:")
    print("-" * 60)
    
    for idx, model in enumerate(models[:10], 1):
        desc = f" - {model['description']}" if model['description'] else ""
        print(f"  {idx}. {model['name']}{desc}")
    
    print("-" * 60)
    print("  0. 使用默认模型 (deepseek-chat)")
    
    try:
        choice = input("\n请选择模型 (输入数字): ").strip()
        
        if choice == "0" or not choice:
            return "deepseek-chat"
        
        idx = int(choice) - 1
        if 0 <= idx < len(models):
            selected = models[idx]['id']
            print(f"✅ 已选择模型: {selected}")
            return selected
        else:
            print("⚠️  无效选择，使用默认模型")
            return "deepseek-chat"
            
    except ValueError:
        print("⚠️  输入无效，使用默认模型")
        return "deepseek-chat"
    except KeyboardInterrupt:
        print("\n⚠️  用户取消，使用默认模型")
        return "deepseek-chat"


def test_full_config(api_key: str, api_url: str, model: str = "") -> Tuple[bool, str]:
    """
    完整配置测试
    返回: (是否成功, 测试报告)
    """
    tester = APIConfigTester(api_key=api_key, api_url=api_url, model=model)
    
    print("\n" + "=" * 60)
    print("🔍 开始测试 API 配置...")
    print("=" * 60)
    
    # 执行测试
    result = tester.test_connection()
    
    # 生成报告
    report = tester.generate_detailed_report()
    
    return result.success, report


# 快捷函数
def quick_test(api_key: str, api_url: str) -> bool:
    """快速测试配置"""
    tester = APIConfigTester(api_key=api_key, api_url=api_url)
    result = tester.test_connection()
    return result.success
