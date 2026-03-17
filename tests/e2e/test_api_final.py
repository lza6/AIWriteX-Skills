#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API全面测试 - 使用NVIDIA API
测试所有API相关功能
"""
import sys
import os
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, 'src')

# API配置
API_URL = "https://integrate.api.nvidia.com/v1"
API_KEY = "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"
API_MODEL = "qwen/qwen3.5-122b-a10b"

# 备选模型
FALLBACK_MODELS = [
    "meta/llama3-70b-instruct",
    "nvidia/nemotron-4-340b-instruct", 
    "microsoft/phi-4",
    "google/gemma-2-27b-it"
]

print("=" * 70)
print("🚀 AIWriteX V2.0 全面API测试")
print(f"主模型: {API_MODEL}")
print("=" * 70)

# 测试结果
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
        print(f"   ✅ 通过 ({duration:.2f}s)")
    elif status == "部分":
        print(f"   ⚠️ 部分通过 ({duration:.2f}s): {message}")
    else:
        print(f"   ❌ 失败 ({duration:.2f}s): {message}")

def try_with_fallback_models(payload_template, test_name="请求"):
    """尝试主模型和备选模型"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    models = [API_MODEL] + FALLBACK_MODELS
    
    for model in models:
        payload = {**payload_template, "model": model}
        
        try:
            response = requests.post(
                f"{API_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                print(f"   📡 使用模型: {model}")
                return response.json()
            else:
                error_text = response.text
                if "DEGRADED" in error_text or "cannot be invoked" in error_text:
                    print(f"   ⚠️ 模型 {model} 降级/不可用")
                    continue
                else:
                    return {"error": f"HTTP {response.status_code}: {error_text[:100]}"}
        except Exception as e:
            print(f"   ⚠️ 模型 {model} 异常: {e}")
            continue
    
    return {"error": "所有模型都不可用"}

# ============ 测试1: API连接 ============
print("\n🧪 测试1: API连接和认证")
start = time.time()
try:
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    response = requests.get(f"{API_URL}/models", headers=headers, timeout=30)
    
    if response.status_code == 200:
        data = response.json()
        model_count = len(data.get('data', []))
        print(f"   📡 连接成功，可用模型: {model_count}个")
        log_test("API连接", "通过", f"可用模型: {model_count}", time.time() - start)
    else:
        log_test("API连接", "失败", f"状态码: {response.status_code}", time.time() - start)
except Exception as e:
    log_test("API连接", "失败", str(e), time.time() - start)

# ============ 测试2: 模型可用性检查 ============
print("\n🧪 测试2: 检查模型可用性")
start = time.time()
try:
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    available_models = []
    for model in [API_MODEL] + FALLBACK_MODELS[:2]:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": "Hi"}],
            "max_tokens": 10
        }
        try:
            response = requests.post(
                f"{API_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=20
            )
            if response.status_code == 200:
                available_models.append(model)
                print(f"   ✅ {model}: 可用")
            else:
                print(f"   ❌ {model}: 不可用 ({response.status_code})")
        except:
            print(f"   ❌ {model}: 请求失败")
    
    if available_models:
        log_test("模型可用性", "通过", f"可用: {len(available_models)}个", time.time() - start)
    else:
        log_test("模型可用性", "失败", "没有可用模型", time.time() - start)
except Exception as e:
    log_test("模型可用性", "失败", str(e), time.time() - start)

# ============ 测试3: 简单生成测试 ============
print("\n🧪 测试3: 简单内容生成")
start = time.time()
try:
    payload = {
        "messages": [{"role": "user", "content": "请用中文回复：你好"}],
        "temperature": 0.7,
        "max_tokens": 100
    }
    
    result = try_with_fallback_models(payload, "内容生成")
    
    if "choices" in result:
        content = result['choices'][0]['message']['content']
        print(f"   📝 回复: {content[:50]}...")
        log_test("内容生成", "通过", f"回复长度: {len(content)}", time.time() - start)
    else:
        log_test("内容生成", "失败", result.get("error", "未知错误"), time.time() - start)
except Exception as e:
    log_test("内容生成", "失败", str(e), time.time() - start)

# ============ 测试4: 标题生成 ============
print("\n🧪 测试4: 标题生成")
start = time.time()
try:
    payload = {
        "messages": [
            {
                "role": "system",
                "content": "你是一个专业的新媒体标题创作者。"
            },
            {
                "role": "user",
                "content": "请为'人工智能改变生活'创作1个吸引人的微信公众号标题，只输出标题本身。"
            }
        ],
        "temperature": 0.8,
        "max_tokens": 100
    }
    
    result = try_with_fallback_models(payload, "标题生成")
    
    if "choices" in result:
        content = result['choices'][0]['message']['content'].strip()
        print(f"   📝 标题: {content}")
        log_test("标题生成", "通过", f"标题: {content[:30]}", time.time() - start)
    else:
        log_test("标题生成", "失败", result.get("error", "未知错误"), time.time() - start)
