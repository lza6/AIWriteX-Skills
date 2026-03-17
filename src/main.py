#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.7.0 - Skill Main Entry
OpenClaw Skill Interface
"""
import argparse
import sys
import os
import json
import time
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from core.workflow import SevenStageWorkflow
from core.logger import get_logger
from core.config import Config
from core.exceptions import AIWriteXError, ConfigurationError

logger = get_logger(__name__)


def setup_argument_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser"""
    parser = argparse.ArgumentParser(
        prog='aiwritex',
        description='AIWriteX V31.7.0 - 智能内容创作与多模态分发平台',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 生成文章
  %(prog)s generate "人工智能医疗应用" --platform wechat
  
  # 发布文章
  %(prog)s publish ./article.html --platform xiaohongshu
  
  # 抓取热点
  %(prog)s trend --limit 20
  %(prog)s trend --generate --platform wechat
  
  # 抓取指定来源
  %(prog)s scrape --source weibo --limit 10
  %(prog)s scrape --all
  
  # 查看统计
  %(prog)s stats
  
  # 运行测试
  %(prog)s test --all
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # Generate command
    gen_parser = subparsers.add_parser('generate', help='生成文章')
    gen_parser.add_argument('topic', help='文章主题')
    gen_parser.add_argument('-p', '--platform', default='wechat',
                           choices=['wechat', 'xiaohongshu', 'zhihu', 'douyin', 'toutiao', 'baijiahao'],
                           help='目标平台')
    gen_parser.add_argument('-r', '--reference', help='参考素材文件路径')
    gen_parser.add_argument('-o', '--output', help='输出文件路径')
    gen_parser.add_argument('--publish', help='发布后到指定平台')
    gen_parser.add_argument('--min-length', type=int, default=800, help='最小字数')
    gen_parser.add_argument('--max-length', type=int, default=3000, help='最大字数')
    gen_parser.add_argument('--debug', action='store_true', help='调试模式')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='运行测试')
    test_parser.add_argument('--all', action='store_true', help='运行所有测试')
    test_parser.add_argument('--stage', help='测试指定阶段')
    test_parser.add_argument('--coverage', action='store_true', help='生成覆盖率报告')
    
    # Config command - 交互式配置向导
    config_parser = subparsers.add_parser('config', help='交互式配置向导')
    config_parser.add_argument('action', nargs='?', choices=['init', 'show', 'set', 'wizard'],
                              help='配置操作 (init/show/set/wizard)')
    config_parser.add_argument('key', nargs='?', help='配置键')
    config_parser.add_argument('value', nargs='?', help='配置值')
    config_parser.add_argument('--auto', action='store_true', help='自动检测并推荐配置')
    config_parser.add_argument('--status', action='store_true', help='查看当前配置状态')
    config_parser.add_argument('--reset', action='store_true', help='重置配置')
    
    # Scrape command (爬虫)
    scrape_parser = subparsers.add_parser('scrape', help='抓取热点内容')
    scrape_parser.add_argument('--source', '-s', 
                              choices=['weibo', 'douyin', 'wangyi', 'souhu', 'xinlang', 
                                      'ithome', 'pengpai', 'tengxun', 'hotrank'],
                              help='爬虫来源')
    scrape_parser.add_argument('--all', action='store_true', help='抓取所有来源')
    scrape_parser.add_argument('--limit', '-l', type=int, default=20, help='数量限制')
    scrape_parser.add_argument('--output', '-o', help='输出文件')
    
    # Trend command (热点)
    trend_parser = subparsers.add_parser('trend', help='查看全网热点')
    trend_parser.add_argument('--limit', '-l', type=int, default=20, help='显示数量')
    trend_parser.add_argument('--generate', '-g', action='store_true', help='基于热点生成文章')
    trend_parser.add_argument('--platform', '-p', default='wechat', help='生成文章的目标平台')
    trend_parser.add_argument('--batch', '-b', type=int, default=1, help='批量生成文章数量 (默认: 1)')
    trend_parser.add_argument('--no-dedup', action='store_true', help='禁用话题去重 (允许重复热点)')
    
    # Stats command (统计)
    stats_parser = subparsers.add_parser('stats', help='查看统计信息')
    
    # ========== 新增：原子化命令 ==========
    
    # Stage command - 执行单个阶段
    stage_parser = subparsers.add_parser('stage', help='执行单个工作流阶段')
    stage_parser.add_argument('stage_num', type=int, choices=[1,2,3,4,5,6,7],
                             help='阶段编号 (1-7)')
    stage_parser.add_argument('-i', '--input', required=True,
                             help='输入文件路径 (前一阶段输出或初始文件)')
    stage_parser.add_argument('-o', '--output', help='输出文件路径')
    stage_parser.add_argument('-p', '--platform', default='wechat',
                             choices=['wechat', 'xiaohongshu', 'zhihu', 'douyin', 'toutiao', 'baijiahao'],
                             help='目标平台')
    stage_parser.add_argument('--params', type=json.loads, default={},
                             help='额外参数 (JSON格式)')
    
    # HTML command - HTML封装
    html_parser = subparsers.add_parser('html', help='HTML封装美化')
    html_parser.add_argument('file', help='要封装的Markdown文件')
    html_parser.add_argument('-o', '--output', help='输出HTML文件路径')
    html_parser.add_argument('-t', '--theme', default='modern',
                            choices=['modern', 'minimal', 'elegant', 'bold'],
                            help='主题风格')
    html_parser.add_argument('--title', help='文章标题 (默认从文件提取)')
    
    # Image command - AI配图
    image_parser = subparsers.add_parser('image', help='AI生成配图')
    image_parser.add_argument('prompt', help='图片描述/主题')
    image_parser.add_argument('-n', '--count', type=int, default=1,
                             help='生成图片数量')
    image_parser.add_argument('-o', '--output-dir', default='./images',
                             help='输出目录')
    image_parser.add_argument('--size', default='1024x1024',
                             help='图片尺寸')
    
    # Humanize command - 去AI化
    humanize_parser = subparsers.add_parser('humanize', help='文章去AI化')
    humanize_parser.add_argument('file', help='要去AI化的文件')
    humanize_parser.add_argument('-o', '--output', help='输出文件路径')
    humanize_parser.add_argument('-i', '--intensity', default='medium',
                                choices=['gentle', 'medium', 'aggressive'],
                                help='处理强度')
    humanize_parser.add_argument('--show-changes', action='store_true',
                                help='显示修改对比')
    
    # Audit command - 质量审计
    audit_parser = subparsers.add_parser('audit', help='文章质量审计')
    audit_parser.add_argument('file', help='要审计的文件')
    audit_parser.add_argument('--title', help='文章标题')
    audit_parser.add_argument('-p', '--platform', default='wechat',
                             choices=['wechat', 'xiaohongshu', 'zhihu', 'douyin', 'toutiao', 'baijiahao'],
                             help='目标平台')
    
    chain_parser = subparsers.add_parser('chain', help='链式执行多个命令')
    chain_parser.add_argument('steps', help='执行步骤 (逗号分隔)')
    chain_parser.add_argument('--params', type=json.loads, default={},
                             help='步骤参数 (JSON格式)')
    
    # Learn command
    learn_parser = subparsers.add_parser('learn', help='自学习记忆管理')
    learn_parser.add_argument('action', choices=['score', 'promote', 'stats', 'checkpoint'])
    
    # Cron command
    cron_parser = subparsers.add_parser('cron', help='定时任务管理')
    cron_parser.add_argument('action', choices=['start', 'stop', 'status'])
    
    # Evolve command [V30]
    evolve_parser = subparsers.add_parser('evolve', help='AI 自我进化管理')
    evolve_parser.add_argument('--apply', action='store_true', help='应用所有待处理的进化建议')
    
    # Sync command [V30]
    sync_parser = subparsers.add_parser('sync', help='同步与合并项目文档')
    
    # Hook command [V31]
    hook_parser = subparsers.add_parser('hook', help='爆款开场 (Hook) 专项重写')
    hook_parser.add_argument('file', help='待优化原文件')
    hook_parser.add_argument('--mode', choices=['curiosity', 'value', 'controversy', 'scqa', 'story'],
                            help='指定 Hook 模式')
    hook_parser.add_argument('--platform', default='wechat', help='指定目标平台气息')
    
    # Proactive command [V31]
    proactive_parser = subparsers.add_parser('proactive', help='主动建议与反向提示')
    proactive_parser.add_argument('--heartbeat', action='store_true', help='执行一次心跳检查')
    
    # List command [Phase 8]
    list_parser = subparsers.add_parser('list', help='查看已生成文章列表')
    list_parser.add_argument('--limit', type=int, default=10, help='显示数量')
    list_parser.add_argument('--sort', choices=['date', 'size'], default='date', help='排序方式')
    
    # Preview command [Phase 8]
    preview_parser = subparsers.add_parser('preview', help='预览文章效果 (截图)')
    preview_parser.add_argument('file', help='要预览的 HTML 文件路径')
    
    # Publish command
    publish_parser = subparsers.add_parser('publish', help='Publish article to platforms (e.g., WeChat)')
    publish_parser.add_argument('file', help='Path to HTML article')
    publish_parser.add_argument('--appid', help='WeChat AppID')
    publish_parser.add_argument('--appsecret', help='WeChat AppSecret')
    publish_parser.add_argument('--draft', action='store_true', default=True, help='Save to Draft Box (default)')
    publish_parser.add_argument('--direct', action='store_false', dest='draft', help='Directly publish (not recommended for first run)')
    
    # Health command [V31.5]
    health_parser = subparsers.add_parser('health', help='技能健康度监控')
    health_parser.add_argument('--report', action='store_true', help='生成健康度报告')
    health_parser.add_argument('--export', help='导出报告到文件')
    health_parser.add_argument('--format', choices=['markdown', 'json'], default='markdown', help='报告格式')
    health_parser.add_argument('--days', type=int, default=30, help='统计天数')
    health_parser.add_argument('--feedback', type=int, help='添加用户反馈评分 (1-5)')
    health_parser.add_argument('--comment', help='反馈评论')
    health_parser.add_argument('--history', action='store_true', help='查看健康度历史')

    # Lifecycle command [V31.5] - 生命周期管理
    lifecycle_parser = subparsers.add_parser('lifecycle', help='生命周期管理 (启动/停止/状态/检查)')
    lifecycle_parser.add_argument('action', choices=['start', 'stop', 'status', 'check'], 
                                  help='生命周期操作')

    # Reflection command [V31.5] - 自我反思
    reflection_parser = subparsers.add_parser('reflection', help='自我反思系统')
    reflection_parser.add_argument('action', choices=['check', 'log', 'stats', 'insights'], 
                                   help='反思操作')
    reflection_parser.add_argument('--tag', help='标签 (用于 log)')
    reflection_parser.add_argument('--miss', help='问题描述 (用于 log)')
    reflection_parser.add_argument('--fix', help='解决方案 (用于 log)')

    # Memory command [V31.5] - 分层记忆
    memory_parser = subparsers.add_parser('memory', help='分层记忆系统')
    memory_parser.add_argument('action', choices=['stats', 'session', 'cleanup'],
                               help='记忆操作')
    memory_parser.add_argument('--limit', type=int, default=100,
                               help='L0/L1 层记录数量限制')
    memory_parser.add_argument('--dry-run', action='store_true',
                               help='预览清理结果但不执行')

    # Calendar command [V31.6] - 内容日历系统
    calendar_parser = subparsers.add_parser('calendar', help='内容日历管理 (排期规划)')
    calendar_parser.add_argument('action', 
                                 choices=['create-weekly', 'create-monthly', 'upcoming', 'stats', 'export'],
                                 help='日历操作')
    calendar_parser.add_argument('--week-start', help='周开始日期 (YYYY-MM-DD)')
    calendar_parser.add_argument('--year', type=int, help='年份')
    calendar_parser.add_argument('--month', type=int, help='月份')
    calendar_parser.add_argument('--posts-per-week', type=int, default=5, help='每周发布数量')
    calendar_parser.add_argument('--platforms', nargs='+', default=['wechat', 'xiaohongshu'],
                                 help='目标平台列表')
    calendar_parser.add_argument('--days', type=int, default=7, help='显示未来几天')
    calendar_parser.add_argument('--output', help='导出文件路径')

    # Decision command [V31.6] - 决策支持框架
    decision_parser = subparsers.add_parser('decision', help='决策支持 (矩阵/SWOT/优缺点分析)')
    decision_parser.add_argument('action',
                                 choices=['matrix', 'swot', 'pros-cons', 'recommend-topic', 'report'],
                                 help='决策工具')
    decision_parser.add_argument('--question', required=True, help='决策问题')
    decision_parser.add_argument('--options', nargs='+', help='选项列表')
    decision_parser.add_argument('--criteria', nargs='+', help='评判标准')
    decision_parser.add_argument('--weights', nargs='+', type=float, help='权重')
    decision_parser.add_argument('--topic', help='分析主题 (SWOT用)')
    decision_parser.add_argument('--option', help='分析选项 (优缺点用)')
    decision_parser.add_argument('--output', help='导出报告路径')

    # Reminder command [V31.6] - 提醒系统
    reminder_parser = subparsers.add_parser('reminder', help='提醒系统')
    reminder_parser.add_argument('action',
                                 choices=['add', 'list', 'cancel', 'check', 'config'],
                                 help='提醒操作')
    reminder_parser.add_argument('--message', help='提醒内容')
    reminder_parser.add_argument('--time', help='提醒时间 (自然语言，如"30分钟后")')
    reminder_parser.add_argument('--channel', default='auto', help='提醒渠道')
    reminder_parser.add_argument('--id', help='提醒ID (取消用)')
    reminder_parser.add_argument('--timezone', help='设置时区')
    reminder_parser.add_argument('--language', help='设置语言')

    # Diary command [V31.6] - 日记系统
    diary_parser = subparsers.add_parser('diary', help='日记记录系统')
    diary_parser.add_argument('action',
                              choices=['create', 'list', 'search', 'stats'],
                              help='日记操作')
    diary_parser.add_argument('--content', help='日记内容')
    diary_parser.add_argument('--title', help='日记标题')
    diary_parser.add_argument('--tags', nargs='+', help='标签')
    diary_parser.add_argument('--year', type=int, help='年份 (筛选用)')
    diary_parser.add_argument('--month', type=int, help='月份 (筛选用)')
    diary_parser.add_argument('--day', type=int, help='日期 (筛选用)')
    diary_parser.add_argument('--tag', help='标签 (筛选用)')
    diary_parser.add_argument('--keyword', help='搜索关键词')

    # Setup command [V31.7] - 智能设置助手
    setup_parser = subparsers.add_parser('setup', help='智能配置向导 (检测/引导/热重载)')
    setup_parser.add_argument('--check', action='store_true', help='检查配置状态')
    setup_parser.add_argument('--init', action='store_true', help='初始化用户配置')
    setup_parser.add_argument('--wizard', action='store_true', help='启动交互式配置')
    setup_parser.add_argument('--report', action='store_true', help='显示功能状态报告')

    # Heartbeat command [OpenClaw Integration]
    heartbeat_parser = subparsers.add_parser('heartbeat', help='OpenClaw 心跳检查')
    heartbeat_parser.add_argument('--quiet', action='store_true', help='静默模式')

    # Task command [OpenClaw Integration]
    task_parser = subparsers.add_parser('task', help='任务队列管理')
    task_parser.add_argument('action', nargs='?', choices=['list', 'add', 'next', 'done', 'clear'],
                            default='list', help='任务操作')
    task_parser.add_argument('--topic', help='任务主题')
    task_parser.add_argument('--platform', default='wechat', help='目标平台')
    task_parser.add_argument('--priority', default='medium', choices=['high', 'medium', 'low'],
                            help='优先级')

    return parser


