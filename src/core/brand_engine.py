#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BrandEngine - Creator Voice DNA Extraction & Management
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from .logger import get_logger
from .content_memory import get_content_memory
from .llm_client import hybrid_chat

logger = get_logger(__name__)

class BrandEngine:
    """
    负责提取和管理品牌声纹 (Voice DNA)
    """
    
    def __init__(self, data_root: str = "data/brand"):
        self.data_root = Path(data_root)
        self.dna_path = self.data_root / "voice_dna.json"
        self.data_root.mkdir(parents=True, exist_ok=True)
        self.memory = get_content_memory()
        
    def extract_voice_dna(self) -> Dict[str, Any]:
        """
        基于历史爆款文章分析并提取声纹指纹
        """
        logger.info("🧪 [BrandEngine] 正在分析历史数据以提取品牌声纹...")
        
        # 1. 获取高质量文章片段 (评分 > 85)
        articles = self.memory.get_recent_articles(limit=5)
        # 简化版：我们假设最近的文章代表了当前的品牌风格
        # 实际更复杂的逻辑会根据 QualityReport 的 strengths 进行聚合
        
        sample_texts = []
        for art in articles:
            # 尝试读取文件内容 (假设 stored in data/articles or similar)
            # 这里简化为从 Episodic Memory 中提取元数据或摘要
            sample_texts.append(f"主题: {art.topic}\n平台: {art.platform}")
            
        if not sample_texts:
             logger.warning("⚠️ [BrandEngine] 历史数据不足，使用默认声纹")
             return self._get_default_dna()

        # 2. 调用 LLM 进行指纹提取
        analysis_prompt = f"""
请作为一名资深品牌顾问，分析以下历史创作记录，提取该作者的“品牌声纹 DNA (Voice DNA)”。

【创作样本】：
{chr(10).join(sample_texts)}

请从以下五个维度提取指纹：
1. LinguisticFingerprint: 语言习惯（如：喜欢用设问、喜欢硬核词汇、常用成语等）
2. EmotionalBaseline: 情感基调（如：冷静客观、热血激昂、幽默毒舌）
3. NarrativeStructure: 叙事偏好（如：总分总、从痛点切入、先讲故事再讲道理）
4. ValueKeywords: 核心价值观关键词
5. ProhibitedPatterns: 禁止模式（该品牌绝对不会使用的语气或词汇）

请以 JSON 格式输出 DNA 内容。
"""
        try:
            response = hybrid_chat(analysis_prompt, temperature=0.3)
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                dna = json.loads(json_match.group(0))
                self.save_dna(dna)
                logger.info("✅ [BrandEngine] 品牌声纹提取成功并持久化")
                return dna
        except Exception as e:
            logger.error(f"❌ [BrandEngine] 声纹提取失败: {e}")
            
        return self._get_default_dna()

    def save_dna(self, dna: Dict[str, Any]):
        """保存 DNA 到本地"""
        with open(self.dna_path, 'w', encoding='utf-8') as f:
            json.dump(dna, f, indent=2, ensure_ascii=False)

    def load_dna(self) -> Dict[str, Any]:
        """加载 DNA，如果不存在则尝试提取"""
        if self.dna_path.exists():
            try:
                with open(self.dna_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return self.extract_voice_dna()

    def _get_default_dna(self) -> Dict[str, Any]:
        return {
            "LinguisticFingerprint": "专业、通透，擅长长短句结合",
            "EmotionalBaseline": "理性中带着关怀",
            "NarrativeStructure": "SCQA (情境-冲突-问题-答案)",
            "ValueKeywords": ["创新", "实战", "深度"],
            "ProhibitedPatterns": ["营销套话", "过度碎片化"]
        }

_brand_engine = None

def get_brand_engine() -> BrandEngine:
    global _brand_engine
    if _brand_engine is None:
        _brand_engine = BrandEngine()
    return _brand_engine
