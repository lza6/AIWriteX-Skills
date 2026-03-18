#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI图片生成器
支持多种图片生成API
"""

import os
import time
from pathlib import Path
from typing import List, Optional


# [V31] 视觉风格模板
STYLE_TEMPLATES = {
    "photography": "Professional studio photography, high-end commercial style, sharp focus, 8k resolution, cinematic lighting, realistic textures, {top_keywords}",
    "illustration": "Modern flat illustration, vibrant vector art, clean lines, minimalist aesthetic, trending on Dribbble, {top_keywords}",
    "3d": "High-quality 3D render, Octane render, C4D style, soft clay textures, isometric view, playful and modern, {top_keywords}",
    "cyberpunk": "Cyberpunk aesthetics, neon lights, futuristic city vibes, synthwave color palette, high detail, rainy night atmosphere, {top_keywords}",
    "organic": "Organic soft textures, nature-inspired, pastel colors, high-end lifestyle photography, zen atmosphere, {top_keywords}"
}


def generate_images(prompt: str, count: int = 1, size: str = "1024x1024",
                   output_dir: Path = Path("./images"), style: str = "photography") -> List[Path]:
    """
    AI生成配图
    
    Args:
        prompt: 图片描述/提示词
        count: 生成数量
        size: 图片尺寸
        output_dir: 输出目录
        
    Returns:
        生成的图片路径列表
        style: 视觉风格 [V31]
    """
    # [V31] 应用风格模板
    if style in STYLE_TEMPLATES:
        final_prompt = STYLE_TEMPLATES[style].format(top_keywords=prompt)
    else:
        final_prompt = prompt

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 获取配置
    api_key = os.environ.get('IMAGE_API_KEY', '')
    provider = os.environ.get('IMAGE_PROVIDER', 'modelscope')
    
    # ComfyUI 不需要 API Key，只需要配置 provider 和 host
    if provider == 'comfyui':
        comfy_host = os.environ.get('COMFYUI_HOST', '127.0.0.1:8000')
        print(f"[ComfyUI] Using local ComfyUI at {comfy_host}")
    elif not api_key:
        print(f"[!] No IMAGE_API_KEY configured, generating mock images (style: {style})")
        # 返回模拟路径
        return [output_dir / f"mock_image_{i}_{int(time.time())}.png" 
                for i in range(count)]
    
    generated_images = []
    
    for i in range(count):
        try:
            timestamp = int(time.time())
            # [Phase 9] 为 ComfyUI 特化文件名，避免缓存冲突
            suffix = "_comfy" if provider == 'comfyui' else ""
            filename = f"image_{timestamp}_{i}{suffix}.png"
            output_path = output_dir / filename
            output_path = output_path.absolute() # 使用绝对路径
            
            # [Phase 10] 实时进度反馈
            progress_msg = f"[Image] Generating {i+1}/{count}..."
            print(f"  > {progress_msg}")
            
            # 根据provider调用不同API
            if provider == 'modelscope':
                success = _generate_modelscope(final_prompt, size, output_path, api_key)
            elif provider == 'openai':
                success = _generate_openai(final_prompt, size, output_path, api_key)
            elif provider == 'openai_compatible':
                # 支持自定义端点的 OpenAI 兼容 API
                api_base = os.environ.get('IMAGE_API_BASE', 'https://api.openai.com/v1')
                success = _generate_openai_compatible(final_prompt, size, output_path, api_key, api_base)
            elif provider == 'comfyui':
                # ComfyUI 不需要传统的 API Key，通常通过 IP 端口直接通讯
                comfy_host = os.environ.get('COMFYUI_HOST', '127.0.0.1:8000')
                success = _generate_comfyui(final_prompt, size, output_path, comfy_host)
            else:
                success = _generate_mock(final_prompt, size, output_path)
            
            if success:
                generated_images.append(output_path)
                print(f"[OK] Generated: {output_path.name}")
            else:
                print(f"[X] Image {i+1} generation failed")
                
        except Exception as e:
            print(f"[ERROR] Generation error: {e}")
    
    return generated_images


def _generate_modelscope(prompt: str, size: str, output_path: Path, api_key: str) -> bool:
    """使用ModelScope API生成图片"""
    try:
        import requests
        
        url = "https://api-inference.modelscope.cn/v1/images/generations"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "Tongyi-MAI/Z-Image-Turbo",
            "prompt": prompt,
            "size": size,
            "n": 1
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            if 'data' in result and len(result['data']) > 0:
                image_url = result['data'][0].get('url')
                if image_url:
                    # 下载图片
                    img_response = requests.get(image_url, timeout=60)
                    if img_response.status_code == 200:
                        output_path.write_bytes(img_response.content)
                        return True
        
        print(f"ModelScope API错误: {response.status_code}")
        return False
        
    except Exception as e:
        print(f"ModelScope生成失败: {e}")
        return False


def _generate_openai_compatible(prompt: str, size: str, output_path: Path, api_key: str, api_base: str) -> bool:
    """[Phase 10] 使用 OpenAI 兼容格式 API 生成图片"""
    try:
        import requests
        
        url = f"{api_base.rstrip('/')}/images/generations"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": os.environ.get('IMAGE_MODEL', 'dall-e-3'),
            "prompt": prompt,
            "size": size,
            "n": 1
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            if 'data' in result and len(result['data']) > 0:
                image_url = result['data'][0].get('url')
                if image_url:
                    img_response = requests.get(image_url, timeout=60)
                    if img_response.status_code == 200:
                        output_path.write_bytes(img_response.content)
                        return True
        
        print(f"OpenAI Compatible API 错误: {response.status_code} - {response.text}")
        return False
        
    except Exception as e:
        print(f"OpenAI Compatible 生成失败: {e}")
        return False


def _generate_openai(prompt: str, size: str, output_path: Path, api_key: str) -> bool:
    """使用OpenAI API生成图片"""
    try:
        import requests
        
        url = "https://api.openai.com/v1/images/generations"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "dall-e-3",
            "prompt": prompt,
            "size": size,
            "n": 1
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            if 'data' in result and len(result['data']) > 0:
                image_url = result['data'][0].get('url')
                if image_url:
                    img_response = requests.get(image_url, timeout=60)
                    if img_response.status_code == 200:
                        output_path.write_bytes(img_response.content)
                        return True
        
        return False
        
    except Exception as e:
        print(f"OpenAI生成失败: {e}")
        return False


def _generate_comfyui(prompt: str, size: str, output_path: Path, host: str) -> bool:
    """[Phase 9] 使用本地 ComfyUI API 生成图片"""
    try:
        import requests
        import json
        import uuid
        
        # 解析尺寸
        width, height = map(int, size.split('x')) if 'x' in size else (768, 1024)
        
        # 构建请求 URL
        prompt_url = f"http://{host}/prompt"
        view_url = f"http://{host}/view"
        
        # 加载工作流模板 (基于用户提供的 z-image专用nf4快速备份.json)
        # 34: CLIPTextEncode (Positive Prompt)
        # 37: EmptyLatentImage (Width/Height)
        workflow = {
            "31": {"inputs": {"unet_name": "z_image_turbo_nvfp4.safetensors", "weight_dtype": "default"}, "class_type": "UNETLoader"},
            "32": {"inputs": {"clip_name": "zImageTurboQuantized_textEncoderFp8Scaled.safetensors", "type": "qwen_image", "device": "default"}, "class_type": "CLIPLoader"},
            "33": {"inputs": {"vae_name": "ae.safetensors"}, "class_type": "VAELoader"},
            "34": {"inputs": {"text": prompt, "clip": ["32", 0]}, "class_type": "CLIPTextEncode"},
            "35": {"inputs": {"seed": int(time.time() * 1000) % 1125899906842624, "steps": 9, "cfg": 1, "sampler_name": "euler", "scheduler": "simple", "denoise": 1, "model": ["31", 0], "positive": ["34", 0], "negative": ["36", 0], "latent_image": ["37", 0]}, "class_type": "KSampler"},
            "36": {"inputs": {"conditioning": ["34", 0]}, "class_type": "ConditioningZeroOut"},
            "37": {"inputs": {"width": width, "height": height, "batch_size": 1}, "class_type": "EmptyLatentImage"},
            "38": {"inputs": {"samples": ["35", 0], "vae": ["33", 0]}, "class_type": "VAEDecode"},
            "39": {"inputs": {"filename_prefix": "AIWriteX", "images": ["38", 0]}, "class_type": "SaveImage"}
        }
        
        client_id = str(uuid.uuid4())
        payload = {"prompt": workflow, "client_id": client_id}
        
        # 1. 提交任务
        response = requests.post(prompt_url, json=payload, timeout=30)
        if response.status_code != 200:
            print(f"ComfyUI 提交失败: {response.text}")
            return False
            
        prompt_id = response.json().get('prompt_id')
        
        # 2. 轮询状态 (简单轮询)
        print(f"[ComfyUI] Processing (ID: {prompt_id})...")
        history_url = f"http://{host}/history/{prompt_id}"
        
        max_retries = 30
        for _ in range(max_retries):
            time.sleep(2)
            hist_resp = requests.get(history_url, timeout=10)
            if hist_resp.status_code == 200:
                history = hist_resp.json()
                if prompt_id in history:
                    # 获取生成的文件名
                    outputs = history[prompt_id].get('outputs', {})
                    for node_id, output in outputs.items():
                        if 'images' in output:
                            img_info = output['images'][0]
                            filename = img_info['filename']
                            subfolder = img_info.get('subfolder', '')
                            
                            # 3. 下载结果
                            img_params = {"filename": filename, "subfolder": subfolder, "type": img_info.get('type', 'output')}
                            img_resp = requests.get(view_url, params=img_params, timeout=30)
                            if img_resp.status_code == 200:
                                output_path.write_bytes(img_resp.content)
                                # [Phase 10] 清理 ComfyUI 显存 (通过发送 unload 指令或空任务，ComfyUI 内部通常有管理，
                                # 这里我们主动调用一次垃圾回收信号接口，如果插件支持的话)
                                try:
                                    requests.post(f"http://{host}/free", timeout=5)
                                except:
                                    pass
                                return True
            
        print(f"ComfyUI 超时或获取历史失败")
        return False
        
    except Exception as e:
        print(f"ComfyUI 执行异常: {e}")
        return False


def _generate_mock(prompt: str, size: str, output_path: Path) -> bool:
    """生成模拟图片（用于测试）"""
    # 创建一个简单的占位图片
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        width, height = map(int, size.split('x'))
        img = Image.new('RGB', (width, height), color=(200, 200, 200))
        draw = ImageDraw.Draw(img)
        
        # 添加文字
        text = f"Mock Image\n{prompt[:30]}..."
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        draw.text((width//4, height//3), text, fill=(50, 50, 50), font=font)
        
        img.save(output_path)
        return True
        
    except ImportError:
        # 如果没有PIL，创建一个空文件
        output_path.write_text(f"Mock image for: {prompt}")
        return True
    except Exception as e:
        print(f"Mock生成失败: {e}")
        return False


def generate_cover_prompt(title: str, content: str = "", platform: str = "wechat", extra_context: List[str] = None) -> dict:
    """
    [V31.8] 深度解析文章内容，生成视觉方案
    
    Returns:
        dict: { 'prompt': str, 'style': str }
    """
    import re
    # 关键字匹配更智能
    theme_map = {
        '科技': ('cyberpunk' if '未来' in content else 'photography'),
        'AI': '3d',
        '教育': 'illustration',
        '情感': 'organic',
        '职场': 'photography',
        '广告': 'illustration',
        '生活': 'illustration',
        '美食': 'photography'
    }
    
    detected_style = 'photography'
    for k, s in theme_map.items():
        if k in title or k in content[:200]:
            detected_style = s
            break
            
    # 针对不同平台优化风格
    if platform == 'xiaohongshu':
        # 小红书更偏向插画或多巴胺配色风格
        detected_style = 'illustration' if detected_style == 'photography' else detected_style
    
    # 提取核心语义
    clean_title = "".join(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]', title))[:20]
    
    # [Phase 8] 注入研究背景
    context_str = ""
    if extra_context:
        context_str = ", ".join(extra_context[:3])
        
    final_prompt = f"Visual representation of {clean_title}"
    if context_str:
        final_prompt += f", thematic elements: {context_str}"

    return {
        'prompt': final_prompt,
        'style': detected_style
    }


if __name__ == '__main__':
    # 测试
    images = generate_images("现代科技场景，蓝色背景", count=2)
    print(f"生成了 {len(images)} 张图片")