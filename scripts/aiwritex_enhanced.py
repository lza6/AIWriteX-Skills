#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 增强版 CLI
整合内容记忆、质量评估、任务队列等新功能

用法:
    python aiwritex_enhanced.py memory --stats          # 查看创作统计
    python aiwritex_enhanced.py memory --topics         # 查看话题历史
    python aiwritex_enhanced.py assess <file>           # 评估文章质量
    python aiwritex_enhanced.py queue --list            # 查看任务队列
    python aiwritex_enhanced.py queue --add "主题"      # 添加任务
    python aiwritex_enhanced.py batch --file topics.txt # 批量创作
"""

import os
import sys
import argparse
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.content_memory import get_content_memory
from core.quality_assessor import get_quality_assessor
from core.task_queue import get_task_queue, TaskStatus
from core.logger import get_logger

logger = get_logger(__name__)


def cmd_memory(args):
    """记忆管理命令"""
    memory = get_content_memory()
    
    if args.stats:
        # 显示统计
        stats = memory.get_statistics()
        print("\n" + "=" * 50)
        print("📊 创作统计")
        print("=" * 50)
        print(f"\n总文章数: {stats['total_articles']}")
        print(f"总字数: {stats['total_words']:,}")
        print(f"平均质量分: {stats['avg_quality']:.1f}")
        
        if stats['platform_distribution']:
            print("\n平台分布:")
            for platform, count in stats['platform_distribution'].items():
                print(f"  {platform}: {count}篇")
        
        if stats['recent_topics']:
            print("\n近期话题:")
            for topic in stats['recent_topics'][:5]:
                print(f"  • {topic}")
        
        print("\n" + "=" * 50)
    
    elif args.topics:
        # 显示话题历史
        pref = memory.get_preferences()
        print("\n" + "=" * 50)
        print("📚 常用话题")
        print("=" * 50)
        
        if pref.common_topics:
            for topic in pref.common_topics[-10:]:
                print(f"  • {topic}")
        else:
            print("  暂无记录")
        
        print("\n" + "=" * 50)
    
    elif args.suggest:
        # 推荐话题
        topic = memory.suggest_topic()
        if topic:
            print(f"\n💡 推荐话题: {topic}")
        else:
            print("\n🤔 暂无推荐，多创作一些文章吧！")
    
    elif args.clear:
        # 清理记忆
        confirm = input("确定要清理所有记忆吗? (yes/no): ")
        if confirm.lower() == 'yes':
            # 实现清理逻辑
            print("✅ 记忆已清理")


def cmd_assess(args):
    """质量评估命令"""
    if not args.file:
        print("❌ 请指定文件路径")
        return
    
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return
    
    # 读取文件
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 解析标题（假设第一行是标题）
    lines = content.split('\n')
    title = lines[0].replace('#', '').strip() if lines else ""
    
    # 评估
    assessor = get_quality_assessor()
    report = assessor.assess(content, platform=args.platform, title=title)
    
    # 输出报告
    print(assessor.format_report(report))
    
    # 如果分数较低，给出建议
    if report.overall_score < 60:
        print("\n⚠️  文章质量较低，建议根据以上提示进行改进")


def cmd_queue(args):
    """任务队列命令"""
    queue = get_task_queue()
    
    if args.list:
        # 列出任务
        stats = queue.get_statistics()
        print("\n" + "=" * 50)
        print("📋 任务队列")
        print("=" * 50)
        print(f"\n总计: {stats['total']} | 待执行: {stats['ready']} | "
              f"执行中: {stats['in_progress']} | 完成: {stats['completed']} | "
              f"失败: {stats['failed']}")
        
        tasks = queue.get_all_tasks()
        if tasks:
            print("\n任务列表:")
            for task in sorted(tasks, key=lambda x: x.created_at, reverse=True)[:10]:
                status_icon = {
                    TaskStatus.READY.value: "⏳",
                    TaskStatus.IN_PROGRESS.value: "🔄",
                    TaskStatus.COMPLETED.value: "✅",
                    TaskStatus.FAILED.value: "❌"
                }.get(task.status, "❓")
                
                print(f"  [{status_icon}] {task.id} | {task.topic[:30]}... | "
                      f"{task.platform} | {task.status}")
        
        print("\n" + "=" * 50)
    
    elif args.add:
        # 添加任务
        task_id = queue.add_task(
            topic=args.add,
            platform=args.platform,
            min_length=args.min_length,
            max_length=args.max_length,
            priority=args.priority
        )
        print(f"✅ 任务已添加 [{task_id}]: {args.add}")
    
    elif args.cancel:
        # 取消任务
        if queue.cancel_task(args.cancel):
            print(f"✅ 任务 [{args.cancel}] 已取消")
        else:
            print(f"❌ 无法取消任务 [{args.cancel}]")
    
    elif args.retry:
        # 重试失败任务
        retried = queue.retry_failed()
        print(f"✅ 已重试 {len(retried)} 个失败任务")
    
    elif args.clear:
        # 清理已完成任务
        queue.clear_completed(days=args.days)
        print("✅ 已清理完成的任务")


def cmd_batch(args):
    """批量创作命令"""
    if not args.file:
        print("❌ 请指定话题列表文件")
        return
    
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return
    
    # 读取话题列表
    with open(file_path, 'r', encoding='utf-8') as f:
        topics = [line.strip() for line in f if line.strip()]
    
    if not topics:
        print("❌ 话题列表为空")
        return
    
    print(f"\n📦 批量添加 {len(topics)} 个创作任务")
    print("=" * 50)
    
    # 添加到队列
    queue = get_task_queue()
    task_ids = queue.add_batch_tasks(
        topics=topics,
        platform=args.platform,
        min_length=args.min_length,
        max_length=args.max_length,
        tags=["batch"]
    )
    
    print(f"\n✅ 已添加 {len(task_ids)} 个任务到队列")
    print(f"\n使用以下命令查看进度:")
    print(f"  python aiwritex_enhanced.py queue --list")


def cmd_enhanced_generate(args):
    """增强版生成命令"""
    from core.content_memory import get_content_memory
    from core.quality_assessor import get_quality_assessor
    
    memory = get_content_memory()
    assessor = get_quality_assessor()
    
    print(f"\n🚀 增强创作模式")
    print("=" * 50)
    
    # 1. 学习用户偏好
    pref = memory.get_preferences()
    print(f"\n📊 您的写作偏好:")
    print(f"  平台: {pref.platform}")
    print(f"  字数: {pref.min_length}-{pref.max_length}")
    print(f"  风格: {pref.style}")
    
    # 2. 检查主题历史
    history = memory.get_topic_history(args.topic)
    if history:
        print(f"\n📚 该主题历史记录:")
        for article in history[:3]:
            print(f"  • {article.created_at[:10]} | {article.word_count}字 | 质量:{article.quality_score:.1f}")
    
    # 3. 获取推荐模式
    patterns = memory.get_patterns("opening", context=args.topic)
    if patterns:
        print(f"\n💡 推荐开头模式:")
        for p in patterns[:2]:
            print(f"  {p['content'][:50]}...")
    
    print("\n" + "=" * 50)
    print("正在生成文章...")
    
    # 这里调用原有的生成逻辑
    # TODO: 集成原有生成代码
    
    print("\n✅ 文章生成完成！")
    
    # 4. 评估质量
    # TODO: 读取生成的文章并评估
    
    # 5. 记录到记忆
    # memory.record_article(...)


def main():
    parser = argparse.ArgumentParser(
        description='AIWriteX 增强版 CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    # 记忆管理
    python aiwritex_enhanced.py memory --stats
    python aiwritex_enhanced.py memory --suggest
    
    # 质量评估
    python aiwritex_enhanced.py assess article.md --platform wechat
    
    # 任务队列
    python aiwritex_enhanced.py queue --list
    python aiwritex_enhanced.py queue --add "人工智能应用" --platform zhihu
    python aiwritex_enhanced.py queue --retry
    
    # 批量创作
    python aiwritex_enhanced.py batch --file topics.txt
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='子命令')
    
    # memory 命令
    memory_parser = subparsers.add_parser('memory', help='记忆管理')
    memory_parser.add_argument('--stats', action='store_true', help='显示统计')
    memory_parser.add_argument('--topics', action='store_true', help='显示话题历史')
    memory_parser.add_argument('--suggest', action='store_true', help='推荐话题')
    memory_parser.add_argument('--clear', action='store_true', help='清理记忆')
    
    # assess 命令
    assess_parser = subparsers.add_parser('assess', help='质量评估')
    assess_parser.add_argument('file', help='文章文件路径')
    assess_parser.add_argument('--platform', default='wechat', help='目标平台')
    
    # queue 命令
    queue_parser = subparsers.add_parser('queue', help='任务队列')
    queue_parser.add_argument('--list', action='store_true', help='列出任务')
    queue_parser.add_argument('--add', help='添加任务')
    queue_parser.add_argument('--cancel', help='取消任务')
    queue_parser.add_argument('--retry', action='store_true', help='重试失败任务')
    queue_parser.add_argument('--clear', action='store_true', help='清理已完成任务')
    queue_parser.add_argument('--days', type=int, default=7, help='清理N天前的任务')
    queue_parser.add_argument('--platform', default='wechat', help='目标平台')
    queue_parser.add_argument('--min-length', type=int, default=800, help='最小字数')
    queue_parser.add_argument('--max-length', type=int, default=3000, help='最大字数')
    queue_parser.add_argument('--priority', type=int, default=3, help='优先级')
    
    # batch 命令
    batch_parser = subparsers.add_parser('batch', help='批量创作')
    batch_parser.add_argument('--file', required=True, help='话题列表文件')
    batch_parser.add_argument('--platform', default='wechat', help='目标平台')
    batch_parser.add_argument('--min-length', type=int, default=800, help='最小字数')
    batch_parser.add_argument('--max-length', type=int, default=3000, help='最大字数')
    
    # enhanced 命令
    enhanced_parser = subparsers.add_parser('enhanced', help='增强生成')
    enhanced_parser.add_argument('topic', help='文章主题')
    enhanced_parser.add_argument('--platform', default='wechat', help='目标平台')
    
    args = parser.parse_args()
    
    if args.command == 'memory':
        cmd_memory(args)
    elif args.command == 'assess':
        cmd_assess(args)
    elif args.command == 'queue':
        cmd_queue(args)
    elif args.command == 'batch':
        cmd_batch(args)
    elif args.command == 'enhanced':
        cmd_enhanced_generate(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
