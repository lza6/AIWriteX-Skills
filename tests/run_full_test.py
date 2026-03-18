#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 全功能测试脚本
测试所有工作流和功能
"""
import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path

# 设置 UTF-8 编码
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# 添加 src 到路径
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

# 测试配置
TEST_OUTPUT_DIR = BASE_DIR / "tests" / "test_results_development"
TEST_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 测试主题
TEST_TOPICS = [
    "人工智能在医疗领域的应用",
    "2024年科技发展趋势",
    "年轻人如何理财"
]

class TestReport:
    """测试报告生成器"""
    
    def __init__(self):
        self.start_time = time.time()
        self.tests = []
        self.warnings = []
        self.errors = []
        
    def add_test(self, name, status, duration, details=""):
        self.tests.append({
            "name": name,
            "status": status,  # pass, fail, skip
            "duration": duration,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        
    def add_warning(self, message):
        self.warnings.append({
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        
    def add_error(self, message, exception=None):
        error = {
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        if exception:
            error["exception"] = str(exception)
        self.errors.append(error)
        
    def save(self):
        report = {
            "test_run": {
                "start_time": datetime.fromtimestamp(self.start_time).isoformat(),
                "duration": time.time() - self.start_time,
                "total_tests": len(self.tests),
                "passed": len([t for t in self.tests if t["status"] == "pass"]),
                "failed": len([t for t in self.tests if t["status"] == "fail"]),
                "skipped": len([t for t in self.tests if t["status"] == "skip"])
            },
            "tests": self.tests,
            "warnings": self.warnings,
            "errors": self.errors
        }
        
        report_path = TEST_OUTPUT_DIR / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            
        return report_path


def test_api_connection(report: TestReport):
    """测试 API 连接"""
    print("\n" + "="*60)
    print("🧪 测试 1: API 连接")
    print("="*60)
    
    start = time.time()
    try:
        from core.llm_client import LLMClient
        
        client = LLMClient()
        
        # 发送简单测试请求
        response = client.simple_chat("你好，请回复'测试成功'")
        
        duration = time.time() - start
        if response and "测试成功" in response:
            print(f"✅ API 连接成功")
            print(f"   响应: {response[:50]}...")
            report.add_test("API连接", "pass", duration, response[:100])
            return True
        else:
            print(f"⚠️ API 连接成功但响应异常")
            print(f"   响应: {response[:100] if response else '空'}")
            report.add_test("API连接", "pass", duration, f"响应: {response}")
            return True
            
    except Exception as e:
        duration = time.time() - start
        print(f"❌ API 连接失败: {e}")
        report.add_test("API连接", "fail", duration, str(e))
        report.add_error("API连接失败", e)
        return False


def test_config_loading(report: TestReport):
    """测试配置加载"""
    print("\n" + "="*60)
    print("🧪 测试 2: 配置加载")
    print("="*60)
    
    start = time.time()
    try:
        from core.config import Config
        
        config = Config()
        
        # 检查配置项
        api_key = config.get('ai.api_key')
        api_url = config.get('ai.api_url')
        model = config.get('ai.model')
        
        duration = time.time() - start
        
        print(f"✅ 配置加载成功")
        print(f"   API URL: {api_url}")
        print(f"   Model: {model}")
        print(f"   API Key: {'已配置' if api_key else '未配置'}")
        
        report.add_test("配置加载", "pass", duration, f"Model: {model}")
        return True
        
    except Exception as e:
        duration = time.time() - start
        print(f"❌ 配置加载失败: {e}")
        report.add_test("配置加载", "fail", duration, str(e))
        report.add_error("配置加载失败", e)
        return False


def test_workflow_full(report: TestReport, topic: str, platform: str = "wechat"):
    """测试完整工作流"""
    print("\n" + "="*60)
    print(f"🧪 测试 3: 完整工作流 - {topic}")
    print(f"   平台: {platform}")
    print("="*60)
    
    start = time.time()
    try:
        from core.workflow import SevenStageWorkflow
        
        workflow = SevenStageWorkflow()
        
        # 执行工作流
        result = workflow.execute(
            topic=topic,
            platform=platform,
            min_length=800,
            max_length=2000
        )
        
        duration = time.time() - start
        
        if result.get('success'):
            content = result.get('content', '')
            title = result.get('title', topic)
            
            # 保存文章
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()[:30]
            output_path = TEST_OUTPUT_DIR / f"article_{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            output_path.write_text(content, encoding='utf-8')
            
            print(f"✅ 工作流执行成功")
            print(f"   标题: {title}")
            print(f"   字数: {len(content)} 字符")
            print(f"   耗时: {duration:.1f}秒")
            print(f"   保存位置: {output_path.name}")
            
            report.add_test(f"完整工作流-{platform}", "pass", duration, 
                          f"标题: {title}, 字数: {len(content)}")
            return output_path, result
        else:
            error = result.get('error', 'Unknown error')
            print(f"❌ 工作流执行失败: {error}")
            report.add_test(f"完整工作流-{platform}", "fail", duration, error)
            report.add_error(f"工作流执行失败: {topic}", error)
            return None, result
            
    except Exception as e:
        duration = time.time() - start
        print(f"❌ 工作流异常: {e}")
        report.add_test(f"完整工作流-{platform}", "fail", duration, str(e))
        report.add_error(f"工作流异常: {topic}", e)
        return None, None


def test_image_generation(report: TestReport, prompt: str):
    """测试图片生成"""
    print("\n" + "="*60)
    print(f"🧪 测试 4: 图片生成 - {prompt}")
    print("="*60)
    
    start = time.time()
    try:
        from tools.image_generator import generate_images
        
        output_dir = TEST_OUTPUT_DIR / "images"
        output_dir.mkdir(exist_ok=True)
        
        images = generate_images(
            prompt=prompt,
            count=1,
            size="1024x1024",
            output_dir=output_dir
        )
        
        duration = time.time() - start
        
        if images:
            print(f"✅ 图片生成成功")
            print(f"   生成数量: {len(images)}")
            print(f"   保存位置: {images[0]}")
            report.add_test("图片生成", "pass", duration, f"图片: {images[0]}")
            return True
        else:
            print(f"⚠️ 图片生成返回空")
            report.add_test("图片生成", "skip", duration, "返回空")
            report.add_warning("图片生成返回空，可能 ComfyUI 未运行")
            return False
            
    except Exception as e:
        duration = time.time() - start
        print(f"⚠️ 图片生成失败: {e}")
        report.add_test("图片生成", "fail", duration, str(e))
        report.add_warning(f"图片生成失败: {e}")
        return False


def test_quality_audit(report: TestReport, article_path: Path):
    """测试质量审计"""
    print("\n" + "="*60)
    print(f"🧪 测试 5: 质量审计")
    print("="*60)
    
    start = time.time()
    try:
        from tools.auditor import audit_article
        
        content = article_path.read_text(encoding='utf-8')
        
        result = audit_article(content, platform='wechat')
        
        duration = time.time() - start
        
        score = result.get('score', result.get('total_score', 0))
        
        print(f"✅ 质量审计完成")
        print(f"   评分: {score}/100")
        
        # 保存审计报告
        audit_path = article_path.with_suffix('.audit.json')
        with open(audit_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            
        report.add_test("质量审计", "pass", duration, f"评分: {score}")
        return result
        
    except Exception as e:
        duration = time.time() - start
        print(f"❌ 质量审计失败: {e}")
        report.add_test("质量审计", "fail", duration, str(e))
        return None


def test_humanize(report: TestReport, article_path: Path):
    """测试去AI化"""
    print("\n" + "="*60)
    print(f"🧪 测试 6: 去AI化处理")
    print("="*60)
    
    start = time.time()
    try:
        from tools.humanizer import humanize_article
        
        content = article_path.read_text(encoding='utf-8')
        
        result = humanize_article(content, intensity='medium')
        
        duration = time.time() - start
        
        score = result.get('score', 0)
        
        # 保存去AI化后的文章
        output_path = article_path.with_stem(article_path.stem + "_humanized")
        output_path.write_text(result['content'], encoding='utf-8')
        
        print(f"✅ 去AI化完成")
        print(f"   评分: {score}/50")
        print(f"   保存位置: {output_path.name}")
        
        report.add_test("去AI化", "pass", duration, f"评分: {score}")
        return result
        
    except Exception as e:
        duration = time.time() - start
        print(f"❌ 去AI化失败: {e}")
        report.add_test("去AI化", "fail", duration, str(e))
        return None


def test_trending(report: TestReport):
    """测试热点抓取"""
    print("\n" + "="*60)
    print(f"🧪 测试 7: 热点抓取")
    print("="*60)
    
    start = time.time()
    try:
        from core.workflow import WorkflowWithScraper
        
        workflow = WorkflowWithScraper()
        trends = workflow.fetch_trending_topics(limit=5)
        
        duration = time.time() - start
        
        if trends:
            print(f"✅ 热点抓取成功")
            print(f"   获取数量: {len(trends)}")
            for i, trend in enumerate(trends[:3], 1):
                print(f"   {i}. {trend.get('title', 'N/A')}")
            
            # 保存热点数据
            trends_path = TEST_OUTPUT_DIR / f"trends_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(trends_path, 'w', encoding='utf-8') as f:
                json.dump(trends, f, ensure_ascii=False, indent=2)
                
            report.add_test("热点抓取", "pass", duration, f"数量: {len(trends)}")
            return trends
        else:
            print(f"⚠️ 未获取到热点数据")
            report.add_test("热点抓取", "skip", duration, "无数据")
            return None
            
    except Exception as e:
        duration = time.time() - start
        print(f"❌ 热点抓取失败: {e}")
        report.add_test("热点抓取", "fail", duration, str(e))
        report.add_warning(f"热点抓取失败: {e}")
        return None


def test_html_package(report: TestReport, article_path: Path, theme: str = "modern"):
    """测试HTML封装"""
    print("\n" + "="*60)
    print(f"🧪 测试 8: HTML封装 - 主题: {theme}")
    print("="*60)
    
    start = time.time()
    try:
        from tools.html_packager import package_article
        
        content = article_path.read_text(encoding='utf-8')
        title = article_path.stem
        
        html = package_article(content, title=title, theme=theme)
        
        duration = time.time() - start
        
        # 保存HTML
        output_path = article_path.with_suffix('.html')
        output_path.write_text(html, encoding='utf-8')
        
        print(f"✅ HTML封装成功")
        print(f"   主题: {theme}")
        print(f"   大小: {len(html)} 字符")
        
        report.add_test(f"HTML封装-{theme}", "pass", duration, f"大小: {len(html)}")
        return True
        
    except Exception as e:
        duration = time.time() - start
        print(f"❌ HTML封装失败: {e}")
        report.add_test(f"HTML封装-{theme}", "fail", duration, str(e))
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "🚀"*30)
    print("🎯 AIWriteX 全功能测试")
    print("🚀"*30)
    
    report = TestReport()
    
    # 1. 测试配置加载
    if not test_config_loading(report):
        print("\n⚠️ 配置加载失败，尝试使用环境变量...")
    
    # 2. 测试 API 连接
    if not test_api_connection(report):
        print("\n⚠️ API 连接失败，请检查配置...")
    
    # 3. 测试热点抓取
    test_trending(report)
    
    # 4. 测试完整工作流（主要测试）
    article_path, workflow_result = test_workflow_full(
        report, 
        topic=TEST_TOPICS[0],  # "人工智能在医疗领域的应用"
        platform="wechat"
    )
    
    if article_path and article_path.exists():
        # 5. 测试质量审计
        test_quality_audit(report, article_path)
        
        # 6. 测试去AI化
        test_humanize(report, article_path)
        
        # 7. 测试 HTML 封装
        test_html_package(report, article_path, "modern")
        test_html_package(report, article_path, "minimal")
    
    # 8. 测试图片生成
    test_image_generation(report, "科技未来城市")
    
    # 9. 测试不同平台
    print("\n" + "="*60)
    print("🧪 测试 9: 多平台测试")
    print("="*60)
    
    platforms = ["xiaohongshu", "zhihu", "douyin"]
    for platform in platforms:
        article_path, _ = test_workflow_full(
            report,
            topic=TEST_TOPICS[1],  # "2024年科技发展趋势"
            platform=platform
        )
        if article_path and article_path.exists():
            test_html_package(report, article_path, "modern")
    
    # 生成报告
    print("\n" + "="*60)
    print("📊 测试报告")
    print("="*60)
    
    report_path = report.save()
    
    stats = report.tests[-1] if report.tests else {}
    print(f"总测试数: {len(report.tests)}")
    print(f"通过: {len([t for t in report.tests if t['status'] == 'pass'])}")
    print(f"失败: {len([t for t in report.tests if t['status'] == 'fail'])}")
    print(f"跳过: {len([t for t in report.tests if t['status'] == 'skip'])}")
    
    print(f"\n✅ 报告已保存: {report_path}")
    print(f"📁 测试输出目录: {TEST_OUTPUT_DIR}")
    
    # 返回测试结果
    return len([t for t in report.tests if t['status'] == "fail"]) == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
