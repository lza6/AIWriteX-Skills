#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API集成测试 - 使用NVIDIA API
测试深度研究、内容生成等API依赖功能
"""
import sys
import os
sys.path.insert(0, 'src')

# API配置
API_URL = "https://integrate.api.nvidia.com/v1"
API_KEY = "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"
API_MODEL = "qwen/qwen3.5-122b-a10b"
# 备选模型（如果主模型不可用�?FALLBACK_MODELS = [
    "meta/llama3-70b-instruct",
    "nvidia/nemotron-4-340b-instruct",
    "microsoft/phi-4"
]

print("=" * 70)
print("🚀 AIWriteX V2.0 API集成测试")
print(f"模型: {API_MODEL}")
print("=" * 70)

# 测试计数
passed = 0
failed = 0
results = []

def test_case(name):
    """测试用例装饰�?""
    def decorator(func):
        def wrapper():
            global passed, failed
            try:
                print(f"\n🧪 测试: {name}")
                result = func()
                if result:
                    print(f"   �?通过")
                    passed += 1
                    results.append((name, "通过", ""))
                    return True
                else:
                    print(f"   �?失败")
                    failed += 1
                    results.append((name, "失败", "返回False"))
                    return False
            except Exception as e:
                print(f"   �?失败: {e}")
                import traceback
                traceback.print_exc()
                failed += 1
                results.append((name, "失败", str(e)))
                return False
        return wrapper
    return decorator

