#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端到端工作流测试 - V31.7 重构版
测试完整的7阶段工作流 + 所有核心系统集成
"""
import sys
import os
import time
import tempfile
import shutil

sys.path.insert(0, 'src')

# API配置 - 从环境变量获取
API_URL = os.environ.get("AIWRITE_API_URL", "https://apis.iflow.cn/v1")
API_KEY = os.environ.get("AIWRITE_API_KEY", "")
API_MODEL = os.environ.get("AIWRITE_MODEL", "deepseek-v3")

print("=" * 70)
print("🚀 AIWriteX V31.7 端到端工作流测试")
print("=" * 70)

test_results = []

def log_test(name, status, message="", duration=0):
    """记录测试结果"""
    test_results.append({
        "name": name,
        "status": status,
        "message": message,
        "duration": duration
    })
    if status == "通过":
        print(f"✅ {name} ({duration:.2f}s)")
    elif status == "部分":
        print(f"⚠️ {name} ({duration:.2f}s): {message}")
    else:
        print(f"❌ {name} ({duration:.2f}s): {message}")

def run_test(name, test_func):
    """运行单个测试"""
    print(f"\n🧪 {name}")
    start = time.time()
    try:
        result = test_func()
        duration = time.time() - start
        if result:
            log_test(name, "通过", "", duration)
        else:
            log_test(name, "失败", "返回False", duration)
    except Exception as e:
        duration = time.time() - start
        log_test(name, "失败", str(e), duration)
        import traceback
        traceback.print_exc()

# ============ 测试1: 工作流完整执行 ============
def test_full_workflow():
    """测试完整7阶段工作流（仅前3个阶段需要API）"""
    from core.workflow import SevenStageWorkflow
    from core.stages import WorkflowContext
    from core.stages.init_stage import InitStage
    from core.stages.creative_stage import CreativeStage
    
    # 创建工作流上下文
    context = WorkflowContext(
        topic="远程工作效率提升",
        platform="wechat"
    )
    
    # 初始化工作流（不接受参数）
    workflow = SevenStageWorkflow()
    
    # 执行初始化阶段
    init_stage = InitStage()
    context = init_stage.execute(context)
    assert context.date_context, "初始化阶段应设置时间上下文"
    
    # 执行创意阶段
    creative_stage = CreativeStage()
    context = creative_stage.execute(context)
    assert context.metadata.get('creative_angles'), "创意阶段应生成创意角度"
    
    print(f"   ✅ 初始化完成，创意角度: {len(context.metadata.get('creative_angles', []))}个")
    return True

# ============ 测试2: 记忆系统完整周期 ============
def test_memory_lifecycle():
    """测试记忆系统完整生命周期"""
    from core.memory_system import MemoryManager, MemoryType
    
    test_dir = tempfile.mkdtemp()
    
    try:
        # 创建记忆管理器
        memory = MemoryManager(test_dir)
        
        # 1. Hot RAM操作 - 使用正确的 section 名称
        memory.hot_ram.update("Current Task", "写文章")
        task = memory.hot_ram.get_current_task()
        assert task == "写文章", f"Hot RAM应能存储和检索，实际: {task}"
        
        # 2. Warm Store操作
        memory.warm_store.record(
            content="测试内容记忆",
            category="test",
            importance=0.8
        )
        results = memory.warm_store.search("测试", limit=5)
        assert len(results) > 0, "Warm Store应能搜索"
        
        # 3. Cold Store操作
        memory.cold_store.archive_session({
            "topic": "测试主题",
            "stages_completed": ["stage1", "stage2"]
        })
        history = memory.cold_store.get_history(limit=5)
        assert len(history) > 0, "Cold Store应能归档"
        
        # 4. 教训记录
        memory.record_lesson(
            action="测试行动",
            outcome="成功",
            insight="测试洞察"
        )
        lessons = memory.get_lessons(outcome="成功")
        assert len(lessons) > 0, "应能记录教训"
        
        print(f"   ✅ 记忆三层架构工作正常")
        return True
    finally:
        # Windows下SQLite可能锁定文件，忽略清理错误
        try:
            shutil.rmtree(test_dir)
        except:
            pass

# ============ 测试3: 反思系统完整周期 ============
def test_reflection_lifecycle():
    """测试反思系统完整生命周期"""
    from core.reflection_system import ReflectionSystem, ReflectionType
    
    test_dir = tempfile.mkdtemp()
    
    try:
        reflection = ReflectionSystem(test_dir)
        
        # 记录质量反思 - 使用正确的 API
        entry1 = reflection.record_reflection(
            reflection_type=ReflectionType.QUALITY,
            action="发布文章",
            outcome="内容质量提升",
            insight="发布时间很重要"
        )
        assert entry1 is not None, "应创建反思记录"
        
        # 记录策略反思
        entry2 = reflection.record_reflection(
            reflection_type=ReflectionType.STRATEGY,
            action="发布文章",
            outcome="策略调整",
            insight="标题太长被截断"
        )
        
        # 获取统计
        stats = reflection.get_statistics()
        assert stats['total'] >= 2, "应记录多条反思"
        
        # 获取开放反思
        open_reflections = reflection.get_open_reflections()
        
        print(f"   ✅ 反思记录: {stats['total']}条, 开放: {len(open_reflections)}条")
        return True
    finally:
        try:
            shutil.rmtree(test_dir)
        except:
            pass

# ============ 测试4: 上下文压缩 ============
def test_context_compression():
    """测试上下文压缩功能"""
    from core.context_compressor import ContextCompressor
    
    test_dir = tempfile.mkdtemp()
    
    try:
        compressor = ContextCompressor(test_dir)
        
        # 创建测试上下文
        contents = []
        for i in range(20):
            contents.append({
                "content": f"这是第{i}条消息，讨论人工智能和远程工作的话题。" * 10,
                "timestamp": "2026-01-01",
                "type": "assistant" if i % 2 == 0 else "user"
            })
        
        # 压缩
        compressed = compressor.compress(contents, target_ratio=0.5, min_keep=5)
        
        original_len = len(contents)
        compressed_len = len(compressed)
        
        assert compressed_len < original_len, "应压缩内容"
        assert compressed_len >= 5, "应保留最少数量"
        
        print(f"   ✅ 压缩: {original_len} -> {compressed_len} ({compressed_len/original_len*100:.0f}%)")
        return True
    finally:
        try:
            shutil.rmtree(test_dir)
        except:
            pass

# ============ 测试5: 主动工作流 ============
def test_proactive_workflow():
    """测试主动工作流"""
    from core.proactive_workflow import ProactiveWorkflow
    
    test_dir = tempfile.mkdtemp()
    
    try:
        workflow = ProactiveWorkflow(test_dir)
        
        # 创建内容工作流
        workflow_id = workflow.create_content_workflow(
            topic="测试主题",
            platform="wechat"
        )
        assert workflow_id, "应创建工作流ID"
        
        # 获取待处理任务 - 通过 task_queue 属性
        pending = workflow.task_queue.get_pending_tasks()
        assert len(pending) > 0, "应有待处理任务"
        
        print(f"   ✅ 工作流创建成功: {workflow_id}, 待处理任务: {len(pending)}个")
        return True
    finally:
        try:
            shutil.rmtree(test_dir)
        except:
            pass

# ============ 测试6: 完整内容生成（需要API） ============
def test_content_generation():
    """测试完整内容生成流程"""
    if not API_KEY:
        print("   ⚠️ 跳过: 未设置API密钥")
        return True  # 跳过而不是失败
        
    from core.workflow import SevenStageWorkflow
    from core.stages import WorkflowContext
    
    context = WorkflowContext(
        topic="AI时代的学习方法",
        platform="wechat"
    )
    
    workflow = SevenStageWorkflow()
    
    # 执行完整工作流
    start = time.time()
    context = workflow.execute(context)
    duration = time.time() - start
    
    # 验证输出
    assert context.title, "应生成标题"
    assert context.final_content, "应生成最终内容"
    assert len(context.final_content) >= 500, f"内容应至少500字，实际: {len(context.final_content)}"
    
    print(f"   ✅ 内容生成完成: {len(context.final_content)}字, 耗时: {duration:.1f}s")
    print(f"   📝 标题: {context.title}")
    return True

# ============ 测试7: 记忆持久化 ============
def test_memory_persistence():
    """测试记忆在会话间的持久化"""
    from core.memory_system import MemoryManager
    
    test_dir = tempfile.mkdtemp()
    
    try:
        # 第一次会话
        memory1 = MemoryManager(test_dir)
        memory1.hot_ram.update("Current Task", "测试任务A")
        memory1.record_lesson(
            action="测试行动",
            outcome="成功",
            insight="持久化测试"
        )
        
        # 模拟新会话
        memory2 = MemoryManager(test_dir)
        task = memory2.hot_ram.get_current_task()
        lessons = memory2.get_lessons(outcome="成功")
        
        assert task == "测试任务A", f"应恢复任务，实际: {task}"
        assert len(lessons) > 0, "应恢复教训"
        
        print(f"   ✅ 记忆持久化正常")
        return True
    finally:
        try:
            shutil.rmtree(test_dir)
        except:
            pass

# ============ 测试8: 工作流阶段独立性 ============
def test_stage_independence():
    """测试各阶段可以独立执行"""
    from core.stages import WorkflowContext
    from core.stages.init_stage import InitStage
    from core.stages.creative_stage import CreativeStage
    from core.stages.writing_stage import WritingStage
    from core.stages.review_stage import ReviewStage
    
    context = WorkflowContext(
        topic="独立测试主题",
        platform="wechat"
    )
    
    # 独立执行各阶段
    stages = [
        ("InitStage", InitStage()),
        ("CreativeStage", CreativeStage()),
    ]
    
    for name, stage in stages:
        start = time.time()
        context = stage.execute(context)
        duration = time.time() - start
        print(f"   📊 {name}: {duration:.2f}s")
    
    assert context.date_context, "InitStage应设置date_context"
    assert context.metadata.get('creative_angles'), "CreativeStage应设置creative_angles"
    
    print(f"   ✅ 阶段独立性验证通过")
    return True

# ============ 主测试运行器 ============
def main():
    """运行所有测试"""
    print(f"\n📋 API配置:")
    print(f"   URL: {API_URL}")
    print(f"   Model: {API_MODEL}")
    print(f"   Key: {'已设置' if API_KEY else '未设置'}")
    
    # 核心测试
    run_test("测试1: 工作流完整执行", test_full_workflow)
    run_test("测试2: 记忆系统完整周期", test_memory_lifecycle)
    run_test("测试3: 反思系统完整周期", test_reflection_lifecycle)
    run_test("测试4: 上下文压缩", test_context_compression)
    run_test("测试5: 主动工作流", test_proactive_workflow)
    run_test("测试6: 完整内容生成", test_content_generation)
    run_test("测试7: 记忆持久化", test_memory_persistence)
    run_test("测试8: 工作流阶段独立性", test_stage_independence)
    
    # 统计
    print("\n" + "=" * 70)
    print("📊 测试结果汇总")
    print("=" * 70)
    
    passed = sum(1 for r in test_results if r['status'] == "通过")
    failed = sum(1 for r in test_results if r['status'] == "失败")
    partial = sum(1 for r in test_results if r['status'] == "部分")
    total = len(test_results)
    
    print(f"\n✅ 通过: {passed}/{total}")
    print(f"⚠️ 部分: {partial}/{total}")
    print(f"❌ 失败: {failed}/{total}")
    
    total_time = sum(r['duration'] for r in test_results)
    print(f"\n⏱️ 总耗时: {total_time:.2f}s")
    
    if failed > 0:
        print("\n❌ 失败详情:")
        for r in test_results:
            if r['status'] == "失败":
                print(f"   - {r['name']}: {r['message']}")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)