#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 动态审美引擎 (Dynamic Aesthetic Engine - DAE)
根据内容情绪和主题生成视觉 DNA 蓝图
"""

import json
from typing import Dict, Any, List, Optional
from .logger import get_logger
from .llm_client import LLMClient

logger = get_logger(__name__)

class AestheticManager:
    """
    视觉审美管理器
    生成的蓝图将直接影响 HTML/CSS 的渲染风格
    """
    
    def __init__(self):
        self.logger = logger
        
    def generate_blueprint(self, topic: str, platform: str, mood: str = "neutral") -> Dict[str, Any]:
        """
        生成视觉 DNA 蓝图
        """
        self.logger.info(f"🎨 正在为话题「{topic}」生成动态视觉 DNA...")
        
        prompt = f"""
请为以下创作任务设计一套高阶视觉审美方案（蓝图）。
话题：{topic}
平台：{platform}
情绪基调：{mood}

输出必须是标准的 JSON 格式，包含以下字段：
1. primary_color: 十六进制主色调（需体现高级感）
2. accent_color: 十六进制强调色
3. bg_color: 十六进制背景色（建议极简浅色或深感暗色）
4. font_family: 建议字体族（如 'Inter', 'LXGW WenKai', 'system-ui'）
5. glassmorphism: 布尔值，是否启用玻璃拟态效果
6. border_radius: 容器圆角大小（像素，如 '24px'）
7. shadow_style: 底部投影风格（如 'soft', 'sharp', 'none'）
8. pattern_type: 背景纹理类型（'grid', 'dots', 'waves', 'mesh_gradient'）
9. layout_mode: 布局模式（'classic', 'magazine', 'minimalist'）

只返回 JSON 内容，不要任何解释。
"""
        try:
            # 优先使用混合客户端或标准客户端生成
            from .openclaw_adapter import HybridLLMClient
            client = LLMClient()
            response = client.simple_chat(prompt, temperature=0.7)
            
            # 清理 JSON
            json_str = response.replace('```json', '').replace('```', '').strip()
            blueprint = json.loads(json_str)
            
            self.logger.info(f"✨ 动态蓝图生成成功: {blueprint.get('layout_mode')}")
            return blueprint
            
        except Exception as e:
            self.logger.warning(f"⚠️ 动态蓝图生成失败: {e}，使用回退方案")
            return self._get_fallback_blueprint(platform)

    def _get_fallback_blueprint(self, platform: str) -> Dict[str, Any]:
        """默认回退方案"""
        if platform == 'xiaohongshu':
            return {
                "primary_color": "#ff2442",
                "accent_color": "#333333",
                "bg_color": "#ffffff",
                "font_family": "system-ui, sans-serif",
                "glassmorphism": True,
                "border_radius": "20px",
                "shadow_style": "soft",
                "pattern_type": "dots",
                "layout_mode": "magazine"
            }
        return {
            "primary_color": "#1a1a1a",
            "accent_color": "#d97758",
            "bg_color": "#fafafa",
            "font_family": "serif",
            "glassmorphism": False,
            "border_radius": "12px",
            "shadow_style": "sharp",
            "pattern_type": "grid",
            "layout_mode": "classic"
        }

# 全局实例
_aesthetic_manager = None

def get_aesthetic_manager() -> AestheticManager:
    global _aesthetic_manager
    if _aesthetic_manager is None:
        _aesthetic_manager = AestheticManager()
    return _aesthetic_manager
