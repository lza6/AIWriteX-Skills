#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComfyUI 图像生成测试
测试与 ComfyUI (127.0.0.1:8000) 的连接和图像生成功能
"""
import os
import sys
import io

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 设置环境变量
os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'
os.environ['IMAGE_PROVIDER'] = 'comfyui'

print('='*70)
print('ComfyUI 图像生成测试')
print('='*70)

# 1. 测试 ComfyUI API 连接
print('\n[步骤 1/4] 测试 ComfyUI API 连接...')
print('-'*50)

import requests

comfy_host = '127.0.0.1:8000'

try:
    # 测试连接
    response = requests.get(f'http://{comfy_host}/system_stats', timeout=5)
    print(f'  状态码: {response.status_code}')
    print(f'  响应: {response.text[:200]}')
    print('  [PASS] ComfyUI 连接成功')
    comfy_connected = True
except Exception as e:
    print(f'  [WARN] 无法连接到 ComfyUI: {e}')
    print('  提示: 请确保 ComfyUI 正在运行 (127.0.0.1:8000)')
    comfy_connected = False

# 2. 测试图像生成器模块导入
print('\n[步骤 2/4] 测试图像生成器模块...')
print('-'*50)

try:
    from tools.image_generator import generate_images, _generate_comfyui, STYLE_TEMPLATES
    
    print(f'  generate_images 函数: 存在')
    print(f'  _generate_comfyui 函数: 存在')
    print(f'  支持的风格: {list(STYLE_TEMPLATES.keys())}')
    print('  [PASS] 图像生成器模块导入成功')
    
except Exception as e:
    print(f'  [FAIL] 图像生成器模块导入失败: {e}')

# 3. 测试图像生成（如果 ComfyUI 正在运行）
print('\n[步骤 3/4] 测试图像生成...')
print('-'*50)

if comfy_connected:
    try:
        from pathlib import Path
        from tools.image_generator import _generate_comfyui
        
        output_dir = Path(__file__).parent / 'test_output' / 'images'
        output_dir.mkdir(parents=True, exist_ok=True)
        
        test_prompt = "A futuristic cityscape with neon lights, cyberpunk style, highly detailed, 8k"
        output_path = output_dir / "test_image.png"
        
        print(f'  提示词: {test_prompt}')
        print(f'  输出路径: {output_path}')
        print(f'  正在生成图像...')
        
        success = _generate_comfyui(
            prompt=test_prompt,
            size="1024x1024",
            output_path=output_path,
            host=comfy_host
        )
        
        if success and output_path.exists():
            print(f'  [PASS] 图像生成成功!')
            print(f'  文件大小: {output_path.stat().st_size / 1024:.2f} KB')
        else:
            print(f'  [FAIL] 图像生成失败')
            
    except Exception as e:
        print(f'  [FAIL] 图像生成测试失败: {e}')
        import traceback
        traceback.print_exc()
else:
    print('  [SKIP] 跳过生成测试 (ComfyUI 未连接)')

# 4. 测试所有图像生成风格
print('\n[步骤 4/4] 测试不同风格...')
print('-'*50)

from tools.image_generator import STYLE_TEMPLATES

test_styles = {
    "photography": "A beautiful sunset over mountains",
    "illustration": "A cute cat illustration",
    "3d": "A 3D render of a modern building",
    "cyberpunk": "A cyberpunk street scene",
    "organic": "A peaceful nature scene"
}

print('  可用的风格模板:')
for style, prompt_template in STYLE_TEMPLATES.items():
    print(f'    - {style}: {prompt_template[:60]}...')

print('\n' + '='*70)
print('ComfyUI 图像生成测试完成')
print('='*70)
