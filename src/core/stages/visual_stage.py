#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 5: Visual Packaging
"""

import time
import re
from datetime import datetime
from pathlib import Path
import markdown
from bs4 import BeautifulSoup, Comment
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..exceptions import handle_exception
from tools.image_generator import generate_images, generate_cover_prompt

class VisualStage(WorkflowStage):
    """Stage 5: Visual Dimension & HTML Packaging"""
    
    def __init__(self):
        super().__init__("Visual Packaging", 5)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute visual stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            actions=["Markdown to HTML conversion", "Visual DNA packaging"]
        )
        
        start_time = time.time()
        content = context.final_content
        
        # 1. Convert markdown to HTML
        scenes = re.findall(r'\[\[V-SCENE:?\s*(.*?)\]\]', content, re.IGNORECASE)
        self.logger.info(f"🖼️ 发现 {len(scenes)} 个视觉分镜标签")
        
        processed_content = content
        for i, scene in enumerate(scenes):
            processed_content = processed_content.replace(f"[[V-SCENE: {scene}]]", f"<!-- SCENE:{i} -->")
            processed_content = processed_content.replace(f"[[V-SCENE:{scene}]]", f"<!-- SCENE:{i} -->")
            
        md = markdown.Markdown(extensions=['extra', 'nl2br'])
        html_body = md.convert(processed_content)
        
        # 2. Styling [Phase 8: Dynamic Aesthetic Engine]
        blueprint = context.visual_blueprint or {}
        primary = blueprint.get('primary_color', '#d97758')
        accent = blueprint.get('accent_color', '#c06b4d')
        bg = blueprint.get('bg_color', '#ffffff')
        radius = blueprint.get('border_radius', '18px')
        font = blueprint.get('font_family', 'system-ui')
        glass = blueprint.get('glassmorphism', False)
        
        glass_effect = f"backdrop-filter: blur(10px); background: rgba(255, 255, 255, 0.7); border: 1px solid rgba(255, 255, 255, 0.3);" if glass else ""
        shadow = "0 10px 30px rgba(0,0,0,0.08)" if blueprint.get('shadow_style') == 'soft' else "0 4px 6px rgba(0,0,0,0.1)"
        
        ptype = blueprint.get('pattern_type', 'none')
        bg_pattern = ""
        if ptype == 'grid':
            bg_pattern = f"background-image: linear-gradient(rgba(0,0,0,0.02) 1px, transparent 1px), linear-gradient(90deg, rgba(0,0,0,0.02) 1px, transparent 1px); background-size: 20px 20px;"
        elif ptype == 'dots':
            bg_pattern = f"background-image: radial-gradient(rgba(0,0,0,0.05) 1px, transparent 1px); background-size: 15px 15px;"

        STYLES = {
            'container': f"margin: 0 auto; padding: 40px 15px; background-color: {bg}; font-family: {font}; letter-spacing: 0.5px; {bg_pattern}",
            'article': f"max-width: 800px; margin: 0 auto; background-color: #ffffff; padding: 35px; border-radius: {radius}; {glass_effect} box-shadow: {shadow};",
            'h1': f"font-size: 32px; font-weight: 800; color: {primary}; line-height: 1.2; margin-bottom: 35px; text-align: center; letter-spacing: -1px;",
            'h2': f"font-size: 24px; font-weight: 700; color: {primary}; margin: 45px 0 25px 0; border-bottom: 4px solid {primary}33; display: inline-block; padding-bottom: 5px;",
            'h3': f"font-size: 20px; font-weight: 600; color: {primary}; margin: 35px 0 15px 0; display: flex; align-items: center; border-left: 4px solid {accent}; padding-left: 12px;",
            'p': "font-size: 17px; color: #334155; line-height: 1.9; margin-bottom: 25px; text-align: justify;",
            'strong': f"color: {primary}; font-weight: 700; border-bottom: 2px solid {accent}66;",
            'blockquote': f"margin: 35px 0; padding: 25px; background-color: {primary}08; border-left: 6px solid {primary}; font-style: italic; color: #475569; border-radius: 0 16px 16px 0;",
            'ul': "padding-left: 20px; margin-bottom: 25px; color: #334155;",
            'li': "margin-bottom: 12px; line-height: 1.7;",
            'img_box': f"margin: 40px 0; text-align: center; border-radius: {radius}; overflow: hidden; box-shadow: 0 12px 24px rgba(0,0,0,0.05);",
            'img': f"max-width: 100%; border-radius: {radius}; display: block; margin: 0 auto;",
            'footer': f"margin-top: 60px; text-align: center; color: #94a3b8; font-size: 13px; border-top: 1px solid #f1f5f9; padding-top: 20px;"
        }
        
        soup = BeautifulSoup(f'<div class="aiwritex-container" style="{STYLES["container"]}"><section class="aiwritex-article" style="{STYLES["article"]}"><header style="text-align: center; margin-bottom: 40px;"><div style="font-size: 12px; color: #94a3b8; margin-bottom: 10px; text-transform: uppercase;">{context.platform.upper()} • {datetime.now().strftime("%Y-%m-%d")}</div><h1 style="{STYLES["h1"]}">{context.title}</h1></header><div class="content-body">{html_body}</div><footer style="{STYLES["footer"]}">Generated by AIWriteX Premium V31.5 • True WeChat Edition</footer></section></div>', 'html.parser')
        
        for tag in soup.find_all(['h2', 'h3', 'p', 'strong', 'blockquote', 'ul', 'ol', 'li']):
            existing_style = tag.get('style', '')
            tag['style'] = (existing_style + " " + STYLES.get(tag.name, STYLES.get('p'))).strip()

        # 3. Image Generation
        generated_images = []
        try:
            for i, scene_desc in enumerate(scenes):
                self.logger.info(f"🎨 正在生成分镜 {i+1}/{len(scenes)}: {scene_desc[:30]}...")
                try:
                    visual_plan = generate_cover_prompt(context.title, scene_desc, context.platform, extra_context=context.metadata.get('research_findings'))
                    imgs = generate_images(prompt=visual_plan['prompt'], count=1, style=visual_plan['style'], output_dir=Path("./output/images"))
                    
                    if imgs:
                        img_rel_path = str(imgs[0])
                        generated_images.append(img_rel_path)
                        img_html = f'<div class="img-wrapper" style="{STYLES["img_box"]}"><img src="{img_rel_path}" style="{STYLES["img"]}"></div>'
                        placeholders = soup.find_all(string=lambda text: isinstance(text, Comment) and text.strip() == f"SCENE:{i}")
                        for ph in placeholders:
                            ph.replace_with(BeautifulSoup(img_html, 'html.parser'))
                except Exception as e:
                    self.logger.warning(f"⚠️ 分镜 {i} 生成异常: {e}")
                    img_html = f'<div class="img-wrapper" style="{STYLES["img_box"]}; background: #f8fafc; padding: 20px; text-align: center;"><div style="font-size: 40px; margin-bottom: 10px;">🎨</div><div style="font-weight: 700; color: {primary};">AI 视觉设计草图 (待生成)</div><div style="font-size: 11px; color: #94a3b8; font-style: italic;">后期可由 AI 自动回补</div></div>'
                    placeholders = soup.find_all(string=lambda text: isinstance(text, Comment) and text.strip() == f"SCENE:{i}")
                    for ph in placeholders:
                        ph.replace_with(BeautifulSoup(img_html, 'html.parser'))
            
            # Final cover if no images generated
            if not generated_images:
                self.logger.info("⚠️ 未发现分镜标签，正在生成兜底封面图...")
                visual_plan = generate_cover_prompt(context.title, content, context.platform)
                imgs = generate_images(prompt=visual_plan['prompt'], count=1, style=visual_plan['style'], output_dir=Path("./output/images"))
                if imgs:
                    img_rel_path = str(imgs[0])
                    generated_images.append(img_rel_path)
                    target_div = soup.find('div', class_='content-body')
                    if target_div:
                        img_html = f'<div class="img-wrapper" style="{STYLES["img_box"]}"><img src="{img_rel_path}" style="{STYLES["img"]}"></div>'
                        target_div.insert(0, BeautifulSoup(img_html, 'html.parser'))
            
            context.html_content = soup.prettify()
            if generated_images:
                context.cover_image = generated_images[0]
                context.visual_evidence = generated_images
        except Exception as e:
            self.logger.warning(f"⚠️ 多模态过程失败: {e}")

        return context
