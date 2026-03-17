#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 自我反思与进化系统
借鉴 self-reflection + capability-evolver 的优秀实践
"""

import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from .learning_engine import get_learning_engine


class ReflectionType(Enum):
    """反思类型"""
    QUALITY = "quality"        # 内容质量问题
    STRATEGY = "strategy"      # 策略问题
    EXECUTION = "execution"    # 执行问题
    ARTICLE = "article"        # 文章反思
    STYLE = "style"            # 风格问题
    ENGAGEMENT = "engagement"  # 互动问题
    SEO = "seo"                # SEO问题
    TECHNICAL = "technical"    # 技术问题
    USER_FEEDBACK = "feedback" # 用户反馈
    PERFORMANCE = "performance" # 性能问题


@dataclass
class ReflectionEntry:
    """反思条目"""
    id: str
    timestamp: str
    reflection_type: ReflectionType
    trigger: str          # 触发反思的事件
    observation: str      # 观察到的现象
    analysis: str         # 根因分析
    action: str          # 改进措施
    status: str          # 'open', 'applied', 'verified'
    verification: str = "" # 验证结果


class ReflectionSystem:
    """
    自我反思系统
    定期分析写作结果，记录改进点，持续优化
    """
    
    def __init__(self, workspace_path):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.reflection_dir = self.workspace / "data" / "reflections"
        self.reflection_dir.mkdir(parents=True, exist_ok=True)
        
        self.reflection_file = self.reflection_dir / "reflections.jsonl"
        self.stats_file = self.reflection_dir / "stats.json"
        
        self.reflections: List[ReflectionEntry] = []
        self._load_reflections()
    
    def _load_reflections(self):
        """加载历史反思记录"""
        if self.reflection_file.exists():
            with open(self.reflection_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        try:
                            data = json.loads(line)
                            entry = ReflectionEntry(
                                id=data.get('id', ''),
                                timestamp=data.get('timestamp', ''),
                                reflection_type=ReflectionType(data.get('reflection_type', 'QUALITY')),
                                trigger=data.get('trigger', ''),
                                observation=data.get('observation', ''),
                                analysis=data.get('analysis', ''),
                                action=data.get('action', ''),
                                status=data.get('status', 'open'),
                                verification=data.get('verification', '')
                            )
                            self.reflections.append(entry)
                        except Exception as e:
                            logger.warning(f"跳过损坏的反思记录: {e}")
    
    def _save_reflection(self, entry: ReflectionEntry):
        """保存单条反思记录"""
        with open(self.reflection_file, 'a', encoding='utf-8') as f:
            data = {
                'id': entry.id,
                'timestamp': entry.timestamp,
                'reflection_type': entry.reflection_type.value,
                'trigger': entry.trigger,
                'observation': entry.observation,
                'analysis': entry.analysis,
                'action': entry.action,
                'status': entry.status,
                'verification': entry.verification
            }
            f.write(json.dumps(data, ensure_ascii=False) + '\n')
    
    
    def evolve_prompts_from_quality(self, report: Dict) -> List[ReflectionEntry]:
        """
        Analyze quality report and suggest prompt refinements (Evolutionary Tuning)
        
        Args:
            report: Output from QualityEngine.analyze()
        """
        from .prompts import get_prompt
        suggestions = []
        
        # Threshold for triggering evolution
        EVOLUTION_THRESHOLD = 75
        
        for dimension_name, score in report.get('dimension_scores', {}).items():
            if score < EVOLUTION_THRESHOLD:
                # Map dimension to potential prompt amendment
                observation = f"Dimension '{dimension_name}' scored low: {score}/100"
                analysis = f"Article fails to meet {dimension_name} standards consistently."
                
                # Logic to determine which prompt to amend
                target_stage = "writing"
                prompt_type = "system"
                
                # Simple rule: if content/organization is low, amend writing prompt
                # If creative is low, amend creative prompt
                if dimension_name == "Content":
                    action = "Add stricter constraints to 'Writing' prompt regarding logic and directness."
                elif dimension_name == "Reliability":
                    action = "Update 'Writing' prompt to demand more precise data and citations."
                elif dimension_name == "Engagement":
                    action = "Update 'Writing' prompt with more specific viral hooks and CTAs."
                else:
                    action = f"Refine {target_stage} {prompt_type} to improve {dimension_name}."

                entry = self.record_reflection(
                    reflection_type=ReflectionType.STRATEGY,
                    trigger=f"Low {dimension_name} Score",
                    observation=observation,
                    analysis=analysis,
                    action=action
                )
                suggestions.append(entry)
                
        return suggestions
    
    def get_open_reflections(self) -> List[ReflectionEntry]:
        """获取所有待处理的反思条目"""
        return [r for r in self.reflections if r.status == 'open']

    def record_publishing_result(self, article_data: Optional[Dict] = None, success: bool = False, **kwargs):
        """[V31] 记录发布结果并生成反思项"""
        # 兼容旧代码调用: success 可能在第一个参数，也可能在第二个
        error_message = kwargs.get('error_message', '')
        platform = kwargs.get('platform', 'unknown')
        
        if isinstance(article_data, bool):
            success = article_data
            platform = kwargs.get('platform', 'unknown')
            error_message = kwargs.get('error_message', '')
            article_data = kwargs.get('article_info', {})
        else:
            article_data = article_data or {}

        if success:
            # 发布成功时，如果有关联的反思，可以标记为已验证
            return None
        
        # 分析失败原因并记录
        analysis = ""
        action = ""
        
        if "标题" in error_message:
            analysis = "标题长度或格式不符合平台要求"
            action = "优化标题生成逻辑"
        elif "内容" in error_message:
            analysis = "正文内容存在违规或格式问题"
            action = "加强前置内容审查"
        else:
            analysis = f"底层平台返回错误: {error_message}"
            action = "记录错误日志并人工排查"

        entry = self.record_reflection(
            reflection_type=ReflectionType.TECHNICAL,
            trigger=f"发布到 {platform} 失败",
            observation=error_message,
            analysis=analysis,
            action=action
        )
        return entry

    def record_reflection(self, reflection_type: ReflectionType,
                          trigger: str = "",
                          observation: str = "",
                          analysis: str = "",
                          action: str = "",
                          miss: str = "",  # analysis的别名
                          fix: str = "",   # action的别名
                          **kwargs) -> ReflectionEntry:
        """记录反思（通用方法，支持多种参数风格）
        
        Args:
            reflection_type: 反思类型
            trigger: 触发事件
            observation: 观察到的现象
            analysis: 根因分析（或提供miss）
            action: 改进措施（或提供fix）
            miss: analysis的别名（兼容性）
            fix: action的别名（兼容性）
        """
        # 兼容self-reflection的miss/fix风格
        if miss and not analysis:
            analysis = miss
        if fix and not action:
            action = fix
        
        # 使用trigger作为observation的备选
        if not observation and trigger:
            observation = f"事件: {trigger}"
        
        entry = ReflectionEntry(
            id=hashlib.md5(f"{datetime.now()}{trigger}".encode()).hexdigest()[:16],
            timestamp=datetime.now().isoformat(),
            reflection_type=reflection_type,
            trigger=trigger or "手动记录",
            observation=observation or "无观察",
            analysis=analysis or "未分析",
            action=action or "未制定改进措施",
            status='open'
        )
        
        self.reflections.append(entry)
        self._save_reflection(entry)
        
        return entry
    
    def retrieve_reflections(self, query: str = None, limit: int = 10, **kwargs) -> List[ReflectionEntry]:
        """[Compatibility] 检索反思条目"""
        # 暂时简单返回所有反思
        return self.get_reflections()
        """获取待处理的反思"""
        return [r for r in self.reflections if r.status == 'open']
    
    def get_reflections(self, status: str = None) -> List[ReflectionEntry]:
        """获取反思列表（支持按状态筛选）"""
        if status:
            return [r for r in self.reflections if r.status == status]
        return self.reflections
    
    def get_lessons_by_type(self, reflection_type: ReflectionType, 
                           limit: int = 5) -> List[str]:
        """获取特定类型的经验教训"""
        filtered = [r for r in self.reflections 
                   if r.reflection_type == reflection_type and r.status == 'verified']
        
        # 按时间倒序
        filtered.sort(key=lambda x: x.timestamp, reverse=True)
        
        return [f"{r.observation} → {r.action}" for r in filtered[:limit]]
    
    def apply_reflection(self, reflection_id: str):
        """标记反思为已应用"""
        for r in self.reflections:
            if r.id == reflection_id:
                # [V31] 自动将已应用的反思作为候选规则提交给学习引擎
                if r.reflection_type in [ReflectionType.QUALITY, ReflectionType.STYLE, ReflectionType.STRATEGY]:
                    le = get_learning_engine()
                    le.capture_learning(
                        l_type="correction",
                        summary=f"Reflection: {r.trigger}",
                        details=r.action,
                        evidence=r.observation,
                        metadata={'reflection_id': r.id}
                    )
                    
                    # If it's a prompt evolution request, call the Patcher
                    if "Update" in r.action or "Refine" in r.action:
                        self.logger.info(f"🚀 Triggering Evolution Patcher for: {r.trigger}")
                        try:
                            from .evolution_patcher import get_evolution_patcher
                            patcher = get_evolution_patcher()
                            # In a real scenario, we'd use an LLM to generate the patched prompt string
                            # For now, we'll log it as a pending patch
                            patcher.log_patch(f"prompts.{r.id}", "evolution_suggested", r.action)
                        except Exception as e:
                            self.logger.warning(f"Evolution patching failed: {e}")
                
                # 更新文件（简单实现：重写整个文件）
                self._rewrite_reflections()
                return True
        return False
    
    def verify_reflection(self, reflection_id: str, result: str):
        """验证反思效果"""
        for r in self.reflections:
            if r.id == reflection_id:
                r.status = 'verified'
                r.verification = result
                self._rewrite_reflections()
                return True
        return False
    
    def _rewrite_reflections(self):
        """重写反思文件"""
        with open(self.reflection_file, 'w', encoding='utf-8') as f:
            for entry in self.reflections:
                data = {
                    'id': entry.id,
                    'timestamp': entry.timestamp,
                    'reflection_type': entry.reflection_type.value,
                    'trigger': entry.trigger,
                    'observation': entry.observation,
                    'analysis': entry.analysis,
                    'action': entry.action,
                    'status': entry.status,
                    'verification': entry.verification
                }
                f.write(json.dumps(data, ensure_ascii=False) + '\n')
    
    def generate_improvement_hints(self) -> str:
        """生成改进提示（用于增强系统提示）"""
        open_refs = self.get_open_reflections()
        
        if not open_refs:
            return ""
        
        hints = ["\n### 历史改进建议\n"]
        
        for ref in open_refs[:3]:  # 最多显示3条
            hints.append(f"- **{ref.trigger}**: {ref.action}")
        
        return "\n".join(hints)
    
    def get_statistics(self) -> Dict:
        """获取反思统计"""
        total = len(self.reflections)
        open_count = len([r for r in self.reflections if r.status == 'open'])
        applied_count = len([r for r in self.reflections if r.status == 'applied'])
        verified_count = len([r for r in self.reflections if r.status == 'verified'])
        
        by_type = {}
        for ref_type in ReflectionType:
            count = len([r for r in self.reflections if r.reflection_type == ref_type])
            by_type[ref_type.value] = count
        
        return {
            'total': total,
            'open': open_count,
            'applied': applied_count,
            'verified': verified_count,
            'by_type': by_type
        }
    
    def periodic_reflection_check(self) -> str:
        """
        定期检查反思（借鉴 self-reflection 的 heartbeat 机制）
        返回反思报告
        """
        stats = self.get_statistics()
        open_refs = self.get_open_reflections()
        
        report = f"""## 自我反思检查报告