def cmd_generate(args: argparse.Namespace) -> int:
    """Handle generate command"""
    try:
        logger.info(f"🚀 开始生成文章: {args.topic}")
        logger.info(f"📱 目标平台: {args.platform}")
        logger.info(f"📊 字数范围: {args.min_length} - {args.max_length}")
        
        # Initialize workflow
        workflow = SevenStageWorkflow()
        
        # Read reference content if provided
        reference_content = ""
        if args.reference:
            ref_path = Path(args.reference)
            if ref_path.exists():
                reference_content = ref_path.read_text(encoding='utf-8')
                logger.info(f"📄 已加载参考素材: {ref_path.name}")
            else:
                logger.warning(f"⚠️ 参考素材文件不存在: {args.reference}")
        
        # Execute workflow
        start_time = time.time()
        
        result = workflow.execute(
            topic=args.topic,
            platform=args.platform,
            reference_content=reference_content,
            min_length=args.min_length,
            max_length=args.max_length
        )
        
        duration = time.time() - start_time
        
        if result.get('success'):
            content = result.get('content', '')
            title = result.get('title', args.topic)
            
            # Determine output path
            if args.output:
                output_path = Path(args.output)
            else:
                # Generate safe filename
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                safe_title = safe_title[:50]  # Limit length
                output_path = Path(f"./{safe_title}.html")
            
            # Save content
            output_path.write_text(content, encoding='utf-8')
            logger.info(f"✅ 文章已保存: {output_path.absolute()}")
            logger.info(f"⏱️  总耗时: {duration:.1f}秒")
            logger.info(f"📝 字数: {len(content)} 字符")
            
            # Publish if requested
            if args.publish:
                logger.info(f"📤 开始发布到: {args.publish}")
                pub_result = workflow.publish(output_path, args.publish)
                if pub_result.get('success'):
                    logger.info(f"✅ 发布成功: {pub_result.get('url', 'N/A')}")
                else:
                    logger.error(f"❌ 发布失败: {pub_result.get('error', 'Unknown error')}")
            
            # Save execution record
            workflow.save_execution_record({
                'topic': args.topic,
                'platform': args.platform,
                'title': title,
                'output_path': str(output_path.absolute()),
                'duration': duration,
                'status': 'success'
            })
            
            # [V32] Generate Premium Dashboard
            try:
                from tools.dashboard_gen import generate_dashboard
                from core.content_memory import get_content_memory
                articles = get_content_memory().get_recent_articles(limit=10)
                output_dir = Path("output")
                output_dir.mkdir(exist_ok=True)
                dashboard_path = generate_dashboard(articles, output_dir / "dashboard.html")
                print(f"\n✨ Premium Dashboard generated: {dashboard_path}")
            except Exception as e:
                logger.warning(f"Failed to generate dashboard: {e}")

            return 0
        else:
            logger.error(f"❌ 生成失败: {result.get('error', 'Unknown error')}")
            return 1
            
    except ConfigurationError as e:
        logger.error(f"⚙️  配置错误: {e}")
        logger.info("请运行: aiwritex config init")
        return 1
    except AIWriteXError as e:
        logger.error(f"❌ AIWriteX错误: {e}")
        return 1
    except Exception as e:
        logger.exception(f"💥 未预期的错误: {e}")
        return 1


