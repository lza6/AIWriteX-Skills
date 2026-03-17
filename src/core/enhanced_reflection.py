#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 增强反思系统
借鉴 self-reflection-1.1.1 + capability-evolver-1.27.3
实现结构化反思 + GEP进化协议
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
import json
import hashlib


class ReflectionType(Enum):
    """反思类型"""
    ARTICLE = "article"  # 文章反思
    EXECUTION = "execution"  # 执行反思
    QUALITY = "quality"  # 质量反思
    STRATEGY = "strategy"  # 策略反思
    USER_FEEDBACK = "user_feedback"  # 用户反馈


class ImprovementArea(Enum):
    """改进领域"""
    TITLE = "title"  # 标题
    OPENING = "opening"  # 开头
    STRUCTURE = "structure"  # 结构
    CONTENT = "content"  # 内容
    STYLE = "style"  # 风格
    SEO = "seo"  # SEO
    ENGAGEMENT = "engagement"  # 互动
    TECHNICAL = "technical"  # 技术


@dataclass
class ReflectionEntry:
    """反思条目"""
    id: str
    timestamp: str
    reflection_type: ReflectionType
    trigger: str  # 触发原因
    observation: str  # 观察
    miss: str  # 做得不好的地方
    fix: str  # 改进方案
    area: ImprovementArea  # 改进领域
    context: Dict[str, Any] = field(default_factory=dict)
    applied: bool = False  # 是否已应用


@dataclass
class EvolutionGene:
    """
    进化基因 (借鉴 capability-evolver)
    可复用的写作技巧资产
    """
    id: str
    name: str
    description: str
    pattern: str  # 模式定义
    application_context: str  # 应用场景
    success_rate: float  # 成功率
    usage_count: int  # 使用次数
    created_at: str
    parent_genes: List[str] = field(default_factory=list)  # 父基因


