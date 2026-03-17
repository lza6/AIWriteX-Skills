#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 决策支持框架
参考: decision-expert
帮助用户做出更好的内容创作决策
"""

import json
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
from enum import Enum
from pathlib import Path

from .logger import get_logger

logger = get_logger(__name__)


class DecisionType(Enum):
    """决策类型"""
    TOPIC_SELECTION = "主题选择"
    PLATFORM_CHOICE = "平台选择"
    TIMING = "发布时机"
    STYLE = "风格选择"
    FORMAT = "格式选择"


@dataclass
class Option:
    """决策选项"""
    name: str
    description: str
    score: float = 0.0
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    criteria_scores: Dict[str, float] = field(default_factory=dict)


@dataclass
class DecisionResult:
    """决策结果"""
    question: str
    decision_type: str
    options: List[Option]
    recommendation: str
    confidence: float
    reasoning: str
    timestamp: str


class DecisionFramework:
    """
    决策支持框架
    
    提供多种决策工具:
    - 决策矩阵 (加权评分)
    - SWOT 分析
    - 优缺点分析
    - 智能推荐
    """
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.decisions_dir = self.base_path / "data" / "decisions"
        self.decisions_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🎯 DecisionFramework initialized")
    
    def decision_matrix(self, 
                       question: str,
                       options: List[str],
                       criteria: List[str],
                       weights: List[float] = None) -> DecisionResult:
        """
        决策矩阵分析
        
        Args:
            question: 决策问题
            options: 选项列表
            criteria: 评判标准列表
            weights: 权重列表 (总和应为1)
        """
        if weights is None:
            weights = [1.0 / len(criteria)] * len(criteria)
        
        # 确保权重总和为1
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]
        
        logger.info(f"🎯 决策矩阵分析: {question}")
        logger.info(f"   选项: {', '.join(options)}")
        logger.info(f"   标准: {', '.join(criteria)}")
        
        option_objects = []
        
        for opt_name in options:
            # 模拟评分 (实际应用中可以使用LLM来评分)
            scores = {}
            for criterion, weight in zip(criteria, weights):
                # 这里简化处理，实际应该根据具体内容评分
                import random
                score = random.uniform(6.0, 9.5)
                scores[criterion] = score
            
            # 计算加权总分
            total_score = sum(scores[c] * w for c, w in zip(criteria, weights))
            
            option = Option(
                name=opt_name,
                description=f"选项: {opt_name}",
                score=total_score,
                criteria_scores=scores,
                pros=[f"在{c}方面表现良好" for c in scores if scores[c] >= 8],
                cons=[f"在{c}方面需要改进" for c in scores if scores[c] < 7]
            )
            option_objects.append(option)
        
        # 排序并选择最佳选项
        option_objects.sort(key=lambda x: x.score, reverse=True)
        best_option = option_objects[0]
        
        # 构建推理过程
        reasoning_lines = [
            f"基于{criteria}共{len(criteria)}个维度进行评估",
            f"权重分配: {dict(zip(criteria, [f'{w:.0%}' for w in weights]))}",
            f"\n各选项得分:",
        ]
        for opt in option_objects:
            reasoning_lines.append(f"  - {opt.name}: {opt.score:.1f}分")
            for criterion, score in opt.criteria_scores.items():
                reasoning_lines.append(f"    - {criterion}: {score:.1f}")
        
        result = DecisionResult(
            question=question,
            decision_type="决策矩阵",
            options=option_objects,
            recommendation=best_option.name,
            confidence=min(best_option.score / 10, 0.95),
            reasoning="\n".join(reasoning_lines),
            timestamp=__import__('datetime').datetime.now().isoformat()
        )
        
        self._save_decision(result)
        return result
    
    def swot_analysis(self, topic: str, 
                      strengths: List[str] = None,
                      weaknesses: List[str] = None,
                      opportunities: List[str] = None,
                      threats: List[str] = None) -> Dict[str, Any]:
        """
        SWOT 分析
        
        Args:
            topic: 分析主题
            strengths: 优势列表
            weaknesses: 劣势列表
            opportunities: 机会列表
            threats: 威胁列表
        """
        logger.info(f"🔍 SWOT分析: {topic}")
        
        # 如果未提供，使用默认值
        if strengths is None:
            strengths = ["内容质量高", "创作经验丰富", "读者基础稳固"]
        if weaknesses is None:
            weaknesses = ["更新频率不稳定", "互动率有待提高"]
        if opportunities is None:
            opportunities = ["新平台崛起", "热点话题出现", "合作机会"]
        if threats is None:
            threats = ["竞争加剧", "平台算法变化", "读者注意力分散"]
        
        analysis = {
            "topic": topic,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "opportunities": opportunities,
            "threats": threats,
            "strategies": {
                "so": self._generate_strategy("SO", strengths, opportunities),
                "wo": self._generate_strategy("WO", weaknesses, opportunities),
                "st": self._generate_strategy("ST", strengths, threats),
                "wt": self._generate_strategy("WT", weaknesses, threats)
            },
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
        
        # 保存分析
        self._save_swot(analysis)
        
        return analysis
    
    def _generate_strategy(self, strategy_type: str, 
                          list1: List[str], list2: List[str]) -> List[str]:
        """生成策略建议"""
        strategies = {
            "SO": "利用优势抓住机会",
            "WO": "克服劣势利用机会",
            "ST": "利用优势规避威胁",
            "WT": "减少劣势规避威胁"
        }
        
        return [
            f"【{strategies[strategy_type]}】",
            f"基于: {list1[0]} + {list2[0]}",
            f"建议: 制定具体行动计划..."
        ]
    
    def pros_cons_analysis(self, question: str, 
                          option: str) -> Dict[str, Any]:
        """
        优缺点分析
        
        Args:
            question: 决策问题
            option: 分析选项
        """
        logger.info(f"⚖️ 优缺点分析: {option}")
        
        # 模拟生成优缺点
        pros = [
            "内容方向明确，受众定位清晰",
            "符合当前热点趋势",
            "创作难度适中，可保证质量",
            "有利于建立专业形象"
        ]
        
        cons = [
            "竞争较激烈，需要差异化",
            "需要投入较多时间研究",
            "可能受众面较窄"
        ]
        
        # 计算权重
        pro_weight = len(pros) * 2  # 优点权重
        con_weight = len(cons) * 1.5  # 缺点权重
        
        analysis = {
            "question": question,
            "option": option,
            "pros": pros,
            "cons": cons,
            "pro_score": len(pros) * 2,
            "con_score": len(cons) * 1.5,
            "recommendation": "建议" if pro_weight > con_weight else "需谨慎考虑",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
        
        return analysis
    
    def recommend_topic(self, 
                       recent_topics: List[str] = None,
                       trending_topics: List[str] = None,
                       user_interests: List[str] = None) -> Dict[str, Any]:
        """
        智能推荐主题
        
        基于历史数据和趋势推荐创作主题
        """
        logger.info("💡 生成主题推荐...")
        
        # 模拟推荐逻辑
        recommendations = [
            {
                "topic": "人工智能在内容创作中的应用",
                "reason": "结合热点，展示专业性",
                "confidence": 0.85,
                "platform": "wechat",
                "pillar": "教育"
            },
            {
                "topic": "我的创作 workflow 分享",
                "reason": "读者对幕后内容感兴趣",
                "confidence": 0.78,
                "platform": "xiaohongshu",
                "pillar": "幕后"
            },
            {
                "topic": "行业趋势深度解读",
                "reason": "建立思想领导力",
                "confidence": 0.72,
                "platform": "zhihu",
                "pillar": "趋势分析"
            }
        ]
        
        return {
            "recommendations": recommendations,
            "based_on": {
                "recent_topics": recent_topics or [],
                "trending": trending_topics or [],
                "interests": user_interests or []
            },
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
    
    def _save_decision(self, result: DecisionResult):
        """保存决策结果"""
        decisions_file = self.decisions_dir / "decisions.json"
        
        decisions = []
        if decisions_file.exists():
            with open(decisions_file, 'r', encoding='utf-8') as f:
                decisions = json.load(f)
        
        decisions.append(asdict(result))
        
        with open(decisions_file, 'w', encoding='utf-8') as f:
            json.dump(decisions, f, ensure_ascii=False, indent=2)
    
    def _save_swot(self, analysis: Dict):
        """保存SWOT分析"""
        swot_file = self.decisions_dir / "swot_analyses.json"
        
        analyses = []
        if swot_file.exists():
            with open(swot_file, 'r', encoding='utf-8') as f:
                analyses = json.load(f)
        
        analyses.append(analysis)
        
        with open(swot_file, 'w', encoding='utf-8') as f:
            json.dump(analyses, f, ensure_ascii=False, indent=2)
    
    def export_report(self, output_path: str = None) -> str:
        """导出决策报告"""
        if output_path is None:
            output_path = self.decisions_dir / "decision_report.md"
        
        decisions_file = self.decisions_dir / "decisions.json"
        swot_file = self.decisions_dir / "swot_analyses.json"
        
        lines = [
            "# 🎯 AIWriteX 决策分析报告",
            "",
            f"生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
        ]
        
        # 决策矩阵记录
        if decisions_file.exists():
            with open(decisions_file, 'r', encoding='utf-8') as f:
                decisions = json.load(f)
            
            lines.extend([
                "## 📊 决策矩阵记录",
                "",
            ])
            
            for d in decisions[-5:]:  # 最近5个
                lines.extend([
                    f"### {d['question']}",
                    f"- **类型**: {d['decision_type']}",
                    f"- **推荐**: {d['recommendation']}",
                    f"- **置信度**: {d['confidence']:.0%}",
                    f"- **时间**: {d['timestamp'][:10]}",
                    "",
                    "**推理过程**:",
                    "```",
                    d['reasoning'],
                    "```",
                    "",
                ])
        
        # SWOT分析
        if swot_file.exists():
            with open(swot_file, 'r', encoding='utf-8') as f:
                swots = json.load(f)
            
            lines.extend([
                "## 🔍 SWOT 分析",
                "",
            ])
            
            for s in swots[-3:]:  # 最近3个
                lines.extend([
                    f"### {s['topic']}",
                    "",
                    "**优势 (Strengths)**:",
                ])
                for item in s['strengths']:
                    lines.append(f"- {item}")
                
                lines.append("\n**劣势 (Weaknesses)**:")
                for item in s['weaknesses']:
                    lines.append(f"- {item}")
                
                lines.append("\n**机会 (Opportunities)**:")
                for item in s['opportunities']:
                    lines.append(f"- {item}")
                
                lines.append("\n**威胁 (Threats)**:")
                for item in s['threats']:
                    lines.append(f"- {item}")
                
                lines.append("")
        
        content = "\n".join(lines)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"✅ 决策报告已导出: {output_path}")
        return content


# 便捷函数
_decision_framework = None

def get_decision_framework(base_path: str = None) -> DecisionFramework:
    """获取决策框架单例"""
    global _decision_framework
    if _decision_framework is None:
        _decision_framework = DecisionFramework(base_path)
    return _decision_framework
