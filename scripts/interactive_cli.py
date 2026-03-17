#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 交互式创作入口
提供友好的对话式交互界面，替代传统命令行参数

用法:
    python interactive_cli.py              # 启动交互式菜单
    python interactive_cli.py --quick      # 快速模式：直接创作
"""

import os
import sys
import argparse
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.config import Config
from core.logger import get_logger

logger = get_logger(__name__)


class InteractiveCLI:
    """交互式命令行界面"""
    
    MAIN_MENU = """
╔══════════════════════════════════════════════════════════════╗
║                 ✍️  AIWriteX 创作中心                        ║
║                                                              ║
║  智能内容创作，一问一答即可完成                                ║
╚══════════════════════════════════════════════════════════════╝

📋 主菜单
  1️⃣  📝 开始创作文章
  2️⃣  🔥 获取热点话题
  3️⃣  📊 查看趋势分析
  4️⃣  🎨 转换文章格式
  5️⃣  ⚙️  配置向导
  6️⃣  📖 使用帮助
  0️⃣  🚪 退出

请选择操作 (0-6): """
    
    PLATFORM_MENU = """
📝 选择发布平台:
  1. 微信公众号 (wechat)
  2. 小红书 (xiaohongshu)
  3. 知乎 (zhihu)
  4. 抖音 (douyin)
  5. 今日头条 (toutiao)
  6. 百家号 (baijiahao)
  7. 通用文章 (general)

请选择 (1-7): """
    
    LENGTH_MENU = """
📏 选择文章长度:
  1. 短文 (~500字)
  2. 标准 (~1000字)
  3. 长文 (~2000字)
  4. 深度 (~3000字)
  5. 自定义

请选择 (1-5): """
    
    HOT_SOURCE_MENU = """
🔥 选择热点来源:
  1. 全网热点（所有平台）
  2. 微博热搜
  3. 知乎热榜
  4. 抖音热点
  5. 今日头条
  6. 百度热搜

请选择 (1-6): """
    
    def __init__(self):
        self.config = Config()
        self.base_dir = Path(__file__).parent.parent
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self, title: str):
        """打印标题"""
        print("\n" + "=" * 50)
        print(f"  {title}")
        print("=" * 50)
    
    def get_platform(self) -> str:
        """获取平台选择"""
        while True:
            choice = input(self.PLATFORM_MENU).strip()
            platforms = {
                '1': 'wechat',
                '2': 'xiaohongshu',
                '3': 'zhihu',
                '4': 'douyin',
                '5': 'toutiao',
                '6': 'baijiahao',
                '7': 'general',
            }
            if choice in platforms:
                return platforms[choice]
            print("❌ 无效选择，请重试")
    
    def get_length(self) -> tuple:
        """获取长度选择"""
        while True:
            choice = input(self.LENGTH_MENU).strip()
            lengths = {
                '1': (400, 600),
                '2': (800, 1200),
                '3': (1600, 2400),
                '4': (2400, 3600),
            }
            if choice in lengths:
                return lengths[choice]
            elif choice == '5':
                min_len = input("  最小字数: ").strip()
                max_len = input("  最大字数: ").strip()
                if min_len.isdigit() and max_len.isdigit():
                    return (int(min_len), int(max_len))
            print("❌ 无效选择，请重试")
    
    def cmd_generate(self):
        """生成文章命令"""
        self.print_header("📝 开始创作文章")
        
        # 获取话题
        topic = input("\n💭 请输入文章主题/话题: ").strip()
        if not topic:
            print("❌ 主题不能为空")
            return
        
        # 选择平台
        platform = self.get_platform()
        
        # 选择长度
        min_len, max_len = self.get_length()
        
        # 确认
        print(f"\n📋 创作参数:")
        print(f"  主题: {topic}")
        print(f"  平台: {platform}")
        print(f"  字数: {min_len} - {max_len}")
        
        confirm = input("\n确认开始创作? (Y/n): ").strip().lower()
        if confirm == 'n':
            print("❌ 已取消")
            return
        
        # 执行创作
        print(f"\n🚀 开始创作...")
        cmd = f'"{self.base_dir}/run.sh" generate "{topic}" --platform {platform} --min-length {min_len} --max-length {max_len}'
        
        try:
            os.system(cmd)
        except Exception as e:
            print(f"❌ 执行失败: {e}")
    
    def cmd_trend(self):
        """获取热点命令"""
        self.print_header("🔥 获取热点话题")
        
        # 选择来源
        source_choice = input(self.HOT_SOURCE_MENU).strip()
        sources = {
            '1': 'all',
            '2': 'weibo',
            '3': 'zhihu',
            '4': 'douyin',
            '5': 'toutiao',
            '6': 'baidu',
        }
        
        source = sources.get(source_choice, 'all')
        
        # 数量
        limit = input("\n获取多少条热点? (默认10): ").strip()
        limit = int(limit) if limit.isdigit() else 10
        
        # 执行
        print(f"\n🚀 获取热点...")
        if source == 'all':
            cmd = f'"{self.base_dir}/run.sh" trend --limit {limit}'
        else:
            cmd = f'"{self.base_dir}/run.sh" scrape --source {source} --limit {limit}'
        
        try:
            os.system(cmd)
        except Exception as e:
            print(f"❌ 执行失败: {e}")
    
    def cmd_convert(self):
        """转换格式命令"""
        self.print_header("🎨 转换文章格式")
        
        # 获取文件路径
        file_path = input("\n📄 请输入Markdown文件路径: ").strip()
        if not file_path or not os.path.exists(file_path):
            print("❌ 文件不存在")
            return
        
        # 选择目标平台
        print("\n选择目标平台:")
        platform = self.get_platform()
        
        # 执行
        print(f"\n🚀 转换格式...")
        cmd = f'"{self.base_dir}/run.sh" html "{file_path}" --platform {platform}'
        
        try:
            os.system(cmd)
        except Exception as e:
            print(f"❌ 执行失败: {e}")
    
    def cmd_config(self):
        """配置向导"""
        wizard_path = self.base_dir / 'scripts' / 'config_wizard.py'
        if wizard_path.exists():
            os.system(f'python "{wizard_path}"')
        else:
            print("❌ 配置向导不存在")
    
    def cmd_help(self):
        """显示帮助"""
        print("""