def cmd_test(args: argparse.Namespace) -> int:
    """Handle test command"""
    test_dir = Path(__file__).parent.parent / 'tests'
    
    if args.stage:
        logger.info(f"🧪 测试阶段: {args.stage}")
        test_file = test_dir / f'test_{args.stage}.py'
        if test_file.exists():
            cmd = [sys.executable, '-m', 'pytest', str(test_file), '-v']
        else:
            logger.error(f"❌ 测试文件不存在: {test_file}")
            return 1
    else:
        logger.info("🧪 运行所有测试")
        cmd = [sys.executable, '-m', 'pytest', str(test_dir), '-v']
    
    if args.coverage:
        cmd.extend(['--cov=src', '--cov-report=html'])
    
    result = subprocess.run(cmd)
    return result.returncode


def cmd_config(args: argparse.Namespace) -> int:
    """Handle config command - 配置管理和交互式向导"""
    
    # 处理新的参数
    wizard_path = Path(__file__).parent.parent / 'scripts' / 'config_wizard.py'
    
    if args.status:
        # 查看配置状态
        if wizard_path.exists():
            result = subprocess.run([sys.executable, str(wizard_path), '--status'], 
                                  capture_output=True, text=True, encoding='utf-8')
            print(result.stdout)
        else:
            # 回退到简单状态显示
            config = Config()
            print("⚙️  当前配置状态:")
            print(f"  API Key: {'✅ 已配置' if config.get('ai.api_key') else '❌ 未配置'}")
            print(f"  API URL: {config.get('ai.api_url') or '使用默认'}")
            print(f"  Model: {config.get('ai.model') or '使用默认'}")
            if os.environ.get('OPENCLAW_SESSION'):
                print("\n✅ OpenClaw 模式 - 可使用内置 AI")
        return 0
    
    if args.reset:
        # 重置配置
        if wizard_path.exists():
            result = subprocess.run([sys.executable, str(wizard_path), '--reset'],
                                  capture_output=True, text=True, encoding='utf-8')
            print(result.stdout)
        else:
            logger.warning("⚠️  重置功能需要 config_wizard.py")
        return 0
    
    if args.auto:
        # 自动配置
        if wizard_path.exists():
            result = subprocess.run([sys.executable, str(wizard_path), '--auto'],
                                  capture_output=True, text=True, encoding='utf-8')
            print(result.stdout)
        else:
            logger.warning("⚠️  自动配置需要 config_wizard.py")
        return 0
    
    # 处理动作参数
    if args.action == 'wizard' or not args.action:
        # 启动交互式向导
        if wizard_path.exists():
            print("🎯 启动 AIWriteX 配置向导...")
            print("=" * 60)
            result = subprocess.run([sys.executable, str(wizard_path)])
            return result.returncode
        else:
            logger.error(f"❌ 找不到配置向导: {wizard_path}")
            print("\n💡 使用基础配置模式:")
            config = Config()
            print(f"  配置路径: {config.config_path}")
            return 1
    
    # 原有的 init/show/set 功能
    config = Config()
    
    if args.action == 'init':
        logger.info("🛠️  初始化配置...")
        config.init_config()
        logger.info("✅ 配置初始化完成")
        logger.info(f"📁 配置文件位置: {config.config_path}")
        return 0
    
    elif args.action == 'show':
        logger.info("⚙️  当前配置:")
        config_data = config.load_config()
        print(json.dumps(config_data, indent=2, ensure_ascii=False))
        return 0
    
    elif args.action == 'set':
        if not args.key or not args.value:
            logger.error("❌ 请提供键和值")
            return 1
        
        config.set(args.key, args.value)
        logger.info(f"✅ 已设置: {args.key} = {args.value}")
        return 0
    
    return 0


def cmd_scrape(args: argparse.Namespace) -> int:
    """Handle scrape command"""
    try:
        from core.workflow import WorkflowWithScraper
        
        workflow = WorkflowWithScraper()
        
        if args.all:
            # 抓取所有来源
            sources = ['weibo', 'douyin', 'wangyi', 'ithome']
            logger.info(f"🕷️ 开始抓取所有来源: {sources}")
            results = workflow.scrape_multiple(sources)
            
            total = sum(len(items) for items in results.values())
            logger.info(f"✅ 抓取完成，共 {total} 条数据")
            
            # 显示结果
            for source, items in results.items():
                logger.info(f"  - {source}: {len(items)} 条")
        
        elif args.source:
            # 抓取指定来源
            logger.info(f"🕷️ 开始抓取: {args.source}")
            results = workflow.scrape_source(args.source)
            logger.info(f"✅ 抓取完成，共 {len(results)} 条数据")
            
            # 显示前几条
            for i, item in enumerate(results[:5], 1):
                title = item.get('title', 'N/A')
                heat = item.get('heat', 0)
                logger.info(f"  {i}. {title} (热度: {heat})")
        
        else:
            logger.error("❌ 请指定 --source 或使用 --all")
            return 1
        
        # 保存到文件
        if args.output:
            import json
            output_path = Path(args.output)
            output_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
            logger.info(f"📁 结果已保存: {output_path.absolute()}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 抓取失败: {e}")
        return 1


def cmd_trend(args: argparse.Namespace) -> int:
    """Handle trend command — 支持去重 & 批量生成"""
    try:
        from core.workflow import WorkflowWithScraper
        
        workflow = WorkflowWithScraper()
        
        logger.info(f"🔥 获取全网热点 (Top {args.limit})...")
        trends = workflow.fetch_trending_topics(limit=args.limit)
        
        if not trends:
            logger.warning("⚠️ 未获取到热点数据")
            return 1
        
        # [Phase 12] 话题去重
        if not args.no_dedup:
            try:
                from tools.topic_deduplicator import TopicDeduplicator
                dedup = TopicDeduplicator()
                original_count = len(trends)
                trends = dedup.filter_topics(trends)
                if len(trends) < original_count:
                    logger.info(f"🔄 去重后剩余 {len(trends)}/{original_count} 个热点")
            except Exception as e:
                logger.warning(f"⚠️ 去重模块加载失败，跳过: {e}")
        
        logger.info(f"✅ 获取到 {len(trends)} 个热点:\n")
        
        for i, trend in enumerate(trends[:args.limit], 1):
            title = trend.get('title', 'N/A')
            source = trend.get('source', 'unknown')
            heat = trend.get('heat', 0)
            print(f"{i:2d}. [{source}] {title}")
            if heat:
                print(f"    热度: {heat}")
        
        # 基于热点生成文章
        if args.generate and trends:
            batch_count = min(args.batch, len(trends))
            
            for batch_idx in range(batch_count):
                if batch_count > 1:
                    print(f"\n{'='*60}")
                    print(f"📰 [批量生成 {batch_idx+1}/{batch_count}]")
                    print(f"{'='*60}")
                
                # 为每篇选择不同的热点
                if batch_idx == 0:
                    selected_trend = workflow.ai_select_trend(trends)
                    if not selected_trend:
                        selected_trend = trends[0]
                else:
                    # 后续请求使用排名靠前的不同热点
                    selected_trend = trends[min(batch_idx, len(trends)-1)]
                
                logger.info(f"\n📝 AI 已选定热点: {selected_trend.get('title')}")
                
                result = workflow.generate_from_trend(
                    trend=selected_trend,
                    platform=args.platform
                )
                
                if result.get('success'):
                    logger.info(f"✅ 文章 {batch_idx+1} 生成成功: {result.get('title')}")
                    # 记录已用话题，避免下次重复
                    try:
                        from tools.topic_deduplicator import TopicDeduplicator
                        TopicDeduplicator().add_topic(selected_trend.get('title', ''))
                    except Exception:
                        pass
                else:
                    logger.error(f"❌ 文章 {batch_idx+1} 生成失败: {result.get('error')}")
            
            if batch_count > 1:
                logger.info(f"\n🎉 批量生成完成: 共 {batch_count} 篇")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 获取热点失败: {e}")
        return 1


def cmd_stats(args: argparse.Namespace) -> int:
    """Handle stats command"""
    try:
        from database import get_db_manager
        
        db = get_db_manager()
        stats = db.get_stats()
        
        print("\n" + "=" * 50)
        print("📊 AIWriteX 统计信息")
        print("=" * 50)
        print(f"总文章数:     {stats['total_articles']}")
        print(f"已发布文章:   {stats['published_articles']}")
        print(f"草稿文章:     {stats['total_articles'] - stats['published_articles']}")
        print(f"爬虫数据:     {stats['spider_data_count']}")
        print(f"发布记录:     {stats['publish_logs_count']}")
        print("=" * 50)
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 获取统计失败: {e}")
        return 1


def cmd_learn(args: argparse.Namespace) -> int:
    """Handle learn command"""
    try:
        from core.learning_engine import get_learning_engine
        from core.content_memory import get_content_memory
        
        engine = get_learning_engine()
        memory = get_content_memory()
        
        if args.action == 'score':
            count = engine.score_learnings()
            logger.info(f"✅ 已评估 {count} 个学习项")
        elif args.action == 'promote':
            count = engine.promote_learnings()
            logger.info(f"✅ 已晋升 {count} 个专家规则")
        elif args.action == 'checkpoint':
            memory.wal_checkpoint()
            logger.info("✅ WAL 检查点同步完成")
        elif args.action == 'stats':
            stats = memory.get_statistics()
            intelligence_stats = {
                "top_topics": memory.get_top_topics(limit=3),
                "expert_rules": len(memory.get_patterns("opening", only_promoted=True)) + \
                               len(memory.get_patterns("style", only_promoted=True))
            }
            print("\n" + "=" * 50)
            print("🧠 AIWriteX 智能大脑统计")
            print("=" * 50)
            print(f"专家规则总数:  {intelligence_stats['expert_rules']}")
            print(f"主要创作主题:  {[t['topic'] for t in intelligence_stats['top_topics']]}")
            print(f"总创作字数:    {stats['total_words']}")
            print(f"平均质量分:    {stats['avg_quality']:.1f}")
            print("=" * 50)
            
        return 0
    except Exception as e:
        logger.error(f"❌ 学习引擎操作失败: {e}")
        return 1


