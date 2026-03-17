#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 全面测试套件
测试覆盖率目标: 100%
包括功能测试、性能测试、压力测试
"""

import sys
import time
import json
import psutil
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import concurrent.futures

sys.path.insert(0, str(Path(__file__).parent / "src"))

class TestResult:
    """测试结果"""
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        self.warnings = []
        self.performance_data = {}
        
    def add_pass(self, test_name: str, duration: float):
        self.passed += 1
        self.performance_data[test_name] = duration
        
    def add_fail(self, test_name: str, error: str, duration: float):
        self.failed += 1
        self.errors.append({"test": test_name, "error": error, "duration": duration})
        
    def add_warning(self, warning: str):
        self.warnings.append(warning)
        
    def summary(self) -> Dict:
        total = self.passed + self.failed
        return {
            "total": total,
            "passed": self.passed,
            "failed": self.failed,
            "pass_rate": f"{(self.passed/total*100):.1f}%" if total > 0 else "0%",
            "errors": self.errors,
            "warnings": self.warnings
        }

class ComprehensiveTester:
    """全面测试器"""
    
    def __init__(self):
        self.workspace = Path(__file__).parent
        self.results = TestResult()
        self.start_time = None
        self.initial_memory = None
        
    def log(self, message: str, level: str = "INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
        
    def get_memory_usage(self) -> Dict:
        """获取内存使用情况"""
        process = psutil.Process()
        return {
            "rss_mb": process.memory_info().rss / 1024 / 1024,
            "vms_mb": process.memory_info().vms / 1024 / 1024,
            "percent": process.memory_percent()
        }
        
    def run_test(self, test_name: str, test_func) -> bool:
        """运行单个测试"""
        self.log(f"开始测试: {test_name}")
        start = time.time()
        
        try:
            test_func()
            duration = time.time() - start
            self.results.add_pass(test_name, duration)
            self.log(f"✅ 通过: {test_name} ({duration:.2f}s)")
            return True
        except Exception as e:
            duration = time.time() - start
            error_msg = f"{type(e).__name__}: {str(e)}"
            self.results.add_fail(test_name, error_msg, duration)
            self.log(f"❌ 失败: {test_name} - {error_msg}", "ERROR")
            return False
            
    # ========== 测试套件 ==========
    
    def test_memory_system(self):
        """测试记忆系统"""
        from core.memory_system import get_memory_system, MemoryType
        
        mem = get_memory_system(self.workspace)
        
        # 测试存储
        mem.store("测试记忆1", MemoryType.FACT, importance=0.8, tags=["test"])
        mem.store("测试记忆2", MemoryType.LESSON, importance=0.9, tags=["test"])
        
        # 测试检索
        results = mem.retrieve("测试", limit=5)
        assert len(results) >= 2, f"期望至少2条结果, 实际{len(results)}"
        
        # 测试统计
        stats = mem.get_stats()
        assert "total_memories" in stats
        
    def test_reflection_system(self):
        """测试反思系统"""
        from core.reflection_system import get_reflection_system, ReflectionType
        
        reflection = get_reflection_system(self.workspace)
        
        # 测试记录反思
        entry = reflection.record_reflection(
            reflection_type=ReflectionType.QUALITY,
            trigger="质量检查",
            observation="发现3个问题",
            miss="标题不够吸引人",
            fix="使用数字+悬念的标题公式"
        )
        assert entry is not None
        
        # 测试检索
        results = reflection.retrieve_reflections("质量", limit=5)
        assert len(results) >= 1
        
    def test_enhanced_reflection(self):
        """测试增强反思系统"""
        from core.enhanced_reflection import (
            get_enhanced_reflection_system,
            ReflectionType,
            ImprovementArea
        )
        
        reflection = get_enhanced_reflection_system(self.workspace)
        
        entry = reflection.reflect(
            reflection_type=ReflectionType.ARTICLE,
            trigger="文章生成完成",
            observation="字数2000",
            miss="开头可以更吸引人",
            fix="使用故事钩子开头",
            area=ImprovementArea.OPENING
        )
        assert entry is not None
        assert entry.id is not None
        
    def test_context_compressor(self):
        """测试上下文压缩"""
        from core.context_compressor import ContextCompressor
        
        compressor = ContextCompressor(self.workspace)
        
        # 测试内容
        content = "\n".join([f"第{i}行内容 " * 20 for i in range(100)])
        original_size = len(content)
        
        compressed = compressor.compress(content, max_tokens=500)
        compressed_size = len(compressed)
        
        assert compressed_size < original_size, "压缩后应该更小"
        
    def test_workflow(self):
        """测试工作流"""
        from core.workflow import WorkflowStage, Stage7Workflow
        
        workflow = Stage7Workflow(self.workspace)
        
        # 测试阶段转换
        assert workflow.current_stage == WorkflowStage.LOGIC_DEEP_DIVE
        
        # 测试状态管理
        workflow.set_state("test_key", "test_value")
        assert workflow.get_state("test_key") == "test_value"
        
    def test_llm_client(self):
        """测试LLM客户端"""
        from core.llm_client import LLMClient
        
        client = LLMClient(
            api_url="https://integrate.api.nvidia.com/v1",
            api_key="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",
            model="qwen/qwen3.5-122b-a10b"
        )
        
        # 测试生成
        response = client.generate(
            "生成一个测试标题，关于AI写作",
            max_tokens=50,
            temperature=0.7
        )
        
        assert response is not None
        assert len(response) > 0
        
    def test_content_memory(self):
        """测试内容记忆"""
        from core.content_memory import ContentMemory
        
        memory = ContentMemory(self.workspace)
        
        # 测试存储
        memory.store_content(
            content="测试内容",
            content_type="article",
            metadata={"topic": "test"}
        )
        
        # 测试检索
        results = memory.search_content("测试", limit=5)
        assert results is not None
        
    def test_learning_engine(self):
        """测试学习引擎"""
        from core.learning_engine import LearningEngine
        
        engine = LearningEngine(self.workspace)
        
        # 测试学习记录
        engine.learn(
            context="测试上下文",
            action="测试动作",
            outcome="success",
            insight="测试洞察"
        )
        
        # 测试检索
        learnings = engine.get_learnings(context="测试")
        assert learnings is not None
        
    def test_quality_checker(self):
        """测试质量检查"""
        from core.quality_checker import check_article_quality
        
        content = "# 测试文章\n\n这是一篇高质量的测试文章，内容丰富，结构清晰。"
        
        report = check_article_quality(content, "测试标题", "wechat")
        
        assert report is not None
        assert report.overall_score >= 0
        assert report.overall_score <= 100
        
    def test_style_manager(self):
        """测试风格管理"""
        from core.style_manager import get_style_manager
        
        manager = get_style_manager(self.workspace)
        
        # 测试获取风格
        prompt = manager.get_style_prompt("professional")
        assert prompt is not None
        assert len(prompt) > 0
        
        # 测试所有风格
        for style in ["professional", "casual", "storytelling", "viral", "academic"]:
            prompt = manager.get_style_prompt(style)
            assert prompt is not None
            
    def test_security_scanner(self):
        """测试安全扫描"""
        from core.security_scanner import scan_content_security
        
        # 测试安全内容
        safe_content = "这是一篇正常的文章。"
        report = scan_content_security(safe_content)
        assert report.overall_score >= 80
        
        # 测试不安全内容
        unsafe_content = "密码: 123456\napi_key: sk-abc123"
        report = scan_content_security(unsafe_content)
        assert report.overall_score < 50
        
    def test_checklist(self):
        """测试检查清单"""
        from core.checklist import get_checklist_manager, CheckStatus
        
        manager = get_checklist_manager(self.workspace)
        
        # 创建清单
        checklist = manager.create_checklist("测试清单", "publish")
        assert checklist is not None
        assert checklist.total_count > 0
        
        # 更新状态
        manager.update_item(checklist.checklist_id, "C001", CheckStatus.PASSED)
        
        # 生成报告
        report = manager.generate_report(checklist.checklist_id)
        assert report is not None
        
    def test_cron_scheduler(self):
        """测试Cron调度"""
        from core.cron_scheduler import (
            get_scheduler,
            TaskType,
            DeliveryMode
        )
        
        scheduler = get_scheduler(self.workspace)
        
        # 测试自然语言解析
        parser = scheduler.nl_parser
        result = parser.parse("3分钟后")
        assert result is not None
        
        # 测试添加任务
        task = scheduler.add_task(
            name="测试任务",
            task_type=TaskType.PUBLISH,
            schedule="5分钟后",
            payload={"test": True},
            delivery_mode=DeliveryMode.SILENT,
            delete_after_run=True
        )
        assert task is not None
        assert task.id is not None
        
        # 清理
        scheduler.remove_task(task.id)
        
    def test_debug_tools(self):
        """测试调试工具"""
        from core.debug_tools import get_debug_tools, analyze_error
        
        tools = get_debug_tools(self.workspace)
        
        # 测试错误分析
        analysis = analyze_error("Connection timeout")
        assert analysis is not None
        assert "error_type" in analysis
        
        # 测试调试会话
        session = tools.start_debug_session("测试问题")
        assert session is not None
        assert session.id is not None
        
        tools.log_step(session.id, "测试步骤", "成功")
        tools.end_session(session.id, "已解决")
        
    def test_proactive_workflow(self):
        """测试主动式工作流"""
        from core.proactive_workflow import ProactiveWorkflow
        
        workflow = ProactiveWorkflow(self.workspace)
        
        # 测试初始化
        assert workflow is not None
        
    def test_config(self):
        """测试配置系统"""
        from core.config import Config
        
        config = Config(self.workspace)
        
        # 测试获取配置
        value = config.get("test_key", "default")
        assert value == "default"
        
        # 测试设置配置
        config.set("test_key", "test_value")
        assert config.get("test_key") == "test_value"
        
    def test_logger(self):
        """测试日志系统"""
        from core.logger import get_logger
        
        logger = get_logger("test", self.workspace)
        
        # 测试日志记录
        logger.info("测试信息")
        logger.warning("测试警告")
        logger.error("测试错误")
        
    # ========== 性能测试 ==========
    
    def test_performance_memory_system(self):
        """性能测试: 记忆系统"""
        from core.memory_system import get_memory_system, MemoryType
        
        mem = get_memory_system(self.workspace)
        
        # 批量存储测试
        start = time.time()
        for i in range(100):
            mem.store(f"性能测试记忆{i}", MemoryType.FACT, importance=0.5)
        duration = time.time() - start
        
        assert duration < 10, f"存储100条记忆应该少于10秒,实际{duration:.2f}秒"
        
        # 检索性能测试
        start = time.time()
        for i in range(10):
            mem.retrieve("性能测试", limit=10)
        duration = time.time() - start
        
        assert duration < 5, f"10次检索应该少于5秒,实际{duration:.2f}秒"
        
    def test_performance_context_compression(self):
        """性能测试: 上下文压缩"""
        from core.context_compressor import ContextCompressor
        
        compressor = ContextCompressor(self.workspace)
        
        # 大内容压缩测试
        large_content = "测试内容 " * 10000
        
        start = time.time()
        compressed = compressor.compress(large_content, max_tokens=1000)
        duration = time.time() - start
        
        assert duration < 5, f"大内容压缩应该少于5秒,实际{duration:.2f}秒"
        
    def test_memory_leak(self):
        """测试内存泄漏"""
        initial_memory = self.get_memory_usage()["rss_mb"]
        
        # 执行多次操作
        from core.memory_system import get_memory_system, MemoryType
        mem = get_memory_system(self.workspace)
        
        for i in range(50):
            mem.store(f"内存测试{i}", MemoryType.FACT)
            results = mem.retrieve("内存测试", limit=10)
            
        final_memory = self.get_memory_usage()["rss_mb"]
        memory_increase = final_memory - initial_memory
        
        assert memory_increase < 100, f"内存增长应该少于100MB,实际{memory_increase:.1f}MB"
        
    # ========== 运行所有测试 ==========
    
    def run_all_tests(self):
        """运行所有测试"""
        self.start_time = time.time()
        self.initial_memory = self.get_memory_usage()["rss_mb"]
        
        self.log("=" * 70)
        self.log("开始全面测试套件")
        self.log("=" * 70)
        self.log(f"初始内存使用: {self.initial_memory:.1f} MB")
        self.log("")
        
        # 功能测试
        self.log("【功能测试阶段】")
        functional_tests = [
            ("记忆系统", self.test_memory_system),
            ("反思系统", self.test_reflection_system),
            ("增强反思", self.test_enhanced_reflection),
            ("上下文压缩", self.test_context_compressor),
            ("工作流", self.test_workflow),
            ("内容记忆", self.test_content_memory),
            ("学习引擎", self.test_learning_engine),
            ("质量检查", self.test_quality_checker),
            ("风格管理", self.test_style_manager),
            ("安全扫描", self.test_security_scanner),
            ("检查清单", self.test_checklist),
            ("Cron调度", self.test_cron_scheduler),
            ("调试工具", self.test_debug_tools),
            ("主动式工作流", self.test_proactive_workflow),
            ("配置系统", self.test_config),
            ("日志系统", self.test_logger),
        ]
        
        for name, test_func in functional_tests:
            self.run_test(f"功能.{name}", test_func)
            
        # API测试
        self.log("")
        self.log("【API测试阶段】")
        api_tests = [
            ("LLM客户端", self.test_llm_client),
        ]
        
        for name, test_func in api_tests:
            self.run_test(f"API.{name}", test_func)
            
        # 性能测试
        self.log("")
        self.log("【性能测试阶段】")
        performance_tests = [
            ("记忆系统性能", self.test_performance_memory_system),
            ("压缩性能", self.test_performance_context_compression),
            ("内存泄漏", self.test_memory_leak),
        ]
        
        for name, test_func in performance_tests:
            self.run_test(f"性能.{name}", test_func)
            
        # 生成报告
        self.generate_report()
        
    def generate_report(self):
        """生成测试报告"""
        total_duration = time.time() - self.start_time
        final_memory = self.get_memory_usage()["rss_mb"]
        memory_delta = final_memory - self.initial_memory
        
        summary = self.results.summary()
        
        self.log("")
        self.log("=" * 70)
        self.log("测试报告")
        self.log("=" * 70)
        self.log(f"总测试数: {summary['total']}")
        self.log(f"通过: {summary['passed']} ✅")
        self.log(f"失败: {summary['failed']} ❌")
        self.log(f"通过率: {summary['pass_rate']}")
        self.log(f"总耗时: {total_duration:.2f}秒")
        self.log(f"内存使用: {self.initial_memory:.1f}MB -> {final_memory:.1f}MB (△{memory_delta:+.1f}MB)")
        
        if summary['errors']:
            self.log("")
            self.log("错误详情:")
            for error in summary['errors']:
                self.log(f"  ❌ {error['test']}: {error['error']}")
                
        if summary['warnings']:
            self.log("")
            self.log("警告:")
            for warning in summary['warnings']:
                self.log(f"  ⚠️ {warning}")
                
        self.log("=" * 70)
        
        # 保存报告
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "summary": summary,
            "performance": self.results.performance_data,
            "memory": {
                "initial_mb": self.initial_memory,
                "final_mb": final_memory,
                "delta_mb": memory_delta
            },
            "duration_seconds": total_duration
        }
        
        report_file = self.workspace / "COMPREHENSIVE_TEST_REPORT.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
            
        self.log(f"\n报告已保存: {report_file}")
        
        # 返回是否全部通过
        return summary['failed'] == 0


if __name__ == "__main__":
    tester = ComprehensiveTester()
    all_passed = tester.run_all_tests()
    
    # 设置退出码
    sys.exit(0 if all_passed else 1)
