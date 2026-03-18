#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX v34.0.0 快速测试脚本
专注于 LLM 调用和文章生成测试
"""

import sys
import json
import time
from datetime import datetime
from pathlib import Path

# 设置项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 测试配置
OUTPUT_DIR = PROJECT_ROOT / "tests" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

LOG_DIR = PROJECT_ROOT / "tests" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


def test_llm_client():
    """测试 LLM 客户端并生成文章"""
    print("\n" + "="*60)
    print("  Test: LLM Client")
    print("="*60)
    
    try:
        from src.core.llm_client import LLMClient
        
        # Initialize LLM client
        client = LLMClient(
            api_url="https://api.kilo.ai/api/gateway/chat/completions",
            api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbnYiOiJwcm9kdWN0aW9uIiwia2lsbFVzZXJJZCI6Im9hdXRoL2dvb2dsZToxMDIyMzM4NzE5MjY3NzIyMjQwODkiLCJhcGlUb2tlblBlcHBlciI6bnVsbCwidmVyc2lvbiI6MywiaWF0IjoxNzczNzE2Njc1LCJleHAiOjE5MzEzOTY2NzV9.eRX7Szu7zn1xrW4A26vv-GJitXA86NjBCEfmK2ERI7Y",
            model="kilo-auto/free"
        )
        
        print(f"[OK] LLM client initialized")
        print(f"  API: {client.api_url}")
        print(f"  Model: {client.model}")
        
        # Test generating article
        test_topic = "Artificial Intelligence's Impact on Future Work"
        prompt = f"""Please write a WeChat article about "{test_topic}". Requirements:
1. Attractive title
2. Easy to understand content
3. About 1500 words
4. Clear structure with subheadings"""
        
        print(f"\n[OK] Generating article...")
        print(f"  Topic: {test_topic}")
        
        start_time = time.time()
        response = client.chat(prompt, max_tokens=2000)
        duration = time.time() - start_time
        
        # Process response
        article = ""
        if hasattr(response, 'content'):
            article = response.content
        elif hasattr(response, 'text'):
            article = response.text
        elif isinstance(response, dict):
            article = response.get('content', '') or response.get('text', '')
        else:
            article = str(response)
        
        print(f"[OK] Article generated")
        print(f"  Time: {duration:.2f}s")
        print(f"  Length: {len(article) if article else 0} chars")
        
        # Save article
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = OUTPUT_DIR / f"test_article_{timestamp}.md"
        
        content = f"""# {test_topic}

> Generated: {datetime.now().isoformat()}
> Time: {duration:.2f}s
> Model: kilo-auto/free

---

{article}

---

## Test Info
- API: https://api.kilo.ai/api/gateway/chat/completions
- Model: kilo-auto/free
- Length: {len(article) if article else 0} chars
- Time: {duration:.2f}s
"""
        
        output_file.write_text(content, encoding='utf-8')
        
        print(f"\n[OK] Article saved to:")
        print(f"  {output_file}")
        
        return True, article, duration
        
    except Exception as e:
        import traceback
        print(f"\n[FAIL] LLM client test failed")
        print(f"  Error: {str(e)}")
        print(f"  Traceback: {traceback.format_exc()}")
        
        # Save error log
        error_file = LOG_DIR / f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        error_file.write_text(f"""# AIWriteX Test Error

Time: {datetime.now().isoformat()}
Error: {str(e)}

Traceback:
{traceback.format_exc()}
""", encoding='utf-8')
        
        return False, str(e), 0


def test_checklist():
    """Test checklist system"""
    print("\n" + "="*60)
    print("  Test: Checklist System")
    print("="*60)
    
    try:
        from src.tools.checklist import ChecklistManager
        
        test_dir = OUTPUT_DIR / "test_checklist"
        test_dir.mkdir(parents=True, exist_ok=True)
        
        cm = ChecklistManager(
            templates_dir=str(PROJECT_ROOT / "templates" / "checklists"),
            data_dir=str(test_dir)
        )
        
        # List templates
        templates = cm.list_templates()
        
        # Execute checklist
        if templates:
            result = cm.execute_checklist(templates[0], {"title": "Test"})
            print(f"[OK] Checklist test passed")
            print(f"  Templates: {len(templates)} available")
            print(f"  Template list: {templates}")
        else:
            print(f"[WARN] No templates, skip execution test")
            print(f"[OK] Checklist init passed")
        
        return True
        
    except Exception as e:
        import traceback
        print(f"[FAIL] Checklist test failed: {str(e)}")
        print(f"  Traceback: {traceback.format_exc()}")
        return False


def main():
    """Main function"""
    print("\n" + "="*60)
    print("  AIWriteX v34.0.0 Quick Test Suite")
    print("="*60)
    print(f"\nOutput Dir: {OUTPUT_DIR}")
    print(f"Log Dir: {LOG_DIR}")
    
    results = {}
    
    # Test checklist system first (simpler)
    results["Checklist"] = test_checklist()
    
    # Test LLM client (core test)
    llm_success, article, duration = test_llm_client()
    results["LLM"] = llm_success
    
    # Print summary
    print("\n" + "="*60)
    print("  Test Summary")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, success in results.items():
        status = "[OK]" if success else "[FAIL]"
        print(f"{status} - {name}")
    
    print("-"*60)
    print(f"Total: {passed}/{total} passed")
    
    # Save test report
    report = {
        "timestamp": datetime.now().isoformat(),
        "results": results,
        "llm_success": llm_success,
        "article_length": len(article) if article else 0,
        "duration": duration
    }
    
    report_file = LOG_DIR / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\nReport: {report_file}")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed!")
        return 0
    else:
        print(f"\n[WARN] {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
