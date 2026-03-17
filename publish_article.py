#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布文章到微信公众号
从环境变量或 .env 文件读取配置，避免硬编码敏感信息
"""
import sys
import os
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from tools.wechat_publisher import publish_to_wechat

# 默认配置（可修改）
HTML_PATH = Path("C:/Users/Administrator.DESKTOP-EGNE9ND/Desktop/skills开发/aiwritex/output/20260313_165128_01 秒判生死当 AI 比医生更懂你为何我们更恐惧.html")
AUTHOR = ""  # 作者，默认空（不在文章显示作者）

def load_config():
    """
    加载配置（优先级：环境变量 > .env 文件 > 用户输入）
    """
    config = {}
    
    # 1. 尝试从 .env 文件加载
    env_file = Path(__file__).parent / '.env'
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip().strip('"\'')
    
    # 2. 环境变量覆盖 .env
    config['WECHAT_APPID'] = os.environ.get('WECHAT_APPID', config.get('WECHAT_APPID', ''))
    config['WECHAT_SECRET'] = os.environ.get('WECHAT_SECRET', config.get('WECHAT_SECRET', ''))
    config['WECHAT_AUTHOR'] = os.environ.get('WECHAT_AUTHOR', config.get('WECHAT_AUTHOR', ''))
    
    return config

def main():
    print("=" * 60)
    print("📤 微信公众号文章发布")
    print("=" * 60)
    print()
    
    # 加载配置
    config = load_config()
    
    app_id = config.get('WECHAT_APPID', '')
    app_secret = config.get('WECHAT_SECRET', '')
    author = config.get('WECHAT_AUTHOR', AUTHOR)  # 使用配置或默认值
    
    # 如果没有配置，提示用户
    if not app_id or not app_secret:
        print("⚠️ 未找到微信配置信息")
        print()
        print("请使用以下方式之一配置：")
        print()
        print("方式 1 - 环境变量（推荐）：")
        print("   set WECHAT_APPID=your_appid")
        print("   set WECHAT_SECRET=your_secret")
        print()
        print("方式 2 - .env 文件：")
        print("   在项目根目录创建 .env 文件，内容如下：")
        print("   WECHAT_APPID=your_appid")
        print("   WECHAT_SECRET=your_secret")
        print("   # 可选：WECHAT_AUTHOR=作者名称")
        print()
        return False
    
    # 检查文件是否存在
    if not HTML_PATH.exists():
        print(f"❌ 错误：文件不存在")
        print(f"   路径: {HTML_PATH}")
        return False
    
    print(f"📄 文章文件: {HTML_PATH.name}")
    if author:
        print(f"👤 作者: {author}")
    print(f"📱 AppID: {app_id[:8]}...")
    print()
    
    # 发布到草稿箱
    success = publish_to_wechat(
        html_path=HTML_PATH,
        app_id=app_id,
        app_secret=app_secret,
        is_draft=True,
        author=author
    )
    
    return success

if __name__ == "__main__":
    try:
        result = main()
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"\n❌ 发布失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
