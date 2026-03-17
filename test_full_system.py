#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 全功能测试套件
测试所有核心模块的功能是否正常工作
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
import io

# 修复 Windows Unicode 输出问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 设置工作目录
WORKSPACE = Path(r"C:\Users\Administrator.DESKTOP-EGNE9ND\Desktop\skills开发\aiwritex")
sys.path.insert(0, str(WORKSPACE / "src"))

# 切换到工作目录
os.chdir(WORKSPACE)

# 设置环境变量
os.environ['AIWRITE_API_URL'] = 'https://api.kilo.ai/api/gateway/chat/completions'
os.environ['AIWRITE_API_KEY'] = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbnYiOiJwcm9kdWN0aW9uIiwia2lsbFVzZXJJZCI6Im9hdXRoL2dvb2dsZToxMDIyMzM4NzE5MjY3NzIyMjQwODkiLCJhcGlUb2tlblBlcHBlciI6bnVsbCwidmVyc2lvbiI6MywiaWF0IjoxNzczNzE2Njc1LCJleHAiOjE5MzEzOTY2NzV9.eRX7Szu7zn1xrW4A26vv-GJitXA86NjBCEfmK2ERI7Y'
os.environ['AIWRITE_MODEL'] = 'kilo-auto/free'
os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'
os.environ['IMAGE_PROVIDER'] = 'comfyui'

class TestResult:
    def __init__(self):
        self.results = []
    
    def add(self, name: str, passed: bool, message: str = ""):
        status = "✅ PASS" if passed else "❌ FAIL"
        self.results.append(f"{status} | {name}")
        if message:
            self.results.append(f"       └─ {message}")
    
    def print_summary(self):
        print("\n" + "=" * 60)
        print("AIWriteX 测试结果汇总")
        print("=" * 60)
        for r in self.results:
            print(r)
        
        passed = sum(1 for r in self.results if "PASS" in r)
        total = len([r for r in self.results if "PASS" in r or "FAIL" in r])
        print("=" * 60)
        print(f"总计: {passed}/{total} 通过")
        print("=" * 60)

def test_config_loading():
    """测试配置加载"""
    result = TestResult()
    print("\n📋 测试 1: 配置加载")
    print("-" * 40)
    
    try:
        from core.config import Config, get_config
        
        # 重置配置单例
        Config._instance = None
        Config._initialized = False
        
        # 加载配置
        config = get_config()
        
        # 检查配置
        ai_config = config.get_ai_config()
        
        result.add("配置加载", True, f"API URL: {ai_config.api_url}")
        result.add("API Key 加载", len(ai_config.api_key) > 0, f"Key 长度: {len(ai_config.api_key)}")
        result.add("Model 设置", ai_config.model == "kilo-auto/free", f"Model: {ai_config.model}")
        
    except Exception as e:
        result.add("配置加载", False, str(e))
    
    return result

def test_llm_connection():
    """测试 LLM API 连接"""
    result = TestResult()
    print("\n📡 测试 2: LLM API 连接")
    print("-" * 40)
    
    try:
        from core.llm_client import LLMClient, get_llm_client
        
        client = get_llm_client()
        
        # 简单测试
        response = client.simple_chat(
            "你好，请用一句话介绍自己",
            system_prompt="你是一个友好的AI助手"
        )
        
        if response and len(response) > 0:
            result.add("LLM 连接", True, f"响应长度: {len(response)}")
            result.add("LLM 响应有效", len(response) > 10, f"响应: {response[:50]}...")
        else:
            result.add("LLM 连接", False, "空响应")
            
    except Exception as e:
        result.add("LLM 连接", False, str(e))
    
    return result

def test_deep_research():
    """测试深度研究功能"""
    result = TestResult()
    print("\n🔍 测试 3: 深度研究系统")
    print("-" * 40)
    
    try:
        from core.deep_research import DeepResearchEngine
        
        engine = DeepResearchEngine()
        
        # 测试研究规划
        topic = "人工智能的未来发展"
        queries = engine.plan_research(topic)
        
        if queries and len(queries) > 0:
            result.add("研究规划", True, f"生成 {len(queries)} 个子问题")
            result.add("子问题有效", all(len(q) > 5 for q in queries), f"第一个问题: {queries[0][:30]}...")
        else:
            result.add("研究规划", False, "未生成子问题")
        
    except Exception as e:
        result.add("深度研究", False, str(e))
    
    return result

def test_image_generator():
    """测试图像生成功能"""
    result = TestResult()
    print("\n🖼️ 测试 4: 图像生成")
    print("-" * 40)
    
    try:
        from tools.image_generator import generate_images, _generate_comfyui
        
        # 测试 ComfyUI 连接
        import requests
        
        host = os.environ.get('COMFYUI_HOST', '127.0.0.1:8000')
        
        try:
            # 检查 ComfyUI 是否运行
            response = requests.get(f"http://{host}/system_stats", timeout=5)
            comfy_running = response.status_code == 200
        except:
            comfy_running = False
        
        if comfy_running:
            result.add("ComfyUI 连接", True, "ComfyUI 服务正在运行")
            
            # 尝试生成图片
            images = generate_images("未来科技城市", count=1, size="512x768", output_dir=WORKSPACE / "test_output")
            result.add("图像生成", len(images) > 0, f"生成 {len(images)} 张图片")
        else:
            result.add("ComfyUI 连接", False, "ComfyUI 服务未运行或无法连接")
            result.add("图像生成", False, "跳过（ComfyUI 不可用）")
            
    except Exception as e:
        result.add("图像生成", False, str(e))
    
    return result

