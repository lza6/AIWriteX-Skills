#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 写作风格管理器
借鉴 blog-writer-0.1.0 和 agent-memory-1.0.0
维护风格一致性和写作DNA
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path
import json
import yaml


@dataclass
class WritingStyle:
    """写作风格定义"""
    name: str
    description: str
    voice: str  # 语气特点
    tone: str   # 语调特点
    vocabulary: List[str]  # 常用词汇
    sentence_patterns: List[str]  # 句式特点
    structure_template: str  # 结构模板
    examples: List[str] = field(default_factory=list)  # 范例
    avoid_words: List[str] = field(default_factory=list)  # 避免词汇


@dataclass
class StyleProfile:
    """用户风格画像"""
    user_id: str
    preferred_styles: List[str]  # 偏好风格
    common_phrases: Dict[str, int]  # 常用短语及频次
    avg_sentence_length: int  # 平均句长
    paragraph_style: str  # 段落风格
    emotion_tendency: str  # 情感倾向
    formality_level: str  # 正式程度


class StyleManager:
    """
    风格管理器
    管理写作风格库和用户风格画像
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace = Path(workspace_path)
        self.styles_dir = self.workspace / "styles"
        self.styles_dir.mkdir(exist_ok=True)
        
        self.styles: Dict[str, WritingStyle] = {}
        self.user_profile: Optional[StyleProfile] = None
        
        self._load_default_styles()
        self._load_user_profile()
    
    def _load_default_styles(self):
        """加载默认风格库"""
        default_styles = {
            "professional": WritingStyle(
                name="professional",
                description="专业严谨风格",
                voice="权威、自信、数据驱动",
                tone="客观、冷静、逻辑清晰",
                vocabulary=["分析", "数据显示", "研究表明", "核心观点", "关键发现"],
                sentence_patterns=[
                    "根据{数据}，{结论}",
                    "从{角度}来看，{观点}",
                    "{现象}的背后，反映了{本质}"
                ],
                structure_template="""
## 核心观点
[直接陈述主旨]

## 数据支撑
[3-5个数据点]

## 深度分析
[逻辑推导]

## 结论与建议
[ actionable insights ]
""",
                avoid_words=["我觉得", "可能", "大概", "也许"]
            ),
            
            "casual": WritingStyle(
                name="casual",
                description="轻松随意风格",
                voice="亲切、随和、像朋友聊天",
                tone="轻松、幽默、有温度",
                vocabulary=["咱们", "说实话", "有意思的是", "你会发现", "简单说"],
                sentence_patterns=[
                    "说实话，{观点}",
                    "你有没有发现{现象}?",
                    "{故事}，这让我想到{观点}"
                ],
                structure_template="""
# 开头钩子
[故事/问题/现象]

# 正文展开
[分段论述，穿插案例]

# 个人感悟
[情感共鸣]

# 互动结尾
[提问/征求意见]
""",
                avoid_words=["综上所述", "由此可见", "基于以上分析"]
            ),
            
            "storytelling": WritingStyle(
                name="storytelling",
                description="故事叙述风格",
                voice="生动、画面感强、有感染力",
                tone="起伏跌宕、引人入胜",
                vocabulary=["那一刻", "突然", "没想到", "转折", "结局是"],
                sentence_patterns=[
                    "那是{时间}，{场景}",
                    "{人物}不会想到，{转折}",
                    "故事的转折发生在{事件}"
                ],
                structure_template="""
# 场景设定
[时间、地点、人物]

# 冲突引入
[问题/挑战]

# 发展过程
[起伏、转折]

# 高潮与结局
[解决方案/启示]
""",
                avoid_words=["首先", "其次", "最后", "第一", "第二"]
            ),
            
            "viral": WritingStyle(
                name="viral",
                description="爆款传播风格",
                voice="煽动性强、情绪化、有冲击力",
                tone="紧迫、震惊、不容错过",
                vocabulary=["震惊", "揭秘", "真相", "必看", "改变人生", "前所未有"],
                sentence_patterns=[
                    "{数字}%的人都不知道{秘密}",
                    "为什么{名人/专家}都在{行动}?",
                    "{时间}后，{结果}将彻底改变"
                ],
                structure_template="""
# 爆炸性标题
[数字+强烈形容词+核心词]

# 开头冲击
[打破认知的观点]

# 层层递进
[3-5个震撼点]

# 行动号召
[立即行动/转发]
""",
                avoid_words=["可能", "也许", "某种程度上"]
            ),
            
            "academic": WritingStyle(
                name="academic",
                description="学术论述风格",
                voice="严谨、客观、引用密集",
                tone="中立、批判性、方法论导向",
                vocabulary=["文献综述", "实证研究", "理论框架", "数据分析", "研究局限性"],
                sentence_patterns=[
                    "已有研究表明{发现}（{作者}, {年份}）",
                    "本研究采用{方法}，旨在{目的}",
                    "结果显示{结论}（p < {值}）"
                ],
                structure_template="""
## 摘要
[研究背景、方法、结果、结论]

## 引言
[文献综述、研究问题]