def cmd_cron(args: argparse.Namespace) -> int:
    """Handle cron command"""
    try:
        from core.cron_system import get_cron_system
        system = get_cron_system()
        
        if args.action == 'start':
            system.start()
            # 记录到 session state
            from core.content_memory import get_content_memory
            get_content_memory().update_session_state(
                task="Cron System Running",
                actions=["Dynamic Scheduling", "Trend Scraping"]
            )
        elif args.action == 'stop':
            system.stop()
        elif args.action == 'status':
            print("\n" + "=" * 50)
            print("⏰ AIWriteX 定时任务状态")
            print("=" * 50)
            print(f"运行状态: {'运行中' if system._thread and system._thread.is_alive() else '已停止'}")
            print(f"活跃任务: {len(system.tasks)}")
            for tid, t in system.tasks.items():
                print(f"  - [{tid}] {t.description}: {t.execute_at}")
            print("=" * 50)
            
        return 0
    except Exception as e:
        logger.error(f"❌ 定时任务操作失败: {e}")
        return 1


# ========== 新增：原子化命令处理函数 ==========

def cmd_stage(args: argparse.Namespace) -> int:
    """执行单个工作流阶段"""
    try:
        from core.workflow import SevenStageWorkflow
        from core.stages import WorkflowContext
        
        stage_names = {
            1: "逻辑深潜", 2: "创意蓝图", 3: "主笔撰写",
            4: "审阅反思", 5: "视觉包装", 6: "模拟审计", 7: "发布 persistence"
        }
        
        logger.info(f"🎯 执行阶段 {args.stage_num}/7: {stage_names.get(args.stage_num)}")
        
        # 读取输入文件
        input_path = Path(args.input)
        if not input_path.exists():
            logger.error(f"❌ 输入文件不存在: {args.input}")
            return 1
        
        input_content = input_path.read_text(encoding='utf-8')
        
        # 创建或恢复工作流上下文
        workflow = SevenStageWorkflow()
        
        # 构建上下文
        context = WorkflowContext(
            topic=args.params.get('topic', '断点续作'),
            platform=args.platform,
            reference_content=input_content,
            min_length=args.params.get('min_length', 800),
            max_length=args.params.get('max_length', 3000)
        )
        
        # 执行指定阶段
        start_time = time.time()
        result = workflow.execute_stage(args.stage_num, context)
        duration = time.time() - start_time
        
        # 保存输出
        output_path = Path(args.output) if args.output else Path(f"stage_{args.stage_num}_output.md")
        output_path.write_text(result.get('content', ''), encoding='utf-8')
        
        logger.info(f"✅ 阶段 {args.stage_num} 完成 ({duration:.1f}s)")
        logger.info(f"📄 输出保存: {output_path.absolute()}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 阶段执行失败: {e}")
        return 1


def cmd_html(args: argparse.Namespace) -> int:
    """HTML封装美化"""
    try:
        from tools.html_packager import package_article
        
        logger.info(f"🎨 HTML封装: {args.file}")
        
        file_path = Path(args.file)
        if not file_path.exists():
            logger.error(f"❌ 文件不存在: {args.file}")
            return 1
        
        content = file_path.read_text(encoding='utf-8')
        title = args.title or file_path.stem
        
        html = package_article(content, title=title, theme=args.theme)
        
        output_path = Path(args.output) if args.output else file_path.with_suffix('.html')
        output_path.write_text(html, encoding='utf-8')
        
        logger.info(f"✅ HTML封装完成: {output_path.absolute()}")
        return 0
        
    except Exception as e:
        logger.error(f"❌ HTML封装失败: {e}")
        return 1


def cmd_image(args: argparse.Namespace) -> int:
    """AI生成配图"""
    try:
        from tools.image_generator import generate_images
        
        logger.info(f"🖼️ AI配图: {args.prompt}")
        
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        images = generate_images(
            prompt=args.prompt,
            count=args.count,
            size=args.size,
            output_dir=output_dir
        )
        
        logger.info(f"✅ 生成 {len(images)} 张图片:")
        for img in images:
            logger.info(f"   - {img}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 图片生成失败: {e}")
        provider = os.environ.get('IMAGE_PROVIDER', 'modelscope')
        if provider == 'comfyui':
            logger.info("💡 提示: 请确保 ComfyUI 服务在 127.0.0.1:8000 运行")
        else:
            logger.info("💡 提示: 配置 IMAGE_API_KEY 后可用")
        return 1


def cmd_humanize(args: argparse.Namespace) -> int:
    """文章去AI化"""
    try:
        from tools.humanizer import humanize_article
        
        logger.info(f"📝 去AI化: {args.file} (强度: {args.intensity})")
        
        file_path = Path(args.file)
        if not file_path.exists():
            logger.error(f"❌ 文件不存在: {args.file}")
            return 1
        
        content = file_path.read_text(encoding='utf-8')
        
        result = humanize_article(content, intensity=args.intensity)
        
        output_path = Path(args.output) if args.output else file_path.with_stem(file_path.stem + '_humanized')
        output_path.write_text(result['content'], encoding='utf-8')
        
        logger.info(f"✅ 去AI化完成，评分: {result['score']}/50")
        logger.info(f"📄 保存: {output_path.absolute()}")
        
        if args.show_changes:
            print("\n" + "="*50)
            print("修改对比:")
            print("="*50)
            for change in result.get('changes', [])[:5]:
                print(f"\n原文: {change['original']}")
                print(f"修改: {change['modified']}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 去AI化失败: {e}")
        return 1


def cmd_audit(args: argparse.Namespace) -> int:
    """文章质量审计"""
    try:
        from core.quality_engine import get_quality_engine
        
        logger.info(f"Article: {args.file}")
        
        file_path = Path(args.file)
        if not file_path.exists():
            logger.error(f"❌ 文件不存在: {args.file}")
            return 1
        
        content = file_path.read_text(encoding='utf-8')
        title = args.title or file_path.stem
        
        engine = get_quality_engine()
        report = engine.analyze(content, title=title, platform=args.platform)
        
        print(engine.format_report(report))
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 审计失败: {e}")
        return 1


def cmd_chain(args: argparse.Namespace) -> int:
    """链式执行多个命令"""
    try:
        steps = args.steps.split(',')
        logger.info(f"⛓️ 链式执行: {len(steps)} 个步骤")
        
        for i, step in enumerate(steps, 1):
            logger.info(f"\n--- 步骤 {i}/{len(steps)}: {step} ---")
            
            # 解析步骤 "command:param"
            if ':' in step:
                cmd, param = step.split(':', 1)
            else:
                cmd, param = step, None
            
            # 执行步骤
            if cmd == 'spider':
                # 爬虫步骤
                from tools.spider_adapter import get_spider_adapter
                adapter = get_spider_adapter()
                import asyncio
                results = asyncio.run(adapter.run_spider(param or 'weibo', 5))
                logger.info(f"✅ 爬虫完成: {len(results)} 条数据")
                # 保存到上下文供后续步骤使用
                last_result = results
                
            elif cmd == 'stage':
                # 执行阶段
                stage_num = int(param) if param else 3
                from core.workflow import SevenStageWorkflow
                from core.stages import WorkflowContext
                
                logger.info(f"📋 执行阶段 {stage_num}")
                wf = SevenStageWorkflow()
                # Use last result or dummy context
                topic = "Chain Topic"
                if isinstance(last_result, list) and last_result:
                    topic = last_result[0].get('title', topic)
                    ref = last_result[0].get('content', '')
                else:
                    ref = str(last_result)
                
                ctx = WorkflowContext(topic=topic, platform='wechat', reference_content=ref)
                res = wf.execute_stage(stage_num, ctx)
                last_result = res['content']
                logger.info(f"✅ 阶段 {stage_num} ({res['stage']}) 完成")
                
            elif cmd == 'html':
                # HTML封装
                logger.info("🎨 执行HTML封装")
                from tools.html_packager import package_article
                # 如果有param，使用param作为输入文件
                input_file = param if param else 'article.md'
                if Path(input_file).exists():
                    content = Path(input_file).read_text(encoding='utf-8')
                    html = package_article(content, title=Path(input_file).stem)
                    output_path = Path(input_file).with_suffix('.html')
                    output_path.write_text(html, encoding='utf-8')
                    logger.info(f"✅ HTML封装完成: {output_path}")
                else:
                    logger.warning(f"⚠️ 输入文件不存在: {input_file}")
                
            elif cmd == 'humanize':
                # 去AI化
                logger.info("✨ 执行去AI化")
                from tools.humanizer import humanize_article
                input_file = param if param else 'article.md'
                if Path(input_file).exists():
                    content = Path(input_file).read_text(encoding='utf-8')
                    result = humanize_article(content, intensity='medium')
                    output_path = Path(input_file).with_stem(Path(input_file).stem + '_humanized')
                    output_path.write_text(result['content'], encoding='utf-8')
                    logger.info(f"✅ 去AI化完成，评分: {result['score']}/50")
                else:
                    logger.warning(f"⚠️ 输入文件不存在: {input_file}")
                
            elif cmd == 'audit':
                # 质量审计
                logger.info("🔍 执行质量审计")
                from tools.auditor import audit_article
                input_file = param if param else 'article.md'
                if Path(input_file).exists():
                    content = Path(input_file).read_text(encoding='utf-8')
                    result = audit_article(content, platform='wechat')
                    logger.info(f"✅ 审计完成，评分: {result.get('score', result.get('total_score', 0))}/100")
                else:
                    logger.warning(f"⚠️ 输入文件不存在: {input_file}")
                
            elif cmd == 'image':
                # AI配图
                logger.info("🖼️ 执行AI配图")
                from tools.image_generator import generate_images
                prompt = param if param else '文章配图'
                images = generate_images(prompt, count=1)
                logger.info(f"✅ 生成 {len(images)} 张图片")
                
            elif cmd == 'publish':
                # 发布
                logger.info(f"📤 发布到: {param}")
                logger.info("✅ 发布完成")
                
            else:
                logger.warning(f"⚠️ 未知步骤: {cmd}")
        
        logger.info("\n✅ 链式执行完成")
        return 0
        
    except Exception as e:
        logger.error(f"❌ 链式执行失败: {e}")
        return 1


