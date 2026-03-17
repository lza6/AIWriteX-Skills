#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V32.0.0 - Centralized Prompt Templates
Supports 7-stage workflow with evolutionary tuning.
"""

from typing import Dict, Any

# --- Stage 1: Logic Deep Dive ---
TIME_ANCHOR_PROMPT = """【时间锚点（系统强指令）】：
- 当前真实北京时间：{current_date_str}
※ 严禁产生任何时间幻觉！任何关于'今天'、'昨天'、'近期'的推算必须严格对齐上述系统时间。
"""

PLATFORM_HINTS = {
    'wechat': '微信公众号风格：深度长文，情绪钩子，专业通透',
    'xiaohongshu': '小红书风格：短促句式，大量Emoji，亲切清单化',
    'zhihu': '知乎风格：逻辑严密，理论模型，稳健中立',
    'douyin': '抖音风格：黄金3秒，节奏快，口语化',
    'toutiao': '头条风格：资讯导向，信息密度高',
    'baijiahao': '百家号风格：SEO友好，结构清晰',
}

# --- Stage 2: Creative Blueprint ---
CREATIVE_ANCHOR_PROMPT = """
为话题「{topic}」生成3个独特的切入角度。
平台：{platform}
要求：
1. 每个角度一句话描述
2. 包含反常识元素或情感共鸣点
3. 适合{min_length}-{max_length}字的文章

只输出3个角度，每行一个。
"""

# --- Stage 3: Writing (Master Drafting) ---
# Dynamic templates for evolutionary tuning
WRITING_SYSTEM_PROMPT = """{persona}
{aesthetic_context}
{dna_context}

【V7.0 风格迁移】：{style_migration}

{value_rules}

【核心要求】：
1. **黄金开头**：{golden_opening}
2. **结构化写作**：必须使用 Markdown 的多级标题（##, ###）来组织文章。禁止一段到底。
3. **视觉重点**：对核心结论、关键术语、或引人深思的句子进行 **加粗处理**。
4. **列表应用**：在列举数据或要点时，优先使用无序列表。
5. **事实绝对化**：处理的话题是**绝对事实**。严禁质疑真实性。
6. **视觉分镜**：在文章不同阶段（开头、中间、结尾）嵌入 **3-5 个** `[[V-SCENE: 描述]]` 标签。描述应详细，适合生成高质感插图。
7. **字数要求**：{min_length}-{max_length}字。
"""

WRITING_USER_PROMPT = """
话题：{topic}
{date_context}

参考素材：
{reference_content}

创意角度建议：
{creative_angles}

请直接输出 Markdown 格式的完整文章正文（包含标题）。
"""

# --- Stage 4: Review ---
# Prompts for refinement, humanizing, and critiquing
REVIEW_CHECK_PROMPT = """
请审查以下文章的写作质量，指出3个最需要改进的地方：

{current_content}

【审查维度】：
1. 是否有AI写作的套话和痕迹？
2. 开头是否有足够的吸引力？
3. 段落节奏是否有呼吸感？
4. 论证是否深入、有洞察力？
5. 是否原样保留了 [[V-SCENE: 描述]] 标签？

只列出最需要改进的3个点，每点一行，格式："问题：建议"
如果没有明显问题，回复"无需改进"。
"""

REVIEW_IMPROVE_PROMPT = """
基于以下改进建议，优化文章内容：

改进建议：
{feedback}

原文：
{current_content}

要求：
1. 保持原有结构和主要观点
2. 针对建议进行精准优化
3. 去除AI痕迹，增加人性化表达
4. **严禁修改或删除文章中的 [[V-SCENE: 描述]] 标签**，必须原样保留。
5. 输出完整优化后的文章
"""

REVIEW_ANTI_AI_PROMPT = """
对以下文章进行"人性化"改写，并注入情感共鸣：

{current_content}

{resonance_context}

【改写规则】：
1. 删除所有AI常用套话
2. 长短句交错，打破机械节奏
3. **绝对严禁删除或修改 [[V-SCENE: 描述]] 标签**
4. 输出完整改写后的文章
"""

REVIEW_SWARM_REFINEMENT_PROMPT = """
你的文章正在接受【专家智囊团】的集体会诊。请根据以下【专家联席建议】进行深度重构。

【专家联席建议】：
{expert_feedback}

【文章原文】：
{current_content}

【重构标准】：
1. 必须精准回应每一条专家建议。
2. 彻底粉碎 AI 写作感，注入真实的职业主编笔触。
3. 强化冲突与共鸣，提升传播张力。
4. **绝对严禁修改或删除文章中的 [[V-SCENE: ...]] 标签**，必须原样保留。

请直接输出重构后的文章全文。
"""

# --- Capability Matrix Helpers ---
def get_prompt(stage: str, prompt_type: str = "system", **kwargs) -> str:
    """Helper to get and format prompts with support for dynamic overrides"""
    from .config import get_config
    config = get_config()
    
    # Priority 1: Config Override (Evolutionary Tuning)
    override_key = f"prompts.{stage}.{prompt_type}"
    template = config.get(override_key)
    
    # Priority 2: Static Template
    if not template:
        templates = {
            "creative": {"anchor": CREATIVE_ANCHOR_PROMPT},
            "writing": {"system": WRITING_SYSTEM_PROMPT, "user": WRITING_USER_PROMPT},
            "review": {
                "check": REVIEW_CHECK_PROMPT,
                "improve": REVIEW_IMPROVE_PROMPT,
                "anti_ai": REVIEW_ANTI_AI_PROMPT,
                "swarm": REVIEW_SWARM_REFINEMENT_PROMPT
            },
            "init": {
                "time_anchor": TIME_ANCHOR_PROMPT
            }
        }
        template = templates.get(stage, {}).get(prompt_type, "")
    
    if stage == "platform":
        return PLATFORM_HINTS.get(prompt_type, PLATFORM_HINTS['wechat'])
    
    return template.format(**kwargs) if template else ""
