#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
7 阶段工作流测试
测试每个阶段是否能正常初始化和执行
"""
import sys
import os
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))


def setup_test_env():
    """设置测试环境"""
    test_dir = Path(tempfile.mkdtemp())
    os.chdir(test_dir)
    
    # 创建必要的目录
    (test_dir / 'data' / 'memory').mkdir(parents=True, exist_ok=True)
    (test_dir / 'data' / 'articles').mkdir(parents=True, exist_ok=True)
    (test_dir / 'output').mkdir(parents=True, exist_ok=True)
    
    return test_dir


def test_workflow_context():
    """测试工作流上下文"""
    print("\n" + "=" * 60)
    print("🧪 测试 WorkflowContext")
    print("=" * 60)
    
    try:
        from core.workflow import WorkflowContext
        
        context = WorkflowContext(
            topic="人工智能在医疗领域的应用",
            platform="wechat",
            min_length=1000,
            max_length=2000
        )
        
        print(f"✅ WorkflowContext 创建成功")
        print(f"📌 主题: {context.topic}")
        print(f"📌 平台: {context.platform}")
        print(f"📌 字数范围: {context.min_length}-{context.max_length}")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_init_stage():
    """测试初始化阶段"""
    print("\n" + "=" * 60)
    print("🧪 测试 InitStage (Stage 1/7)")
    print("=" * 60)
    
    try:
        from core.workflow import WorkflowContext, InitStage
        
        context = WorkflowContext(
            topic="人工智能在医疗领域的应用",
            platform="wechat"
        )
        
        stage = InitStage()
        print(f"✅ InitStage 初始化成功")
        print(f"📊 阶段名称: {stage.name}")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_creative_stage():
    """测试创意阶段"""
    print("\n" + "=" * 60)
    print("🧪 测试 CreativeStage (Stage 2/7)")
    print("=" * 60)
    
    try:
        from core.workflow import WorkflowContext, CreativeStage
        
        context = WorkflowContext(topic="测试主题", platform="wechat")
        stage = CreativeStage()
        
        print(f"✅ CreativeStage 初始化成功")
        print(f"📊 阶段名称: {stage.name}")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_workflow_integration():
    """测试完整工作流集成"""
    print("\n" + "=" * 60)
    print("🧪 测试完整 7 阶段工作流")
    print("=" * 60)
    
    try:
        from core.workflow import SevenStageWorkflow, WorkflowContext
        
        # SevenStageWorkflow 不需要参数
        workflow = SevenStageWorkflow()
        
        print(f"✅ SevenStageWorkflow 创建成功")
        print(f"📊 阶段数量: {len(workflow.stages)}")
        
        # 显示所有阶段
        for i, stage in enumerate(workflow.stages, 1):
            print(f"   Stage {i}: {stage.name}")
        
        # 测试创建 WorkflowContext
        context = WorkflowContext(
            topic="远程办公的未来趋势",
            platform="wechat",
            min_length=800,
            max_length=1500
        )
        print(f"✅ WorkflowContext 创建成功")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_memory_system():
    """测试内存系统"""
    print("\n" + "=" * 60)
    print("🧪 测试内存系统")
    print("=" * 60)
    
    try:
        from core.content_memory import ContentMemory
        
        memory = ContentMemory()
        print(f"✅ ContentMemory 初始化成功")
        
        # 测试更新会话状态
        memory.update_session_state(
            task="测试任务",
            context="测试上下文"
        )
        print(f"✅ 会话状态更新成功")
        
        # 测试获取统计
        stats = memory.get_statistics()
        print(f"📊 内存统计: {stats}")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_proactive_system():
    """测试主动建议系统"""
    print("\n" + "=" * 60)
    print("🧪 测试主动建议系统")
    print("=" * 60)
    
    try:
        from core.proactive import get_proactive_assistant
        
        assistant = get_proactive_assistant()
        print(f"✅ ProactiveAssistant 初始化成功")
        
        # 测试生成建议
        suggestions = assistant.generate_suggestions()
        print(f"📊 生成建议数量: {len(suggestions)}")
        
        for i, sug in enumerate(suggestions[:3], 1):
            print(f"   建议 {i}: [{sug.get('type', 'N/A')}] {sug.get('message', 'N/A')[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_health_monitor():
    """测试健康监控系统"""
    print("\n" + "=" * 60)
    print("🧪 测试健康监控系统")
    print("=" * 60)
    
    try:
        from core.health_monitor import get_health_monitor
        
        monitor = get_health_monitor()
        print(f"✅ HealthMonitor 初始化成功")
        
        # 生成健康报告
        report = monitor.generate_health_report(days=7)
        print(f"📊 健康评分: {report.overall_score}/100")
        print(f"📊 健康状态: {report.status.value}")
        print(f"📊 可靠性: {report.reliability_score}")
        print(f"📊 性能: {report.performance_score}")
        print(f"📊 质量: {report.quality_score}")
        print(f"📊 满意度: {report.satisfaction_score}")
        
        # 导出报告
        output = monitor.export_report(report, format='markdown')
        print(f"✅ 报告导出成功 (长度: {len(output)} 字符)")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 AIWriteX 7 阶段工作流测试套件")
    print("=" * 60)
    
    # 设置测试环境
    test_dir = setup_test_env()
    print(f"\n📁 测试目录: {test_dir}")
    
    results = []
    
    # 运行测试
    results.append(("WorkflowContext", test_workflow_context()))
    results.append(("InitStage", test_init_stage()))
    results.append(("CreativeStage", test_creative_stage()))
    results.append(("SevenStageWorkflow", test_workflow_integration()))
    results.append(("MemorySystem", test_memory_system()))
    results.append(("ProactiveSystem", test_proactive_system()))
    results.append(("HealthMonitor", test_health_monitor()))
    
    # 清理
    os.chdir(Path(__file__).parent.parent)
    shutil.rmtree(test_dir, ignore_errors=True)
    
    # 汇总
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status} - {name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\n总计: {passed}/{total} 通过 ({passed/total*100:.1f}%)")
    
    sys.exit(0 if passed == total else 1)
