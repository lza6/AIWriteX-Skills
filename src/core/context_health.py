"""
上下文健康检查模块

参考 focus-mind 技能，实现上下文健康度检测功能。
用于监控 AIWriteX 运行时的上下文状态，提供健康报告和优化建议。
"""

import time
import json
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class HealthScore:
    """健康评分"""
    level: str  # green/yellow/red
    score: int  # 0-100
    details: str


@dataclass
class ContextHealth:
    """上下文健康状态"""
    timestamp: int
    token_count: int
    repeat_ratio: float
    goal_clarity: float
    time_span: float
    code_density: float
    conversation_quality: float
    focus_score: float
    overall_score: int
    level: str  # green/yellow/red


class ContextHealthChecker:
    """上下文健康检查器"""
    
    # 评分权重
    WEIGHTS = {
        'token_count': 0.35,
        'repeat_ratio': 0.15,
        'goal_clarity': 0.20,
        'time_span': 0.10,
        'code_density': 0.10,
        'conversation_quality': 0.05,
        'focus_score': 0.05
    }
    
    # 阈值配置
    THRESHOLDS = {
        'green': 80,  # 健康
        'yellow': 50,  # 警告
        'red': 0       # 危险
    }
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.threshold_tokens = self.config.get('threshold_tokens', 10000)
    
    def analyze(self, context: Dict) -> ContextHealth:
        """分析上下文健康状态"""
        
        # 1. Token 数量评估
        token_count = context.get('token_count', 0)
        token_score = self._score_token_count(token_count)
        
        # 2. 重复信息比例
        repeat_ratio = context.get('repeat_ratio', 0.0)
        repeat_score = self._score_repeat_ratio(repeat_ratio)
        
        # 3. 目标清晰度
        goal_clarity = context.get('goal_clarity', 0.5)
        
        # 4. 时间跨度
        time_span = context.get('time_span', 0.0)
        time_score = self._score_time_span(time_span)
        
        # 5. 代码密度
        code_density = context.get('code_density', 0.0)
        code_score = self._score_code_density(code_density)
        
        # 6. 对话质量
        conversation_quality = context.get('conversation_quality', 0.5)
        
        # 7. 思维聚焦度
        focus_score = context.get('focus_score', 0.5)
        
        # 计算总分 (0-100)
        overall_score = int(
            (
                token_score * self.WEIGHTS['token_count'] +
                repeat_score * self.WEIGHTS['repeat_ratio'] +
                goal_clarity * self.WEIGHTS['goal_clarity'] +
                time_score * self.WEIGHTS['time_span'] +
                code_score * self.WEIGHTS['code_density'] +
                conversation_quality * self.WEIGHTS['conversation_quality'] +
                focus_score * self.WEIGHTS['focus_score']
            ) * 100
        )
        
        # 确定等级
        level = self._get_level(overall_score)
        
        return ContextHealth(
            timestamp=int(time.time()),
            token_count=token_count,
            repeat_ratio=repeat_ratio,
            goal_clarity=goal_clarity,
            time_span=time_span,
            code_density=code_density,
            conversation_quality=conversation_quality,
            focus_score=focus_score,
            overall_score=overall_score,
            level=level
        )
    
    def _score_token_count(self, count: int) -> float:
        """评估 Token 数量"""
        if count < 3000:
            return 1.0
        elif count < 5000:
            return 0.9
        elif count < 8000:
            return 0.7
        elif count < 10000:
            return 0.5
        else:
            return 0.3
    
    def _score_repeat_ratio(self, ratio: float) -> float:
        """评估重复信息比例"""
        if ratio < 0.1:
            return 1.0
        elif ratio < 0.2:
            return 0.8
        elif ratio < 0.3:
            return 0.6
        else:
            return 0.4
    
    def _score_time_span(self, span: float) -> float:
        """评估时间跨度（小时）"""
        if span < 1:
            return 1.0
        elif span < 3:
            return 0.8
        elif span < 6:
            return 0.6
        else:
            return 0.4
    
    def _score_code_density(self, density: float) -> float:
        """评估代码密度
        
        对于文章写作场景：
        - 0-0.1: 低密度，正常状态，得高分
        - 0.1-0.3: 中等密度
        - 0.3-0.5: 较高密度
        - >0.5: 高密度，可能有代码片段
        """
        if density <= 0.1:
            return 1.0  # 低密度是正常的
        elif density < 0.3:
            return 0.8
        elif density < 0.5:
            return 0.6
        else:
            return 0.4
    
    def _get_level(self, score: int) -> str:
        """根据分数确定等级"""
        if score >= self.THRESHOLDS['green']:
            return 'green'
        elif score >= self.THRESHOLDS['yellow']:
            return 'yellow'
        else:
            return 'red'
    
    def format_report(self, health: ContextHealth) -> str:
        """格式化健康报告"""
        
        emoji_map = {
            'green': '🟢',
            'yellow': '🟡',
            'red': '🔴'
        }
        
        emoji = emoji_map.get(health.level, '⚪')
        
        report = f"""
## 上下文健康报告 {emoji}

| 指标 | 数值 | 评分 |
|------|------|------|
| Token 数量 | {health.token_count} | {health.overall_score}% |
| 重复比例 | {health.repeat_ratio:.1%} | - |
| 目标清晰度 | {health.goal_clarity:.1%} | - |
| 时间跨度 | {health.time_span:.1f}h | - |

**总体评分**: {health.overall_score}/100 ({health.level.upper()})

"""
        
        # 添加建议
        if health.level == 'red':
            report += """
### ⚠️ 需要清理！

建议：
1. 压缩上下文，移除冗余信息
2. 创建新的会话继续当前任务
3. 使用摘要功能压缩历史记录
"""
        elif health.level == 'yellow':
            report += """
### 🟡 建议关注

建议：
1. 留意上下文增长趋势
2. 考虑定期清理不需要的历史
"""
        else:
            report += """
### 🟢 状态良好

当前上下文状态健康，可以继续当前任务。
"""
        
        return report
    
    def need_cleanup(self, context: Dict, threshold: Optional[int] = None) -> bool:
        """判断是否需要清理"""
        token_count = context.get('token_count', 0)
        threshold = threshold or self.threshold_tokens
        return token_count > threshold


def analyze_context_health(context: Dict) -> ContextHealth:
    """快速分析上下文健康状态"""
    checker = ContextHealthChecker()
    return checker.analyze(context)


def need_cleanup(context: Dict, threshold: int = 10000) -> bool:
    """快速判断是否需要清理"""
    checker = ContextHealthChecker({'threshold_tokens': threshold})
    return checker.need_cleanup(context, threshold)


if __name__ == '__main__':
    # 测试
    test_context = {
        'token_count': 8000,
        'repeat_ratio': 0.15,
        'goal_clarity': 0.8,
        'time_span': 2.0,
        'code_density': 0.1,
        'conversation_quality': 0.7,
        'focus_score': 0.6
    }
    
    checker = ContextHealthChecker()
    health = checker.analyze(test_context)
    print(checker.format_report(health))
