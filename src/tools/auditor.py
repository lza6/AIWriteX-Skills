#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文章质量审计工具
"""

import re
from typing import Dict, List


def audit_article(content: str, title: str = "", platform: str = 'wechat') -> Dict:
    """
    文章质量审计
    
    Args:
        content: 文章内容
        title: 文章标题
        platform: 目标平台
        
    Returns:
        审计结果字典
    """
    # 基础统计
    word_count = len(content)
    char_count = len(content.replace('\n', '').replace(' ', ''))
    
    # 计算预估阅读时间（按每分钟300字）
    read_time_minutes = max(1, word_count // 300)
    read_time = f"{read_time_minutes}分钟"
    
    # 段落分析
    paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
    paragraph_count = len(paragraphs)
    avg_para_length = char_count // max(1, paragraph_count)
    
    # 句子分析
    sentences = re.split(r'[。！？]', content)
    sentences = [s.strip() for s in sentences if s.strip()]
    sentence_count = len(sentences)
    avg_sentence_length = char_count // max(1, sentence_count)
    
    # 平台标准
    platform_standards = {
        'wechat': {'min': 800, 'max': 3000, 'ideal': 1500},
        'xiaohongshu': {'min': 300, 'max': 1000, 'ideal': 600},
        'zhihu': {'min': 1000, 'max': 5000, 'ideal': 2000},
        'douyin': {'min': 200, 'max': 800, 'ideal': 400},
        'toutiao': {'min': 800, 'max': 3000, 'ideal': 1500},
        'baijiahao': {'min': 500, 'max': 2000, 'ideal': 1000},
    }
    
    standard = platform_standards.get(platform, platform_standards['wechat'])
    
    # 各维度评分
    dimensions = {}
    
    # 1. 长度评分
    if standard['min'] <= char_count <= standard['max']:
        length_score = 100
    elif char_count < standard['min']:
        length_score = max(0, 100 - (standard['min'] - char_count) // 10)
    else:
        length_score = max(0, 100 - (char_count - standard['max']) // 20)
    dimensions['长度适宜'] = min(100, int(length_score))
    
    # 2. 结构评分（段落数量）
    if 5 <= paragraph_count <= 20:
        structure_score = 100
    elif paragraph_count < 5:
        structure_score = 60
    else:
        structure_score = 80
    dimensions['结构清晰'] = structure_score
    
    # 3. 可读性评分（句子长度）
    if 15 <= avg_sentence_length <= 35:
        readability_score = 100
    elif avg_sentence_length < 15:
        readability_score = 70
    else:
        readability_score = max(0, 100 - (avg_sentence_length - 35))
    dimensions['可读性'] = min(100, int(readability_score))
    
    # 4. 标题评分
    title_score = 80
    if title:
        if len(title) >= 10 and len(title) <= 30:
            title_score += 10
        if any(c in title for c in ['？', '！', '如何', '为什么', '揭秘']):
            title_score += 10
    dimensions['标题吸引力'] = min(100, title_score)
    
    # 5. 内容丰富度
    rich_elements = 0
    if '##' in content:  # 有标题
        rich_elements += 1
    if re.search(r'!\[.*?\]\(.*?\)', content):  # 有图片
        rich_elements += 1
    if re.search(r'```', content):  # 有代码块
        rich_elements += 1
    if re.search(r'\[.*?\]\(.*?\)', content):  # 有链接
        rich_elements += 1
    if re.search(r'[-*] ', content):  # 有列表
        rich_elements += 1
    
    dimensions['内容丰富度'] = min(100, 60 + rich_elements * 10)
    
    # 计算总分
    total_score = sum(dimensions.values()) // len(dimensions)
    
    # 生成建议
    suggestions = []
    
    if char_count < standard['min']:
        suggestions.append(f"字数偏少，建议扩充到{standard['min']}字以上")
    elif char_count > standard['max']:
        suggestions.append(f"字数偏多，建议精简到{standard['max']}字以内")
    
    if paragraph_count < 5:
        suggestions.append("段落较少，建议增加分段以提升可读性")
    
    if avg_sentence_length > 40:
        suggestions.append("句子较长，建议拆分长句")
    
    if title_score < 90:
        suggestions.append("标题可以更有吸引力（使用疑问句、数字等）")
    
    if rich_elements < 3:
        suggestions.append("内容可以更丰富（添加图片、列表、引用等）")
    
    # AI痕迹检测
    ai_markers = [
        ('此外', '过度使用"此外"'),
        ('综上所述', '使用总结词'),
        ('总而言之', '使用总结词'),
        ('让人不禁思考', '使用AI常用表达'),
        ('不仅...而且', '使用并列结构'),
    ]
    
    ai_issues = []
    for marker, desc in ai_markers:
        if marker in content:
            ai_issues.append(desc)
    
    if ai_issues:
        suggestions.append(f"检测到AI痕迹: {', '.join(ai_issues[:3])}")
    
    return {
        'score': total_score,
        'word_count': char_count,
        'paragraph_count': paragraph_count,
        'sentence_count': sentence_count,
        'avg_sentence_length': avg_sentence_length,
        'read_time': read_time,
        'dimensions': dimensions,
        'suggestions': suggestions,
        'ai_issues': ai_issues,
        'standard': standard,
    }


def quick_audit(file_path: str) -> Dict:
    """快速审计文件"""
    from pathlib import Path
    
    path = Path(file_path)
    if not path.exists():
        return {'error': '文件不存在'}
    
    content = path.read_text(encoding='utf-8')
    title = path.stem
    
    return audit_article(content, title)


if __name__ == '__main__':
    # 测试
    sample = """
# 测试文章

这是一个测试段落。这是一段比较长的句子，包含了多个信息点，可能会影响可读性得分。

此外，我们还可以看到其他的特性。

- 列表项1
- 列表项2

综上所述，这是一个测试。
"""
    
    result = audit_article(sample, "测试文章")
    print(f"总分: {result['score']}")
    print(f"字数: {result['word_count']}")
    print(f"建议: {result['suggestions']}")
