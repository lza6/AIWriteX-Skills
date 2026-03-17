#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V32 - Full Workflow Test with Progress Monitor
测试完整文章生成流程和进度监控
"""
import os
import sys
import time

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# 设置测试环境
os.environ['AIWRITE_API_KEY'] = 'sk-1df10e72ec86d26d7a603957da34229f'
os.environ['AIWRITE_API_URL'] = 'https://apis.iflow.cn/v1/chat/completions'
os.environ['AIWRITE_MODEL'] = 'deepseek-v3'

from core.workflow import SevenStageWorkflow
from core.progress_monitor import get_progress_monitor
from core.logger import get_logger

logger = get_logger(__name__)

def main():
    print("=" * 70)
    print("🚀 AIWriteX V32 完整工作流测试")
    print("=" * 70)
    print()
    
    # 创建工作流
    print("💡 正在创建工作流...")
    workflow = SevenStageWorkflow()
    print("✅ 工作流创建成功")
    print()
    
    # 测试主题
    topic = "人工智能在医疗领域的应用前景"
    platform = "wechat"
    
    print(f"📝 文章主题: {topic}")
    print(f"📱 目标平台: {platform}")
    print(f"🤖 使用模型: deepseek-v3")
    print()
    print("⏳ 开始生成文章（预计需要1-3分钟）...")
    print("-" * 70)
    
    try:
        # 执行工作流
        start_time = time.time()
        result = workflow.execute(
            topic=topic,
            platform=platform,
            min_length=800,
            max_length=1500
        )
        total_time = time.time() - start_time
        
        print("-" * 70)
        print()
        
        if result.get('success'):
            print("✨ 文章生成成功！")
            print()
            print(f"📊 执行摘要:")
            print(f"   标题: {result.get('title', 'N/A')}")
            print(f"   总耗时: {total_time:.1f}秒")
            print(f"   字数: {len(result.get('content', ''))} 字符")
            
            # 显示各阶段耗时
            if 'timings' in result:
                print()
                print("⏱️  各阶段耗时:")
                stage_names = {
                    'init': '逻辑深度挖掘',
                    'creative': '创意蓝图构建',
                    'writing': '主笔撰写',
                    'review': '反思迭代',
                    'visual': '视觉包装',
                    'audit': '质量审计',
                    'persistence': '持久化存储'
                }
                for stage_key, duration in result['timings'].items():
                    stage_name = stage_names.get(stage_key, stage_key)
                    print(f"   • {stage_name}: {duration:.1f}s")
            
            # 显示进度摘要
            if 'progress_summary' in result:
                summary = result['progress_summary']
                print()
                print("📈 进度监控摘要:")
                print(f"   会话ID: {summary.get('session_id')}")
                print(f"   完成阶段: {summary.get('completed')}/{summary.get('total_stages')}")
                print(f"   成功率: {summary.get('progress_percent', 0):.1f}%")
            
            print()
            print(f"💾 输出文件:")
            print(f"   {result.get('output_path', 'N/A')}")
            
            # 显示文章预览
            content = result.get('content', '')
            if content:
                print()
                print("📝 文章内容预览（前300字符）:")
                print("-" * 70)
                print(content[:300] + "..." if len(content) > 300 else content)
                print("-" * 70)
            
            print()
            print("✅ 测试通过！所有功能正常工作。")
            return 0
            
        else:
            print("❌ 文章生成失败")
            print(f"错误: {result.get('error', 'Unknown error')}")
            print(f"失败阶段: {result.get('stage', 'Unknown')}")
            return 1
            
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