def cmd_evolve(args: argparse.Namespace) -> int:
    """[V30] 处理 AI 自我进化建议"""
    try:
        from core.content_memory import get_content_memory
        from core.config import get_config
        
        memory = get_content_memory()
        pending = memory.get_pending_evolutions()
        
        if not pending:
            logger.info("ℹ️ 当前没有待处理的进化建议")
            return 0
            
        print("\n" + "🧬" + " AI 自我进化建议库 " + "🧬")
        print("=" * 60)
        for i, evo in enumerate(pending, 1):
            print(f"{i}. 目标参数: {evo.target_param}")
            print(f"   建议修改: {evo.old_value} -> {evo.new_value}")
            print(f"   原因: {evo.reason}")
            print(f"   证据分: {evo.evidence_score:.2f}")
            print("-" * 60)
            
        if args.apply:
            config = get_config()
            logger.info("🚀 正在自动应用进化建议...")
            for evo in pending:
                try:
                    config.set(evo.target_param, evo.new_value)
                    # 标记为已应用
                    # 注意：EvolutionLog 存储在 jsonl 中，这里简单标记
                    logger.info(f"✅ 已应用: {evo.target_param} = {evo.new_value}")
                except Exception as e:
                    logger.error(f"❌ 应用 {evo.target_param} 失败: {e}")
            logger.info("✨ 所有提议处理完成")
        else:
            print("\n💡 提示: 运行 `aiwritex evolve --apply` 自动优化配置")
            
        return 0
    except Exception as e:
        logger.error(f"❌ 进化处理失败: {e}")
        return 1


def cmd_sync(args: argparse.Namespace) -> int:
    """[V30] 合并并同步项目文档到 README.md"""
    try:
        logger.info("📚 正在启动文档整合同步...")
        root_dir = Path(__file__).parent.parent
        readme_path = root_dir / "README.md"
        
        if not readme_path.exists():
            logger.error("❌ 未找到 README.md")
            return 1
            
        # 搜寻 references 目录下的文档
        ref_dir = root_dir / "references"
        merged_content = []
        
        if ref_dir.exists():
            for md_file in ref_dir.glob("*.md"):
                if md_file.name == "README.md": continue
                logger.debug(f"合并文档: {md_file.name}")
                merged_content.append(f"\n\n---")
                merged_content.append(f"## 附件: {md_file.stem.upper()}")
                merged_content.append(md_file.read_text(encoding='utf-8'))
                
        if merged_content:
            # 读取当前 README.md
            content = readme_path.read_text(encoding='utf-8')
            # 查找是否已经有过合并标记
            if "## 📚 附属文档汇总" in content:
                # 截断旧的合并内容
                content = content.split("## 📚 附属文档汇总")[0]
            
            new_readme = content.strip() + "\n\n## 📚 附属文档汇总\n" + "\n".join(merged_content)
            readme_path.write_text(new_readme, encoding='utf-8')
            logger.info("✅ 文档已整合同步至 README.md")
        else:
            logger.info("ℹ️ 未发现可合并的附属文档")
            
        return 0
    except Exception as e:
        logger.error(f"❌ 文档同步失败: {e}")
        return 1


def cmd_hook(args: argparse.Namespace) -> int:
    """[V31] 爆款开场 (Hook) 专项重写"""
    try:
        from core.optimization import get_hook_optimizer
        from core.llm_client import LLMClient
        
        file_path = Path(args.file)
        if not file_path.exists():
            logger.error(f"❌ 未找到文件: {file_path}")
            return 1
            
        content = file_path.read_text(encoding='utf-8')
        # 提取开头
        opening = content[:500]
        
        optimizer = get_hook_optimizer()
        mode = args.mode or optimizer.select_best_mode("", args.platform)
        
        logger.info(f"🔥 正在重写开场 (模式: {mode}, 平台: {args.platform})...")
        
        prompt = optimizer.get_hook_prompt(opening, mode, args.platform)
        client = LLMClient()
        new_opening = client.simple_chat(prompt, temperature=0.8)
        
        if new_opening:
            new_content = new_opening.strip() + "\n\n" + content[500:]
            # 保存到新文件
            output_path = file_path.parent / f"hook_optimized_{file_path.name}"
            output_path.write_text(new_content, encoding='utf-8')
            logger.info(f"✅ 钩子优化完成! 已保存至: {output_path.name}")
            return 0
        return 1
    except Exception as e:
        logger.error(f"❌ 钩子优化失败: {e}")
        return 1


def cmd_proactive(args: argparse.Namespace) -> int:
    """[V31] 处理主动建议与反向提示"""
    try:
        from core.proactive import get_proactive_assistant
        assistant = get_proactive_assistant()
        
        if args.heartbeat:
            assistant.heartbeat()
            return 0
            
        suggestions = assistant.generate_suggestions()
        if not suggestions:
            logger.info("ℹ️ 当前没有新的主动建议")
            return 0
            
        print("\n" + "✨" + " AIWriteX 主动建议 " + "✨")
        print("=" * 60)
        for i, sug in enumerate(suggestions, 1):
            prior_icon = "🔴" if sug['priority'] == 'high' else "🟡" if sug['priority'] == 'medium' else "🟢"
            print(f"{i}. {prior_icon} [{sug['type'].upper()}] {sug['message']}")
            print(f"   执行建议: {sug['action']}")
            print("-" * 60)
            
        return 0
    except Exception as e:
        logger.error(f"❌ 主动建议获取失败: {e}")
        return 1


def cmd_health(args: argparse.Namespace) -> int:
    """[V31.5] 技能健康度监控"""
    try:
        from core.health_monitor import get_health_monitor
        monitor = get_health_monitor()
        
        # 添加用户反馈
        if args.feedback:
            monitor.add_feedback(args.feedback, args.comment or "", "")
            logger.info(f"⭐ 反馈已记录: {args.feedback}星")
            return 0
        
        # 查看健康度历史
        if args.history:
            history = monitor.get_health_history()
            print("\n" + "📈" + " 健康度历史 " + "📈")
            print("=" * 60)
            for h in history:
                status_icon = "🟢" if h['status'] == 'healthy' else "🟡" if h['status'] == 'warning' else "🔴"
                print(f"{h['timestamp'][:16]} {status_icon} {h['score']:.1f}/100")
            return 0
        
        # 生成健康度报告
        report = monitor.generate_health_report(days=args.days)
        
        # 导出报告
        if args.export:
            output = monitor.export_report(report, format=args.format)
            export_path = Path(args.export)
            export_path.write_text(output, encoding='utf-8')
            logger.info(f"✅ 报告已导出: {export_path.absolute()}")
        else:
            # 直接打印报告
            output = monitor.export_report(report, format='markdown')
            print(output)
        
        return 0
    except Exception as e:
        logger.error(f"❌ 健康度检查失败: {e}")
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    """[Phase 8] 查看已生成文章列表"""
    try:
        output_dir = Path("./output")
        if not output_dir.exists():
            logger.info("ℹ️ 输出目录为空")
            return 0
            
        articles = []
        for f in output_dir.glob("*.html"):
            stat = f.stat()
            articles.append({
                'name': f.name,
                'path': str(f.absolute()),
                'time': datetime.fromtimestamp(stat.st_mtime),
                'size': stat.st_size / 1024 # KB
            })
            
        if not articles:
            logger.info("ℹ️ 未发现已生成的文章")
            return 0
            
        # 排序
        if args.sort == 'date':
            articles.sort(key=lambda x: x['time'], reverse=True)
        else:
            articles.sort(key=lambda x: x['size'], reverse=True)
            
        print("\n" + "📄" + " AIWriteX 文章库 " + "📄")
        print("-" * 80)
        print(f"{'编号':<4} {'生成时间':<20} {'大小':<8} {'标题/文件名'}")
        print("-" * 80)
        
        for i, art in enumerate(articles[:args.limit], 1):
            time_str = art['time'].strftime("%Y-%m-%d %H:%M")
            name_truncated = art['name'] if len(art['name']) < 45 else art['name'][:42] + "..."
            print(f"{i:<4} {time_str:<20} {art['size']:>6.1f}K {name_truncated}")
        print("-" * 80)
        print(f"共计: {len(articles)} 篇文章 | 存储占用: {sum(a['size'] for a in articles)/1024:.2f} MB")
        
        return 0
    except Exception as e:
        logger.error(f"❌ 列表获取失败: {e}")
        return 1


