#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test LLM API"""
import sys
import os
sys.path.insert(0, 'src')

# Set test env
os.environ['AIWRITE_API_KEY'] = 'sk-1df10e72ec86d26d7a603957da34229f'
os.environ['AIWRITE_API_URL'] = 'https://apis.iflow.cn/v1/chat/completions'
os.environ['AIWRITE_MODEL'] = 'deepseek-v3'
os.environ['AIWRITE_LOG_LEVEL'] = 'INFO'

from core.llm_client import LLMClient

print('Testing LLM Client...')
client = LLMClient()
print(f'Client created: {type(client).__name__}')

print('\nTesting API call...')
try:
    response = client.chat("你好，这是一个测试。请简短回复'测试成功'")
    print(f'Response received: {len(response.content)} chars')
    print(f'Content: {response.content[:200]}')
    print('\nLLM API test passed!')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
