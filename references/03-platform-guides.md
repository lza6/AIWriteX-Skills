# 平台发布指南

本文档详细介绍 AIWriteX 支持的各平台发布功能。

## 支持的平台

| 平台 | 状态 | 特性 |
|------|------|------|
| 微信公众号 | ✅ 支持 | 富文本、图文混排、引用样式 |
| 小红书 | ✅ 支持 | 短内容、Emoji适配、标签优化 |
| 知乎 | ✅ 支持 | 专业长文、Markdown、引用规范 |
| 抖音 | ✅ 支持 | 短视频文案 |
| 头条 | ✅ 支持 | 新闻资讯风格 |
| 百家号 | ✅ 支持 | SEO优化 |

## 微信公众号

### 特点
- 支持富文本格式
- 图文混排
- 引用样式
- 分割线样式

### 内容规范
- 标题：建议 20 字以内
- 正文：建议 800-2000 字
- 图片：建议添加封面图

### 代码示例
```python
from src.publishers.wechat import WechatPublisher

publisher = WechatPublisher()

# 格式化内容
formatted = publisher.format(article, {
    "title": "AI医疗发展趋势分析",
    "author": "AIWriteX",
    "cover_image": "cover.jpg"
})

# 发布
result = publisher.publish(formatted)
```

### 输出示例
```markdown
# AI医疗发展趋势分析

## 引言
随着人工智能技术的快速发展...

## 技术应用
### 诊断辅助
...

## 结论
...
```

## 小红书

### 特点
- 短内容为主（100-500 字）
- 大量 Emoji 使用
- 话题标签优化
- 表情符号点缀

### 内容规范
- 标题：建议 18 字以内
- 正文：建议 100-500 字
- 标签：建议 3-5 个

### 代码示例
```python
from src.publishers.xiaohongshu import XiaohongshuPublisher

publisher = XiaohongshuPublisher()

# 格式化内容
formatted = publisher.format(article, {
    "title": "AI医疗太神奇了",
    "tags": ["AI医疗", "科技", "健康"],
    "emoji_style": "high"
})
```

### 输出示例
```markdown
😱 姐妹们！AI医疗真的来了！

最近了解到AI在医疗领域的应用
简直惊掉下巴😲

✅ 智能诊断
✅ 药物研发
✅ 个性化治疗

#AI医疗 #科技 #健康
```

## 知乎

### 特点
- 专业长文支持
- Markdown 格式
- 引用规范
- 代码块支持

### 内容规范
- 标题：建议 25 字以内
- 正文：建议 1000-5000 字
- 引用：规范标注来源

### 代码示例
```python
from src.publishers.zhihu import ZhihuPublisher

publisher = ZhihuPublisher()

# 格式化内容
formatted = publisher.format(article, {
    "title": "AI医疗技术的发展现状与未来展望",
    "outline": True,
    "code_support": True
})
```

### 输出示例
```markdown
# AI医疗技术的发展现状与未来展望

## 摘要
...

## 一、引言
...

## 二、技术现状
> 引用来源：《Nature Medicine》

### 2.1 深度学习应用
```python
model = load_ai_diagnosis_model()
```
```

## 抖音

### 特点
- 短视频文案
- 简洁有力
- 行动号召 (CTA)
- 话题标签

### 内容规范
- 标题：建议 30 字以内
- 文案：建议 50-150 字

### 输出示例
```markdown
# AI医疗

姐妹们！AI看病要来了👀

不用排队！不用挂号！

#AI医疗 #科技改变生活 #健康
```

## 头条

### 特点
- 新闻资讯风格
- 标题吸引力
- SEO优化
- 热点追踪

### 内容规范
- 标题：建议 28 字以内
- 正文：建议 500-1500 字

## 平台选择建议

| 使用场景 | 推荐平台 |
|---------|---------|
| 专业深度 | 知乎 |
| 社交传播 | 小红书 |
| 品牌建设 | 公众号 |
| 新闻资讯 | 头条 |
| 短视频配合 | 抖音 |

## 多平台同时发布

```python
from src.tools.publisher_adapter import PublisherAdapter

adapter = PublisherAdapter()

# 同时发布到多个平台
results = adapter.publish_multi(
    article=article,
    platforms=["wechat", "xiaohongshu", "zhihu"]
)

for platform, result in results.items():
    print(f"{platform}: {result.status}")
```

---

*本文档是 AIWriteX 参考文档的一部分。*