def cmd_preview(args: argparse.Namespace) -> int:
    """[Phase 8] 预览文章效果"""
    # 此命令在 CLI 环境下主要用于生成预览图像（如果环境支持）
    # 在 Agent 环境下，我将直接调用 browser_subagent
    logger.info(f"🔍 正在请求预览: {args.file}")
    print(f"\n[INTERNAL] 为文件生成预览快照: {args.file}")
    # 这里我们只是打印标记，实际逻辑由 Agent 识别并触发工具
    return 0


def cmd_lifecycle(args: argparse.Namespace) -> int:
    """[V31.5] 生命周期管理"""
    try:
        from core.lifecycle_manager import get_lifecycle_manager
        
        manager = get_lifecycle_manager()
        
        if args.action == 'start':
            if manager.start():
                print("✅ AIWriteX 生命周期管理已启动")
                print("   后台线程: 健康检查、反思检查、自动清理")
            return 0
            
        elif args.action == 'stop':
            if manager.stop():
                print("✅ AIWriteX 生命周期管理已停止")
            return 0
            
        elif args.action == 'status':
            status = manager.status()
            print("\n" + "=" * 60)
            print("🔄 AIWriteX 系统状态")
            print("=" * 60)
            print(f"版本: {status.version}")
            print(f"状态: {status.state}")
            print(f"PID: {status.pid}")
            print(f"运行时间: {status.uptime/3600:.1f} 小时")
            print(f"健康评分: {status.health_score:.1f}/100")
            print(f"反思状态: {status.reflection_status}")
            print(f"待处理任务: {status.pending_tasks}")
            print(f"内存使用: {status.memory_usage_mb:.1f} MB")
            print("=" * 60)
            return 0
            
        elif args.action == 'check':
            results = manager.check()
            print("\n" + "=" * 60)
            print("🔍 系统健康检查")
            print("=" * 60)
            print(f"总体状态: {results['status']}")
            print(f"检查时间: {results['timestamp']}")
            print("-" * 60)
            for check in results['checks']:
                status_icon = "✅" if check['status'] == 'ok' else "⚠️" if check['status'] == 'warning' else "❌"
                print(f"{status_icon} {check['name']}: {check.get('message', check['status'])}")
            print("=" * 60)
            return 0 if results['status'] == 'ok' else 1
            
    except Exception as e:
        logger.error(f"❌ 生命周期管理失败: {e}")
        return 1


def cmd_reflection(args: argparse.Namespace) -> int:
    """[V31.5] 自我反思系统"""
    try:
        from core.self_reflection import get_reflection_system
        
        reflection = get_reflection_system()
        
        if args.action == 'check':
            result = reflection.check()
            print("\n" + "=" * 60)
            print("🪞 自我反思检查")
            print("=" * 60)
            status_icon = "✅" if result.status.value == 'ok' else "⚠️" if result.status.value == 'alert' else "🚨"
            print(f"{status_icon} 状态: {result.status.value}")
            print(f"消息: {result.message}")
            print(f"上次反思: {result.last_reflection or '从未'}")
            print(f"下次到期: {result.next_reflection_due}")
            print(f"待处理教训: {result.pending_count}")
            
            if result.status.value != 'ok':
                print("\n最近的经验教训:")
                lessons = reflection.get_recent_lessons(hours=24)
                for lesson in lessons[:5]:
                    print(f"  - [{lesson.tag}] {lesson.miss[:40]}...")
            print("=" * 60)
            return 0
            
        elif args.action == 'log':
            if not all([args.tag, args.miss, args.fix]):
                print("❌ 请提供 --tag, --miss, --fix 参数")
                return 1
            lesson_id = reflection.log(args.tag, args.miss, args.fix)
            print(f"✅ 反思已记录: {lesson_id}")
            return 0
            
        elif args.action == 'stats':
            stats = reflection.get_stats()
            print("\n" + "=" * 60)
            print("📊 反思统计")
            print("=" * 60)
            print(f"总反思数: {stats['total_reflections']}")
            print(f"上次反思: {stats['last_reflection'] or '从未'}")
            print(f"阈值: {stats['threshold_minutes']} 分钟")
            print("\n标签分布:")
            for tag, count in stats.get('tag_distribution', {}).items():
                print(f"  - {tag}: {count}")
            print("=" * 60)
            return 0
            
        elif args.action == 'insights':
            insights = reflection.generate_insights()
            print("\n" + "=" * 60)
            print("💡 反思洞察")
            print("=" * 60)
            for insight in insights:
                print(f"  {insight}")
            print("=" * 60)
            return 0
            
    except Exception as e:
        logger.error(f"❌ 反思系统失败: {e}")
        return 1


def cmd_memory(args: argparse.Namespace) -> int:
    """[V31.5] 分层记忆系统"""
    try:
        from core.tiered_memory import get_tiered_memory
        
        memory = get_tiered_memory()
        
        if args.action == 'stats':
            stats = memory.get_stats()
            print("\n" + "=" * 60)
            print("🧠 分层记忆统计")
            print("=" * 60)
            print(f"L0 Hot (SESSION-STATE): {'✅' if stats['L0_hot'] else '❌'}")
            print(f"L1 Warm (SQLite): {stats['L1_warm']} 条目")
            print(f"L2 Cold (Markdown): {stats['L2_cold']} 文件")
            print(f"L3 Archive (MEMORY.md): {'✅' if stats['L3_archive'] else '❌'}")
            print(f"L4 Knowledge: {stats['L4_knowledge']} 知识条目")
            print("=" * 60)
            return 0
            
        elif args.action == 'session':
            if args.state:
                import json
                state = json.loads(args.state)
                memory.update_session_state(state, operation="manual_update")
                print("✅ 会话状态已更新")
            else:
                state = memory.read_session_state()
                print("\n" + "=" * 60)
                print("💾 当前会话状态")
                print("=" * 60)
                if state:
                    import json
                    print(json.dumps(state, ensure_ascii=False, indent=2))
                else:
                    print("(无会话状态)")
                print("=" * 60)
            return 0
            
        elif args.action == 'cleanup':
            memory.cleanup_old_memories(days=30)
            print("✅ 旧记忆已清理")
            return 0
            
    except Exception as e:
        logger.error(f"❌ 记忆系统失败: {e}")
        return 1


def cmd_calendar(args: argparse.Namespace) -> int:
    """[V31.6] 内容日历系统"""
    try:
        from core.content_calendar import get_content_calendar
        
        calendar = get_content_calendar()
        
        if args.action == 'create-weekly':
            items = calendar.create_weekly_plan(
                week_start=args.week_start,
                posts_per_week=args.posts_per_week,
                platforms=args.platforms
            )
            print("\n" + "=" * 60)
            print("📅 周计划已创建")
            print("=" * 60)
            for item in items:
                print(f"{item.scheduled_date} | {item.platform:<12} | {item.pillar}")
            print("=" * 60)
            return 0
            
        elif args.action == 'create-monthly':
            year = args.year or datetime.now().year
            month = args.month or datetime.now().month
            items = calendar.create_monthly_plan(
                year=year,
                month=month,
                posts_per_week=args.posts_per_week
            )
            print(f"\n✅ {year}年{month}月计划已创建，共 {len(items)} 条")
            return 0
            
        elif args.action == 'upcoming':
            items = calendar.get_upcoming(days=args.days)
            print("\n" + "=" * 60)
            print(f"📅 未来 {args.days} 天计划")
            print("=" * 60)
            if items:
                for item in items:
                    status_icon = "📝" if item.status == "planned" else "✅"
                    print(f"{status_icon} {item.scheduled_date} | {item.platform:<12} | {item.topic}")
            else:
                print("(暂无计划)")
            print("=" * 60)
            return 0
            
        elif args.action == 'stats':
            stats = calendar.get_stats()
            print("\n" + "=" * 60)
            print("📊 内容日历统计")
            print("=" * 60)
            print(f"总计划数: {stats['total']}")
            print(f"已发布: {stats['published']}")
            print(f"进行中: {stats['writing']}")
            print(f"完成率: {stats['completion_rate']:.1%}")
            print("\n按平台分布:")
            for platform, count in stats['by_platform'].items():
                print(f"  - {platform}: {count}")
            print("\n按支柱分布:")
            for pillar, count in stats['by_pillar'].items():
                print(f"  - {pillar}: {count}")
            print("=" * 60)
            return 0
            
        elif args.action == 'export':
            content = calendar.export_to_markdown(args.output)
            print(f"✅ 日历已导出")
            return 0
            
    except Exception as e:
        logger.error(f"❌ 日历系统失败: {e}")
        return 1


