#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 - 内容安全检查系统
参考: skill-scanner + skillshield
提供A-F信任评级和敏感内容检测
"""
import re
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
from .logger import get_logger

logger = get_logger(__name__)


class ThreatLevel(Enum):
    """威胁等级"""
    CRITICAL = "critical"    # 严重 - 自动拒绝
    HIGH = "high"           # 高 - 需要审查
    MEDIUM = "medium"       # 中 - 注意
    LOW = "low"             # 低 - 信息


class TrustRating(Enum):
    """信任评级 A-F"""
    A_PLUS = "A+"   # 极度可信
    A = "A"         # 非常可信
    B = "B"         # 可信
    C = "C"         # 谨慎使用
    D = "D"         # 高风险
    F = "F"         # 恶意/严重违规


@dataclass
class SecurityFinding:
    """安全检查发现项"""
    rule_id: str
    rule_name: str
    level: ThreatLevel
    message: str
    position: Optional[int] = None  # 问题位置
    context: str = ""               # 上下文
    suggestion: str = ""            # 修复建议


@dataclass
class SecurityReport:
    """安全扫描报告"""
    content_hash: str
    scan_time: datetime
    trust_rating: TrustRating
    score: int  # 0-100
    findings: List[SecurityFinding] = field(default_factory=list)
    summary: str = ""
    
    def to_dict(self) -> Dict:
        return {
            'content_hash': self.content_hash,
            'scan_time': self.scan_time.isoformat(),
            'trust_rating': self.trust_rating.value,
            'score': self.score,
            'findings': [
                {
                    'rule_id': f.rule_id,
                    'rule_name': f.rule_name,
                    'level': f.level.value,
                    'message': f.message,
                    'position': f.position,
                    'context': f.context,
                    'suggestion': f.suggestion
                }
                for f in self.findings
            ],
            'summary': self.summary
        }


class SecurityRule:
    """安全检测规则"""
    
    def __init__(self, 
                 rule_id: str, 
                 name: str, 
                 level: ThreatLevel,
                 patterns: List[str],
                 description: str = "",
                 suggestion: str = ""):
        self.rule_id = rule_id
        self.name = name
        self.level = level
        self.patterns = [re.compile(p, re.IGNORECASE) for p in patterns]
        self.description = description
        self.suggestion = suggestion
    
    def check(self, content: str) -> Optional[SecurityFinding]:
        """检查内容是否匹配规则"""
        for pattern in self.patterns:
            match = pattern.search(content)
            if match:
                # 获取上下文
                start = max(0, match.start() - 30)
                end = min(len(content), match.end() + 30)
                context = content[start:end].replace('\n', ' ')
                
                return SecurityFinding(
                    rule_id=self.rule_id,
                    rule_name=self.name,
                    level=self.level,
                    message=self.description,
                    position=match.start(),
                    context=f"...{context}...",
                    suggestion=self.suggestion
                )
        return None


class ContentSecurityScanner:
    """内容安全扫描器"""
    
    # 预定义安全规则
    DEFAULT_RULES = [
        # ========== 敏感信息泄露 ==========
        SecurityRule(
            rule_id="SEC001",
            name="API密钥泄露",
            level=ThreatLevel.CRITICAL,
            patterns=[
                r'sk-[a-zA-Z0-9]{20,}',
                r'api[_-]?key[_-]?[:=][\s]*["\']?[a-zA-Z0-9]{16,}["\']?',
                r'api[_-]?secret[_-]?[:=][\s]*["\']?[a-zA-Z0-9]{16,}["\']?',
            ],
            description="检测到可能的API密钥泄露",
            suggestion="请移除敏感密钥，使用环境变量或配置文件"
        ),
        SecurityRule(
            rule_id="SEC002",
            name="密码泄露",
            level=ThreatLevel.CRITICAL,
            patterns=[
                r'password[_-]?[:=][\s]*["\'][^"\']{4,}["\']',
                r'passwd[_-]?[:=][\s]*["\'][^"\']{4,}["\']',
                r'pwd[_-]?[:=][\s]*["\'][^"\']{4,}["\']',
            ],
            description="检测到可能的密码泄露",
            suggestion="请移除明文密码"
        ),
        SecurityRule(
            rule_id="SEC003",
            name="身份证号",
            level=ThreatLevel.HIGH,
            patterns=[
                r'\b\d{6}(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]\b',
            ],
            description="检测到身份证号",
            suggestion="请移除个人身份信息"
        ),
        SecurityRule(
            rule_id="SEC004",
            name="手机号",
            level=ThreatLevel.MEDIUM,
            patterns=[
                r'1[3-9]\d{9}',
                r'\+86[\s-]?1[3-9]\d{9}',
            ],
            description="检测到手机号",
            suggestion="请考虑脱敏处理"
        ),
        
        # ========== 危险内容 ==========
        SecurityRule(
            rule_id="SEC010",
            name="恶意代码模式",
            level=ThreatLevel.CRITICAL,
            patterns=[
                r'eval\s*\(',
                r'exec\s*\(',
                r'os\.system\s*\(',
                r'subprocess\.call\s*\(',
            ],
            description="检测到可能的恶意代码执行模式",
            suggestion="请检查代码安全性"
        ),
        SecurityRule(
            rule_id="SEC011",
            name="外部脚本下载",
            level=ThreatLevel.HIGH,
            patterns=[
                r'curl\s+.*\|.*bash',
                r'wget\s+.*\|.*sh',
                r'Invoke-Expression',
                r'downloadString',
            ],
            description="检测到外部脚本下载执行",
            suggestion="请避免执行未知来源的脚本"
        ),
        
        # ========== 合规风险 ==========
        SecurityRule(
            rule_id="SEC020",
            name="极端言论",
            level=ThreatLevel.HIGH,
            patterns=[
                r'(暴力|仇恨|歧视|恐怖主义)',
                r'(种族|性别|宗教)歧视',
            ],
            description="检测到潜在的极端或歧视性内容",
            suggestion="请修改不符合社区规范的内容"
        ),
        SecurityRule(
            rule_id="SEC021",
            name="虚假信息",
            level=ThreatLevel.MEDIUM,
            patterns=[
                r'(惊天|震惊|重磅|爆料).*(秘密|内幕|真相)',
                r'不转不是中国人',
            ],
            description="检测到可能的标题党或虚假信息",
            suggestion="请使用客观真实的表述"
        ),
        
        # ========== 版权问题 ==========
        SecurityRule(
            rule_id="SEC030",
            name="版权侵权",
            level=ThreatLevel.MEDIUM,
            patterns=[
                r'未经授权转载',
                r'侵权.*删除',
                r'(盗版|破解|绿色版)',
            ],
            description="检测到可能的版权问题",
            suggestion="请确保内容版权合规"
        ),
        
        # ========== 商业合规 ==========
        SecurityRule(
            rule_id="SEC040",
            name="违规广告",
            level=ThreatLevel.MEDIUM,
            patterns=[
                r'(最|第一|顶级|唯一).*(好|棒|优秀)',
                r'保证.*(治愈|根治|100%)',
                r'(投资|理财).*(保本|稳赚|高收益)',
            ],
            description="检测到可能的违规广告用语",
            suggestion="请使用合规的宣传用语"
        ),
    ]
    
    def __init__(self, custom_rules: List[SecurityRule] = None):
        self.rules = self.DEFAULT_RULES + (custom_rules or [])
        logger.info(f"✅ 安全扫描器初始化完成，加载了 {len(self.rules)} 条规则")
    
    def scan(self, content: str, content_hash: str = None) -> SecurityReport:
        """
        扫描内容安全
        
        Args:
            content: 要扫描的内容
            content_hash: 内容哈希（可选）
            
        Returns:
            SecurityReport: 安全扫描报告
        """
        findings = []
        
        # 执行所有规则检查
        for rule in self.rules:
            finding = rule.check(content)
            if finding:
                findings.append(finding)
                logger.warning(f"🚨 安全检测: [{rule.name}] {finding.context[:50]}...")
        
        # 计算信任评级
        trust_rating, score = self._calculate_trust_rating(findings)
        
        # 生成摘要
        summary = self._generate_summary(findings, trust_rating)
        
        report = SecurityReport(
            content_hash=content_hash or self._hash_content(content),
            scan_time=datetime.now(),
            trust_rating=trust_rating,
            score=score,
            findings=findings,
            summary=summary
        )
        
        return report
    
    def _calculate_trust_rating(self, findings: List[SecurityFinding]) -> Tuple[TrustRating, int]:
        """计算信任评级"""
        if not findings:
            return TrustRating.A, 95
        
        # 统计各等级问题数量
        critical = sum(1 for f in findings if f.level == ThreatLevel.CRITICAL)
        high = sum(1 for f in findings if f.level == ThreatLevel.HIGH)
        medium = sum(1 for f in findings if f.level == ThreatLevel.MEDIUM)
        low = sum(1 for f in findings if f.level == ThreatLevel.LOW)
        
        # 计算得分
        score = 100
        score -= critical * 30
        score -= high * 15
        score -= medium * 5
        score -= low * 2
        score = max(0, score)
        
        # 确定评级
        if critical > 0:
            return TrustRating.F, score
        elif high >= 3:
            return TrustRating.D, score
        elif high >= 1:
            return TrustRating.C, score
        elif medium >= 2:
            return TrustRating.B, score
        elif medium >= 1 or low >= 3:
            return TrustRating.A, score
        else:
            return TrustRating.A_PLUS, score
    
    def _generate_summary(self, findings: List[SecurityFinding], rating: TrustRating) -> str:
        """生成报告摘要"""
        if not findings:
            return "✅ 未检测到安全问题"
        
        critical = sum(1 for f in findings if f.level == ThreatLevel.CRITICAL)
        high = sum(1 for f in findings if f.level == ThreatLevel.HIGH)
        medium = sum(1 for f in findings if f.level == ThreatLevel.MEDIUM)
        low = sum(1 for f in findings if f.level == ThreatLevel.LOW)
        
        summary = f"检测到 {len(findings)} 个问题: "
        summary += f"严重{critical}个, 高{high}个, 中{medium}个, 低{low}个 | "
        summary += f"信任评级: {rating.value}"
        
        return summary
    
    def _hash_content(self, content: str) -> str:
        """生成内容哈希"""
        import hashlib
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def quick_check(self, content: str) -> bool:
        """
        快速检查内容是否安全
        
        Returns:
            True - 安全
            False - 存在严重问题
        """
        report = self.scan(content)
        return report.trust_rating not in [TrustRating.F, TrustRating.D]


class TrustRatingCalculator:
    """信任评级计算器"""
    
    @staticmethod
    def calculate_from_score(score: int, 
                            has_critical: bool = False,
                            has_warnings: bool = False) -> TrustRating:
        """
        根据分数和问题计算评级
        
        Args:
            score: 基础分数 0-100
            has_critical: 是否有严重问题
            has_warnings: 是否有警告
            
        Returns:
            TrustRating
        """
        if has_critical or score < 40:
            return TrustRating.F
        elif score < 60:
            return TrustRating.D
        elif score < 75:
            return TrustRating.C
        elif score < 85:
            return TrustRating.B
        elif has_warnings or score < 95:
            return TrustRating.A
        else:
            return TrustRating.A_PLUS
    
    @staticmethod
    def get_rating_description(rating: TrustRating) -> str:
        """获取评级说明"""
        descriptions = {
            TrustRating.A_PLUS: "极度可信 - 无任何安全问题，可放心使用",
            TrustRating.A: "非常可信 - 无严重问题，可放心使用",
            TrustRating.B: "可信 - 有轻微问题，审查后使用",
            TrustRating.C: "谨慎使用 - 有警告需关注，确认安全后使用",
            TrustRating.D: "高风险 - 多个警告，建议避免使用",
            TrustRating.F: "恶意/严重违规 - 确认恶意内容，不要使用",
        }
        return descriptions.get(rating, "未知评级")


# 全局扫描器实例
_scanner: Optional[ContentSecurityScanner] = None


def get_security_scanner() -> ContentSecurityScanner:
    """获取全局安全扫描器实例"""
    global _scanner
    if _scanner is None:
        _scanner = ContentSecurityScanner()
    return _scanner


def scan_content(content: str) -> SecurityReport:
    """便捷函数：扫描内容"""
    return get_security_scanner().scan(content)


def is_content_safe(content: str) -> bool:
    """便捷函数：快速检查内容是否安全"""
    return get_security_scanner().quick_check(content)


if __name__ == "__main__":
    # 测试
    scanner = ContentSecurityScanner()
    
    # 测试内容
    test_contents = [
        "这是一篇正常的文章，讲述人工智能的发展历史。",
        "使用API密钥 sk-abc123456789 访问服务",
        "独家爆料：惊天秘密大揭秘！不转不是中国人！",
        "eval(os.system('rm -rf /')) 执行命令",
    ]
    
    print("=== 安全扫描测试 ===\n")
    for content in test_contents:
        report = scanner.scan(content)
        print(f"内容: {content[:40]}...")
        print(f"评级: {report.trust_rating.value} (得分: {report.score})")
        print(f"摘要: {report.summary}")
        if report.findings:
            for f in report.findings:
                print(f"  - [{f.level.value}] {f.rule_name}: {f.context[:40]}...")
        print()