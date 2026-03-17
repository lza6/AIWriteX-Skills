#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
"""
API 测试脚本
"""
import os
import sys
import time
import requests

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 测试配置
API_URL = 'https://api.kilo.ai/api/gateway/chat/completions'
API_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbnYiOiJwcm9kdWN0aW9uIiwia2lsbFVzZXJJZCI6Im9hdXRoL2dvb2dsZToxMDIyMzM4NzE5MjY3NzIyMjQwODkiLCJhcGlUb2tlblBlcHBlciI6bnVsbCwidmVyc2lvbiI6MywiaWF0IjoxNzczNzE2Njc1LCJleHAiOjE5MzEzOTY2NzV9.eRX7Szu7zn1xrW4A26vv-GJitXA86NjBCEfmK2ERI7Y'
MODEL = 'kilo-auto/free'

def test_llm_api():
    """测试 LLM API 连接"""
    print('='*60)
    print('测试 LLM API 连接')
    print('='*60)
    print(f'API URL: {API_URL}')
    print(f'Model: {MODEL}')
    print()
    
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': MODEL,
        'messages': [
            {'role': 'user', 'content': '你好，请回复"测试成功"'}
        ],
        'max_tokens': 50
    }
    
    try:
        start_time = time.time()
        print('正在发送请求...')
        response = requests.post(API_URL, headers=headers, json=data, timeout=60)
        elapsed = time.time() - start_time
        
        print(f'状态码: {response.status_code}')
        print(f'响应时间: {elapsed:.2f}秒')
        print()
        
        if response.status_code == 200:
            result = response.json()
            print('✅ API 连接成功!')
            print()
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print(f'回复内容: {content}')
            else:
                print(f'完整响应: {result}')
        else:
            print(f'❌ 错误响应: {response.text}')
            
    except Exception as e:
        print(f'❌ 连接失败: {e}')


def test_llm_client():
    """测试 LLM 客户端"""
    print()
    print('='*60)
    print('测试 LLM 客户端模块')
    print('='*60)
    
    # 设置环境变量
    os.environ['AIWRITE_API_URL'] = API_URL
    os.environ['AIWRITE_API_KEY'] = API_KEY
    os.environ['AIWRITE_MODEL'] = MODEL
    
    try:
        from core.llm_client import LLMClient
        
        client = LLMClient()
        print(f'✅ LLMClient 创建成功')
        print(f'   API URL: {client.api_url}')
        print(f'   Model: {client.model}')
        
        # 发送测试消息
        print()
        print('发送测试消息...')
        messages = [{'role': 'user', 'content': '你好'}]
        response = client.chat(messages)
        
        print(f'✅ 响应: {response.content[:100]}...' if len(response.content) > 100 else f'✅ 响应: {response.content}')
        
    except Exception as e:
        print(f'❌ LLMClient 测试失败: {e}')
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    test_llm_api()
    test_llm_client()