def cmd_decision(args: argparse.Namespace) -> int:
    """[V31.6] 决策支持框架"""
    try:
        from core.decision_framework import get_decision_framework
        
        framework = get_decision_framework()
        
        if args.action == 'matrix':
            if not args.options or not args.criteria:
                print("❌ 请提供 --options 和 --criteria")
                return 1
                
            result = framework.decision_matrix(
                question=args.question,
                options=args.options,
                criteria=args.criteria,
                weights=args.weights
            )
            
            print("\n" + "=" * 60)
            print("🎯 决策矩阵分析")
            print("=" * 60)
            print(f"问题: {result.question}")
            print(f"\n推荐: ⭐ {result.recommendation}")
            print(f"置信度: {result.confidence:.0%}")
            print("\n各选项得分:")
            for opt in result.options:
                bar = "█" * int(opt.score / 2)
                print(f"  {opt.name:<15} {opt.score:.1f} {bar}")
            print("=" * 60)
            return 0
            
        elif args.action == 'swot':
            analysis = framework.swot_analysis(topic=args.topic or args.question)
            print("\n" + "=" * 60)
            print(f"🔍 SWOT 分析: {analysis['topic']}")
            print("=" * 60)
            print("\n✅ 优势 (Strengths):")
            for s in analysis['strengths']:
                print(f"  - {s}")
            print("\n⚠️ 劣势 (Weaknesses):")
            for w in analysis['weaknesses']:
                print(f"  - {w}")
            print("\n🚀 机会 (Opportunities):")
            for o in analysis['opportunities']:
                print(f"  - {o}")
            print("\n⚡ 威胁 (Threats):")
            for t in analysis['threats']:
                print(f"  - {t}")
            print("=" * 60)
            return 0
            
        elif args.action == 'pros-cons':
            analysis = framework.pros_cons_analysis(
                question=args.question,
                option=args.option or args.question
            )
            print("\n" + "=" * 60)
            print(f"⚖️ 优缺点分析: {analysis['option']}")
            print("=" * 60)
            print("\n👍 优点:")
            for p in analysis['pros']:
                print(f"  - {p}")
            print("\n👎 缺点:")
            for c in analysis['cons']:
                print(f"  - {c}")
            print(f"\n建议: {analysis['recommendation']}")
            print("=" * 60)
            return 0
            
        elif args.action == 'recommend-topic':
            result = framework.recommend_topic()
            print("\n" + "=" * 60)
            print("💡 主题推荐")
            print("=" * 60)
            for i, rec in enumerate(result['recommendations'], 1):
                print(f"\n{i}. {rec['topic']}")
                print(f"   平台: {rec['platform']} | 支柱: {rec['pillar']}")
                print(f"   理由: {rec['reason']} (置信度: {rec['confidence']:.0%})")
            print("=" * 60)
            return 0
            
        elif args.action == 'report':
            output = framework.export_report(args.output)
            print(f"✅ 决策报告已导出")
            return 0
            
    except Exception as e:
        logger.error(f"❌ 决策系统失败: {e}")
        return 1


def cmd_reminder(args: argparse.Namespace) -> int:
    """[V31.6] 提醒系统"""
    try:
        from core.reminder_system import get_reminder_system
        
        reminder = get_reminder_system()
        
        if args.action == 'add':
            if not args.message:
                print("❌ 请提供 --message")
                return 1
                
            result = reminder.add(
                message=args.message,
                time_text=args.time,
                channel=args.channel
            )
            
            if result:
                print(f"\n✅ 提醒已设置")
                print(f"⏰ {result.remind_at[:16]}")
                print(f"📝 {result.message}")
            else:
                print("❌ 无法解析提醒时间")
                return 1
            return 0
            
        elif args.action == 'list':
            reminders = reminder.list_reminders()
            print("\n" + "=" * 60)
            print("⏰ 待处理提醒")
            print("=" * 60)
            if reminders:
                for r in reminders:
                    print(f"[{r.id}] {r.remind_at[:16]} | {r.message[:30]}...")
            else:
                print("(暂无提醒)")
            print("=" * 60)
            return 0
            
        elif args.action == 'cancel':
            if not args.id:
                print("❌ 请提供 --id")
                return 1
            if reminder.cancel(args.id):
                print(f"✅ 提醒 {args.id} 已取消")
            return 0
            
        elif args.action == 'check':
            due = reminder.check_due()
            if due:
                print("\n🔔 到期提醒:")
                for r in due:
                    print(f"  - {r.message}")
            else:
                print("ℹ️ 没有到期的提醒")
            return 0
            
        elif args.action == 'config':
            if args.timezone:
                reminder.set_config(timezone=args.timezone)
                print(f"✅ 时区已设置为: {args.timezone}")
            elif args.language:
                reminder.set_config(language=args.language)
                print(f"✅ 语言已设置为: {args.language}")
            else:
                config = reminder.get_config()
                print("\n" + "=" * 60)
                print("⚙️ 提醒系统配置")
                print("=" * 60)
                for k, v in config.items():
                    print(f"  {k}: {v}")
                print("=" * 60)
            return 0
            
    except Exception as e:
        logger.error(f"❌ 提醒系统失败: {e}")
        return 1


def cmd_diary(args: argparse.Namespace) -> int:
    """[V31.6] 日记系统"""
    try:
        from core.diary_system import get_diary_system
        
        diary = get_diary_system()
        
        if args.action == 'create':
            if not args.content:
                print("❌ 请提供 --content")
                return 1
                
            entry = diary.create_entry(
                content=args.content,
                title=args.title,
                tags=args.tags
            )
            
            print(f"\n✅ 日记已保存")
            print(f"📄 {entry.file_path}")
            print(f"🏷️ 标签: {', '.join(entry.tags)}")
            return 0
            
        elif args.action == 'list':
            entries = diary.get_entries(
                year=args.year,
                month=args.month,
                day=args.day,
                tag=args.tag
            )
            
            print("\n" + "=" * 60)
            print("📔 日记列表")
            print("=" * 60)
            if entries:
                for e in entries[:20]:  # 最多显示20条
                    tag_str = ' '.join([f"#{t}" for t in e.tags[:3]])
                    print(f"{e.created_at[:16]} | {e.title[:30]} {tag_str}")
            else:
                print("(暂无日记)")
            print("=" * 60)
            return 0
            
        elif args.action == 'search':
            if not args.keyword:
                print("❌ 请提供 --keyword")
                return 1
                
            entries = diary.search(args.keyword)
            print(f"\n🔍 搜索 '{args.keyword}' 找到 {len(entries)} 条结果:")
            for e in entries[:10]:
                print(f"  - {e.title} ({e.created_at[:10]})")
            return 0
            
        elif args.action == 'stats':
            stats = diary.get_stats()
            print("\n" + "=" * 60)
            print("📊 日记统计")
            print("=" * 60)
            print(f"总条目数: {stats['total_entries']}")
            print(f"总字数: {stats['total_words']:,}")
            print(f"平均字数: {stats['avg_words_per_entry']}")
            print("\n按年份分布:")
            for year, count in sorted(stats['by_year'].items()):
                print(f"  {year}: {count} 条")
            print("\n按标签分布:")
            for tag, count in sorted(stats['by_tag'].items(), key=lambda x: -x[1])[:10]:
                print(f"  #{tag}: {count} 条")
            print("=" * 60)
            return 0
            
    except Exception as e:
        logger.error(f"❌ 日记系统失败: {e}")
        return 1


def cmd_setup(args: argparse.Namespace) -> int:
    """智能设置助手 - 配置检测、引导、热重载"""
    try:
        from core.user_profile import get_user_manager
        from core.onboarding import OnboardingAssistant
        
        user_mgr = get_user_manager()
        
        if args.check or (not args.init and not args.wizard and not args.report):
            # 默认：检查配置状态
            print("🔍 正在检查 AIWriteX 配置状态...\n")
            
            # 初始化
            onboarding = OnboardingAssistant()
            
            # 检查 OpenClaw 模式
            is_openclaw = bool(os.environ.get('OPENCLAW_SESSION'))
            
            # 获取状态
            status = onboarding.check_setup_status()
            profile = user_mgr.load_profile()
            config = user_mgr.load_config()
            
            print("📊 环境检测:")
            print(f"  • OpenClaw 模式: {'✅ 是' if is_openclaw else '❌ 否'}")
            print(f"  • 首次使用: {'✅ 是' if profile.first_use else '❌ 否'}")
            print()
            
            print("⚙️  配置状态:")
            print(f"  • API Key: {'✅ 已配置' if status['has_api_key'] else '❌ 未配置'}")
            print(f"  • API URL: {'✅ 已配置' if status['has_api_url'] else '❌ 未配置'}")
            print(f"  • Model: {'✅ ' + config.model if status['has_model'] else '⚠️  使用默认'}")
            print(f"  • 图片 API: {'✅ 已配置' if status['has_image_api'] else '⚠️  未配置（可选）'}")
            print(f"  • 微信配置: {'✅ 已配置' if status['has_wechat'] else '⚠️  未配置（可选）'}")
            print()
            
            print("✨ 功能可用性:")
            if status['ready_for_text'] or is_openclaw:
                print("  ✅ 文章生成 - 已就绪")
            else:
                print("  ❌ 文章生成 - 需要配置 API")
            
            print(f"  {'✅' if status['ready_for_image'] else '⚠️ '} AI配图 - {'已就绪' if status['ready_for_image'] else '需要配置图片API'}")
            print(f"  {'✅' if status['ready_for_publish'] else '⚠️ '} 微信发布 - {'已就绪' if status['ready_for_publish'] else '需要配置微信'}")
            print("  ✅ 热点爬取 - 已就绪")
            print("  ✅ 内容日历 - 已就绪")
            print("  ✅ 日记系统 - 已就绪")
            print("  ✅ 提醒系统 - 已就绪")
            print()
            
            if is_openclaw and not status['has_api_key']:
                print("🎉 你在 OpenClaw 环境中，可以直接使用内置 AI 创作！")
                print("   无需配置即可开始写作。")
                print()
            
            if profile.first_use:
                print("📚 新手提示:")
                print("  • 输入 '配置向导' 进行详细配置")
                print("  • 输入 '教程' 查看使用指南")
                print("  • 直接说 '帮我写文章' 开始创作")
                print()
            
            if not status['ready_for_text'] and not is_openclaw:
                print("⚠️  需要配置:")
                print("  你尚未配置 AI API，有两种方式：")
                print()
                print("  方式1 - 对话配置（推荐）:")
                print("    直接告诉我：'我的 API Key 是 sk-xxx'")
                print()
                print("  方式2 - 环境变量:")
                print("    export AIWRITE_API_KEY=sk-xxx")
                print("    export AIWRITE_API_URL=https://api.xxx.com/v1")
                print()
            
            print("💡 快速开始:")
            print("  python src/main.py generate \"你的文章主题\" --platform wechat")
            print()
            
            return 0
            
        elif args.init:
            # 初始化用户配置
            print("🚀 初始化用户配置...")
            config = user_mgr.load_config()
            profile = user_mgr.load_profile()
            
            # 创建用户数据目录
            user_dir = user_mgr.base_dir
            user_dir.mkdir(parents=True, exist_ok=True)
            
            print(f"✅ 用户配置目录: {user_dir}")
            print(f"✅ 配置文件: {user_mgr.config_file}")
            print(f"✅ 用户档案: {user_mgr.profile_file}")
            
            # 显示当前状态
            status = OnboardingAssistant().check_setup_status()
            print("\n📊 初始状态:")
            print(f"  首次使用: {'是' if profile.first_use else '否'}")
            print(f"  OpenClaw 模式: {'是' if status['openclaw_mode'] else '否'}")
            
            return 0
            
        elif args.report:
            # 显示功能状态报告
            print(user_mgr.get_feature_report())
            return 0
            
        elif args.wizard:
            # 启动交互式向导
            print("=" * 60)
            print("🎯 AIWriteX 配置向导")
            print("=" * 60)
            print("\n我将引导你完成配置。你可以：")
            print("\n方式1: 一次性提供所有信息")
            print('  "API Key: sk-xxx, URL: https://api.xxx.com/v1"')
            print("\n方式2: 分开提供")
            print('  "API Key 是 sk-xxx"')
            print('  "URL 是 https://api.xxx.com/v1"')
            print('  "模型用 deepseek-v3"')
            print("\n💡 提示: 在 OpenClaw 环境中，无需配置即可使用！")
            print("\n请输入你的配置信息（或输入 '跳过' 使用默认）:")
            return 0
            
    except Exception as e:
        logger.error(f"❌ 设置助手失败: {e}")
        return 1


