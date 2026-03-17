#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test config loading"""
import sys
import os
sys.path.insert(0, 'src')

# Set test env
os.environ['AIWRITE_API_KEY'] = 'sk-1df10e72ec86d26d7a603957da34229f'
os.environ['AIWRITE_API_URL'] = 'https://apis.iflow.cn/v1/chat/completions'
os.environ['AIWRITE_MODEL'] = 'deepseek-v3'

from core.config import Config
Config._instance = None
Config._initialized = False
config = Config()
print('Config loaded:')
print(f'  Model: {config.config["ai"]["model"]}')
print(f'  API Key: {config.config["ai"]["api_key"][:20]}...')
print(f'  API URL: {config.config["ai"]["api_url"][:40]}...')
print('Config test passed!')