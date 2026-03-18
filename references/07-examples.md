# 使用示例

本文档提供 AIWriteX 的详细使用示例。

## 场景一：生成公众号文章

### 用户请求
```
帮我写一篇关于AI医疗发展的公众号文章
```

### AIWriteX 执行流程

1. **热点发现** - 抓取 AI 医疗相关热点
2. **话题聚类** - 分析话题趋势
3. **素材收集** - 收集权威资料
4. **智能写作** - 生成文章
5. **内容优化** - 去 AI 化 + 质量审计
6. **格式适配** - 适配公众号格式

### 输出示例

```markdown
# AI医疗：新时代的技术革新

## 当人工智能遇见医疗

想象一下，你走进医院，不再需要排队长达数小时等待诊断。AI医生能够在几秒钟内分析你的检查报告，给出精准的诊断建议。这不是科幻，而是正在发生的现实。

## AI医疗的核心应用

### 1. 智能影像诊断
AI能够通过深度学习技术，自动识别X光片、CT扫描中的异常病灶，准确率甚至超过经验丰富的放射科医生。

### 2. 药物研发
传统的药物研发需要10-15年时间，而AI可以将这个过程缩短到2-3年，大幅降低研发成本。

### 3. 个性化治疗
基于患者的基因数据，AI可以制定个性化的治疗方案，提高治疗效果。

## 未来展望

AI医疗的发展才刚刚开始...
```

## 场景二：基于热点创作

### 用户请求
```
今天有什么热点？生成一篇小红书
```

### 执行流程

1. **获取热点** - 抓取今日热搜
2. **智能推荐** - 推荐创作主题
3. **生成内容** - 小红书风格
4. **添加标签** - 优化 SEO

### 输出示例

```markdown
😱 姐妹们！AI医疗真的来了！

今天热搜全是AI医疗相关
作为一个科技爱好者 必须来分享一下

✅ 智能诊断 准确率98%
✅ 远程问诊 不用跑医院
✅ 药品管理 再也不怕吃错药

#AI医疗 #科技改变生活 #健康
```

## 场景三：质量审计

### 用户请求
```
帮我审计一下这篇文章的质量
```

### AIWriteX 执行

```json
{
  "report": {
    "overall_score": 85,
    "dimensions": {
      "structure": {
        "score": 90,
        "details": "结构清晰，层次分明"
      },
      "readability": {
        "score": 88,
        "details": "语言流畅，易于阅读"
      },
      "seo": {
        "score": 75,
        "details": "关键词密度适中，建议增加内链"
      },
      "eeat": {
        "score": 85,
        "details": "专业性强，经验丰富"
      },
      "humanize": {
        "score": 80,
        "details": "建议增加更多个人经历"
      }
    },
    "suggestions": [
      "建议在第三段增加数据来源标注",
      "可添加1-2个真实案例",
      "结尾处可增加行动号召"
    ]
  }
}
```

## 场景四：定时任务

### 创建每日任务

```bash
# 每天早上8点生成热点文章
python src/main.py task \
  --add "每日热点" \
  --platform wechat \
  --schedule "0 8 * * *" \
  --priority high
```

### 查看任务队列

```bash
python src/main.py task --list
```

### 输出

```
任务队列：
1. [高优先级] 每日热点 - 计划: 2026-03-18 08:00
2. [普通] AI医疗文章 - 计划: 2026-03-17 15:00
```

## 场景五：多平台发布

### 代码示例

```python
from src.tools.publisher_adapter import PublisherAdapter

adapter = PublisherAdapter()

# 一次生成，多平台发布
results = adapter.publish_multi(
    topic="AI医疗发展趋势",
    platforms=["wechat", "xiaohongshu", "zhihu"],
    options={
        "wechat": {"style": "formal"},
        "xiaohongshu": {"emoji": True},
        "zhihu": {"length": "long"}
    }
)

# 输出
{
    "wechat": {"status": "success", "url": "..."},
    "xiaohongshu": {"status": "success", "url": "..."},
    "zhihu": {"status": "success", "url": "..."}
}
```

## 场景六：自定义工作流

### 仅执行特定阶段

```python
from src.core.workflow import SevenStageWorkflow

workflow = SevenStageWorkflow()

# 仅执行写作和优化阶段
result = workflow.execute(
    topic="测试主题",
    stages=["writing", "optimize"],
    input_material="已有素材..."
)

print(result.article)
```

### 自定义阶段配置

```python
workflow = SevenStageWorkflow(config={
    "writing": {
        "model": "gpt-4",
        "temperature": 0.9
    },
    "optimize": {
        "humanize_level": "high",
        "audit_enabled": True
    }
})

result = workflow.execute(topic="AI医疗")
```

## 场景七：OpenClaw 集成

### 心跳触发

在 OpenClaw 中配置心跳：

```json
{
  "heartbeat": {
    "skill": "aiwritex",
    "every": "60m",
    "activeHours": {
      "start": "06:00",
      "end": "23:00"
    },
    "action": "python src/main.py heartbeat"
  }
}
```

### 任务队列

```bash
# OpenClaw 中调用
User: 添加一个任务：写一篇关于量子计算的文章

AIWriteX: 已添加到任务队列，将在工作流空闲时执行。
```

---

*本文档是 AIWriteX 参考文档的一部分。*
