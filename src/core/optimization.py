#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 - Content Optimization Engine
爆款钩子 (Hook) 与传播力优化
"""

from typing import List, Dict, Any, Optional
from .logger import get_logger
from .content_memory import get_content_memory

logger = get_logger(__name__)

class HookOptimizer:
    """
    爆款钩子优化器
    基于行为心理学和传播学公式重写开篇
    """
    
    HOOK_MODES = {
        "curiosity": {
            "name": "好奇心鸿沟 (Curiosity Gap)",
            "description": "提供一个不完整的惊人信息，迫使读者通过继续阅读来填补认知空白。",
            "example": "本以为这只是个普通技巧，直到我看到了它的结果..."
        },
        "value": {
            "name": "高价值承诺 (High-Value Promise)",
            "description": "直接告诉读者他们能得到什么具体好处。",
            "example": "学会这3个公式，你的写作效率将提升200%。"
        },
        "controversy": {
            "name": "颠覆认知 (Counter-Intuitive/Controversy)",
            "description": "挑战常识，引发反思或好奇。",
            "example": "别再相信所谓的‘努力就有回报’了，这才是成功的真相。"
        },
        "scqa": {
            "name": "SCQA 叙事模型",
            "description": "情境 (Situation) - 冲突 (Complication) - 问题 (Question) - 答案 (Answer)。",
            "example": "原本市场很平稳，但突然流量成本暴涨。该怎么办？这里有个方案。"
        },
        "story": {
            "name": "故事开场 (In Media Res)",
            "description": "直接切入冲突最激烈的一幕。",
            "example": "那天深夜，服务器突然全部宕机，我手里还拿着那杯没喝完的咖啡。"
        }
    }

    def __init__(self):
        self.logger = logger

    def get_hook_prompt(self, current_opening: str, mode: str, platform: str) -> str:
        """生成 Hook 重写提示词"""
        mode_info = self.HOOK_MODES.get(mode, self.HOOK_MODES["curiosity"])
        
        prompt = f"""
请基于【{mode_info['name']}】模式，为以下文章开头进行“爆款化”重写。

【原始开头】：
{current_opening}

【重写模式描述】：
{mode_info['description']}

【重写要求】：
1. 第一句话必须瞬间抓住注意力（钩子强度 max）
2. 适配 {platform} 平台的语气（例如小红书多点 emoji，知乎更专业等）
3. 长度控制在 100-200 字左右
4. 保持与后续内容的衔接自然

直接输出重写后的内容，无需解释。
"""
        return prompt

    def select_best_mode(self, topic: str, platform: str) -> str:
        """根据主题和平台选择最佳模式，优先查询历史记忆"""
        memory = get_content_memory()
        
        # 1. 尝试从最高分文章中提取成功模式
        try:
            # [V31] 获取表现最好的前 10 篇文章
            top_articles = memory.get_top_performing_articles(limit=10)
            if top_articles:
                mode_counts = {}
                for record in top_articles:
                    # 过滤平台
                    if record.platform != platform and platform != "all":
                        continue
                        
                    # 检查 quality_details 或 tags 中的模式记录
                    hook_mode = record.quality_details.get("hook_mode")
                    if hook_mode in self.HOOK_MODES:
                        mode_counts[hook_mode] = mode_counts.get(hook_mode, 0) + 2 # 明确记录权重大
                    else:
                        tags = record.tags or []
                        for tag in tags:
                            if tag in self.HOOK_MODES:
                                mode_counts[tag] = mode_counts.get(tag, 0) + 1
                
                if mode_counts:
                    best_mode = max(mode_counts, key=mode_counts.get)
                    self.logger.info(f"📈 [V31] 基于历史高分文章选择 Hook 模式: {best_mode}")
                    return best_mode
        except Exception as e:
            self.logger.warning(f"从历史记忆选择模式失败: {e}")

        # 2. 默认降级逻辑
        if platform == 'xiaohongshu':
            mode = "curiosity" # 小红书适合好奇心
        elif platform == 'zhihu':
            mode = "value"     # 知乎适合价值承诺
        elif platform == 'douyin':
            mode = "story"     # 抖音适合故事冲突
        else:
            mode = "scqa"      # 默认 SCQA 比较稳
            
        # 记录选择决策到 WAL
        memory.wal_record("decision", f"Selected hook mode '{mode}' for platform '{platform}'")
        return mode

# 全局实例
_optimizer = None

def get_hook_optimizer() -> HookOptimizer:
    global _optimizer
    if _optimizer is None:
        _optimizer = HookOptimizer()
    return _optimizer
