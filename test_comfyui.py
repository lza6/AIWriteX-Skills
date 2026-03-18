#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 ComfyUI 连接"""

import sys
sys.path.insert(0, 'src')

import os
os.environ['IMAGE_PROVIDER'] = 'comfyui'
os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'

from tools.image_generator import generate_images
from pathlib import Path

print("=" * 60)
print("Testing ComfyUI Image Generation")
print("=" * 60)
print(f"Provider: {os.environ.get('IMAGE_PROVIDER')}")
print(f"Host: {os.environ.get('COMFYUI_HOST')}")
print("=" * 60)

# 测试生成图片
output_dir = Path("./tests/test_images")
output_dir.mkdir(parents=True, exist_ok=True)

try:
    images = generate_images(
        prompt="A futuristic city with neon lights",
        count=1,
        size="512x512",
        output_dir=output_dir,
        style="cyberpunk"
    )
    
    print("\n" + "=" * 60)
    print("RESULT:")
    print(f"  Generated: {len(images)} images")
    for img in images:
        exists = img.exists()
        size = img.stat().st_size if exists else 0
        print(f"  File: {img}")
        print(f"  Exists: {exists}")
        print(f"  Size: {size} bytes")
    print("=" * 60)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
