#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面代码扫描测试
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

def test_module_import(module_path, import_name=None):
    """测试模块导入"""
    print(f'\n测试导入: {module_path}')
    try:
        module = __import__(module_path, fromlist=[import_name] if import_name else [])
        if import_name:
            getattr(module, import_name)
        print(f'  [PASS] {module_path}')
        test_results['passed'].append(module_path)
        return module
    except Exception as e:
        print(f'  [FAIL] {module_path}: {e}')
        test_results['failed'].append((module_path, str(e)))
        return None

def test_class_instantiation(module, class_name, *args, **kwargs):
    """测试类实例化"""
    print(f'  测试实例化: {class_name}')
    try:
        cls = getattr(module, class_name)
        instance = cls(*args, **kwargs)
        print(f'    [PASS] {class_name}()')
        return instance
    except Exception as e:
        print(f'    [FAIL] {class_name}(): {e}')
        return None

def test_class_method(instance, method_name, *args, **kwargs):
    """测试类方法"""
    print(f'  测试方法: {method_name}')
    try:
        method = getattr(instance, method_name)
        result = method(*args, **kwargs)
        print(f'    [PASS] {method_name}()')
        return result
    except Exception as e:
        print(f'    [FAIL] {method_name}(): {e}')
        return None

print('='*60)
print('全面代码扫描测试')
print('='*60)

# 1. 测试核心模块导入
print('\n[1] 测试核心模块导入')
print('-'*40)

test_module_import('core.config')
test_module_import('core.logger')
test_module_import('core.exceptions')

# 2. 测试 LLM 客户端
print('\n[2] 测试 LLM 客户端')
print('-'*40)

llm_module = test_module_import('core.llm_client')
if llm_module:
    test_class_instantiation(llm_module, 'LLMClient')

# 3. 测试记忆系统
print('\n[3] 测试记忆系统')
print('-'*40)

memory_module = test_module_import('core.memory_system')
if memory_module:
    # 测试 MemoryManager
    workspace = os.path.dirname(__file__)
    test_class_instantiation(memory_module, 'MemoryManager', workspace)
    # 测试 HotRAM
    test_class_instantiation(memory_module, 'HotRAM', workspace)

# 4. 测试工作流
print('\n[4] 测试工作流')
print('-'*40)

workflow_module = test_module_import('core.workflow')
if workflow_module:
    # 测试 SevenStageWorkflow
    wf = test_class_instantiation(workflow_module, 'SevenStageWorkflow')
    if wf:
        # 检查可用的方法
        print(f'  SevenStageWorkflow 方法: {[m for m in dir(wf) if not m.startswith("_")]}')

# 5. 测试图像生成器
print('\n[5] 测试图像生成器')
print('-'*40)

image_module = test_module_import('tools.image_generator')

# 6. 测试其他核心模块
print('\n[6] 测试其他核心模块')
print('-'*40)

test_module_import('core.content_memory')
test_module_import('core.reflection_system')
test_module_import('core.decision_framework')

# 7. 测试工具模块
print('\n[7] 测试工具模块')
print('-'*40)

test_module_import('tools.html_packager')
test_module_import('tools.publisher_adapter')
test_module_import('tools.wechat_publisher')

# 打印结果汇总
print('\n' + '='*60)
print('测试结果汇总')
print('='*60)
print(f'通过: {len(test_results["passed"])}')
print(f'失败: {len(test_results["failed"])}')

if test_results['failed']:
    print('\n失败详情:')
    for module, error in test_results['failed']:
        print(f'  - {module}: {error}')
