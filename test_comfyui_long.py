#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComfyUI 图像生成测试 - 增加等待时间
"""
import os
import sys
import io
import time

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 设置环境变量
os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'
os.environ['IMAGE_PROVIDER'] = 'comfyui'

print('='*70)
print('ComfyUI 图像生成测试 (增加等待时间)')
print('='*70)

comfy_host = '127.0.0.1:8000'

# 1. 测试连接
print('\n[1] 测试 ComfyUI 连接...')
print('-'*50)

import requests
try:
    resp = requests.get(f'http://{comfy_host}/system_stats', timeout=5)
    print(f'  状态: {resp.status_code} - ComfyUI 运行中')
    print(f'  版本: {resp.json().get("system", {}).get("comfyui_version")}')
except Exception as e:
    print(f'  错误: {e}')

# 2. 测试图像生成 - 增加等待时间
print('\n[2] 图像生成测试 (等待更长时间)...')
print('-'*50)

try:
    from pathlib import Path
    import uuid
    
    # 导入生成函数
    from tools.image_generator import _generate_comfyui
    
    output_dir = Path(__file__).parent / 'test_output' / 'images'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    test_prompt = "A beautiful sunset over mountains, golden hour, professional photography"
    output_path = output_dir / f"test_image_{int(time.time())}.png"
    
    print(f'  提示词: {test_prompt}')
    print(f'  输出: {output_path.name}')
    print(f'  正在生成 (可能需要 1-3 分钟首次加载模型)...')
    
    success = _generate_comfyui(
        prompt=test_prompt,
        size="1024x1024",
        output_path=output_path,
        host=comfy_host
    )
    
    if success and output_path.exists():
        size_kb = output_path.stat().st_size / 1024
        print(f'  ✅ 成功! 文件大小: {size_kb:.2f} KB')
        print(f'  路径: {output_path}')
    else:
        print(f'  ❌ 失败')
        
except Exception as e:
    print(f'  错误: {e}')
    import traceback
    traceback.print_exc()

# 3. 测试不同风格
print('\n[3] 测试其他风格...')
print('-'*50)

styles_to_test = [
    ("cyberpunk", "Neon city street at night, rain, futuristic"),
    ("3d", "Cute 3D character, Pixar style, animation"),
    ("illustration", "Flat vector illustration of a cat, modern"),
]

for style, prompt in styles_to_test:
    print(f'\n  风格: {style}')
    print(f'  提示词: {prompt}')
    
    output_path = Path(__file__).parent / 'test_output' / 'images' / f"test_{style}_{int(time.time())}.png"
    
    try:
        success = _generate_comfyui(
            prompt=prompt,
            size="1024x1024",
            output_path=output_path,
            host=comfy_host
        )
        
        if success and output_path.exists():
            size_kb = output_path.stat().st_size / 1024
            print(f'    ✅ 成功! ({size_kb:.1f} KB)')
        else:
            print(f'    ❌ 失败')
            
    except Exception as e:
        print(f'    错误: {e}')

print('\n' + '='*70)
print('测试完成')
print('='*70)

# 列出生成的文件
print('\n生成的图像文件:')
for f in Path(__file__).parent / 'test_output' / 'images':
    if f.suffix in ['.png', '.jpg']:
        print(f'  - {f.name} ({f.stat().st_size / 1024:.1f} KB)')
