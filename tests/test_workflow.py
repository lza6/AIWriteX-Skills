#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test workflow stages"""
import sys
import os
sys.path.insert(0, 'src')

# Set test env
os.environ['AIWRITE_API_KEY'] = 'sk-1df10e72ec86d26d7a603957da34229f'
os.environ['AIWRITE_API_URL'] = 'https://apis.iflow.cn/v1/chat/completions'
os.environ['AIWRITE_MODEL'] = 'deepseek-v3'
os.environ['AIWRITE_LOG_LEVEL'] = 'INFO'

print('Testing Workflow...')

from core.workflow import SevenStageWorkflow

print('Creating workflow...')
workflow = SevenStageWorkflow()
print(f'Workflow created: {type(workflow).__name__}')

# Test stage 1
print('\nTesting Stage 1: Logic Deep Dive...')
try:
    from core.stages import WorkflowContext
    context = WorkflowContext(topic="人工智能在医疗领域的应用", platform="wechat")
    result = workflow.execute_stage(1, context)
    print(f'  Status: {"success" if result.get("success") else "failed"}')
    print(f'  Stage: {result.get("stage", "unknown")}')
    if result.get('success'):
        print('  Stage 1 test passed!')
    else:
        print(f'  Error: {result.get("error", "Unknown")}')
except Exception as e:
    print(f'  Error: {e}')
    import traceback
    traceback.print_exc()

print('\nWorkflow test completed!')