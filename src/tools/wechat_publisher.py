#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WeChat Official Account Publisher (V2)
支持: 草稿箱 (Draft Box) + 直接发布
修复: 使用 add_material?type=image (参考 weixin.publisher.ts)

Pipeline:
  Step 1: Detect public IP & show whitelist reminder
  Step 2: Get Access Token
  Step 3: Extract title (AI-generated) + digest
  Step 4: Upload article images → replace local paths with WeChat URLs
  Step 5: Upload cover image (random selection from article)
  Step 6: Submit draft or publish
"""

import os
import re
import io
import json
import random
import logging
import requests
from pathlib import Path
from typing import List, Dict, Optional
from core.content_memory import get_content_memory

logger = logging.getLogger("aiwritex.wechat")

WECHAT_THEMES = {
    "modern_clean": """
        <style>
            .rich_media_content { font-family: -apple-system-font,BlinkMacSystemFont,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei UI","Microsoft YaHei",Arial,sans-serif; color: #333; line-height: 1.75; letter-spacing: 0.05em; }
            h2 { border-bottom: 2px solid #d97758; padding-bottom: 5px; margin-top: 40px; color: #d97758; font-size: 1.3em; }
            h3 { color: #c06b4d; margin-top: 30px; font-size: 1.1em; }
            blockquote { border-left: 4px solid #d97758; background: #faf9f5; padding: 15px; margin: 20px 0; color: #666; font-style: italic; }
            code { background: #f0f0f0; padding: 2px 5px; border-radius: 3px; font-family: Menlo,Monaco,Consolas,"Courier New",monospace; }
            strong { color: #d97758; }
            .v-scene-tag { display: none; } /* Hide the V-SCENE tags in final WeChat render */
        </style>
    """,
    "dark_luxury": """
        <style>
            .rich_media_content { font-family: "Optima", "Charter", sans-serif; color: #2c3e50; line-height: 1.8; }
            h2 { border-left: 8px solid #2c3e50; padding-left: 15px; background: #f8f9fa; margin: 40px 0 20px; font-variant: small-caps; }
            h3 { text-decoration: underline; color: #34495e; }
            p { margin-bottom: 20px; text-align: justify; }
            strong { background: linear-gradient(transparent 60%, #e9ecef 0); }
        </style>
    """
}


class WeChatPublisher:
    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.access_token = None

    # ─── Step 1: IP Check ──────────────────────────────────────
    def check_and_show_ip(self):
        """检测当前出口 IP 并提醒用户配置白名单"""
        print("\n" + "=" * 60)
        print("🌐 [Step 1/6] 检测当前网络环境...")
        print("=" * 60)
        try:
            ip_resp = requests.get("https://api.ipify.org?format=json", timeout=5)
            curr_ip = ip_resp.json().get("ip", "未知")
            print(f"  📡 当前出口 IP: {curr_ip}")
            print(f"  💡 请确保该 IP 已添加到微信公众号后台 IP 白名单中")
            print(f"     路径: 设置与开发 → 基本配置 → IP 白名单")
        except Exception:
            print("  ⚠️ 无法检测出口 IP，请手动访问 https://www.ip138.com 查看")
        print()

    # ─── Step 2: Access Token ──────────────────────────────────
    def get_access_token(self) -> Optional[str]:
        """获取微信 Access Token"""
        print("🔑 [Step 2/6] 获取 Access Token...")
        url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.app_id}&secret={self.app_secret}"
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            if "access_token" in data:
                self.access_token = data["access_token"]
                print(f"  ✅ Token 获取成功 (有效期 {data.get('expires_in', 7200)} 秒)")
                return self.access_token
            else:
                errcode = data.get("errcode")
                print(f"  ❌ 获取失败: {data}")
                if errcode == 40164:
                    print("  🛑 原因: 当前出口 IP 不在白名单中！请按上方提示配置。")
                elif errcode == 40013:
                    print("  🛑 原因: AppID 无效，请检查。")
                elif errcode == 40125:
                    print("  🛑 原因: AppSecret 无效，请检查。")
                return None
        except Exception as e:
            print(f"  ❌ 网络请求异常: {e}")
            return None

    # ─── Step 4: Upload Content Image ──────────────────────────
    def upload_content_image(self, image_path: Path) -> Optional[str]:
        """上传图文消息内的图片获取微信 URL (不占素材额度)"""
        if not self.access_token:
            return None
        url = f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={self.access_token}"
        try:
            with open(image_path, 'rb') as f:
                safe_name = f"img_{random.randint(10000,99999)}.png"
                files = {'media': (safe_name, f, 'image/png')}
                response = requests.post(url, files=files, timeout=30)
                data = response.json()
                if "url" in data:
                    return data["url"]
                else:
                    print(f"    ⚠️ 上传失败: {data}")
                    return None
        except Exception as e:
            print(f"    ⚠️ 上传异常: {e}")
            return None

    # ─── Step 5: Upload Cover (Permanent Material) ─────────────
    def upload_cover_image(self, image_path: Path) -> Optional[str]:
        """
        上传封面图到永久素材库获取 media_id
        参考: weixin.publisher.ts → uploadImage()
        使用 add_material?type=image (不是 type=thumb)
        """
        if not self.access_token:
            return None

        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={self.access_token}&type=image"

        try:
            # 压缩图片以确保 < 1MB (微信限制)
            from PIL import Image
            img = Image.open(image_path).convert('RGB')
            
            # 缩小到合理尺寸
            img.thumbnail((1200, 800), Image.LANCZOS)
            
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85, optimize=True)
            size_kb = buffer.tell() / 1024
            buffer.seek(0)
            
            print(f"    📐 封面尺寸: {img.size[0]}x{img.size[1]}, {size_kb:.1f} KB")
            
            safe_name = f"cover_{random.randint(10000,99999)}.jpg"
            files = {'media': (safe_name, buffer, 'image/jpeg')}
            response = requests.post(url, files=files, timeout=30)
            data = response.json()
            
            if "media_id" in data:
                return data["media_id"]
            else:
                print(f"    ⚠️ 上传封面失败: {data}")
                return None
        except ImportError:
            # 没有 Pillow，直接上传原图
            with open(image_path, 'rb') as f:
                safe_name = f"cover_{random.randint(10000,99999)}.jpg"
                files = {'media': (safe_name, f, 'image/jpeg')}
                response = requests.post(url, files=files, timeout=30)
                data = response.json()
                if "media_id" in data:
                    return data["media_id"]
                print(f"    ⚠️ 上传封面失败: {data}")
                return None
        except Exception as e:
            print(f"    ⚠️ 上传异常: {e}")
            return None

    def inject_theme(self, html_content: str, theme_name: str = "modern_clean") -> str:
        """Inject CSS theme into HTML content for WeChat"""
        theme_css = WECHAT_THEMES.get(theme_name, WECHAT_THEMES["modern_clean"])
        # Insert before </body> if exists, else append
        if "</body>" in html_content:
            return html_content.replace("</body>", f"{theme_css}</body>")
        return html_content + theme_css

    # ─── Step 6: Create Draft ──────────────────────────────────
    def create_draft(self, title: str, content: str, thumb_media_id: str,
                     digest: str = "", author: str = "") -> bool:
        """创建草稿"""
        if not self.access_token:
            return False

        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={self.access_token}"

        article = {
            "title": title,
            "content": content,
            "thumb_media_id": thumb_media_id,
            "digest": digest[:120] if digest else "",
            "show_cover_pic": 1
        }
        # 只有作者非空时才添加
        if author:
            article["author"] = author

        try:
            print(f"  📊 调试信息:")
            print(f"     标题: [{title}] ({len(title)} 字)")
            print(f"     摘要: {digest[:50]}..." if digest else "     摘要: (自动)")
            print(f"     内容: {len(content) / 1024:.1f} KB")

            # 修复乱码：使用 ensure_ascii=False 保持中文原样
            payload = {"articles": [article]}
            json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            headers = {'Content-Type': 'application/json; charset=utf-8'}
            response = requests.post(url, data=json_data, headers=headers, timeout=60)
            data = response.json()
            if data.get("media_id"):
                print(f"  ✅ 草稿创建成功! Media ID: {data['media_id']}")
                return True
            else:
                print(f"  ❌ 创建草稿失败: {data}")
                errcode = data.get("errcode")
                if errcode == 45003:
                    print(f"  💡 标题超限 (当前 {len(title)} 字)，微信限制约 20 个字")
                elif errcode == 45005:
                    print(f"  💡 正文内容超长，请缩短文章长度")
                elif errcode == 40007:
                    print(f"  💡 封面 media_id 无效，可能已过期，请重新上传")
                return False
        except Exception as e:
            print(f"  ❌ 创建草稿异常: {e}")
            return False


# ═══════════════════════════════════════════════════════════════════
# Main Pipeline
# ═══════════════════════════════════════════════════════════════════
def publish_to_wechat(html_path: Path, app_id: str, app_secret: str, is_draft: bool = True, author: str = ""):
    """主要发布入口 — 6 步流水线
    
    Args:
        html_path: HTML文件路径
        app_id: 微信公众号AppID
        app_secret: 微信公众号AppSecret
        is_draft: 是否保存为草稿（默认True）
        author: 文章作者（可选，默认空）
    """
    
    print("\n" + "🚀" * 20)
    print(f"  AIWriteX → 微信公众号 发布流程")
    print(f"  文件: {html_path.name}")
    print(f"  模式: {'草稿箱' if is_draft else '直接发布 (需已开通个人认证)'}")
    if author:
        print(f"  作者: {author}")
    print("🚀" * 20 + "\n")

    publisher = WeChatPublisher(app_id, app_secret)

    # ─── Step 1: IP Check ──────────────────────────────────────
    publisher.check_and_show_ip()

    # ─── Step 2: Access Token ──────────────────────────────────
    if not publisher.get_access_token():
        return False

    # ─── Step 3: Parse HTML & Generate AI Title ────────────────
    print("\n📄 [Step 3/6] 解析文章内容 & AI 生成标题...")
    html_content = html_path.read_text(encoding='utf-8')

    # 生成 AI 标题
    try:
        from tools.title_generator import generate_ai_title
        ai_title = generate_ai_title(html_content)
    except Exception as e:
        logger.warning(f"AI 标题生成模块加载失败: {e}")
        ai_title = None

    if ai_title:
        title = ai_title
        print(f"  📌 AI 标题: {title}")
    else:
        # 降级: 从 H1 或文件名提取
        title = None
        h1_match = re.search(r'<h1[^>]*>(.*?)</h1>', html_content, re.DOTALL)
        if h1_match:
            title = re.sub(r'<[^>]+>', '', h1_match.group(1)).strip()
        if not title:
            title = html_path.stem
        # 清理日期前缀
        title = re.sub(r'^\d{8}_\d{6}_\d+\s*', '', title).strip()
        
        # 微信API标题限制64字节（UTF-8编码）
        title_bytes = title.encode('utf-8')
        if len(title_bytes) > 64:
            # 智能截断：计算能放入64字节的最大字符数
            truncated = title
            while len(truncated.encode('utf-8')) > 61:  # 留3字节给省略号
                truncated = truncated[:-1]
            title = truncated + "…"
            print(f"  ⚠️ 标题超长 ({len(title_bytes)} 字节)，已截断为: {title}")
            # [V31] 记录标题截断决策
            get_content_memory().wal_record("decision", f"WeChat title truncated: {title}")
        else:
            print(f"  📌 提取标题: {title} ({len(title_bytes)} 字节)")

    # 摘要: 从正文提取前120字，而不是留空
    # 尝试从第一段提取
    first_para_match = re.search(r'<p[^>]*>(.*?)</p>', html_content, re.DOTALL)
    if first_para_match:
        digest = re.sub(r'<[^>]+>', '', first_para_match.group(1)).strip()
        # 限制120字符（微信摘要限制）
        if len(digest) > 120:
            digest = digest[:119] + "…"
    else:
        digest = ""

    # ─── Step 3.6: Inject Premium Theme ────────────────────────
    print("🎨 [Step 3.6/6] 注入高级排版主题...")
    html_content = publisher.inject_theme(html_content, theme_name="modern_clean")

    # ─── Step 3.5: Clean HTML Content ──────────────────────────
    print("\n🧹 [Step 3.5/6] 清理HTML内容...")
    # 移除 WECHAT • 日期 等元信息
    html_content = re.sub(r'<div[^>]*style="[^"]*font-size:\s*12px[^"]*"[^>]*>\s*WECHAT\s*•\s*\d{4}-\d{2}-\d{2}\s*</div>', '', html_content, flags=re.IGNORECASE)
    # 移除底部 "Generated by AIWriteX" 信息
    html_content = re.sub(r'<div[^>]*>\s*Generated by AIWriteX[^<]*</div>', '', html_content, flags=re.IGNORECASE)
    # 清理多余的空行
    html_content = re.sub(r'\n\s*\n', '\n', html_content)
    print("  ✅ HTML内容已清理")

    # ─── Step 4: Upload Images ─────────────────────────────────
    print(f"\n🖼️ [Step 4/6] 上传文章配图...")
    img_srcs = re.findall(r'src="([^"]+)"', html_content)
    local_images = [src for src in img_srcs if not src.startswith('http')]
    print(f"  📦 发现 {len(local_images)} 张本地图片需要上传")

    processed_content = html_content
    uploaded_image_paths = []

    for i, img_src in enumerate(local_images):
        print(f"  > [{i+1}/{len(local_images)}] 上传中: {Path(img_src).name}")
        
        local_img_path = Path(img_src)
        if not local_img_path.is_absolute():
            clean_src = img_src.replace('../', '').replace('./', '')
            local_img_path = html_path.parent / clean_src
            if not local_img_path.exists():
                local_img_path = html_path.parent / "images" / Path(clean_src).name

        if local_img_path.exists():
            wechat_url = publisher.upload_content_image(local_img_path)
            if wechat_url:
                processed_content = processed_content.replace(img_src, wechat_url)
                uploaded_image_paths.append(local_img_path)
                print(f"    ✅ 已替换为微信 URL")
            else:
                print(f"    ⚠️ 上传失败，保留原路径")
        else:
            print(f"    ⚠️ 找不到本地文件: {img_src}")

    # ─── Step 5: Upload Cover (Random Selection) ───────────────
    print(f"\n🎨 [Step 5/6] 上传封面素材 (随机选取)...")
    cover_media_id = None
    
    if uploaded_image_paths:
        # 随机选择一张作为封面
        cover_path = random.choice(uploaded_image_paths)
        print(f"  🎲 随机选中封面: {cover_path.name}")
        cover_media_id = publisher.upload_cover_image(cover_path)
        if cover_media_id:
            print(f"  ✅ 封面上传成功: {cover_media_id[:20]}...")
            # [V31] 记录封面选择决策
            get_content_memory().wal_record("decision", f"WeChat cover selected: {cover_path.name}")
    
    if not cover_media_id:
        print("  ❌ 无法获取封面 Media ID，无法创建草稿")
        print("  💡 提示: 请确保文章中至少包含一张有效的本地图片作为封面")
        return False

    # ─── Step 6: Submit ────────────────────────────────────────
    print(f"\n📝 [Step 6/6] 提交到微信{'草稿箱' if is_draft else '直接发布'}...")
    success = publisher.create_draft(title, processed_content, cover_media_id, digest, author)

    if success:
        # [V31] 记录到事件记忆 (Episodic Memory)
        get_content_memory().record_article(
            topic=title,
            platform="wechat",
            word_count=len(processed_content),
            quality_score=0.8, # 默认初始分
            file_path=str(html_path),
            tags=["published", "wechat"]
        )
        
        print("\n" + "=" * 60)
        print("✨ 发布完成！")
        print("=" * 60)
        if is_draft:
            print("📋 文章已保存到草稿箱")
            print("👉 请前往微信公众号后台 → 内容管理 → 草稿箱 查看")
            print("💡 提示: 如果已开通个人认证，下次可使用 --direct 参数直接发布")
        else:
            print("📢 文章已直接发布！")
    else:
        print("\n❌ 发布失败，请检查上方日志排查问题")

    return success


if __name__ == "__main__":
    pass
