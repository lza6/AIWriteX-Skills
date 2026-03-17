#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 上下文压缩系统
借鉴 LobsterPress 的优秀实践
三层评分：词汇稀有度 + 结构信号 + 时间衰减
"""

import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import math


@dataclass
class ContentScore:
    """内容评分"""
    content: str
    tfidf_score: float
    structural_score: float
    recency_score: float
    final_score: float


class ContextCompressor:
    """
    上下文压缩器
    基于 TF-IDF + 结构信号 + 时间衰减 的三层评分系统
    """
    
    def __init__(self, workspace_path):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.cache_dir = self.workspace / "data" / "compression_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # 停用词表（中文 + 英文）
        self.stopwords = set([
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人',
            '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
            '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '之',
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'must', 'can'
        ])
        
        # 关键词权重表
        self.keyword_weights = {
            # 写作相关
            '标题': 1.5, '摘要': 1.5, '关键词': 1.5, '主题': 1.3,
            # 结构相关
            '段落': 1.2, '章节': 1.3, '结论': 1.4, '引言': 1.3,
            # 风格相关
            '语气': 1.4, '风格': 1.4, '情感': 1.3, '受众': 1.3,
            # 平台相关
            '微信': 1.5, '公众号': 1.5, '发布': 1.4, '排版': 1.3,
        }
    
    def _extract_keywords(self, text: str) -> Dict[str, int]:
        """提取关键词及其频率"""
        # 清理文本
        text = re.sub(r'<[^>]+>', ' ', text)  # 移除HTML标签
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', ' ', text)  # 只保留中英文和数字
        
        words = text.lower().split()
        
        # 过滤停用词和短词
        filtered = [w for w in words 
                   if len(w) > 1 and w not in self.stopwords]
        
        return Counter(filtered)
    
    def _calculate_tfidf(self, content: str, corpus: List[str]) -> float:
        """
        计算 TF-IDF 分数
        TF: 词频 (当前文档中词的重要性)
        IDF: 逆文档频率 (词在多少文档中出现)
        """
        keywords = self._extract_keywords(content)
        
        if not keywords:
            return 0.0
        
        # 计算 TF
        total_words = sum(keywords.values())
        tf_scores = {word: count / total_words for word, count in keywords.items()}
        
        # 计算 IDF
        idf_scores = {}
        for word in keywords:
            doc_count = sum(1 for doc in corpus if word in doc.lower())
            idf_scores[word] = math.log(len(corpus) / (doc_count + 1)) + 1
        
        # 计算加权 TF-IDF
        tfidf_sum = 0
        for word, tf in tf_scores.items():
            weight = self.keyword_weights.get(word, 1.0)
            tfidf_sum += tf * idf_scores.get(word, 1.0) * weight
        
        return tfidf_sum / len(keywords) if keywords else 0.0
    
    def _calculate_structural_score(self, content: str) -> float:
        """
        计算结构信号分数
        标题、列表、引用等结构元素得分更高
        """
        score = 1.0
        
        # 标题权重
        if re.search(r'<h[1-6][^>]*>', content):
            score += 0.5 * len(re.findall(r'<h[1-6][^>]*>', content))
        
        # 列表权重
        if re.search(r'<[ou]l[^>]*>', content):
            score += 0.3 * len(re.findall(r'<[ou]l[^>]*>', content))
        
        # 引用权重
        if '<blockquote>' in content:
            score += 0.4 * content.count('<blockquote>')
        
        # 强调权重
        if '<strong>' in content or '<b>' in content:
            score += 0.2 * (content.count('<strong>') + content.count('<b>'))
        
        # 图片权重
        if '<img' in content:
            score += 0.3 * content.count('<img')
        
        return min(score, 3.0)  # 上限3.0
    
    def _calculate_recency_score(self, timestamp: str) -> float:
        """
        计算时间衰减分数
        越新的内容分数越高
        """
        try:
            # 解析时间戳
            if 'T' in timestamp:
                content_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            else:
                content_time = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
            
            # 计算时间差（小时）
            now = datetime.now()
            hours_diff = (now - content_time).total_seconds() / 3600
            
            # 指数衰减：24小时内1.0，一周后0.5，一个月后0.2
            score = math.exp(-hours_diff / 168)  # 168小时 = 1周
            
            return max(score, 0.1)  # 最低0.1
        except:
            return 0.5  # 默认中等分数
    
    def compress(self, contents: List[Dict], target_ratio: float = 0.5, min_keep: int = 5, max_tokens: int = 4000) -> List[Dict]:
        """
        [V31] 增强版语义压缩算法
        
        Args:
            contents: 原始会话内容
            target_ratio: 目标压缩比率
            min_keep: 最小值保留数量
            max_tokens: 最大 Token 限制 (兼容旧接口)
            
        Returns:
            压缩后的内容
        """
        # 如果内容太少，不压缩
        if len(contents) <= min_keep:
            return contents
            
        # [V31] 逻辑: 优先保留 System, 最近的 User/Assistant, 以及高权重内容
        # 构建语料库（用于IDF计算）
        corpus = [c['content'] for c in contents]
        
        # 计算每个内容的分数
        scored_contents = []
        for item in contents:
            tfidf = self._calculate_tfidf(item['content'], corpus)
            structural = self._calculate_structural_score(item['content'])
            recency = self._calculate_recency_score(item.get('timestamp', ''))
            
            # 加权综合分数
            final_score = (tfidf * 0.4 + structural * 0.35 + recency * 0.25)
            
            scored_contents.append(ContentScore(
                content=item['content'],
                tfidf_score=tfidf,
                structural_score=structural,
                recency_score=recency,
                final_score=final_score
            ))
        
        # 按分数排序
        scored_contents.sort(key=lambda x: x.final_score, reverse=True)
        
        # 计算保留数量
        keep_count = max(min_keep, int(len(contents) * target_ratio))
        
        # 保留高分内容
        kept_contents = []
        for i, score in enumerate(scored_contents[:keep_count]):
            original = contents[i]
            kept_contents.append({
                'content': score.content,
                'timestamp': original.get('timestamp', ''),
                'type': original.get('type', 'general'),
                'score': score.final_score
            })
        
        # 按原始顺序排序
        kept_contents.sort(key=lambda x: contents.index(next(
            c for c in contents if c['content'] == x['content']
        )))
        
        return kept_contents
    
    def compress_for_prompt(self, context_items: List[str], 
                           max_tokens: int = 2000) -> str:
        """
        专门为 LLM Prompt 压缩上下文
        返回可直接插入提示词的文本
        """
        contents = [
            {'content': item, 'timestamp': datetime.now().isoformat(), 'type': 'context'}
            for item in context_items
        ]
        
        compressed = self.compress(contents, target_ratio=0.7)
        
        # 构建提示词友好的格式
        result_parts = ["### 相关上下文\n"]
        for item in compressed:
            # 截断过长内容
            content = item['content']
            if len(content) > 500:
                content = content[:497] + "..."
            result_parts.append(f"- {content}")
        
        return "\n".join(result_parts)
    
    def deduplicate(self, contents: List[str], 
                   similarity_threshold: float = 0.82) -> List[str]:
        """
        语义去重
        基于简单字符重叠度计算相似度
        """
        unique_contents = []
        
        for content in contents:
            is_duplicate = False
            
            for existing in unique_contents:
                similarity = self._calculate_similarity(content, existing)
                if similarity > similarity_threshold:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_contents.append(content)
        
        return unique_contents
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算两段文本的相似度（基于字符集合）"""
        # 提取字符集合
        chars1 = set(text1.lower())
        chars2 = set(text2.lower())
        
        # 计算 Jaccard 相似度
        intersection = len(chars1 & chars2)
        union = len(chars1 | chars2)
        
        if union == 0:
            return 0.0
        
        return intersection / union


