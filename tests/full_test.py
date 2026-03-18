#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX v34.0.0 完整测试（包含图像生成和HTML包装）
"""

import sys
import os
import json
import time
from datetime import datetime
from pathlib import Path

# 设置项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 设置 ComfyUI 环境变量
os.environ['IMAGE_PROVIDER'] = 'comfyui'
os.environ['COMFYUI_HOST'] = 'localhost:8000'
os.environ['IMAGE_API_KEY'] = 'local_comfyui'

# 测试配置
OUTPUT_DIR = PROJECT_ROOT / "tests" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGES_DIR = OUTPUT_DIR / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

LOG_DIR = PROJECT_ROOT / "tests" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


def generate_article():
    """生成文章"""
    print("\n" + "="*60)
    print("  Step 1: Generate Article")
    print("="*60)
    
    try:
        from src.core.llm_client import LLMClient
        
        client = LLMClient(
            api_url="https://api.kilo.ai/api/gateway/chat/completions",
            api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbnYiOiJwcm9kdWN0aW9uIiwia2lsbFVzZXJJZCI6Im9hdXRoL2dvb2dsZToxMDIyMzM4NzE5MjY3NzIyMjQwODkiLCJhcGlUb2tlblBlcHBlciI6bnVsbCwidmVyc2lvbiI6MywiaWF0IjoxNzczNzE2Njc1LCJleHAiOjE5MzEzOTY2NzV9.eRX7Szu7zn1xrW4A26vv-GJitXA86NjBCEfmK2ERI7Y",
            model="kilo-auto/free"
        )
        
        test_topic = "AI人工智能对未来工作的影响"
        prompt = f"""请为微信公众号撰写一篇关于"{test_topic}"的文章，要求：
1. 标题吸引人
2. 内容深入浅出
3. 字数约1500字
4. 结构清晰，有小标题
5. 语言生动有趣"""
        
        print(f"Topic: {test_topic}")
        
        start_time = time.time()
        response = client.chat(prompt, max_tokens=2000)
        duration = time.time() - start_time
        
        # 处理响应
        article = ""
        if hasattr(response, 'content'):
            article = response.content
        elif hasattr(response, 'text'):
            article = response.text
        elif isinstance(response, dict):
            article = response.get('content', '') or response.get('text', '')
        else:
            article = str(response)
        
        print(f"[OK] Article generated")
        print(f"  Time: {duration:.2f}s")
        print(f"  Length: {len(article)} chars")
        
        return True, article, test_topic, duration
        
    except Exception as e:
        import traceback
        print(f"[FAIL] Article generation failed: {str(e)}")
        print(f"  Traceback: {traceback.format_exc()}")
        return False, str(e), "", 0


def generate_image(title: str):
    """生成封面图片"""
    print("\n" + "="*60)
    print("  Step 2: Generate Cover Image (ComfyUI)")
    print("="*60)
    
    try:
        from src.tools.image_generator import generate_images, generate_cover_prompt
        
        # 生成封面提示词
        visual_plan = generate_cover_prompt(title, "", "wechat")
        print(f"Visual prompt: {visual_plan['prompt']}")
        print(f"Style: {visual_plan['style']}")
        
        # 生成图片
        images = generate_images(
            prompt=visual_plan['prompt'],
            count=1,
            style=visual_plan['style'],
            output_dir=IMAGES_DIR,
            size="1024x1024"
        )
        
        if images:
            print(f"[OK] Image generated: {images[0].name}")
            return True, str(images[0])
        else:
            print(f"[WARN] No images generated")
            return False, ""
            
    except Exception as e:
        import traceback
        print(f"[FAIL] Image generation failed: {str(e)}")
        print(f"  Traceback: {traceback.format_exc()}")
        return False, ""


def generate_html(article: str, title: str, image_path: str = ""):
    """生成HTML包装"""
    print("\n" + "="*60)
    print("  Step 3: Generate HTML Wrapper")
    print("="*60)
    
    try:
        # 简单的HTML模板
        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.8;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: #fff;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .cover-image {{
            width: 100%;
            height: 300px;
            object-fit: cover;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }}
        .cover-image img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}
        .content {{
            padding: 30px 40px;
        }}
        h1 {{
            font-size: 28px;
            color: #1a1a1a;
            margin-bottom: 20px;
            line-height: 1.4;
        }}
        .article-body {{
            font-size: 16px;
            line-height: 1.8;
        }}
        .article-body p {{
            margin-bottom: 16px;
            text-align: justify;
        }}
        .article-body h2 {{
            font-size: 20px;
            color: #2c3e50;
            margin: 24px 0 12px;
            border-left: 4px solid #667eea;
            padding-left: 12px;
        }}
        .article-body h3 {{
            font-size: 16px;
            color: #34495e;
            margin: 20px 0 10px;
        }}
        .article-body ul, .article-body ol {{
            margin: 12px 0;
            padding-left: 24px;
        }}
        .article-body li {{
            margin: 6px 0;
        }}
        .footer {{
            padding: 20px 40px;
            background: #f8f9fa;
            border-top: 1px solid #eee;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="cover-image">
            {f'<img src="{image_path}" alt="Cover">' if image_path else ''}
        </div>
        <div class="content">
            <h1>{title}</h1>
            <div class="article-body">
                {article.replace(chr(10), '</p><p>')}
            </div>
        </div>
        <div class="footer">
            <p>Generated by AIWriteX v34.0.0</p>
            <p>Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>"""
        
        # 保存 HTML 文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        html_file = OUTPUT_DIR / f"article_{timestamp}.html"
        html_file.write_text(html_content, encoding='utf-8')
        
        print(f"[OK] HTML generated: {html_file.name}")
        print(f"  Path: {html_file}")
        
        return True, str(html_file)
        
    except Exception as e:
        import traceback
        print(f"[FAIL] HTML generation failed: {str(e)}")
        print(f"  Traceback: {traceback.format_exc()}")
        return False, ""


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  AIWriteX v34.0.0 Full Test")
    print("  (Article + Image + HTML)")
    print("="*60)
    print(f"\nOutput Dir: {OUTPUT_DIR}")
    print(f"Images Dir: {IMAGES_DIR}")
    
    results = {
        "article": False,
        "image": False,
        "html": False
    }
    
    article = ""
    title = ""
    image_path = ""
    html_path = ""
    article_time = 0
    
    # Step 1: 生成文章
    success, article, title, article_time = generate_article()
    results["article"] = success
    
    if success:
        # Step 2: 生成图片
        success, image_path = generate_image(title)
        results["image"] = success
        
        # Step 3: 生成 HTML
        success, html_path = generate_html(article, title, image_path)
        results["html"] = success
    
    # 打印结果汇总
    print("\n" + "="*60)
    print("  Test Summary")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, success in results.items():
        status = "[OK]" if success else "[FAIL]"
        print(f"{status} - {name}")
    
    print("-"*60)
    print(f"Total: {passed}/{total} passed")
    
    # 保存测试报告
    report = {
        "timestamp": datetime.now().isoformat(),
        "results": results,
        "article_time": article_time,
        "article_length": len(article),
        "image_path": image_path,
        "html_path": html_path
    }
    
    report_file = LOG_DIR / f"full_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\nReport: {report_file}")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed!")
        return 0
    else:
        print(f"\n[WARN] {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
