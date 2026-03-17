#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
V31.6 新功能测试套件
测试内容:
- 内容日历系统 (content_calendar)
- 决策支持框架 (decision_framework)
- 提醒系统 (reminder_system)
- 日记系统 (diary_system)
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import unittest
import tempfile
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from core.content_calendar import ContentCalendar, get_content_calendar
from core.decision_framework import DecisionFramework, get_decision_framework
from core.reminder_system import ReminderSystem, get_reminder_system
from core.diary_system import DiarySystem, get_diary_system


class TestContentCalendar(unittest.TestCase):
    """测试内容日历系统"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.calendar = ContentCalendar(self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_create_weekly_plan(self):
        """测试创建周计划"""
        items = self.calendar.create_weekly_plan(
            week_start="2026-03-17",  # 下周一
            posts_per_week=3,
            platforms=["wechat", "xiaohongshu"]
        )
        
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0].platform, "wechat")
        self.assertEqual(items[0].status, "planned")
    
    def test_get_upcoming(self):
        """测试获取未来计划"""
        # 创建一些计划
        self.calendar.create_weekly_plan(posts_per_week=2)
        
        # 获取未来计划
        upcoming = self.calendar.get_upcoming(days=30)
        self.assertGreaterEqual(len(upcoming), 2)
    
    def test_get_stats(self):
        """测试获取统计信息"""
        self.calendar.create_weekly_plan(posts_per_week=3)
        
        stats = self.calendar.get_stats()
        self.assertEqual(stats['total'], 3)
        self.assertEqual(stats['planned'], 3)
        self.assertIn('by_platform', stats)
        self.assertIn('by_pillar', stats)


class TestDecisionFramework(unittest.TestCase):
    """测试决策支持框架"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.framework = DecisionFramework(self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_decision_matrix(self):
        """测试决策矩阵"""
        result = self.framework.decision_matrix(
            question="选择哪个平台发布?",
            options=["微信公众号", "小红书", "知乎"],
            criteria=["受众匹配", "内容形式", "互动性"],
            weights=[0.4, 0.3, 0.3]
        )
        
        self.assertIsNotNone(result.recommendation)
        self.assertGreater(result.confidence, 0)
        self.assertEqual(len(result.options), 3)
    
    def test_swot_analysis(self):
        """测试SWOT分析"""
        analysis = self.framework.swot_analysis(
            topic="AI写作工具推广",
            strengths=["技术领先", "用户基础好"],
            weaknesses=["品牌知名度低"],
            opportunities=["市场需求大"],
            threats=["竞争激烈"]
        )
        
        self.assertEqual(analysis['topic'], "AI写作工具推广")
        self.assertEqual(len(analysis['strengths']), 2)
        self.assertIn('strategies', analysis)
    
    def test_pros_cons_analysis(self):
        """测试优缺点分析"""
        analysis = self.framework.pros_cons_analysis(
            question="是否应该尝试新平台?",
            option="尝试小红书"
        )
        
        self.assertEqual(analysis['option'], "尝试小红书")
        self.assertGreater(len(analysis['pros']), 0)
        self.assertGreater(len(analysis['cons']), 0)


class TestReminderSystem(unittest.TestCase):
    """测试提醒系统"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.reminder = ReminderSystem(self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_parse_natural_language(self):
        """测试自然语言时间解析"""
        # 测试中文
        result = self.reminder.parse_natural_language("30分钟后", language='zh')
        self.assertIsNotNone(result)
        
        # 测试英文
        result = self.reminder.parse_natural_language("in 2 hours", language='en')
        self.assertIsNotNone(result)
        
        # 测试明天
        result = self.reminder.parse_natural_language("明天下午3点", language='zh')
        self.assertIsNotNone(result)
    
    def test_add_reminder(self):
        """测试添加提醒"""
        reminder = self.reminder.add(
            message="完成文章撰写",
            time_text="30分钟后",
            language='zh'
        )
        
        self.assertIsNotNone(reminder)
        self.assertEqual(reminder.message, "完成文章撰写")
        self.assertEqual(reminder.status, "pending")
    
    def test_list_reminders(self):
        """测试列出提醒"""
        # 添加一些提醒
        self.reminder.add("任务1", "1小时后", language='zh')
        self.reminder.add("任务2", "2小时后", language='zh')
        
        # 列出提醒
        reminders = self.reminder.list_reminders()
        self.assertGreaterEqual(len(reminders), 2)


class TestDiarySystem(unittest.TestCase):
    """测试日记系统"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.diary = DiarySystem(self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_create_entry(self):
        """测试创建日记条目"""
        entry = self.diary.create_entry(
            content="今天完成了一个重要功能开发",
            title="开发日志",
            tags=["开发", "工作"]
        )
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry.title, "开发日志")
        self.assertIn("开发", entry.tags)
        self.assertTrue(Path(entry.file_path).exists())
    
    def test_get_entries(self):
        """测试获取日记条目"""
        # 创建几条日记
        self.diary.create_entry("内容1", tags=["工作"])
        self.diary.create_entry("内容2", tags=["学习"])
        
        # 获取所有日记
        entries = self.diary.get_entries()
        self.assertGreaterEqual(len(entries), 2)
    
    def test_search(self):
        """测试搜索日记"""
        # 创建包含特定关键词的日记
        self.diary.create_entry("今天学习了 Python 编程")
        
        # 搜索
        results = self.diary.search("Python")
        self.assertGreaterEqual(len(results), 1)
    
    def test_extract_tags(self):
        """测试自动提取标签"""
        content = "今天开了个会，讨论了项目进展 #会议 #项目"
        tags = self.diary._extract_tags(content)
        
        self.assertIn("会议", tags)


def run_tests():
    """运行所有测试"""
    print("\n" + "=" * 70)
    print("🧪 AIWriteX V31.6 新功能测试套件")
    print("=" * 70)
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(loader.loadTestsFromTestCase(TestContentCalendar))
    suite.addTests(loader.loadTestsFromTestCase(TestDecisionFramework))
    suite.addTests(loader.loadTestsFromTestCase(TestReminderSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestDiarySystem))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 打印结果
    print("\n" + "=" * 70)
    print("📊 测试结果摘要")
    print("=" * 70)
    print(f"测试总数: {result.testsRun}")
    print(f"通过: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✅ 所有测试通过!")
        return 0
    else:
        print("\n❌ 部分测试失败")
        return 1


if __name__ == '__main__':
    sys.exit(run_tests())