def test_task_queue():
    """测试任务队列"""
    result = TestResult()
    print("\n📬 测试 5: 任务队列")
    print("-" * 40)
    
    try:
        from core.task_queue import WritingTaskQueue, TaskStatus
        
        queue = WritingTaskQueue()
        
        # 添加任务
        task_id = queue.add_task(
            topic="测试任务",
            platform="wechat",
            priority=3
        )
        
        result.add("添加任务", task_id is not None, f"Task ID: {task_id}")
        
        # 获取任务
        task = queue.get_task(task_id)
        result.add("获取任务", task is not None, f"任务主题: {task.topic if task else 'N/A'}")
        
        # 列出任务
        tasks = queue.list_tasks()
        result.add("列出任务", len(tasks) > 0, f"任务数量: {len(tasks)}")
        
    except Exception as e:
        result.add("任务队列", False, str(e))
    
    return result

def test_content_calendar():
    """测试内容日历"""
    result = TestResult()
    print("\n📅 测试 6: 内容日历")
    print("-" * 40)
    
    try:
        from core.content_calendar import ContentCalendar, ContentItem
        
        calendar = ContentCalendar()
        
        # 生成计划
        items = calendar.create_weekly_plan(
            posts_per_week=5
        )
        
        result.add("生成周计划", len(items) > 0, f"生成 {len(items)} 个内容项")
        
        # 获取近期内容
        upcoming = calendar.get_upcoming(days=7)
        result.add("获取近期内容", True, f"近期内容: {len(upcoming)} 个")
        
    except Exception as e:
        result.add("内容日历", False, str(e))
    
    return result

def test_cron_system():
    """测试定时任务系统"""
    result = TestResult()
    print("\n⏰ 测试 7: 定时任务系统")
    print("-" * 40)
    
    try:
        from core.cron_system import CronSystem, get_cron_system
        
        system = get_cron_system(workspace=WORKSPACE)
        
        # 列出任务
        tasks = system.tasks
        result.add("Cron 系统加载", True, f"当前任务数: {len(tasks)}")
        
        # 测试调度
        task_id = system.schedule(
            description="测试定时任务",
            time_expr="每天 10:00",
            command="test_command",
            target="main"
        )
        
        result.add("任务调度", task_id is not None, f"Task ID: {task_id}")
        
    except Exception as e:
        result.add("定时任务系统", False, str(e))
    
    return result

def test_memory_system():
    """测试记忆系统"""
    result = TestResult()
    print("\n🧠 测试 8: 记忆系统")
    print("-" * 40)
    
    try:
        from core.memory_system import get_memory_manager, MemoryManager
        
        memory = get_memory_manager(workspace_path=WORKSPACE)
        
        # 存储记忆
        memory_id = memory.store(
            content="测试记忆内容",
            category="test",
            importance=0.5
        )
        
        result.add("存储记忆", memory_id is not None, f"Memory ID: {memory_id}")
        
        # 搜索记忆 - 使用正确的 API
        results = memory.retrieve(query="测试")
        result.add("搜索记忆", True, f"找到 {len(results)} 条记忆")
        
    except Exception as e:
        result.add("记忆系统", False, str(e))
    
    return result

def test_workflow():
    """测试工作流"""
    result = TestResult()
    print("\n🔄 测试 9: 工作流系统")
    print("-" * 40)
    
    try:
        from core.workflow import create_workflow, SevenStageWorkflow
        
        engine = create_workflow(with_scraper=False, with_publisher=False)
        
        # 获取可用阶段
        stages = engine.stages
        
        result.add("工作流加载", len(stages) > 0, f"可用阶段: {len(stages)} 个")
        
    except Exception as e:
        result.add("工作流系统", False, str(e))
    
    return result

def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("🚀 AIWriteX 全功能测试套件")
    print("=" * 60)
    print(f"工作目录: {WORKSPACE}")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    all_results = []
    
    # 运行所有测试
    all_results.append(test_config_loading())
    all_results.append(test_llm_connection())
    all_results.append(test_deep_research())
    all_results.append(test_image_generator())
    all_results.append(test_task_queue())
    all_results.append(test_content_calendar())
    all_results.append(test_cron_system())
    all_results.append(test_memory_system())
    all_results.append(test_workflow())
    
    # 打印汇总
    print("\n")
    for r in all_results:
        r.print_summary()
    
    # 统计
    total_passed = sum(1 for r in all_results for res in r.results if "PASS" in res)
    total_failed = sum(1 for r in all_results for res in r.results if "FAIL" in res)
    
    print(f"\n🎯 最终结果: {total_passed} 通过, {total_failed} 失败")
    
    return total_failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
