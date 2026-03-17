#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
去AI化工具 - 让文章更像人类写作
基于Humanizer-zh项目原理实现
"""

import re
from typing import Dict, List, Tuple


def humanize_article(content: str, intensity: str = 'medium') -> Dict:
    """
    文章去AI化处理
    
    Args:
        content: 文章内容
        intensity: 处理强度 (gentle, medium, aggressive)
        
    Returns:
        包含处理后内容和评分的字典
    """
    changes = []
    original_content = content
    
    # AI痕迹模式定义
    patterns = {
        'ai_phrases': [
            (r'(?:此外|另外|除此之外).*?(?:，|。)', '此外→删除或改为"顺便提一下"'),
            (r'(?:总而言之|综上所述|总的来说).*?(?:，|。)', '总结词→删除'),
            (r'(?:让人不禁思考|值得我们深思).*?(?:，|。)', '深思词→删除'),
            (r'(?:这是一个|这是一个关于).*?(?:，|。)', '这是一个→直接切入'),
            (r'(?:在当今|在当下|在当前).*?(?:，|。)', '在当今→直接说事实'),
        ],
        'formal_fillers': [
            (r'(?:为了实现这一目标|为了达到这个目的).*?(?:，|。)', '目标填充→删除'),
            (r'(?:通过.*?方式|通过.*?方法).*?(?:，|。)', '通过方式→直接说做了什么'),
            (r'(?:在这个过程中|在这个过程中).*?(?:，|。)', '过程填充→删除'),
        ],
        'ai_markers': [
            (r'(?:不仅.*?而且.*?|既.*?又.*?).*?(?:，|。)', '并列词→拆成短句'),
            (r'(?:首先.*?其次.*?最后|第一.*?第二.*?第三).*', '列举词→改为自然叙述'),
        ],
    }
    
    # 根据强度选择处理级别
    if intensity == 'gentle':
        # 温和：只处理最明显的AI痕迹
        active_patterns = patterns['ai_phrases'][:3]
    elif intensity == 'medium':
        # 中等：处理AI痕迹和正式填充词
        active_patterns = patterns['ai_phrases'] + patterns['formal_fillers']
    else:
        # 激进：处理所有模式
        active_patterns = patterns['ai_phrases'] + patterns['formal_fillers'] + patterns['ai_markers']
    
    modified_content = content
    
    # 应用替换
    for pattern, description in active_patterns:
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        for match in matches:
            original = match.group(0)
            # 根据模式生成修改建议
            modified = generate_alternative(original, intensity)
            modified_content = modified_content.replace(original, modified, 1)
            changes.append({
                'original': original[:50] + '...' if len(original) > 50 else original,
                'modified': modified[:50] + '...' if len(modified) > 50 else modified,
                'description': description
            })
    
    # 额外处理：打破长句
    if intensity in ['medium', 'aggressive']:
        modified_content = break_long_sentences(modified_content)
    
    # 额外处理：添加口语化表达
    if intensity == 'aggressive':
        modified_content = add_colloquialisms(modified_content)
    
    # 计算评分
    score = calculate_human_score(original_content, modified_content, changes)
    
    return {
        'content': modified_content,
        'original': original_content,
        'changes': changes,
        'change_count': len(changes),
        'score': score,
        'intensity': intensity
    }


def generate_alternative(original: str, intensity: str) -> str:
    """生成替代文本"""
    # 简单替换规则
    replacements = {
        '此外': ['顺便说一句', '还有', '另外'],
        '另外': ['还有', '顺便提一下'],
        '综上所述': ['', '总的来说'],
        '总而言之': ['', '简单说'],
        '让人不禁思考': ['', '让人想到'],
        '这是一个': [''],
        '在当今': ['现在', '如今', ''],
        '为了实现这一目标': ['', '为了这个目标'],
    }
    
    result = original
    for key, alternatives in replacements.items():
        if key in result:
            # 选择第一个非空替代
            for alt in alternatives:
                if alt:
                    result = result.replace(key, alt, 1)
                    break
                else:
                    # 如果是空的，直接删除这个词
                    result = result.replace(key + '，', '')
                    result = result.replace(key, '')
            break
    
    return result if result else original


def break_long_sentences(content: str) -> str:
    """打破长句子"""
    # 将长句子（超过50字）尝试拆分
    sentences = re.split(r'([。！？])', content)
    result = []
    
    for i in range(0, len(sentences)-1, 2):
        sentence = sentences[i] + (sentences[i+1] if i+1 < len(sentences) else '')
        if len(sentence) > 50 and '，' in sentence:
            # 尝试在逗号处拆分
            parts = sentence.split('，')
            if len(parts) >= 2:
                # 保留前半部分，后半部分加句号
                mid = len(parts) // 2
                first_half = '，'.join(parts[:mid]) + '。'
                second_half = '，'.join(parts[mid:])
                result.append(first_half)
                result.append(second_half)
                continue
        result.append(sentence)
    
    return ''.join(result)


def add_colloquialisms(content: str) -> str:
    """添加口语化表达"""
    # 在适当位置添加口语词
    colloquial_starts = [
        '说实话，', '老实说，', '讲真，', '其实，',
        '不得不说，', '你可能想不到，'
    ]
    
    # 在段落开头随机添加（简化实现）
    paragraphs = content.split('\n')
    result = []
    
    for i, para in enumerate(paragraphs):
        if i > 0 and i % 3 == 0 and para.strip() and not para.startswith('##'):
            # 每3个段落添加一个口语化开头
            import random
            para = random.choice(colloquial_starts) + para
        result.append(para)
    
    return '\n'.join(result)


def calculate_human_score(original: str, modified: str, changes: List) -> int:
    """计算人性化评分 (0-50)"""
    score = 30  # 基础分
    
    # 根据修改数量加分
    score += min(len(changes) * 2, 10)
    
    # 检查句子长度变化（短句更多更自然）
    orig_sentences = len(re.findall(r'[。！？]', original))
    mod_sentences = len(re.findall(r'[。！？]', modified))
    if mod_sentences > orig_sentences:
        score += 5  # 句子变短加分
    
    # 检查是否有口语化表达
    colloquial_patterns = ['说实话', '老实说', '讲真', '其实', '不得不说']
    if any(p in modified for p in colloquial_patterns):
        score += 5
    
    return min(score, 50)


if __name__ == '__main__':
    # 测试
    sample = """
此外，人工智能在医疗领域的应用已经取得了显著的成果。
综上所述，我们可以看出AI技术的发展前景广阔。
为了实现这一目标，我们需要持续投入研发资源。
"""
    
    result = humanize_article(sample, intensity='medium')
    print(f"修改数量: {result['change_count']}")
    print(f"人性化评分: {result['score']}/50")
    print(f"处理后内容:\n{result['content']}")