except Exception as e:
    log_test("标题生成", "失败", str(e), time.time() - start)

# ============ 测试5: DeepResearch引擎 ============
print("\n🧪 测试5: DeepResearch引擎")
start = time.time()
try:
    from core.deep_research import DeepResearchEngine
    
    engine = DeepResearchEngine(
        api_key=API_KEY,
        api_url=API_URL,
        model=API_MODEL
    )
    print(f"   ✅ 引擎初始化成功")
    
    # 测试查询分解（不调用API）
    queries = engine.plan_research("人工智能在医疗领域的应用")
    print(f"   📝 分解出 {len(queries)} 个子查询")
    
    log_test("DeepResearch引擎", "通过", f"子查询数: {len(queries)}", time.time() - start)
except Exception as e:
    log_test("DeepResearch引擎", "失败", str(e), time.time() - start)
    import traceback
    traceback.print_exc()

# ============ 测试6: 响应时间测试 ============
print("\n🧪 测试6: API响应时间")
start = time.time()
try:
    payload = {
        "messages": [{"role": "user", "content": "请回复数字1"}],
        "max_tokens": 50
    }
    
    result = try_with_fallback_models(payload, "响应时间测试")
    duration = time.time() - start
    
    if "choices" in result:
        if duration < 5:
            rating = "🌟 优秀"
        elif duration < 10:
            rating = "👍 良好"
        else:
            rating = "⚠️ 较慢"
        
        print(f"   ⏱️ 响应时间: {duration:.2f}s {rating}")
        log_test("响应时间", "通过", f"{duration:.2f}s", duration)
    else:
        log_test("响应时间", "失败", result.get("error", "未知错误"), duration)
except Exception as e:
    log_test("响应时间", "失败", str(e), time.time() - start)

# ============ 测试7: 错误处理 ============
print("\n🧪 测试7: 错误处理 - 无效密钥")
start = time.time()
try:
    headers = {
        "Authorization": "Bearer invalid_key",
        "Content-Type": "application/json"
    }
    payload = {
        "model": API_MODEL,
        "messages": [{"role": "user", "content": "测试"}],
        "max_tokens": 50
    }
    
    response = requests.post(
        f"{API_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=30
    )
    
    if response.status_code == 401:
        print(f"   ✅ 正确返回401未授权")
        log_test("错误处理", "通过", "正确返回401", time.time() - start)
    else:
        log_test("错误处理", "部分", f"返回{response.status_code}而非401", time.time() - start)
except Exception as e:
    log_test("错误处理", "失败", str(e), time.time() - start)

# ============ 测试8: 内存系统 + API集成 ============
print("\n🧪 测试8: 记忆系统与API集成")
start = time.time()
try:
    import tempfile
    import shutil
    from core.memory_system import MemoryManager
    
    test_dir = tempfile.mkdtemp()
    
    # 初始化记忆系统
    memory = MemoryManager(test_dir)
    
    # 记录API调用历史
    memory.remember_preference("api_endpoint", API_URL, importance=0.9)
    memory.record_lesson(
        action="测试API连接",
        outcome="成功",
        insight=f"模型 {API_MODEL} 可用"
    )
    
    # 检索
    prefs = memory.recall_preference("api_endpoint")
    lessons = memory.get_lessons(outcome="成功")
    
    print(f"   ✅ 记忆系统正常工作")
    print(f"   📝 记录偏好: {len(prefs)}条")
    print(f"   📝 记录教训: {len(lessons)}条")
    
    shutil.rmtree(test_dir)
    
    log_test("记忆+API集成", "通过", f"偏好:{len(prefs)}, 教训:{len(lessons)}", time.time() - start)
except Exception as e:
    log_test("记忆+API集成", "失败", str(e), time.time() - start)
    import traceback
    traceback.print_exc()

# ============ 测试总结 ============
print("\n" + "=" * 70)
print("📊 全面测试总结")
print("=" * 70)

passed = sum(1 for r in test_results if r["status"] == "通过")
partial = sum(1 for r in test_results if r["status"] == "部分")
failed = sum(1 for r in test_results if r["status"] == "失败")
total = len(test_results)

print(f"\n✅ 通过: {passed}")
print(f"⚠️ 部分: {partial}")
print(f"❌ 失败: {failed}")
print(f"📊 总计: {total}")
print(f"🎯 成功率: {passed/total*100:.1f}%")

if partial > 0 or failed > 0:
    print("\n📋 详细结果:")
    for r in test_results:
        if r["status"] != "通过":
            print(f"   {r['name']}: {r['status']} - {r['message']}")

# 性能评估
total_time = sum(r["duration"] for r in test_results)
print(f"\n⏱️ 总测试时间: {total_time:.2f}s")

if passed == total:
    print("\n🌟 所有测试通过！系统运行正常。")
elif passed + partial == total:
    print("\n👍 基本功能正常，部分非关键功能受限。")
else:
    print("\n⚠️ 存在功能异常，建议检查配置和API状态。")

print("\n" + "=" * 70)