## 方法
[研究设计、数据来源、分析方法]

## 结果
[数据呈现、统计分析]

## 讨论
[解释、局限、未来研究]

## 参考文献
[标准引用格式]
""",
                avoid_words=["我", "我们", "本人"]
            )
        }
        
        self.styles.update(default_styles)
        
        # 从文件加载自定义风格
        for style_file in self.styles_dir.glob("*.yaml"):
            try:
                with open(style_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    style = WritingStyle(**data)
                    self.styles[style.name] = style
            except Exception as e:
                print(f"⚠️ 加载风格文件失败 {style_file}: {e}")
    
    def _load_user_profile(self):
        """加载用户风格画像"""
        profile_file = self.styles_dir / "user_profile.json"
        if profile_file.exists():
            try:
                with open(profile_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_profile = StyleProfile(**data)
            except Exception as e:
                print(f"⚠️ 加载用户画像失败: {e}")
    
    def get_style(self, style_name: str) -> Optional[WritingStyle]:
        """获取风格定义"""
        return self.styles.get(style_name)
    
    def list_styles(self) -> List[str]:
        """列出所有可用风格"""
        return list(self.styles.keys())
    
    def get_style_prompt(self, style_name: str) -> str:
        """
        获取风格提示词
        用于注入到LLM提示中
        """
        style = self.get_style(style_name)
        if not style:
            return ""
        
        prompt = f"""
## 写作风格指南

**风格**: {style.name} - {style.description}

**语气(Voice)**: {style.voice}

**语调(Tone)**: {style.tone}

**推荐词汇**:
{chr(10).join(f'- {word}' for word in style.vocabulary[:10])}

**推荐句式**:
{chr(10).join(f'- {pattern}' for pattern in style.sentence_patterns[:3])}

**结构模板**:
{style.structure_template}

**避免使用**:
{', '.join(style.avoid_words)}

**写作要求**:
1. 严格遵循上述风格
2. 使用推荐的词汇和句式
3. 避免使用禁用词汇
4. 按照结构模板组织内容
"""
        return prompt
    
    def analyze_content_style(self, content: str) -> Dict[str, Any]:
        """
        分析内容风格
        返回风格特征分析
        """
        analysis = {
            "avg_sentence_length": 0,
            "paragraph_count": 0,
            "common_phrases": {},
            "suggested_style": "",
            "formality_score": 0
        }
        
        # 分析句长
        sentences = content.split("。")
        if sentences:
            avg_len = sum(len(s) for s in sentences) / len(sentences)
            analysis["avg_sentence_length"] = round(avg_len, 1)
        
        # 分析段落
        paragraphs = [p for p in content.split("\n\n") if p.strip()]
        analysis["paragraph_count"] = len(paragraphs)
        
        # 检测正式程度
        formal_words = ["因此", "综上所述", "研究表明", "分析显示"]
        casual_words = ["我觉得", "说实话", "其实", "咱们"]
        
        formal_count = sum(content.count(w) for w in formal_words)
        casual_count = sum(content.count(w) for w in casual_words)
        
        if formal_count > casual_count:
            analysis["formality_score"] = 70 + min(formal_count * 5, 30)
            analysis["suggested_style"] = "professional"
        else:
            analysis["formality_score"] = 30 + min(casual_count * 5, 40)
            analysis["suggested_style"] = "casual"
        
        return analysis
    
    def save_user_profile(self, profile: StyleProfile):
        """保存用户风格画像"""
        self.user_profile = profile
        profile_file = self.styles_dir / "user_profile.json"
        
        with open(profile_file, 'w', encoding='utf-8') as f:
            json.dump({
                "user_id": profile.user_id,
                "preferred_styles": profile.preferred_styles,
                "common_phrases": profile.common_phrases,
                "avg_sentence_length": profile.avg_sentence_length,
                "paragraph_style": profile.paragraph_style,
                "emotion_tendency": profile.emotion_tendency,
                "formality_level": profile.formality_level
            }, f, ensure_ascii=False, indent=2)
    
    def create_custom_style(self, style: WritingStyle) -> bool:
        """创建自定义风格"""
        try:
            style_file = self.styles_dir / f"{style.name}.yaml"
            with open(style_file, 'w', encoding='utf-8') as f:
                yaml.dump({
                    "name": style.name,
                    "description": style.description,
                    "voice": style.voice,
                    "tone": style.tone,
                    "vocabulary": style.vocabulary,
                    "sentence_patterns": style.sentence_patterns,
                    "structure_template": style.structure_template,
                    "examples": style.examples,
                    "avoid_words": style.avoid_words
                }, f, allow_unicode=True, default_flow_style=False)
            
            self.styles[style.name] = style
            return True
        except Exception as e:
            print(f"❌ 创建风格失败: {e}")
            return False


# 全局管理器实例
_style_manager = None


def get_style_manager(workspace_path: Path = None) -> StyleManager:
    """获取风格管理器实例"""
    global _style_manager
    if _style_manager is None:
        if workspace_path is None:
            workspace_path = Path.cwd()
        _style_manager = StyleManager(workspace_path)
    return _style_manager