╔══════════════════════════════════════════════════════════════╗
║                     📖 使用帮助                              ║
╚══════════════════════════════════════════════════════════════╝

🎯 快速开始:
  1. 选择"开始创作文章"
  2. 输入主题，选择平台和字数
  3. AI自动生成完整文章

💡 提示:
  • 首次使用建议先运行"配置向导"
  • 可以配置自己的API Key以获得更快响应
  • 不配置也能使用内置AI，完全免费

📚 更多功能:
  • 获取热点 - 查看全网热门话题
  • 转换格式 - 将Markdown转为各平台格式
  • 配置向导 - 一键配置API参数

🔧 命令行模式:
  run.sh generate "主题"              # 生成文章
  run.sh trend --limit 10            # 获取热点
  run.sh html article.md             # 转换格式

""")
        input("按回车键返回主菜单...")
    
    def run(self):
        """运行主循环"""
        while True:
            try:
                choice = input(self.MAIN_MENU).strip()
                
                if choice == '0':
                    print("\n👋 感谢使用 AIWriteX，再见！")
                    break
                elif choice == '1':
                    self.cmd_generate()
                elif choice == '2':
                    self.cmd_trend()
                elif choice == '3':
                    print("\n📊 功能开发中...")
                elif choice == '4':
                    self.cmd_convert()
                elif choice == '5':
                    self.cmd_config()
                elif choice == '6':
                    self.cmd_help()
                else:
                    print("\n❌ 无效选择，请重试")
                
                if choice != '6':
                    input("\n按回车键继续...")
                    self.clear_screen()
                    
            except KeyboardInterrupt:
                print("\n\n👋 再见！")
                break
            except Exception as e:
                print(f"\n❌ 错误: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='AIWriteX 交互式创作入口',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--quick', action='store_true', help='快速模式：直接创作')
    
    args = parser.parse_args()
    
    cli = InteractiveCLI()
    
    if args.quick:
        cli.cmd_generate()
    else:
        cli.run()


if __name__ == '__main__':
    main()