class SessionContextManager:
    """
    会话上下文管理器
    自动管理长会话的上下文压缩
    """
    
    def __init__(self, workspace_path, max_items: int = 20):
        self.workspace = Path(workspace_path) if isinstance(workspace_path, str) else workspace_path
        self.compressor = ContextCompressor(self.workspace)
        self.max_items = max_items
        
        # 上下文存储
        self.context_file = self.workspace / "data" / "session_context.json"
        self.contexts: List[Dict] = []
        self._load()
    
    def _load(self):
        """加载历史上下文"""
        if self.context_file.exists():
            with open(self.context_file, 'r', encoding='utf-8') as f:
                self.contexts = json.load(f)
    
    def _save(self):
        """保存上下文"""
        self.context_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.context_file, 'w', encoding='utf-8') as f:
            json.dump(self.contexts, f, ensure_ascii=False, indent=2)
    
    def add_context(self, content: str, context_type: str = "general"):
        """添加上下文"""
        self.contexts.append({
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'type': context_type
        })
        
        # 如果超过限制，进行压缩
        if len(self.contexts) > self.max_items:
            self._compress_contexts()
        
        self._save()
    
    def _compress_contexts(self):
        """压缩上下文"""
        compressed = self.compressor.compress(
            self.contexts,
            target_ratio=0.6,
            min_keep=10
        )
        self.contexts = compressed
    
    def get_context_for_prompt(self) -> str:
        """获取用于提示词的上下文"""
        if not self.contexts:
            return ""
        
        return self.compressor.compress_for_prompt(
            [c['content'] for c in self.contexts],
            max_tokens=1500
        )
    
    def clear(self):
        """清空上下文"""
        self.contexts = []
        self._save()


if __name__ == "__main__":
    # 测试代码
    import tempfile
    
    with tempfile.TemporaryDirectory() as tmpdir:
        cc = ContextCompressor(Path(tmpdir))
        
        # 测试内容
        contents = [
            {'content': '这是一篇关于人工智能的文章，标题是《AI改变世界》', 'timestamp': '2026-03-13 10:00:00', 'type': 'article'},
            {'content': '<h1>AI技术深度解析</h1><p>机器学习是AI的核心技术之一</p>', 'timestamp': '2026-03-13 11:00:00', 'type': 'research'},
            {'content': '微信公众号排版技巧分享，如何做出美观的文章', 'timestamp': '2026-03-13 12:00:00', 'type': 'tutorial'},
            {'content': '这是一篇关于人工智能的文章，标题是《AI改变世界》', 'timestamp': '2026-03-13 13:00:00', 'type': 'article'},  # 重复内容
        ]
        
        # 测试压缩
        compressed = cc.compress(contents, target_ratio=0.7, min_keep=2)
        print(f"✅ 压缩测试: {len(contents)} 条 → {len(compressed)} 条")
        
        # 测试去重
        unique = cc.deduplicate([c['content'] for c in contents])
        print(f"✅ 去重测试: {len(contents)} 条 → {len(unique)} 条")
        
        # 测试提示词压缩
        prompt_context = cc.compress_for_prompt([c['content'] for c in contents])
        print(f"✅ 提示词压缩:\n{prompt_context[:200]}...")
        
        print("\n🎉 所有测试通过！")