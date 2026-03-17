#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CritiqueSwarm - Multi-persona expert evaluation system
"""

import json
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, field
from .logger import get_logger
from .llm_client import hybrid_chat
from .brand_engine import get_brand_engine

logger = get_logger(__name__)

@dataclass
class SwarmCritique:
    """单个专家的审核意见"""
    persona: str
    score: float
    feedback: List[str]
    critical_fix: Optional[str] = None

@dataclass
class SwarmReport:
    """集群审核总报告"""
    consensus_score: float
    individual_critiques: List[SwarmCritique]
    consolidated_plan: List[str]
    needs_revision: bool

class CritiqueSwarm:
    """
    人格化集群审核系统
    通过模拟多领域的专家“会诊”，提供比单一评估更具深度的反馈。
    """
    
    PERSONAS = {
        "LogicExpert": {
            "name": "逻辑架构师",
            "prompt": "你是一位专注于文章结构、逻辑流和论证严密性的专家。评估内容是否条理清晰，段落过渡是否自然。",
            "weight": 0.25
        },
        "EngagementPro": {
            "name": "爆款内容官",
            "prompt": "你是一位拥有百万粉账号经验的运营专家。评估开篇是否有钩子(Hook)，内容是否具备传播性，是否符合平台受众口味。",
            "weight": 0.30
        },
        "AntiAIGuardian": {
            "name": "去AI化卫士",
            "prompt": "你是一位对AI生成痕迹极其敏感的编辑。评估内容是否过于机械、套路化，识别典型的AI常用词，并建议如何注入人性化表达。",
            "weight": 0.25
        },
        "StyleMaestro": {
            "name": "文案美学大师",
            "prompt": "你是一位资深文学作家。评估遣词造句的优美度、修辞的使用以及文字的情感张力。",
            "weight": 0.20
        },
        "BrandGuardian": {
            "name": "品牌身份卫士",
            "prompt": "你负责确保文章内容符合创作者的独特品牌基因 (Brand DNA)。核对语气、价值观和语言指纹是否统一。",
            "weight": 0.15 # 调整总权重以保持 1.0 或接近
        }
    }

    def conduct_critique(self, content: str, platform: str, topic: str) -> SwarmReport:
        """
        开始集成会诊
        """
        logger.info(f"👥 集群审核 (Critique Swarm) 正在启动，评估主题: {topic[:30]}...")
        
        individual_critiques = []
        
        # 加载品牌 DNA
        brand_dna = get_brand_engine().load_dna()
        
        for role, info in self.PERSONAS.items():
            logger.info(f"  🔍 {info['name']} 正在审阅...")
            critique = self._get_individual_critique(role, info, content, platform, topic, brand_dna)
            individual_critiques.append(critique)
            
        # 计算共识评分
        consensus_score = sum(c.score * self.PERSONAS[c.persona]["weight"] for c in individual_critiques)
        
        # 整合改进方案
        consolidated_plan = self._consolidate_feedback(individual_critiques)
        
        # 判定是否需要强制修订 (阈值 80)
        needs_revision = consensus_score < 80
        
        report = SwarmReport(
            consensus_score=round(consensus_score, 1),
            individual_critiques=individual_critiques,
            consolidated_plan=consolidated_plan,
            needs_revision=needs_revision
        )
        
        logger.info(f"📊 集群会诊完毕: 共识评分 {report.consensus_score}/100, 建议修订: {needs_revision}")
        return report

    def _get_individual_critique(self, role: str, info: Dict, content: str, platform: str, topic: str, brand_dna: Dict = None) -> SwarmCritique:
        """获取单个专家的反馈"""
        dna_context = f"\n【参考品牌 DNA】:\n{json.dumps(brand_dna, ensure_ascii=False, indent=2)}" if brand_dna else ""
        
        prompt = f"""
你现在的身份是：{info['name']}
{info['prompt']}
{dna_context}

请根据以下信息对文章进行审核：
主题：{topic}
平台：{platform}

【待审核文章内容】：
{content[:5000]}

请根据你所在的专家视角，对文章进行深度点评。
必须按以下 JSON 格式输出你的审核结果：
{{
  "score": 0-100的数字,
  "feedback": ["核心优点或缺点1", "核心优点或缺点2", ...],
  "critical_fix": "如果只有一个地方必须修改，请指出来，否则设为null"
}}
"""
        try:
            response = hybrid_chat(prompt, temperature=0.3)
            
            # 更加鲁棒的 JSON 提取逻辑
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                clean_json = json_match.group(0)
                data = json.loads(clean_json)
            else:
                # 尝试再次清理
                clean_json = response.strip().replace("```json", "").replace("```", "")
                data = json.loads(clean_json)
            
            return SwarmCritique(
                persona=role,
                score=float(data.get("score", 70)),
                feedback=data.get("feedback", []),
                critical_fix=data.get("critical_fix")
            )
        except Exception as e:
            logger.warning(f"  ⚠️ {info['name']} 审核失败: {e}, 使用保底分")
            return SwarmCritique(persona=role, score=75.0, feedback=["审核系统暂时不可用"])

    def _consolidate_feedback(self, critiques: List[SwarmCritique]) -> List[str]:
        """将多方意见整合为一份作战计划"""
        plan = []
        for c in critiques:
            name = self.PERSONAS[c.persona]["name"]
            if c.critical_fix:
                plan.append(f"🔴 [{name} 必改]: {c.critical_fix}")
            for fb in c.feedback[:2]:
                 if "✅" not in fb: # 仅保留意见类
                    plan.append(f"💡 [{name} 建议]: {fb}")
        return plan

_swarm = None

def get_critique_swarm() -> CritiqueSwarm:
    global _swarm
    if _swarm is None:
        _swarm = CritiqueSwarm()
    return _swarm