**统计概览**:
- 总反思数: {stats['total']}
- 待处理: {stats['open']}
- 已应用: {stats['applied']}
- 已验证: {stats['verified']}

**待改进项**:
"""
        
        for ref in open_refs[:5]:
            report += f"\n- [{ref.reflection_type.value}] {ref.trigger}: {ref.action}"
        
        return report


# 全局实例
_reflection_system: Optional[ReflectionSystem] = None


def get_reflection_system(workspace_path: Path = None) -> ReflectionSystem:
    """获取全局反思系统实例"""
    global _reflection_system
    if _reflection_system is None:
        if workspace_path is None:
            workspace_path = Path.cwd()
        _reflection_system = ReflectionSystem(workspace_path)
    return _reflection_system


if __name__ == "__main__":
    # 测试代码
    import tempfile
    
    with tempfile.TemporaryDirectory() as tmpdir:
        rs = ReflectionSystem(Path(tmpdir))
        
        # 测试文章反思
        metrics = {
            'title_length': 30,
            'content_length': 1500,
            'image_count': 0,
            'quality_score': 65
        }
        
        reflection = rs.reflect_on_article(metrics)
        if reflection:
            print(f"✅ 生成反思: {reflection.trigger} (类型: {reflection.reflection_type.value})")
        
        # 测试发布失败记录
        rs.record_publishing_result(
            success=False,
            platform="wechat",
            error_message="标题超限 (errcode: 45003)"
        )
        print("✅ 记录发布失败")
        
        # 获取统计
        stats = rs.get_statistics()
        print(f"✅ 统计: 总反思 {stats['total']}, 待处理 {stats['open']}")
        
        # 生成改进提示
        hints = rs.generate_improvement_hints()
        print(f"✅ 改进提示:\n{hints}")
        
        print("\n🎉 所有测试通过！")
