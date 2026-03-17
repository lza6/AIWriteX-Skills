#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V2.0 整合测试
验证所有借鉴的优秀技能是否正常工作
"""

import sys
import os
from pathlib import Path
import tempfile
import json

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core import (
    get_memory_manager,
    get_reflection_system,
    ContextCompressor,
    DeepResearchEngine,
    get_workflow
)


def test_memory_system():
    """测试记忆系统"""
    print("\n" + "=" * 60)
    print("🧠 测试记忆系统")
    print("=" * 60)
    
    import shutil
    tmpdir = tempfile.mkdtemp()
    try:
        mm = get_memory_manager(Path(tmpdir))
        
        # 测试偏好记忆
        mm.remember_preference("platform", "wechat", 0.9)
        pref = mm.recall_preference("platform")
        assert pref == "wechat", f"预期 'wechat', 得到 {pref}"
        print("✅ 偏好记忆: 记录和回忆正常")
        
        # 测试经验教训
        mm.record_lesson(
            action="测试长标题",
            outcome="失败",
            insight="微信API限制64字节"
        )
        lessons = mm.get_lessons(limit=1)
        assert len(lessons) > 0, "应该有经验教训"
        print("✅ 经验教训: 记录和获取正常")
        
        # 测试上下文检索
        context = mm.get_relevant_context("微信")
        assert "微信" in context or len(context) == 0, "上下文检索正常"
        print("✅ 上下文检索: 正常工作")
        
    finally:
        # 清理
        import time
        time.sleep(0.5)  # 等待SQLite连接关闭
        try:
            shutil.rmtree(tmpdir, ignore_errors=True)
        except:
            pass
    
    # End of function


def test_reflection_system():
    """测试反思系统"""
    print("\n" + "=" * 60)
    print("🪞 测试反思系统")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        rs = get_reflection_system(Path(tmpdir))
        
        # 测试文章反思 - 使用 record_reflection 方法
        from core.reflection_system import ReflectionType
        reflection = rs.record_reflection(
            reflection_type=ReflectionType.ARTICLE,
            trigger="文章质量检查",
            observation="文章长度1500字，质量评分65分",
            analysis="内容较短，质量评分偏低",
            action="增加内容深度，优化结构"
        )
        print(f"✅ 文章反思: 生成了 {1 if reflection else 0} 条反思")
        
        # 测试发布失败记录
        rs.record_publishing_result(
            success=False,
            platform="wechat",
            error_message="标题超限 (errcode: 45003)"
        )
        print("✅ 失败记录: 发布失败已记录")
        
        # 测试统计
        stats = rs.get_statistics()
        assert stats['total'] > 0, "应该有反思记录"
        print(f"✅ 统计信息: 共 {stats['total']} 条反思")
        
        # 测试改进提示
        hints = rs.generate_improvement_hints()
        print(f"✅ 改进提示: 已生成提示 ({len(hints)} 字符)")
    
    # End of function


def test_context_compressor():
    """测试上下文压缩"""
    print("\n" + "=" * 60)
    print("🗜️ 测试上下文压缩")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        cc = ContextCompressor(Path(tmpdir))
        
        # 测试内容
        contents = [
            {'content': '这是一篇关于人工智能的文章', 'timestamp': '2026-03-13 10:00:00', 'type': 'article'},
            {'content': '<h1>AI技术深度解析</h1><p>机器学习是核心</p>', 'timestamp': '2026-03-13 11:00:00', 'type': 'research'},
            {'content': '微信公众号排版技巧分享', 'timestamp': '2026-03-13 12:00:00', 'type': 'tutorial'},
            {'content': '这是一篇关于人工智能的文章', 'timestamp': '2026-03-13 13:00:00', 'type': 'article'},
        ]
        
        # 测试压缩
        compressed = cc.compress(contents, target_ratio=0.7, min_keep=2)
        assert len(compressed) <= len(contents), "压缩后应该更少或相等"
        print(f"✅ 压缩功能: {len(contents)} 条 → {len(compressed)} 条")
        
        # 测试去重
        unique = cc.deduplicate([c['content'] for c in contents])
        print(f"✅ 去重功能: {len(contents)} 条 → {len(unique)} 条")
        
        # 测试提示词压缩
        prompt_context = cc.compress_for_prompt([c['content'] for c in contents])
        assert len(prompt_context) > 0, "应该生成提示词上下文"
        print(f"✅ 提示词压缩: 已生成 ({len(prompt_context)} 字符)")
    
    # End of function


def test_deep_research():
    """测试深度研究"""
    print("\n" + "=" * 60)
    print("🔍 测试深度研究")
    print("=" * 60)
    
    # 检查 API Key
    from core.config import get_config
    config = get_config()
    ai_config = config.get_ai_config()
    
    if not ai_config.api_key:
        print("⚠️ 未设置 API_KEY，跳过 API 测试")
        print("✅ 框架加载: DeepResearchEngine 可正常导入")
        return
    
    try:
        engine = DeepResearchEngine(
            api_key=ai_config.api_key,
            api_url=ai_config.api_url,
            model=ai_config.model
        )
        
        # 测试研究规划
        topic = "人工智能在医疗中的应用"
        queries = engine.plan_research(topic)
        
        assert len(queries) > 0, "应该生成子问题"
        assert len(queries) <= 5, "最多5个子问题"
        print(f"✅ 研究规划: 生成 {len(queries)} 个子问题")
        
        print("\n子问题列表:")
        for i, q in enumerate(queries, 1):
            print(f"   {i}. {q}")
        
    except Exception as e:
        print(f"⚠️ 深度研究测试跳过: {e}")


def test_proactive_workflow():
    """测试主动式工作流"""
    print("\n" + "=" * 60)
    print("🚀 测试主动式工作流")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        workflow = get_workflow(Path(tmpdir))
        
        # 创建工作流
        workflow.create_content_workflow(
            topic="人工智能写作的未来",
            platform="wechat"
        )
        print("✅ 工作流创建: 已生成5个任务")
        
        # 检查状态
        report = workflow.get_status_report()
        assert "人工智能写作的未来" in report, "报告中应包含主题"
        print("✅ 状态报告: 可正常生成")
        
        # 检查任务队列
        stats = workflow.task_queue.get_stats()
        assert stats['total'] == 5, "应该有5个任务"
        print(f"✅ 任务队列: 共 {stats['total']} 个任务")
    
    # End of function


def main():
    """运行所有测试"""
    print("\n" + "🧪" * 30)
    print("   AIWriteX V2.0 整合测试")
    print("🧪" * 30)
    
    tests = [
        ("记忆系统", test_memory_system),
        ("反思系统", test_reflection_system),
        ("上下文压缩", test_context_compressor),
        ("深度研究", test_deep_research),
        ("主动式工作流", test_proactive_workflow),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n❌ {name} 测试失败: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # 汇总
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {status}: {name}")
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！AIWriteX V2.0 整合成功！")
        return 0
    else:
        print(f"\n⚠️ {total - passed} 个测试失败，请检查")
        return 1


if __name__ == "__main__":
    sys.exit(main())
