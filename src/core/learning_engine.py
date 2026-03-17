#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 自动学习引擎
从评估结果中提取成功模式和经验
"""

import re
import hashlib
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from .logger import get_logger
from .content_memory import get_content_memory
from .quality_engine import QualityEngineReport
from .evolution_patcher import get_patcher
from .budget_manager import get_budget_manager

logger = get_logger(__name__)

class LearningEngine:
    """
    自动学习引擎
    分析创作结果，将成功经验转化为持久化规则
    """
    
    def __init__(self, memory=None):
        self.memory = memory or get_content_memory()
        self.patcher = get_patcher()
        self.budget = get_budget_manager()
        
    def process_result(self, topic: str, platform: str, content: str, 
                       report: QualityEngineReport, article_path: str):
        """分析创作结果并学习"""
        logger.info(f"🧠 学习引擎正在分析文章: {topic[:30]}...")
        
        # 1. Record article events (Episodic Memory)
        word_count = len(content)  # Simplified word count
        self.memory.record_article(
            topic=topic,
            platform=platform,
            word_count=word_count,
            quality_score=report.overall_score,
            file_path=article_path,
            tags=[],
            quality_details=report.dimension_scores
        )
        
        # 2. 学习主题知识 (Semantic Memory)
        self.memory.learn_topic(topic, category="article")
        self.memory.update_preferences(platform=platform, common_topic=topic)
        
        # 3. 提取成功模式 (Procedural Memory) - 现在使用 Promotion Workflow
        if report.overall_score >= 85:
            # 捕获优质开头
            self._capture_successful_patterns(content, platform, topic, report)
            
        logger.info(f"✅ 学习完成，当前总文章数: {self.memory.get_statistics()['total_articles']}")

    def _capture_successful_patterns(self, content: str, platform: str, topic: str, report: QualityEngineReport):
        """捕获潜在的成功片段到学习收件箱"""
        # 预处理：移除标题行
        lines = content.split('\n')
        text_lines = [l.strip() for l in lines if l.strip() and not l.strip().startswith('#')]
        
        # 重新组合并按双换行切分段落
        clean_text = '\n\n'.join(text_lines)
        paragraphs = [p.strip() for p in clean_text.split('\n\n') if p.strip()]
        
        if not paragraphs: return
        
        # 捕获开头模式
        opening = paragraphs[0]
        if 10 < len(opening) < 800:
            self.capture_learning(
                l_type="discovery",
                summary=f"优质开头: {topic[:20]}",
                details=opening,
                evidence=f"评分: {report.overall_score}",
                metadata={
                    "pattern_type": "opening",
                    "platform": platform,
                    "topic": topic,
                    "score": report.overall_score
                }
            )
            
        # [V30] 检测开头的情感共鸣
        self._detect_emotional_resonance(opening, platform, topic, report)
            
        # 捕获金句/风格片段
        for para in paragraphs[1:]:
            if 10 < len(para) < 300:
                has_punchline_feature = any(mark in para for mark in ["！", "？", "：", "——"]) or (len(para) < 100)
                if has_punchline_feature:
                    self.capture_learning(
                        l_type="discovery",
                        summary=f"风格片段: {para[:20]}...",
                        details=para,
                        evidence=f"维度分: {report.overall_score}",
                        metadata={
                            "pattern_type": "style",
                            "platform": platform,
                                "topic": topic
                        }
                    )
                
                # [V30] 专门的情感共鸣检测 (幽默/文学)
                self._detect_emotional_resonance(para, platform, topic, report)

    def _detect_emotional_resonance(self, text: str, platform: str, topic: str, report: QualityEngineReport):
        """[V30] 检测并捕获幽默或文学性片段"""
        # 幽默特征：感叹号、反讽关键词、拟人化、特定表情、反转
        humor_triggers = ["竟然", "万万没想到", "这就尴尬了", "哈哈", "😂", "🤣", "捂脸"]
        is_humorous = any(t in text for t in humor_triggers) or (len(text) < 150 and "？" in text and "！" in text)
        
        # 文学特征：诗意词汇、排比、修辞
        literary_triggers = ["犹如", "凝望", "岁月", "砥砺", "苍穹", "斑驳", "氤氲"]
        is_literary = any(t in text for t in literary_triggers) or (len(text) > 200 and "，“" in text)

        if is_humorous:
            self.capture_learning(
                l_type="discovery",
                summary=f"发现幽默火花: {text[:20]}...",
                details=text,
                evidence=f"评分: {report.overall_score}",
                metadata={
                    "pattern_type": "style",
                    "platform": platform,
                    "topic": topic,
                    "tags": ["humor"]
                }
            )
            
        if is_literary:
            self.capture_learning(
                l_type="discovery",
                summary=f"发现文学笔触: {text[:20]}...",
                details=text,
                evidence=f"评分: {report.overall_score}",
                metadata={
                    "pattern_type": "style",
                    "platform": platform,
                    "topic": topic,
                    "tags": ["literary"]
                }
            )

    def _extract_successful_patterns(self, content: str, platform: str, topic: str, report: QualityEngineReport):
        """提取成功的写作片段"""
        # 预处理：移除标题行
        lines = content.split('\n')
        text_lines = [l.strip() for l in lines if l.strip() and not l.strip().startswith('#')]
        
        # 重新组合并按双换行切分段落
        clean_text = '\n\n'.join(text_lines)
        paragraphs = [p.strip() for p in clean_text.split('\n\n') if p.strip()]
        
        if not paragraphs: return
        
        # 提取开头模式
        opening = paragraphs[0]
        # 放宽长度限制，适应更多风格 (10-800字)
        if 10 < len(opening) < 800:
            self.memory.save_pattern(
                pattern_type="opening",
                content=opening,
                context=topic,
                platform=platform,
                effectiveness=report.overall_score / 100,
                tags=["high_score"]
            )
            logger.debug(f"✨ 提取到优质开头模式 ({len(opening)}字)")
            
        # 提取金句/风格片段
        for para in paragraphs[1:]:
            # 寻找包含情感色彩或问句的短段落 (10-300字)
            if 10 < len(para) < 300:
                # 检查是否有金句特征：感叹号、问号、冒号、破折号或是较短的陈述
                has_punchline_feature = any(mark in para for mark in ["！", "？", "：", "——"]) or (len(para) < 100)
                if has_punchline_feature:
                    self.memory.save_pattern(
                        pattern_type="style",
                        content=para,
                        context=topic,
                        platform=platform,
                        effectiveness=report.overall_score / 100,
                        tags=["punchline"]
                    )
                
    def get_context_enhancement(self, topic: str, platform: str) -> str:
        """获取用于增强提示词的记忆背景"""
        enhancement = []
        
        # 1. 获取该主题的历史表现
        history = self.memory.get_topic_history(topic)
        if history:
            enhancement.append(f"【历史记录】：你曾写过关于此主题的{len(history)}篇文章。上次平均质量分: {sum(h.quality_score for h in history)/len(history):.1f}")
            
        # 2. 获取成功的规则/模式
        promoted_openings = self.memory.get_patterns("opening", platform=platform, only_promoted=True)
        if promoted_openings:
            enhancement.append("【专家级开头参考】：")
            for i, p in enumerate(promoted_openings[:2], 1):
                enhancement.append(f"  模式{i}: {p['content'][:100]}...")
                
        # 3. 获取风格参考
        style_patterns = self.memory.get_patterns("style", platform=platform, min_effectiveness=0.8)
        if style_patterns:
            enhancement.append("【历史成功文风】：")
            for p in style_patterns[:1]:
                enhancement.append(f"  参考片段: {p['content'][:150]}...")
                
        if not enhancement:
            return ""
            
        return "\n".join(enhancement)

    # ═══════════════════════════════════════════════════════════════
    # Promotion Workflow - 捕获、评分、晋升
    # ═══════════════════════════════════════════════════════════════

    def capture_learning(self, l_type: str, summary: str, details: str, 
                         evidence: str = "", metadata: Dict = None):
        """
        1. Capture: 捕获原始学习候选者 (WAL 协议)
        l_type choices: mistake, correction, discovery, decision, regression
        """
        record = {
            "id": hashlib.md5(f"{summary}{datetime.now()}".encode()).hexdigest()[:8],
            "timestamp": datetime.now().isoformat(),
            "type": l_type,
            "summary": summary,
            "details": details,
            "evidence": evidence,
            "metadata": metadata or {},
            "status": "captured",
            "reuse_value": "medium",
            "confidence": "medium",
            "impact_scope": "project"
        }
        # 写入 WAL
        self.memory.wal_log("learning", record)
        logger.info(f"📥 已捕获学习候选者: {summary[:30]} ({l_type})")
        return record["id"]

    def capture_error(self, error_msg: str, stage: str = None, details: Dict = None):
        """[V31] 捕获运行时错误"""
        summary = f"错误: {error_msg[:40]}..."
        error_details = f"错误详情: {error_msg}"
        if details:
            error_details += f"\n上下文: {json.dumps(details, ensure_ascii=False)}"
            
        return self.capture_learning(
            l_type="mistake",
            summary=summary,
            details=error_details,
            evidence="自动捕获",
            metadata={
                "area": "runtime",
                "stage": stage,
                "error_type": "exception"
            }
        )

    def capture_correction(self, old_val: str, new_val: str, reason: str = "用户更正"):
        """[V31] 捕获更正建议"""
    def learn(self, context: str, action: str, outcome: str, insight: str):
        """学习接口简化版 - 自动判断学习类型
        
        Args:
            context: 上下文/场景
            action: 执行的动作
            outcome: 结果 (success/failure)
            insight: 洞察/经验
        """
        l_type = "discovery" if outcome == "success" else "mistake"
        
        return self.capture_learning(
            l_type=l_type,
            summary=f"{context}: {action}",
            details=f"上下文: {context}\n动作: {action}\n结果: {outcome}\n洞察: {insight}",
            evidence=f"outcome={outcome}",
            metadata={
                "area": context,
                "action": action,
                "outcome": outcome
            }
        )
    
    def capture_correction(self, old_val: str, new_val: str, reason: str = "用户更正"):
        """[V31] 捕获更正建议"""
        return self.capture_learning(
            l_type="correction",
            summary=f"更正: {reason}",
            details=f"原文: {old_val}\n改为: {new_val}",
            evidence="人工反馈",
            metadata={
                "area": "content",
                "correction_type": "manual"
            }
        )

    def score_learnings(self) -> int:
        """
        2. Score: 评估并打分收件箱中的学习项
        """
        scored_count = 0
        log_files = sorted(self.memory.wal_dir.glob("learning_*.log"))
        
        for log_file in log_files:
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if data.get("status") == "captured":
                    # 启发式评估：VFM 协议 (Value-First Modification)
                    score = 0
                    
                    # 1. 频率与重用价值 (3x)
                    reuse_weight = 3
                    reuse_value = 1 if data.get("type") == "correction" else 0.5
                    score += (reuse_value * 10) * reuse_weight
                    
                    # 2. 失败减少/反馈价值 (3x)
                    feedback_weight = 3
                    feedback_value = 1 if data.get("type") in ["mistake", "correction"] else 0.3
                    score += (feedback_value * 10) * feedback_weight
                    
                    # 3. 证据与置信度 (2x)
                    confidence_weight = 2
                    meta = data.get("metadata", {})
                    base_quality = int(meta.get("score", 70)) / 100
                    score += (base_quality * 10) * confidence_weight
                    
                    # 4. 影响范围 (2x)
                    scope_weight = 2
                    scope_value = 1 # 默认 project 范围
                    score += (scope_value * 5) * scope_weight
                    
                    # 最终分数归一化到 0-100
                    data["score"] = min(100, int(score * 2))
                    data["status"] = "scored"
                    data["reuse_value"] = "high" if data["score"] > 80 else "medium"
                    data["confidence"] = "high" if base_quality > 0.8 else "medium"
                    
                    with open(log_file, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False)
                    scored_count += 1
            except Exception as e:
                logger.error(f"❌ 评估学习项失败: {e}")
                
        if scored_count > 0:
            logger.info(f"⚖️ 已评估 {scored_count} 个学习项")
        return scored_count

    def merge_candidates(self) -> int:
        """
        [V31] 2.5 Merge: 合并重复或相似的学习项
        """
        log_files = sorted(self.memory.wal_dir.glob("learning_*.log"))
        seen_details = {} # hash -> file_path
        merge_count = 0
        
        for log_file in log_files:
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if data.get("status") not in ["scored", "captured"]: continue
                
                # 语义指纹去重（改进：使用前100个字符或特定元数据）
                content = data.get("details", "").strip()
                # 移除空白和特殊符号
                fingerprint = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', content)[:100]
                content_hash = hashlib.md5(fingerprint.encode()).hexdigest()
                
                if content_hash in seen_details:
                    # 发现重复，合并到先前的记录
                    prev_file = seen_details[content_hash]
                    with open(prev_file, 'r', encoding='utf-8') as f:
                        prev_data = json.load(f)
                    
                    # 强化证据：增加分数和信心度
                    prev_data["score"] = min(100, int(prev_data.get("score", 50) * 1.1))
                    if "related_ids" not in prev_data: prev_data["related_ids"] = []
                    prev_data["related_ids"].append(data["id"])
                    
                    with open(prev_file, 'w', encoding='utf-8') as f:
                        json.dump(prev_data, f, ensure_ascii=False)
                    
                    log_file.unlink() # 删除重复项
                    merge_count += 1
                else:
                    seen_details[content_hash] = log_file
            except Exception as e:
                logger.error(f"❌ 合并学习项失败: {e}")
        
        if merge_count > 0:
            logger.info(f"🧬 已合并 {merge_count} 个相似学习项")
        return merge_count

    def promote_learnings(self) -> int:
        """
        3. Promote: 晋升高质量学习项到持久化记忆 (MEMORY.md/Patterns)
        """
        promoted_count = 0
        self.merge_candidates() # 晋升前先合并
        
        log_files = sorted(self.memory.wal_dir.glob("learning_*.log"))
        
        for log_file in log_files:
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 晋升门槛：分数 >= 85
                if data.get("status") == "scored" and data.get("score", 0) >= 85:
                    meta = data.get("metadata", {})
                    p_type = meta.get("pattern_type")
                    
                    if p_type:
                        # 晋升为模式
                        self.memory.save_pattern(
                            pattern_type=p_type,
                            content=data["details"],
                            context=meta.get("topic", "learned"),
                            platform=meta.get("platform", "all"),
                            effectiveness=data["score"] / 100,
                            tags=["promoted", data["type"]] + meta.get("tags", []),
                            promoted=True
                        )
                    elif data.get("type") == "correction":
                        # 更正项同步到 SESSION-STATE 近期决策
                        self.memory.update_session_state(
                            decisions=[f"Correction Applied: {data['summary']}"]
                        )
                    
                    data["status"] = "promoted"
                    log_file.unlink() # 晋升后移除
                    promoted_count += 1
            except Exception as e:
                logger.error(f"❌ 晋升学习项失败: {e}")
                
        if promoted_count > 0:
            logger.info(f"🏆 已晋升 {promoted_count} 个专家规则")
        
        # 4. Cleanup: 清理过慢或过低分的项（如：保留7天或分数始终低于40且超过3天）
        self.cleanup_old_candidates()
        
        return promoted_count

    def cleanup_old_candidates(self, max_days: int = 7):
        """清理过期的低质量或冗余学习记录"""
        log_files = sorted(self.memory.wal_dir.glob("learning_*.log"))
        now = datetime.now()
        cleanup_count = 0
        
        for log_file in log_files:
            try:
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                days_old = (now - mtime).days
                
                if days_old > max_days:
                    log_file.unlink()
                    cleanup_count += 1
                else:
                    # 对于分值极低的内容，缩短保留时间
                    with open(log_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    if data.get("score", 0) < 40 and days_old > 2:
                        log_file.unlink()
                        cleanup_count += 1
            except:
                continue
        
        if cleanup_count > 0:
            logger.info(f"🧹 [Cleanup] 清理了 {cleanup_count} 条过期学习记录")

    def analyze_evolution_trends(self) -> List[Any]:
        """
        [V30] 核心认知进化逻辑：分析历史创作表现，提议参数优化
        """
        from .content_memory import EvolutionLog
        
        # 1. 获取近期文章历史数据
        history = self.memory.get_recent_articles(days=30, limit=100)
        if len(history) < 5:
            logger.debug("ℹ️ 进化分析所需样本不足 (至少 5 篇)")
            return []
            
        suggestions = []
        
        # 示例进化逻辑 A: 如果平均分持续偏低，建议增加反思迭代数
        avg_score = sum(a.quality_score for a in history) / len(history)
        if avg_score < 75:
            suggestions.append(EvolutionLog(
                timestamp=datetime.now().isoformat(),
                target_param="stages.review.max_iterations",
                old_value="current", # 占位，实际由 config 模块填入
                new_value=3, # 建议值
                reason=f"近期平均质量分仅 {avg_score:.1f}，需加强自审力度",
                evidence_score=0.8
            ))
            
        # 示例进化逻辑 B: 平台适配度分析 (如果某个平台分高，可以晋升该平台的特有模式)
        platform_scores = {}
        for a in history:
            if a.platform not in platform_scores: platform_scores[a.platform] = []
            platform_scores[a.platform].append(a.quality_score)
            
        platform_scores = {}
        for a in history:
            if a.platform not in platform_scores: platform_scores[a.platform] = []
            platform_scores[a.platform].append(a.quality_score)
            
        for platform, scores in platform_scores.items():
            platform_avg = sum(scores) / len(scores)
            if platform_avg > 90 and len(scores) >= 3:
                target = "content.default_platform"
                current_val = self.patcher.config_manager.get(target)
                suggestions.append(EvolutionLog(
                    timestamp=datetime.now().isoformat(),
                    target_param=target,
                    old_value=current_val,
                    new_value=platform,
                    reason=f"{platform} 平台表现极佳 (均分 {platform_avg:.1f})，建议作为主攻方向",
                    evidence_score=0.9
                ))

        # 记录到记忆系统并尝试生成补丁
        for suggest in suggestions:
            # 注入锚点上下文
            if not hasattr(suggest, 'metadata'):
                suggest.metadata = {}
            suggest.metadata['patch_context'] = suggest.old_value
            
            self.memory.log_evolution(suggest)
            
            # 如果证据分极高且涉及配置参数，自动应用补丁 (现在会自动进行锚点校验)
            if suggest.evidence_score >= 0.9 and "." in suggest.target_param:
                 self.patcher._apply_single_patch(suggest)
            
        return suggestions

# 全局引擎实例
_learning_engine = None

def get_learning_engine(memory=None) -> LearningEngine:
    """获取全局学习引擎实例"""
    global _learning_engine
    if memory:
        return LearningEngine(memory=memory)
    if _learning_engine is None:
        _learning_engine = LearningEngine()
    return _learning_engine


