#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Title Generator
根据文章内容，使用 LLM 生成多个候选标题并自动择优。
参考: aiwritex-python/services/ai-trend-publish/src/prompts/summarizer.prompt.ts
"""

import logging
import re

logger = logging.getLogger("aiwritex.title_gen")

TITLE_SYSTEM_PROMPT = """你是一个专业的内容创作者和标题生成器。你的任务是：
1. 从内容中提炼最核心、最有价值的信息
2. 生成3个引人注目且专业的标题候选
3. 每个标题要简洁明了，不超过20个中文字符
4. 标题要准确反映内容的核心观点
5. 标题要具有新闻性质，避免营销或广告语气
6. 标题应当包含关键词，提高搜索引擎可见度
7. 标题风格要保持一致性，符合行业专业标准

请只返回3个标题，每行一个，不要返回其他内容。格式：
标题1
标题2
标题3"""

TITLE_USER_PROMPT = """请为以下内容生成3个专业的中文标题，标题应当简洁有力，能够吸引目标读者点击阅读：

{content}

要求：
1. 每个标题长度控制在20字以内
2. 包含内容中的核心关键词
3. 使用新闻报道风格，避免营销语气
4. 准确反映内容主旨，不夸大或误导
5. 只返回3个标题，每行一个"""


def generate_ai_title(content: str, max_content_chars: int = 2000) -> str:
    """
    使用 AI 生成文章标题
    
    Args:
        content: 文章内容 (HTML/Markdown/纯文本)
        max_content_chars: 发送给 AI 的最大内容字符数
        
    Returns:
        最优标题字符串
    """
    # 1. 清理 HTML 标签，提取纯文本
    clean_text = re.sub(r'<[^>]+>', '', content)
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    # 截取前 N 字符避免 token 超限
    if len(clean_text) > max_content_chars:
        clean_text = clean_text[:max_content_chars]
    
    # 2. 调用 LLM
    try:
        from core.llm_client import get_llm_response
        
        prompt = TITLE_USER_PROMPT.format(content=clean_text)
        
        print("  🤖 [AI 标题生成] 正在生成候选标题...")
        response = get_llm_response(
            f"{TITLE_SYSTEM_PROMPT}\n\n{prompt}",
            temperature=0.7
        )
        
        # 3. 解析候选标题
        candidates = [
            line.strip().lstrip('0123456789.、）) ')
            for line in response.strip().split('\n')
            if line.strip() and len(line.strip()) > 2
        ]
        
        if not candidates:
            logger.warning("AI 未返回有效标题，使用默认")
            return None
        
        # 4. 选择最优标题 (优先选择长度在 10-20 字之间的)
        best = None
        for title in candidates:
            # 去掉引号包裹
            title = title.strip('"\'《》「」')
            if 5 <= len(title) <= 20:
                best = title
                break
        
        if not best:
            best = candidates[0].strip('"\'《》「」')[:20]
        
        print(f"  📝 候选标题:")
        for i, t in enumerate(candidates[:3], 1):
            marker = " ✅" if t.strip('"\'《》「」') == best else ""
            print(f"     {i}. {t}{marker}")
        
        return best
        
    except Exception as e:
        logger.warning(f"AI 标题生成失败: {e}")
        return None