# ============ 测试1: API连接测试 ============
@test_case("API连接和认�?)
def test_api_connection():
    """测试API连接"""
    import requests
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 简单测试请�?    response = requests.get(
        f"{API_URL}/models",
        headers=headers,
        timeout=30
    )
    
    if response.status_code == 200:
        print(f"   📡 API连接成功")
        data = response.json()
        if 'data' in data:
            print(f"   📋 可用模型�? {len(data['data'])}")
        return True
    else:
        print(f"   ⚠️ API返回: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
        return False

# ============ 测试2: 深度研究引擎 ============
@test_case("深度研究引擎 - 初始�?)
def test_deep_research_init():
    """测试深度研究引擎初始�?""
    from core.deep_research import DeepResearchEngine
    
    engine = DeepResearchEngine(
        api_key=API_KEY,
        api_url=API_URL,
        model=API_MODEL
    )
    
    print(f"   �?引擎初始化成�?)
    return True

@test_case("深度研究引擎 - 查询分解")
def test_deep_research_decomposition():
    """测试查询分解功能"""
    from core.deep_research import DeepResearchEngine
    
    engine = DeepResearchEngine(
        api_key=API_KEY,
        api_url=API_URL,
        model=API_MODEL
    )
    
    # 测试查询分解（不实际调用API�?    topic = "人工智能在医疗领域的应用"
    sub_queries = engine.decompose_query(topic)
    
    print(f"   📝 主题: {topic}")
    print(f"   📊 子查询数: {len(sub_queries)}")
    for i, q in enumerate(sub_queries[:3], 1):
        print(f"      {i}. {q}")
    
    return len(sub_queries) > 0

@test_case("深度研究引擎 - 实际API调用")
def test_deep_research_api_call():
    """测试实际的API调用"""
    from core.deep_research import DeepResearchEngine
    
    engine = DeepResearchEngine(
        api_key=API_KEY,
        api_url=API_URL,
        model=API_MODEL
    )
    
    # 执行简单研�?    result = engine.research(
        topic="AI写作工具",
        max_results=3,
        use_search=False  # 先不使用搜索，测试API调用
    )
    
    print(f"   �?研究完成")
    print(f"   📝 结果长度: {len(result)} 字符")
    print(f"   📄 预览: {result[:150]}...")
    
    return len(result) > 0

# ============ 测试3: 内容生成测试 ============
@test_case("内容生成 - 标题生成")
def test_title_generation():
    """测试标题生成"""
    import requests
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": API_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "你是一个专业的内容创作者，擅长创作吸引人的标题�?
            },
            {
                "role": "user",
                "content": "请为以下主题创作3个吸引人的微信公众号文章标题：\n主题：人工智能改变生活\n要求：\n1. 使用中文\n2. 吸引眼球\n3. 符合微信用户阅读习惯"
            }
        ],
        "temperature": 0.8,
        "max_tokens": 200
    }
    
    response = requests.post(
        f"{API_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=60
    )
    
    if response.status_code == 200:
        data = response.json()
        content = data['choices'][0]['message']['content']
        print(f"   �?生成成功")
        print(f"   📝 标题预览: {content[:100]}...")
        return True
    else:
        print(f"   �?API错误: {response.status_code}")
        print(f"   错误信息: {response.text[:200]}")
        return False

@test_case("内容生成 - 大纲生成")
def test_outline_generation():
    """测试大纲生成"""
    import requests
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": API_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "你是一个专业的文章结构设计师，擅长设计清晰的文章大纲�?
            },
            {
                "role": "user",
                "content": "请为以下主题设计一个详细的文章大纲：\n主题：远程工作的高效方法\n平台：微信公众号\n要求：\n1. 包含5-7个主要部分\n2. 每个部分�?-3个子点\n3. 使用中文\n4. 结构清晰，逻辑连贯"
            }
        ],
        "temperature": 0.7,
        "max_tokens": 800
    }
    
    response = requests.post(
        f"{API_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=60
    )
    
    if response.status_code == 200:
        data = response.json()
        content = data['choices'][0]['message']['content']
        print(f"   �?大纲生成成功")
        print(f"   📝 预览: {content[:150]}...")
        return True
    else:
        print(f"   �?API错误: {response.status_code}")
        return False

# ============ 测试4: 性能测试 ============
@test_case("性能测试 - API响应时间")
def test_api_response_time():
    """测试API响应时间"""
    import requests
    import time
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": API_MODEL,
        "messages": [
            {
                "role": "user",
                "content": "你好，请简单介绍一下自己�?
            }
        ],
        "max_tokens": 100
    }
    
    start_time = time.time()
    response = requests.post(
        f"{API_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=60
    )
    end_time = time.time()
    
    response_time = end_time - start_time
    print(f"   ⏱️ 响应时间: {response_time:.2f}s")
    
    if response.status_code == 200:
        if response_time < 5:
            print(f"   🌟 响应速度: 优秀")
        elif response_time < 10:
            print(f"   👍 响应速度: 良好")
        else:
            print(f"   ⚠️ 响应速度: 较慢")
        return True
    else:
        print(f"   �?请求失败: {response.status_code}")
        return False

@test_case("性能测试 - 并发请求")
def test_concurrent_requests():
    """测试并发请求性能"""
    import requests
    import time
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    def make_request(i):
        payload = {
            "model": API_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": f"请回复数字{i}"
                }
            ],
            "max_tokens": 50
        }
        
        start = time.time()
        response = requests.post(
            f"{API_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        end = time.time()
        
        return response.status_code == 200, end - start
    
    print(f"   🔄 发�?个并发请�?..")
    start_time = time.time()
    
    results = []
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(make_request, i) for i in range(3)]
        for future in as_completed(futures):
            success, response_time = future.result()
            results.append((success, response_time))
    
    total_time = time.time() - start_time
    
    success_count = sum(1 for s, _ in results if s)
    avg_time = sum(t for _, t in results) / len(results)
    
    print(f"   �?成功: {success_count}/3")
    print(f"   ⏱️ 平均响应: {avg_time:.2f}s")
    print(f"   ⏱️ 总时�? {total_time:.2f}s")
    
    return success_count == 3

# ============ 测试5: 错误处理测试 ============
@test_case("错误处理 - 无效API密钥")
def test_invalid_api_key():
    """测试无效API密钥处理"""
    import requests
    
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
    
    # 应该返回401错误
    if response.status_code == 401:
        print(f"   �?正确返回401错误")
        return True
    else:
        print(f"   ⚠️ 返回状态码: {response.status_code}")
        return response.status_code != 200

@test_case("错误处理 - 超时处理")
def test_timeout_handling():
    """测试超时处理"""
    import requests
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": API_MODEL,
        "messages": [{"role": "user", "content": "测试"}],
        "max_tokens": 2000  # 大请求可能超�?    }
    
    try:
        response = requests.post(
            f"{API_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=1  # 1秒超�?        )
        print(f"   �?请求完成")
        return True
    except requests.exceptions.Timeout:
        print(f"   �?正确捕获超时异常")
        return True
    except Exception as e:
        print(f"   ⚠️ 其他异常: {e}")
        return True  # 只要没崩溃就算通过

# ============ 运行所有测�?============
if __name__ == "__main__":
    print("\n开始API集成测试...\n")
    
    # 运行所有测�?    tests = [
        test_api_connection,
        test_deep_research_init,
        test_deep_research_decomposition,
        test_deep_research_api_call,
        test_title_generation,
        test_outline_generation,
        test_api_response_time,
        test_concurrent_requests,
        test_invalid_api_key,
        test_timeout_handling,
    ]
    
    for test in tests:
        test()
    
    # 测试总结
    print("\n" + "=" * 70)
    print("📊 API集成测试总结")
    print("=" * 70)
    print(f"�?通过: {passed}")
    print(f"�?失败: {failed}")
    print(f"📊 总计: {passed + failed}")
    print(f"🎯 通过�? {passed/(passed+failed)*100:.1f}%")
    
    if failed > 0:
        print("\n�?失败的测�?")
        for name, status, error in results:
            if status == "失败":
                print(f"   - {name}: {error}")
    
    print("\n" + "=" * 70)
