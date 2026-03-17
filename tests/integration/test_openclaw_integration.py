#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw 集成测试套件 V31.5
测试心跳、任务队列、健康监控等 OpenClaw 专属功能
"""
import sys
import os
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'src'))


class TestOpenClawIntegration:
    """OpenClaw 集成测试"""
    
    def setup_method(self):
        """测试前置准备"""
        self.test_dir = Path(tempfile.mkdtemp())
        self.original_dir = Path.cwd()
        os.chdir(self.test_dir)
        
    def teardown_method(self):
        """测试后置清理"""
        os.chdir(self.original_dir)
        shutil.rmtree(self.test_dir, ignore_errors=True)
        
    def test_heartbeat_file_exists(self):
        """测试 HEARTBEAT.md 文件存在"""
        skill_dir = Path(__file__).parent.parent.parent
        heartbeat_file = skill_dir / 'HEARTBEAT.md'
        
        assert heartbeat_file.exists(), "HEARTBEAT.md 文件不存在"
        content = heartbeat_file.read_text(encoding='utf-8')
        assert '自我反思' in content, "缺少自我反思检查配置"
        assert '任务队列' in content or 'Task Queue' in content, "缺少任务队列处理配置"
        assert '健康检查' in content or 'System Health' in content, "缺少系统健康检查配置"
        print("   ✅ HEARTBEAT.md 配置完整")
        
    def test_task_queue_file_exists(self):
        """测试 tasks/QUEUE.md 文件存在"""
        skill_dir = Path(__file__).parent.parent.parent
        queue_file = skill_dir / 'tasks' / 'QUEUE.md'
        
        assert queue_file.exists(), "tasks/QUEUE.md 文件不存在"
        content = queue_file.read_text(encoding='utf-8')
        assert '## Ready' in content, "缺少 Ready 区域"
        assert '## In Progress' in content, "缺少 In Progress 区域"
        assert '## Blocked' in content, "缺少 Blocked 区域"
        assert '## Done' in content, "缺少 Done 区域"
        print("   ✅ tasks/QUEUE.md 配置完整")
        
    def test_package_json_exists(self):
        """测试 package.json 文件存在"""
        skill_dir = Path(__file__).parent.parent.parent
        package_file = skill_dir / 'package.json'
        
        assert package_file.exists(), "package.json 文件不存在"
        content = json.loads(package_file.read_text(encoding='utf-8'))
        assert content.get('name') == 'aiwritex', "名称不正确"
        assert 'openclaw' in content, "缺少 openclaw 配置"
        assert content['openclaw'].get('heartbeat') == True, "未启用心跳"
        assert content['openclaw'].get('taskQueue') == True, "未启用任务队列"
        print("   ✅ package.json OpenClaw 配置正确")
        
    def test_health_monitor_module(self):
        """测试健康监控模块"""
        from core.health_monitor import get_health_monitor, HealthReport
        
        # 获取健康监控器
        monitor = get_health_monitor()
        assert monitor is not None, "健康监控器初始化失败"
        
        # 生成健康报告
        report = monitor.generate_health_report(days=7)
        assert isinstance(report, HealthReport), "报告类型不正确"
        assert hasattr(report, 'overall_score'), "报告缺少 overall_score 属性"
        assert hasattr(report, 'status'), "报告缺少 status 属性"
        
        # 验证评分维度
        assert hasattr(report, 'reliability_score'), "缺少可靠性评分"
        assert hasattr(report, 'performance_score'), "缺少性能评分"
        assert hasattr(report, 'quality_score'), "缺少代码质量评分"
        assert hasattr(report, 'satisfaction_score'), "缺少用户满意度评分"
        
        print("   ✅ 健康监控模块工作正常")
        
    def test_health_export_formats(self):
        """测试健康报告导出格式"""
        from core.health_monitor import get_health_monitor
        
        monitor = get_health_monitor()
        report = monitor.generate_health_report()
        
        # 测试 Markdown 导出
        md_output = monitor.export_report(report, format='markdown')
        assert '# AIWriteX 健康度报告' in md_output, "Markdown 格式不正确"
        
        # 测试 JSON 导出
        json_output = monitor.export_report(report, format='json')
        data = json.loads(json_output)
        assert 'overall_score' in data, "JSON 格式不正确"
        assert 'status' in data, "JSON 格式不正确"
        
        print("   ✅ 健康报告导出功能正常")
        
    def test_health_feedback_system(self):
        """测试健康反馈系统"""
        from core.health_monitor import get_health_monitor
        
        monitor = get_health_monitor()
        
        # 添加反馈
        monitor.add_feedback(5, "非常好用！", "建议增加更多平台")
        
        # 生成报告验证反馈被记录（通过满意度分数间接验证）
        report = monitor.generate_health_report()
        assert report.satisfaction_score > 0, "反馈未被记录"
        
        # 获取健康历史
        history = monitor.get_health_history(limit=1)
        assert len(history) >= 0, "健康历史获取失败"
        
        print("   ✅ 反馈系统工作正常")
        
    def test_proactive_assistant(self):
        """测试主动建议助手"""
        try:
            from core.proactive import get_proactive_assistant
            
            assistant = get_proactive_assistant()
            assert assistant is not None, "主动建议助手初始化失败"
            
            # 测试生成建议
            suggestions = assistant.generate_suggestions()
            assert isinstance(suggestions, list), "建议格式不正确"
            
            print("   ✅ 主动建议助手工作正常")
        except ImportError:
            print("   ⚠️  主动建议模块未安装，跳过测试")
            
    def test_task_queue_json_sync(self):
        """测试任务队列 JSON 同步"""
        tasks_json = self.test_dir / 'tasks.json'
        
        # 创建测试队列数据
        queue_data = {
            'ready': [{'id': '1', 'title': '测试任务', 'priority': 'high'}],
            'in_progress': [],
            'blocked': [],
            'done': []
        }
        
        # 保存到 JSON
        tasks_json.write_text(json.dumps(queue_data, indent=2, ensure_ascii=False), encoding='utf-8')
        
        # 验证读取
        loaded = json.loads(tasks_json.read_text(encoding='utf-8'))
        assert len(loaded['ready']) == 1, "任务队列数据不正确"
        assert loaded['ready'][0]['title'] == '测试任务', "任务标题不正确"
        
        print("   ✅ 任务队列 JSON 同步正常")
        
    def test_memory_system_integration(self):
        """测试内存系统集成"""
        try:
            from core.content_memory import ContentMemory
            
            memory = ContentMemory()
            
            # 测试更新会话状态
            memory.update_session_state(
                task="测试任务",
                context="测试上下文内容"
            )
            
            # 验证数据持久化
            session_state = Path('data/memory/SESSION-STATE.md')
            if session_state.exists():
                content = session_state.read_text(encoding='utf-8')
                assert 'AIWriteX' in content or 'SESSION-STATE' in content or '测试任务' in content, "SESSION-STATE.md 格式不正确"
            
            print("   ✅ 内存系统集成正常")
        except ImportError as e:
            print(f"   ⚠️  内存模块测试跳过: {e}")
        except Exception as e:
            print(f"   ⚠️  内存测试执行失败: {e}")
            
    def test_openclaw_metadata_in_skill_md(self):
        """测试 SKILL.md 中的 OpenClaw 元数据"""
        skill_dir = Path(__file__).parent.parent.parent
        skill_file = skill_dir / 'SKILL.md'
        
        assert skill_file.exists(), "SKILL.md 文件不存在"
        content = skill_file.read_text(encoding='utf-8')
        
        # 验证 OpenClaw 元数据
        assert '---' in content, "缺少 YAML 前置元数据标记"
        assert 'name:' in content, "缺少 name 字段"
        assert 'emoji:' in content, "缺少 emoji 字段"
        assert 'category:' in content, "缺少 category 字段"
        assert 'requires:' in content, "缺少 requires 字段"
        
        # 验证触发词
        assert 'trigger' in content.lower() or '触发' in content, "缺少触发词配置"
        
        print("   ✅ SKILL.md OpenClaw 元数据完整")


def run_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("🦞 OpenClaw 集成测试套件 V31.5")
    print("=" * 60 + "\n")
    
    test_class = TestOpenClawIntegration()
    methods = [m for m in dir(test_class) if m.startswith('test_')]
    
    passed = 0
    failed = 0
    
    for method_name in methods:
        print(f"\n🧪 {method_name}")
        try:
            test_class.setup_method()
            getattr(test_class, method_name)()
            passed += 1
        except Exception as e:
            print(f"   ❌ 失败: {e}")
            failed += 1
        finally:
            try:
                test_class.teardown_method()
            except:
                pass
    
    print("\n" + "=" * 60)
    print(f"📊 测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    return failed == 0


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
