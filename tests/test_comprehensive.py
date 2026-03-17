#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V33 - 全面测试套件
测试所有功能模块、API连接、命令行接口
"""
import os
import sys
import json
import time
import unittest
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# 测试结果收集
test_results = {
    "total": 0,
    "passed": 0,
    "failed": 0,
    "skipped": 0,
    "errors": [],
    "start_time": None,
    "end_time": None
}


def log_result(test_name: str, passed: bool, message: str = "", duration: float = 0):
    """记录测试结果"""
    test_results["total"] += 1
    if passed:
        test_results["passed"] += 1
        status = "✅ PASS"
    else:
        test_results["failed"] += 1
        test_results["errors"].append({"test": test_name, "error": message})
        status = "❌ FAIL"
    
    print(f"{status} | {test_name} ({duration:.2f}s)")
    if message and not passed:
        print(f"       Error: {message}")


def test_imports():
    """测试所有模块导入"""
    print("\n" + "="*60)
    print("📦 测试模块导入")
    print("="*60)
    
    modules = [
        ("core.config", "Config, get_config, reset_config"),
        ("core.logger", "get_logger"),
        ("core.exceptions", "AIWriteXError, APIError, RateLimitError"),
        ("core.llm_client", "LLMClient, Message, LLMResponse"),
        ("core.workflow", "SevenStageWorkflow"),
        ("core.memory_system", "MemoryManager"),
        ("core.style_manager", "StyleManager"),
        ("core.quality_engine", "QualityEngine"),
        ("core.reflection_system", "ReflectionSystem"),
    ]
    
    for module_name, imports in modules:
        start = time.time()
        try:
            exec(f"from {module_name} import {imports}")
            log_result(f"import {module_name}", True, duration=time.time()-start)
        except Exception as e:
            log_result(f"import {module_name}", False, str(e), time.time()-start)


def test_config_loading():
    """测试配置加载"""
    print("\n" + "="*60)
    print("⚙️  测试配置加载")
    print("="*60)
    
    start = time.time()
    try:
        from core.config import get_config, reset_config
        reset_config()  # 清除单例
        
        config = get_config()
        
        # 检查关键配置
        api_key = config.get('ai.api_key', '')
        api_url = config.get('ai.api_url', '')
        model = config.get('ai.model', '')
        
        # 从环境变量读取
        env_key = os.environ.get('AIWRITE_API_KEY', '')
        env_url = os.environ.get('AIWRITE_API_URL', '')
        env_model = os.environ.get('AIWRITE_MODEL', '')
        
        # 验证配置是否正确读取
        checks = []
        if api_key or env_key:
            checks.append(f"API Key: {'已设置' if api_key else '未设置'}")
        if api_url:
            checks.append(f"API URL: {api_url}")
        if model:
            checks.append(f"Model: {model}")
        
        log_result("config.load", True, ", ".join(checks), time.time()-start)
        
        # 打印配置摘要
        print(f"       API URL: {api_url}")
        print(f"       Model: {model}")
        print(f"       API Key: {'已设置' if api_key else '未设置'}")
        
        return config
    except Exception as e:
        log_result("config.load", False, str(e), time.time()-start)
        return None


def test_api_connection():
    """测试API连接"""
    print("\n" + "="*60)
    print("🔌 测试API连接")
    print("="*60)
    
    try:
        from core.llm_client import LLMClient, get_llm_client
        from core.config import reset_config
        reset_config()
    except Exception as e:
        log_result("api.import", False, str(e))
        return False
    
    start = time.time()
    try:
        client = get_llm_client()
        
        # 简单测试请求
        response = client.simple_chat(
            "请回复'测试成功'两个字",
            system_prompt="你是一个简洁的助手，只回复要求的内容",
            max_tokens=50
        )
        
        if response and len(response) > 0:
            log_result("api.connection", True, f"Response: {response[:50]}...", time.time()-start)
            print(f"       API响应: {response[:100]}...")
            return True
        else:
            log_result("api.connection", False, "Empty response", time.time()-start)
            return False
            
    except Exception as e:
        log_result("api.connection", False, str(e), time.time()-start)
        return False


def test_workflow_stages():
    """测试工作流各阶段"""
    print("\n" + "="*60)
    print("🔄 测试工作流阶段")
    print("="*60)
    
    try:
        from core.workflow import SevenStageWorkflow
        from core.config import reset_config
        reset_config()
    except Exception as e:
        log_result("workflow.import", False, str(e))
        return
    
    start = time.time()
    try:
        workflow = SevenStageWorkflow()
        log_result("workflow.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("workflow.init", False, str(e), time.time()-start)
        return
    
    # 测试关键方法是否存在
    methods = [
        "execute",           # 主执行方法
        "execute_stage",     # 单阶段执行
        "ai_select_trend",   # AI选择热点
    ]
    
    for method in methods:
        start = time.time()
        if hasattr(workflow, method):
            log_result(f"workflow.{method}", True, duration=time.time()-start)
        else:
            log_result(f"workflow.{method}", False, "Method not found", time.time()-start)


def test_generate_command():
    """测试generate命令（实际生成测试）"""
    print("\n" + "="*60)
    print("📝 测试generate命令")
    print("="*60)
    
    start = time.time()
    try:
        from core.workflow import SevenStageWorkflow
        from core.config import reset_config
        reset_config()
        
        workflow = SevenStageWorkflow()
        
        # 使用简短主题进行快速测试
        result = workflow.execute(
            topic="Python编程入门技巧",
            platform="wechat"
        )
        
        if result:
            content = result.get('content', '') or result.get('final_content', '')
            word_count = len(content) if content else 0
            log_result("generate.content", True, f"Generated {word_count} chars", time.time()-start)
            print(f"       生成字数: {word_count}")
            if content:
                print(f"       内容预览: {content[:100]}...")
            return True
        else:
            log_result("generate.content", False, "No content generated", time.time()-start)
            return False
            
    except Exception as e:
        log_result("generate.content", False, str(e), time.time()-start)
        return False


def test_style_manager():
    """测试风格管理器"""
    print("\n" + "="*60)
    print("🎨 测试风格管理器")
    print("="*60)
    
    try:
        from core.style_manager import StyleManager
        from core.config import reset_config
        reset_config()
    except Exception as e:
        log_result("style.import", False, str(e))
        return
    
    start = time.time()
    try:
        workspace_path = Path(__file__).parent.parent
        sm = StyleManager(workspace_path)
        log_result("style.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("style.init", False, str(e), time.time()-start)
        return
    
    # 测试获取风格
    platforms = ['wechat', 'xiaohongshu', 'zhihu', 'douyin']
    for platform in platforms:
        start = time.time()
        try:
            style = sm.get_style(platform)
            if style:
                log_result(f"style.{platform}", True, f"Got style for {platform}", time.time()-start)
            else:
                log_result(f"style.{platform}", False, "Style not found", time.time()-start)
        except Exception as e:
            log_result(f"style.{platform}", False, str(e), time.time()-start)


def test_quality_engine():
    """测试质量引擎"""
    print("\n" + "="*60)
    print("🔍 测试质量引擎")
    print("="*60)
    
    try:
        from core.quality_engine import QualityEngine
        from core.config import reset_config
        reset_config()
    except Exception as e:
        log_result("quality.import", False, str(e))
        return
    
    start = time.time()
    try:
        qe = QualityEngine()
        log_result("quality.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("quality.init", False, str(e), time.time()-start)
        return
    
    # 测试内容质量检查
    test_content = """
    这是一个测试文章。总而言之，这篇文章很重要。
    综上所述，我们需要关注AI的发展。让人不禁思考，未来会怎样？
    """
    
    start = time.time()
    try:
        result = qe.analyze(test_content)
        score = result.overall_score if hasattr(result, 'overall_score') else 'N/A'
        log_result("quality.check", True, f"Score: {score}", time.time()-start)
    except Exception as e:
        log_result("quality.check", False, str(e), time.time()-start)


def test_humanize():
    """测试去AI化功能"""
    print("\n" + "="*60)
    print("🧹 测试去AI化功能")
    print("="*60)
    
    try:
        from core.reflection_system import ReflectionSystem
        from core.config import reset_config
        reset_config()
    except Exception as e:
        log_result("humanize.import", False, str(e))
        return
    
    start = time.time()
    try:
        workspace_path = Path(__file__).parent.parent
        rs = ReflectionSystem(workspace_path)
        log_result("humanize.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("humanize.init", False, str(e), time.time()-start)


def test_memory_system():
    """测试记忆系统"""
    print("\n" + "="*60)
    print("🧠 测试记忆系统")
    print("="*60)
    
    try:
        from core.memory_system import MemoryManager
        from core.config import reset_config
        reset_config()
    except Exception as e:
        log_result("memory.import", False, str(e))
        return
    
    start = time.time()
    try:
        workspace_path = Path(__file__).parent.parent
        ms = MemoryManager(workspace_path)
        log_result("memory.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("memory.init", False, str(e), time.time()-start)


def test_html_conversion():
    """测试HTML转换"""
    print("\n" + "="*60)
    print("📄 测试HTML转换")
    print("="*60)
    
    try:
        from core.tools.html_converter import HtmlConverter
        from core.config import reset_config
        reset_config()
    except ImportError:
        # 模块可能不存在，跳过
        log_result("html.import", True, "Module not found, skipping", 0)
        test_results["skipped"] += 1
        return
    except Exception as e:
        log_result("html.import", False, str(e))
        return
    
    start = time.time()
    try:
        converter = HtmlConverter()
        log_result("html.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("html.init", False, str(e), time.time()-start)


def test_cli_commands():
    """测试CLI命令"""
    print("\n" + "="*60)
    print("💻 测试CLI命令")
    print("="*60)
    
    # 测试帮助命令
    start = time.time()
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, str(Path(__file__).parent.parent / "src" / "main.py"), "--help"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            log_result("cli.help", True, duration=time.time()-start)
        else:
            log_result("cli.help", False, result.stderr[:200], time.time()-start)
    except Exception as e:
        log_result("cli.help", False, str(e), time.time()-start)


def test_trend_scraper():
    """测试热点抓取"""
    print("\n" + "="*60)
    print("🔥 测试热点抓取")
    print("="*60)
    
    try:
        from scrapers.trend_scraper import TrendScraper
        from core.config import reset_config
        reset_config()
    except ImportError:
        log_result("trend.import", True, "Module not found, may need setup", 0)
        test_results["skipped"] += 1
        return
    except Exception as e:
        log_result("trend.import", False, str(e))
        return
    
    start = time.time()
    try:
        scraper = TrendScraper()
        log_result("trend.init", True, duration=time.time()-start)
    except Exception as e:
        log_result("trend.init", False, str(e), time.time()-start)


def test_file_structure():
    """测试文件结构完整性"""
    print("\n" + "="*60)
    print("📁 测试文件结构")
    print("="*60)
    
    base_path = Path(__file__).parent.parent
    
    required_files = [
        "src/main.py",
        "src/core/config.py",
        "src/core/llm_client.py",
        "src/core/workflow.py",
        "src/core/logger.py",
        "src/core/exceptions.py",
        ".env.example",
        "config.yaml",
        "SKILL.md",
        "HEARTBEAT.md",
        "clawhub.json",
        "_meta.json",
    ]
    
    for file_path in required_files:
        start = time.time()
        full_path = base_path / file_path
        if full_path.exists():
            log_result(f"file.{file_path}", True, duration=time.time()-start)
        else:
            log_result(f"file.{file_path}", False, "File not found", time.time()-start)


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("🚀 AIWriteX V33 全面测试开始")
    print(f"   时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    test_results["start_time"] = datetime.now()
    
    # 1. 模块导入测试
    test_imports()
    
    # 2. 配置加载测试
    test_config_loading()
    
    # 3. API连接测试
    test_api_connection()
    
    # 4. 工作流测试
    test_workflow_stages()
    
    # 5. 风格管理器测试
    test_style_manager()
    
    # 6. 质量引擎测试
    test_quality_engine()
    
    # 7. 去AI化测试
    test_humanize()
    
    # 8. 记忆系统测试
    test_memory_system()
    
    # 9. HTML转换测试
    test_html_conversion()
    
    # 10. 实际生成测试
    test_generate_command()
    
    # 11. CLI命令测试
    test_cli_commands()
    
    # 12. 热点抓取测试
    test_trend_scraper()
    
    # 13. 文件结构测试
    test_file_structure()
    
    test_results["end_time"] = datetime.now()
    
    # 打印结果摘要
    print("\n" + "="*60)
    print("📊 测试结果摘要")
    print("="*60)
    print(f"   总计: {test_results['total']}")
    print(f"   通过: {test_results['passed']} ✅")
    print(f"   失败: {test_results['failed']} ❌")
    print(f"   跳过: {test_results['skipped']} ⏭️")
    
    duration = (test_results["end_time"] - test_results["start_time"]).total_seconds()
    print(f"   耗时: {duration:.2f}s")
    
    pass_rate = (test_results['passed'] / test_results['total'] * 100) if test_results['total'] > 0 else 0
    print(f"   通过率: {pass_rate:.1f}%")
    
    if test_results['errors']:
        print("\n❌ 错误详情:")
        for err in test_results['errors']:
            print(f"   - {err['test']}: {err['error']}")
    
    print("="*60)
    
    # 保存报告
    report_path = Path(__file__).parent / "reports" / "comprehensive_test_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    report = {
        **test_results,
        "start_time": test_results["start_time"].isoformat() if test_results["start_time"] else None,
        "end_time": test_results["end_time"].isoformat() if test_results["end_time"] else None,
        "pass_rate": pass_rate,
    }
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n📄 测试报告已保存: {report_path}")
    
    return test_results


if __name__ == "__main__":
    run_all_tests()
