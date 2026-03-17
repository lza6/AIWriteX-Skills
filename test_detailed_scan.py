#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细代码扫描测试 - 修复版
"""
import os
import sys
import io

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 设置测试环境变量
os.environ['AIWRITE_API_URL'] = 'https://api.kilo.ai/api/gateway/chat/completions'
os.environ['AIWRITE_API_KEY'] = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbnYiOiJwcm9kdWN0aW9uIiwia2lsbFVzZXJJZCI6Im9hdXRoL2dvb2dsZToxMDIyMzM4NzE5MjY3NzIyMjQwODkiLCJhcGlUb2tlblBlcHBlciI6bnVsbCwidmVyc2lvbiI6MywiaWF0IjoxNzczNzE2Njc1LCJleHAiOjE5MzEzOTY2NzV9.eRX7Szu7zn1xrW4A26vv-GJitXA86NjBCEfmK2ERI7Y'
os.environ['AIWRITE_MODEL'] = 'kilo-auto/free'
os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'

test_results = {
    'passed': [],
    'failed': []
}

def run_test(name, func):
    """运行测试并记录结果"""
    print(f'\n测试: {name}')
    print('-'*40)
    try:
        result = func()
        print(f'  [PASS] {name}')
        test_results['passed'].append(name)
        return result
    except Exception as e:
        print(f'  [FAIL] {name}: {e}')
        test_results['failed'].append((name, str(e)))
        import traceback
        traceback.print_exc()
        return None

print('='*60)
print('详细代码扫描测试')
print('='*60)

# 1. 测试 LLM 客户端
def test_llm_client():
    from core.llm_client import LLMClient
    client = LLMClient()
    print(f'  API URL: {client.api_url}')
    print(f'  Model: {client.model}')
    # 发送测试消息
    messages = [{'role': 'user', 'content': '你好'}]
    response = client.chat(messages)
    print(f'  响应: {response.content[:50]}...')
    return client

run_test('LLM 客户端', test_llm_client)

# 2. 测试记忆系统
def test_memory_system():
    from core.memory_system import MemoryManager, HotRAM
    workspace = os.path.dirname(__file__)
    # 测试 MemoryManager
    mm = MemoryManager(workspace)
    print(f'  MemoryManager 创建成功')
    # 测试 HotRAM
    hr = HotRAM(workspace)
    print(f'  HotRAM 创建成功')
    return mm

run_test('记忆系统', test_memory_system)

# 3. 测试工作流
def test_workflow():
    from core.workflow import SevenStageWorkflow
    wf = SevenStageWorkflow()
    print(f'  SevenStageWorkflow 创建成功')
    # 检查可用方法
    methods = [m for m in dir(wf) if not m.startswith('_')]
    print(f'  可用方法: {methods}')
    return wf

run_test('工作流', test_workflow)

# 4. 测试配置
def test_config():
    from core.config import get_config, Config
    config = get_config()
    ai_config = config.get_ai_config()
    print(f'  AI API URL: {ai_config.api_url}')
    print(f'  AI Model: {ai_config.model}')
    return config

run_test('配置', test_config)

# 5. 测试图像生成器（不实际生成，只检查逻辑）
def test_image_generator():
    from tools.image_generator import generate_images, STYLE_TEMPLATES
    print(f'  支持的风格: {list(STYLE_TEMPLATES.keys())}')
    # 测试不实际生成，只验证函数存在
    print(f'  generate_images 函数存在: {callable(generate_images)}')
    return True

run_test('图像生成器（逻辑）', test_image_generator)

# 6. 测试内容记忆
def test_content_memory():
    from core.content_memory import get_content_memory
    cm = get_content_memory()
    print(f'  ContentMemory 创建成功')
    return cm

run_test('内容记忆', test_content_memory)

# 7. 测试反思系统
def test_reflection_system():
    from core.reflection_system import ReflectionSystem
    workspace = os.path.dirname(__file__)
    rs = ReflectionSystem(workspace)
    print(f'  ReflectionSystem 创建成功')
    return rs

run_test('反思系统', test_reflection_system)

# 8. 测试决策框架
def test_decision_framework():
    from core.decision_framework import DecisionFramework
    df = DecisionFramework()
    print(f'  DecisionFramework 创建成功')
    return df

run_test('决策框架', test_decision_framework)

# 9. 测试日志系统
def test_logger():
    from core.logger import get_logger
    logger = get_logger('test')
    print(f'  Logger 创建成功')
    return logger

run_test('日志系统', test_logger)

# 10. 测试异常处理
def test_exceptions():
    from core.exceptions import AIWriteXError, ConfigurationError, APIError
    print(f'  AIWriteXError: {AIWriteXError}')
    print(f'  ConfigurationError: {ConfigurationError}')
    print(f'  APIError: {APIError}')
    return True

run_test('异常处理', test_exceptions)

# 打印结果汇总
print('\n' + '='*60)
print('测试结果汇总')
print('='*60)
print(f'通过: {len(test_results["passed"])}')
print(f'失败: {len(test_results["failed"])}')

if test_results['failed']:
    print('\n失败详情:')
    for name, error in test_results['failed']:
        print(f'  - {name}: {error}')
