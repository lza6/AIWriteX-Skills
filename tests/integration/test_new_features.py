#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试新功能"""
import sys
sys.path.insert(0, 'src')

from core.quality_checker import check_article_quality
from core.style_manager import get_style_manager
from core.enhanced_reflection import get_enhanced_reflection_system
from pathlib import Path

print("=" * 60)
print("AIWriteX V2.0 新功能测试")
print("=" * 60)

# 测试质量检查
content = """
# 人工智能改变生活的3个惊人方式

你知道吗？人工智能正在悄悄重塑我们的日常生活。

## 1. 智能助手让效率翻倍
数据显示，使用AI助手的用户工作效率提升了45%。

## 2. 个性化推荐更懂你
根据2024年研究，推荐算法准确率达到89%。

## 3. 自动化节省宝贵时间
每天平均节省2.3小时。

你觉得AI还会改变什么？欢迎留言讨论！
"""

print("\n1. 测试内容质量检查...")
report = check_article_quality(content, 'AI改变生活', 'wechat')
print(f"   总分: {report.overall_score}")
pass_count = sum(1 for c in report.checks if str(c.status) == "CheckStatus.PASS")
print(f"   通过: {pass_count}/{len(report.checks)}")
print("   质量检查系统正常")

# 测试风格管理
print("\n2. 测试风格管理...")
manager = get_style_manager(Path('.'))
styles = manager.list_styles()
print(f"   可用风格: {len(styles)}个")
print(f"   风格列表: {', '.join(styles)}")

prompt = manager.get_style_prompt('professional')
print(f"   风格提示词长度: {len(prompt)}字符")
print("   风格管理系统正常")

# 测试反思系统
print("\n3. 测试增强反思系统...")
reflection = get_enhanced_reflection_system(Path('.'))
from core.enhanced_reflection import ReflectionType, ImprovementArea
entry = reflection.reflect(
    reflection_type=ReflectionType.ARTICLE,
    trigger="测试文章",
    observation="文章质量不错",
    miss="开头可以更吸引人",
    fix="使用更强的钩子开头",
    area=ImprovementArea.OPENING
)
print(f"   反思条目ID: {entry.id}")
print(f"   总反思数: {len(reflection.reflections)}")
print("   反思系统正常")

print("\n" + "=" * 60)
print("所有新功能测试通过！")
print("=" * 60)