class EnhancedReflectionSystem:
    """
    增强反思系统
    整合自我反思 + GEP进化协议
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace = workspace_path
        self.reflection_dir = self.workspace / "data" / "reflections"
        self.genes_dir = self.workspace / "data" / "genes"
        self.reflection_dir.mkdir(parents=True, exist_ok=True)
        self.genes_dir.mkdir(parents=True, exist_ok=True)
        
        self.reflection_file = self.reflection_dir / "reflections.jsonl"
        self.genes_file = self.genes_dir / "genes.json"
        
        self.reflections: List[ReflectionEntry] = []
        self.genes: Dict[str, EvolutionGene] = {}
        
        self._load_reflections()
        self._load_genes()
    
    def _load_reflections(self):
        """加载历史反思"""
        if self.reflection_file.exists():
            with open(self.reflection_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        entry = ReflectionEntry(
                            id=data['id'],
                            timestamp=data['timestamp'],
                            reflection_type=ReflectionType(data['reflection_type']),
                            trigger=data['trigger'],
                            observation=data['observation'],
                            miss=data['miss'],
                            fix=data['fix'],
                            area=ImprovementArea(data['area']),
                            context=data.get('context', {}),
                            applied=data.get('applied', False)
                        )
                        self.reflections.append(entry)
                    except Exception as e:
                        print(f"⚠️ 加载反思条目失败: {e}")
    
    def _load_genes(self):
        """加载进化基因"""
        if self.genes_file.exists():
            with open(self.genes_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for gene_id, gene_data in data.items():
                    self.genes[gene_id] = EvolutionGene(**gene_data)
    
    def reflect(self, 
                reflection_type: ReflectionType,
                trigger: str,
                observation: str,
                miss: str,
                fix: str,
                area: ImprovementArea,
                context: Dict = None) -> ReflectionEntry:
        """
        记录反思
        
        Args:
            reflection_type: 反思类型
            trigger: 触发原因
            observation: 观察到的现象
            miss: 做得不好的地方
            fix: 改进方案
            area: 改进领域
            context: 上下文信息
            
        Returns:
            ReflectionEntry: 反思条目
        """
        entry_id = hashlib.md5(
            f"{trigger}{datetime.now()}".encode()
        ).hexdigest()[:12]
        
        entry = ReflectionEntry(
            id=entry_id,
            timestamp=datetime.now().isoformat(),
            reflection_type=reflection_type,
            trigger=trigger,
            observation=observation,
            miss=miss,
            fix=fix,
            area=area,
            context=context or {},
            applied=False
        )
        
        self.reflections.append(entry)
        self._save_reflection(entry)
        
        # 检查是否需要创建进化基因
        self._check_create_gene(entry)
        
        return entry
    
    def _save_reflection(self, entry: ReflectionEntry):
        """保存反思到文件"""
        with open(self.reflection_file, 'a', encoding='utf-8') as f:
            json.dump({
                'id': entry.id,
                'timestamp': entry.timestamp,
                'reflection_type': entry.reflection_type.value,
                'trigger': entry.trigger,
                'observation': entry.observation,
                'miss': entry.miss,
                'fix': entry.fix,
                'area': entry.area.value,
                'context': entry.context,
                'applied': entry.applied
            }, f, ensure_ascii=False)
            f.write('\n')
    
    def _check_create_gene(self, entry: ReflectionEntry):
        """
        检查是否需要基于反思创建进化基因
        当同类反思达到一定数量时创建
        """
        # 查找同类反思
        similar_reflections = [
            r for r in self.reflections
            if r.area == entry.area and r.reflection_type == entry.reflection_type
        ]
        
        # 如果同类反思达到3条，创建基因
        if len(similar_reflections) >= 3:
            gene_id = f"{entry.area.value}_{entry.reflection_type.value}_{len(self.genes)}"
            
            # 汇总改进方案
            fixes = [r.fix for r in similar_reflections[-3:]]
            combined_fix = "; ".join(fixes)
            
            gene = EvolutionGene(
                id=gene_id,
                name=f"{entry.area.value}_improvement_pattern",
                description=f"基于{len(similar_reflections)}次反思总结的{entry.area.value}改进模式",
                pattern=combined_fix,
                application_context=f"适用于{entry.reflection_type.value}类型的{entry.area.value}问题",
                success_rate=0.0,
                usage_count=0,
                created_at=datetime.now().isoformat()
            )
            
            self.genes[gene_id] = gene
            self._save_genes()
    
    def _save_genes(self):
        """保存基因库"""
        data = {gene_id: asdict(gene) for gene_id, gene in self.genes.items()}
        with open(self.genes_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_lessons(self, area: ImprovementArea = None, limit: int = 5) -> List[Dict]:
        """获取经验教训"""
        lessons = []
        
        for entry in reversed(self.reflections):
            if area and entry.area != area:
                continue
            
            lessons.append({
                'id': entry.id,
                'timestamp': entry.timestamp,
                'type': entry.reflection_type.value,
                'area': entry.area.value,
                'miss': entry.miss,
                'fix': entry.fix,
                'applied': entry.applied
            })
            
            if len(lessons) >= limit:
                break
        
        return lessons
    
    def get_relevant_genes(self, area: ImprovementArea) -> List[EvolutionGene]:
        """获取相关进化基因"""
        relevant = [
            gene for gene in self.genes.values()
            if area.value in gene.application_context
        ]
        return sorted(relevant, key=lambda g: g.success_rate, reverse=True)
    
    def apply_gene(self, gene_id: str) -> bool:
        """应用进化基因"""
        if gene_id in self.genes:
            self.genes[gene_id].usage_count += 1
            self._save_genes()
            return True
        return False
    
    def report_success(self, gene_id: str):
        """报告基因应用成功"""
        if gene_id in self.genes:
            gene = self.genes[gene_id]
            # 更新成功率
            gene.success_rate = (
                (gene.success_rate * (gene.usage_count - 1) + 1) / gene.usage_count
            )
            self._save_genes()
    
    def get_reflection_stats(self) -> Dict[str, Any]:
        """获取反思统计"""
        total = len(self.reflections)
        applied = sum(1 for r in self.reflections if r.applied)
        
        # 按领域统计
        area_counts = {}
        for entry in self.reflections:
            area = entry.area.value
            area_counts[area] = area_counts.get(area, 0) + 1
        
        # 按类型统计
        type_counts = {}
        for entry in self.reflections:
            rtype = entry.reflection_type.value
            type_counts[rtype] = type_counts.get(rtype, 0) + 1
        
        return {
            'total_reflections': total,
            'applied_count': applied,
            'application_rate': round(applied / total * 100, 1) if total > 0 else 0,
            'genes_count': len(self.genes),
            'area_distribution': area_counts,
            'type_distribution': type_counts
        }
    
    def generate_evolution_prompt(self) -> str:
        """
        生成进化提示词
        整合反思和基因为LLM提供改进指导
        """
        # 获取最近的反思
        recent_lessons = self.get_lessons(limit=5)
        
        # 获取高成功率基因
        successful_genes = [
            g for g in self.genes.values()
            if g.success_rate > 0.5
        ]
        
        prompt_parts = ["## 历史反思与改进建议\n"]
        
        if recent_lessons:
            prompt_parts.append("### 最近反思:")
            for lesson in recent_lessons:
                prompt_parts.append(
                    f"- [{lesson['area']}] {lesson['miss']} → {lesson['fix']}"
                )
        
        if successful_genes:
            prompt_parts.append("\n### 已验证有效的技巧:")
            for gene in successful_genes[:3]:
                prompt_parts.append(
                    f"- {gene.name}: {gene.pattern[:100]}..."
                )
        
        return "\n".join(prompt_parts)
    
    def reflect_on_article(self, 
                          article_metrics: Dict,
                          content: str = "") -> Optional[ReflectionEntry]:
        """
        对文章进行反思
        
        Args:
            article_metrics: 文章指标
            content: 文章内容
            
        Returns:
            ReflectionEntry: 反思条目
        """
        # 分析文章问题
        issues = []
        
        if article_metrics.get('readability_score', 0) < 60:
            issues.append(("可读性较低", ImprovementArea.CONTENT))
        
        if article_metrics.get('engagement_rate', 0) < 0.03:
            issues.append(("互动率偏低", ImprovementArea.ENGAGEMENT))
        
        if len(content) < 800:
            issues.append(("内容偏短", ImprovementArea.CONTENT))
        
        if not issues:
            return None
        
        # 记录反思
        miss, area = issues[0]
        fix = self._suggest_fix(area)
        
        return self.reflect(
            reflection_type=ReflectionType.ARTICLE,
            trigger=f"文章分析完成，得分: {article_metrics.get('overall_score', 0)}",
            observation=f"文章长度{len(content)}字，可读性{article_metrics.get('readability_score', 0)}",
            miss=miss,
            fix=fix,
            area=area,
            context=article_metrics
        )
    
    def _suggest_fix(self, area: ImprovementArea) -> str:
        """根据领域建议改进方案"""
        suggestions = {
            ImprovementArea.TITLE: "使用数字+情绪词+关键词结构",
            ImprovementArea.OPENING: "开头使用SCQA模型或故事钩子",
            ImprovementArea.STRUCTURE: "增加小标题，每3-5段一个层级",
            ImprovementArea.CONTENT: "添加数据、案例、引用支撑观点",
            ImprovementArea.STYLE: "调整句式长度，增加短句",
            ImprovementArea.SEO: "优化关键词密度到2-3%",
            ImprovementArea.ENGAGEMENT: "结尾添加互动问题或CTA",
            ImprovementArea.TECHNICAL: "检查Markdown格式和链接"
        }
        return suggestions.get(area, "持续优化")


# 全局系统实例
_reflection_system = None


def get_enhanced_reflection_system(workspace_path: Path = None) -> EnhancedReflectionSystem:
    """获取增强反思系统实例"""
    global _reflection_system
    if _reflection_system is None:
        if workspace_path is None:
            workspace_path = Path.cwd()
        _reflection_system = EnhancedReflectionSystem(workspace_path)
    return _reflection_system
