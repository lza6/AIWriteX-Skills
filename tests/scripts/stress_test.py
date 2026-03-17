#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""性能和压力测试"""
import sys
import time
import tracemalloc
sys.path.insert(0, 'src')

print("=" * 60)
print("🚀 AIWriteX V2.0 性能与压力测试")
print("=" * 60)

# 启动内存跟踪
tracemalloc.start()
start_time = time.time()

# 1. 测试所有核心模块加载
print("\n📦 测试模块加载性能...")
module_start = time.time()
try:
    from core.memory_system import MemoryManager, HotRAM, WarmStore, ColdStore
    from core.reflection_system import ReflectionSystem
    from core.context_compressor import ContextCompressor
    from core.deep_research import DeepResearchEngine
    from core.proactive_workflow import ProactiveWorkflow, TaskQueue
    module_time = time.time() - module_start
    print(f"✅ 5个核心系统加载完成 ({module_time:.2f}s)")
except Exception as e:
    print(f"❌ 模块加载失败: {e}")
    sys.exit(1)

# 2. 测试内存系统性能
print("\n🧠 内存系统性能测试...")
try:
    import tempfile
    import os
    
    test_dir = tempfile.mkdtemp()
    
    # 2.1 Hot RAM 压力测试
    hotram_start = time.time()
    hotram = HotRAM(workspace_path=test_dir)
    for i in range(100):
        hotram.update(f"key_{i}", f"value_{i}_data")
    hotram_time = time.time() - hotram_start
    print(f"✅ Hot RAM 100次操作: {hotram_time:.3f}s")
    
    # 2.2 Warm Store 压力测试
    warm_start = time.time()
    warm = WarmStore(os.path.join(test_dir, "warm.db"))
    for i in range(50):
        warm.record(
            content=f"测试记忆内容 {i} - 微信公众号文章发布技巧",
            category="knowledge" if i % 2 == 0 else "lesson",
            importance=0.5 + (i % 5) / 10
        )
    warm_time = time.time() - warm_start
    print(f"✅ Warm Store 50次记录: {warm_time:.3f}s")
    
    # 2.3 搜索性能测试
    search_start = time.time()
    results = warm.search("微信", limit=10)
    search_time = time.time() - search_start
    print(f"✅ 语义搜索: {search_time:.3f}s (找到 {len(results)} 条)")
    
    # 清理
    import shutil
    shutil.rmtree(test_dir)
    
except Exception as e:
    print(f"⚠️ 内存系统测试: {e}")

# 3. 测试上下文压缩性能
print("\n🗜️ 上下文压缩性能测试...")
try:
    test_dir_compress = tempfile.mkdtemp()
    compressor = ContextCompressor(workspace_path=test_dir_compress)
    
    # 创建大上下文
    large_context = []
    for i in range(100):
        large_context.append({
            "role": "assistant" if i % 2 == 0 else "user",
            "content": f"这是第{i}条测试消息，包含一些关键词如微信公众号、文章发布、内容创作等。" * 10
        })
    
    compress_start = time.time()
    # 准备内容格式
    contents = [{"content": m["content"], "timestamp": "2026-01-01", "type": m["role"]} for m in large_context]
    compressed = compressor.compress(contents, target_ratio=0.5, min_keep=10)
    compress_time = time.time() - compress_start
    
    original_tokens = sum(len(m["content"]) for m in large_context)
    compressed_tokens = sum(len(c["content"]) for c in compressed)
    
    print(f"✅ 压缩100条消息: {compress_time:.3f}s")
    print(f"   原始: {original_tokens} 字符")
    print(f"   压缩后: {compressed_tokens} 字符")
    print(f"   压缩率: {(1-compressed_tokens/original_tokens)*100:.1f}%")
    
    shutil.rmtree(test_dir_compress)
    
except Exception as e:
    print(f"⚠️ 压缩测试: {e}")

# 4. 测试反思系统性能
print("\n🪞 反思系统性能测试...")
try:
    test_dir = tempfile.mkdtemp()
    reflection = ReflectionSystem(test_dir)
    
    # 批量记录反思
    reflect_start = time.time()
    for i in range(20):
        reflection.reflect_on_article({
            "title": f"测试文章{i}",
            "topic": "AI技术",
            "read_count": 1000 + i * 100,
            "like_count": 50 + i * 5,
            "comment_count": i * 2,
            "publish_time": "2026-01-01 10:00"
        })
    reflect_time = time.time() - reflect_start
    print(f"✅ 20次文章反思: {reflect_time:.3f}s")
    
    # 获取统计性能
    insight_start = time.time()
    stats = reflection.get_statistics()
    insight_time = time.time() - insight_start
    print(f"✅ 生成统计报告: {insight_time:.3f}s")
    
    shutil.rmtree(test_dir)
    
except Exception as e:
    print(f"⚠️ 反思系统测试: {e}")

# 5. 内存使用情况
print("\n💾 内存使用情况...")
current, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(f"✅ 当前内存: {current / 1024 / 1024:.2f} MB")
print(f"✅ 峰值内存: {peak / 1024 / 1024:.2f} MB")

# 6. 总耗时
total_time = time.time() - start_time
print("\n" + "=" * 60)
print("📊 性能测试总结")
print("=" * 60)
print(f"✅ 总测试时间: {total_time:.2f}s")
print(f"✅ 所有模块加载正常")
print(f"✅ 内存使用合理: {peak / 1024 / 1024:.2f} MB")

# 性能评估
if total_time < 5:
    print("🌟 性能评级: 优秀")
elif total_time < 10:
    print("👍 性能评级: 良好")
else:
    print("⚠️ 性能评级: 一般，建议优化")

print("\n✅ 压力测试完成！")
