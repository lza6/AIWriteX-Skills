#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5 增强功能测试
测试新的分层记忆、自我反思和生命周期管理系统
"""

import sys
import os
import unittest
from pathlib import Path
from datetime import datetime

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.tiered_memory import TieredMemoryManager, MemoryEntry, get_tiered_memory
from core.self_reflection import SelfReflectionSystem, ReflectionStatus, get_reflection_system
from core.lifecycle_manager import LifecycleManager, LifecycleState, get_lifecycle_manager


class TestTieredMemory(unittest.TestCase):
    """测试分层记忆系统"""
    
    @classmethod
    def setUpClass(cls):
        cls.test_dir = Path(__file__).parent.parent / "temp_test_memory"
        cls.test_dir.mkdir(exist_ok=True)
        cls.memory = TieredMemoryManager(str(cls.test_dir))
    
    def test_l0_session_state(self):
        """测试 L0 Hot RAM"""
        state = {
            "current_task": "test_article",
            "topic": "AI测试",
            "stage": 3,
            "decisions": [{"type": "topic", "content": "AI测试"}]
        }
        
        self.memory.update_session_state(state, "test")
        
        # 验证文件已创建
        self.assertTrue(self.memory.session_state_path.exists())
        
        # 验证可以读取
        read_state = self.memory.read_session_state()
        self.assertIsNotNone(read_state)
        self.assertEqual(read_state["current_task"], "test_article")
    
    def test_l1_warm_store(self):
        """测试 L1 Warm Store (SQLite)"""
        entry = MemoryEntry(
            id="test_001",
            content="测试记忆内容",
            memory_type="semantic",
            layer="L1",
            timestamp=datetime.now().isoformat(),
            tags=["test", "memory"],
            metadata={"test": True}
        )
        
        entry_id = self.memory.store_warm(entry)
        self.assertEqual(entry_id, "test_001")
        
        # 搜索
        results = self.memory.search_warm("测试", limit=5)
        self.assertGreaterEqual(len(results), 1)
    
    def test_l2_cold_store(self):
        """测试 L2 Cold Store (Markdown)"""
        entry = MemoryEntry(
            id="cold_001",
            content="冷存储测试内容",
            memory_type="episodic",
            layer="L2",
            timestamp=datetime.now().isoformat(),
            tags=["cold", "test"]
        )
        
        file_path = self.memory.store_cold(entry, "test_cold.md")
        self.assertTrue(Path(file_path).exists())
    
    def test_l3_archive(self):
        """测试 L3 Archive (MEMORY.md)"""
        self.memory.add_to_archive("测试归档内容", category="test")
        self.assertTrue(self.memory.memory_md_path.exists())
    
    def test_l4_knowledge(self):
        """测试 L4 Knowledge"""
        file_path = self.memory.store_knowledge(
            "test_rule",
            "expert_rules",
            "这是一条测试专家规则",
            {"version": "1.0", "author": "test"}
        )
        self.assertTrue(Path(file_path).exists())
    
    def test_stats(self):
        """测试统计信息"""
        stats = self.memory.get_stats()
        self.assertIn("L0_hot", stats)
        self.assertIn("L1_warm", stats)
        self.assertIn("L2_cold", stats)
        self.assertIn("L3_archive", stats)
        self.assertIn("L4_knowledge", stats)


class TestSelfReflection(unittest.TestCase):
    """测试自我反思系统"""
    
    @classmethod
    def setUpClass(cls):
        cls.test_dir = Path(__file__).parent.parent / "temp_test_reflection"
        cls.test_dir.mkdir(exist_ok=True)
        cls.reflection = SelfReflectionSystem(str(cls.test_dir), threshold_minutes=60)
    
    def test_check_never_reflected(self):
        """测试从未反思时的检查"""
        result = self.reflection.check()
        # 从未反思过，应该返回 ALERT
        self.assertEqual(result.status, ReflectionStatus.ALERT)
        self.assertIn("从未", result.message)
    
    def test_log_and_retrieve(self):
        """测试记录和检索反思"""
        lesson_id = self.reflection.log(
            tag="quality",
            miss="测试问题",
            fix="测试解决方案",
            context={"test": True}
        )
        
        self.assertIsNotNone(lesson_id)
        
        # 检索
        lessons = self.reflection.get_recent_lessons(hours=1)
        self.assertGreaterEqual(len(lessons), 1)
    
    def test_stats(self):
        """测试反思统计"""
        # 先记录一些数据
        self.reflection.log("quality", "问题1", "解决1")
        self.reflection.log("api", "问题2", "解决2")
        
        stats = self.reflection.get_stats()
        self.assertIn("total_reflections", stats)
        self.assertIn("tag_distribution", stats)
        self.assertGreaterEqual(stats["total_reflections"], 2)


class TestLifecycleManager(unittest.TestCase):
    """测试生命周期管理器"""
    
    @classmethod
    def setUpClass(cls):
        cls.test_dir = Path(__file__).parent.parent / "temp_test_lifecycle"
        cls.test_dir.mkdir(exist_ok=True)
        cls.manager = LifecycleManager(str(cls.test_dir))
    
    def test_status_stopped(self):
        """测试停止状态"""
        status = self.manager.status()
        self.assertEqual(status.state, "stopped")
        self.assertEqual(status.version, "31.5.0")
    
    def test_check(self):
        """测试健康检查"""
        results = self.manager.check()
        self.assertIn("status", results)
        self.assertIn("checks", results)
        self.assertIsInstance(results["checks"], list)


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def test_all_systems_initialization(self):
        """测试所有系统可以一起初始化"""
        test_dir = Path(__file__).parent.parent / "temp_test_integration"
        test_dir.mkdir(exist_ok=True)
        
        # 初始化所有系统
        memory = get_tiered_memory(str(test_dir))
        reflection = get_reflection_system(str(test_dir))
        lifecycle = get_lifecycle_manager(str(test_dir))
        
        # 验证都成功创建
        self.assertIsNotNone(memory)
        self.assertIsNotNone(reflection)
        self.assertIsNotNone(lifecycle)
        
        # 验证可以获取统计
        mem_stats = memory.get_stats()
        ref_stats = reflection.get_stats()
        
        self.assertIsInstance(mem_stats, dict)
        self.assertIsInstance(ref_stats, dict)


def run_tests():
    """运行所有测试"""
    print("=" * 70)
    print("AIWriteX V31.5 增强功能测试")
    print("=" * 70)
    print()
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(loader.loadTestsFromTestCase(TestTieredMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestSelfReflection))
    suite.addTests(loader.loadTestsFromTestCase(TestLifecycleManager))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print()
    print("=" * 70)
    if result.wasSuccessful():
        print("✅ 所有测试通过!")
    else:
        print(f"❌ {len(result.failures)} 个测试失败, {len(result.errors)} 个错误")
    print("=" * 70)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