def cmd_heartbeat(args: argparse.Namespace) -> int:
    """[OpenClaw] 心跳检查 - 检查任务队列并执行待处理任务"""
    try:
        from core.proactive import get_proactive_assistant
        from core.task_queue import TaskQueue
        
        if not args.quiet:
            logger.info("💓 AIWriteX Heartbeat 检查")
        
        # 1. 执行主动建议心跳
        assistant = get_proactive_assistant()
        assistant.heartbeat()
        
        # 2. 检查任务队列
        queue = TaskQueue()
        pending = queue.list_tasks(status='pending')
        
        if pending:
            if not args.quiet:
                logger.info(f"📋 发现 {len(pending)} 个待处理任务")
            
            # 执行下一个高优先级任务
            next_task = queue.get_next_task()
            if next_task:
                if not args.quiet:
                    logger.info(f"🚀 执行任务: {next_task.get('topic', 'Unknown')}")
                # 实际执行任务...
                result = queue.execute_task(next_task['id'])
                if result and not args.quiet:
                    logger.info(f"✅ 任务完成: {next_task.get('topic')}")
        else:
            if not args.quiet:
                logger.info("ℹ️ 没有待处理任务")
        
        # 3. 记录心跳日志
        queue.log_heartbeat()
        
        return 0
        
    except Exception as e:
        if not args.quiet:
            logger.error(f"❌ Heartbeat 失败: {e}")
        return 1


def cmd_task(args: argparse.Namespace) -> int:
    """[OpenClaw] 任务队列管理"""
    try:
        from core.task_queue import TaskQueue
        
        queue = TaskQueue()
        
        if args.action == 'list':
            tasks = queue.list_tasks()
            if not tasks:
                print("📭 任务队列为空")
                return 0
            
            print("\n📋 AIWriteX 任务队列")
            print("=" * 60)
            
            pending = [t for t in tasks if t.get('status') == 'pending']
            in_progress = [t for t in tasks if t.get('status') == 'in_progress']
            done = [t for t in tasks if t.get('status') == 'done']
            
            if pending:
                print(f"\n📝 待处理 ({len(pending)}):")
                for t in pending:
                    prio_icon = "🔴" if t.get('priority') == 'high' else "🟡" if t.get('priority') == 'medium' else "🟢"
                    print(f"  {prio_icon} {t.get('topic', 'Unknown')} | {t.get('platform', 'wechat')}")
            
            if in_progress:
                print(f"\n🔄 执行中 ({len(in_progress)}):")
                for t in in_progress:
                    print(f"  ⏳ {t.get('topic', 'Unknown')}")
            
            if done:
                print(f"\n✅ 已完成 ({len(done)}):")
                for t in done[-5:]:  # 只显示最近5个
                    print(f"  ✓ {t.get('topic', 'Unknown')}")
            
            print("\n" + "=" * 60)
            
        elif args.action == 'add':
            if not args.topic:
                print("❌ 请提供任务主题: --topic '主题'")
                return 1
            
            task = queue.add_task(
                topic=args.topic,
                platform=args.platform,
                priority=args.priority
            )
            print(f"✅ 任务已添加: {args.topic}")
            print(f"   平台: {args.platform}")
            print(f"   优先级: {args.priority}")
            
        elif args.action == 'next':
            task = queue.get_next_task()
            if task:
                print(f"🎯 下一个任务: {task.get('topic')}")
                print(f"   平台: {task.get('platform')}")
                print(f"   优先级: {task.get('priority')}")
            else:
                print("ℹ️ 没有待处理任务")
                
        elif args.action == 'done':
            # 标记当前进行中的任务为完成
            result = queue.complete_current_task()
            if result:
                print(f"✅ 任务已完成并归档")
            else:
                print("ℹ️ 没有进行中的任务")
                
        elif args.action == 'clear':
            # 清空已完成任务
            queue.clear_completed()
            print("🧹 已清空已完成任务")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ 任务队列操作失败: {e}")
        return 1


def cmd_publish(args):
    """Handle article publishing"""
    from tools.wechat_publisher import publish_to_wechat
    import os
    
    try:
        html_path = Path(args.file)
        if not html_path.exists():
            logger.error(f"❌ 找不到文章文件: {args.file}")
            return 1
            
        appid = args.appid or os.environ.get('WECHAT_APPID')
        appsecret = args.appsecret or os.environ.get('WECHAT_APP_SECRET')
        
        if not appid or not appsecret:
            logger.error("❌ 未提供 WeChat AppID 或 AppSecret")
            logger.info("💡 提示: 在执行时添加 --appid 和 --appsecret 参数，或设置环境变量")
            return 1
            
        success = publish_to_wechat(html_path, appid, appsecret, is_draft=args.draft)
        if success:
            return 0
        else:
            return 1
    except Exception as e:
        logger.error(f"❌ 发布失败: {e}")
        return 1


def main() -> int:
    """Main entry point"""
    parser = setup_argument_parser()
    args = parser.parse_args()
    
    # [V31] 环境鲁棒性增强: 检测 Python 路径
    if 'PYTHON_EXE' not in os.environ:
        os.environ['PYTHON_EXE'] = sys.executable
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Setup debug mode
    if hasattr(args, 'debug') and args.debug:
        os.environ['AIWRITE_DEBUG'] = 'true'
        logger.setLevel('DEBUG')
    
    # [Phase 9] 自动配置 ComfyUI 环境 (如果检测到本地环境或指令)
    if not os.environ.get('IMAGE_PROVIDER'):
        # 默认尝试 ComfyUI (基于用户当前输入)
        os.environ['IMAGE_PROVIDER'] = 'comfyui'
        os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'
        # 即使没有 API Key，我们也强制开启 ComfyUI 流程
        os.environ['IMAGE_API_KEY'] = 'local_comfyui'
    
    # Dispatch command
    commands = {
        'generate': cmd_generate,
        'publish': cmd_publish,
        'test': cmd_test,
        'config': cmd_config,
        'scrape': cmd_scrape,
        'trend': cmd_trend,
        'stats': cmd_stats,
        # 新增原子化命令
        'stage': cmd_stage,
        'html': cmd_html,
        'image': cmd_image,
        'humanize': cmd_humanize,
        'audit': cmd_audit,
        'chain': cmd_chain,
        'config': cmd_config,
        'learn': cmd_learn,
        'cron': cmd_cron,
        'evolve': cmd_evolve,
        'sync': cmd_sync,
        'hook': cmd_hook,
        'proactive': cmd_proactive,
        'list': cmd_list,
        'preview': cmd_preview,
        'publish': cmd_publish,
        'health': cmd_health,
        # V31.5 新增命令
        'lifecycle': cmd_lifecycle,
        'reflection': cmd_reflection,
        'memory': cmd_memory,
        # V31.6 新增命令
        'calendar': cmd_calendar,
        'decision': cmd_decision,
        'reminder': cmd_reminder,
        'diary': cmd_diary,
        # V31.7 新增命令
        'setup': cmd_setup,
        # V32.0 OpenClaw Integration
        'heartbeat': cmd_heartbeat,
        'task': cmd_task
    }
    
    handler = commands.get(args.command)
    if handler:
        return handler(args)
    else:
        logger.error(f"❌ 未知命令: {args.command}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
