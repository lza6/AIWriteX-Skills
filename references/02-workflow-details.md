# 7阶段认知工作流详解

本文档详细介绍 AIWriteX 的 7 阶段认知工作流。

## 工作流概览

```mermaid
graph LR
    A[阶段1: 热点发现] --> B[阶段2: 话题聚类]
    B --> C[阶段3: 素材收集]
    C --> D[阶段4: 智能写作]
    D --> E[阶段5: 内容优化]
    E --> F[阶段6: 多模分发]
    F --> G[阶段7: 发布监控]
```

## 阶段详解

### 阶段1: 热点发现

**目标**: 自动抓取全网热点话题

**功能**:
- 抓取微博、知乎、抖音、头条等平台热搜
- 实时监控热点话题变化
- 智能评分热点价值

**产出**:
- 热点话题列表（按热度排序）
- 话题热度趋势图
- 相关性分析

**代码示例**:
```python
from src.scrapers.spider_manager import SpiderManager

manager = SpiderManager()
trends = manager.crawl_all(limit=20)

for trend in trends:
    print(f"{trend.title}: {trend.hot_score}")
```

### 阶段2: 话题聚类

**目标**: 智能分析话题关联性

**功能**:
- 话题语义分析
- 相似话题归类
- 用户关注度预测

**产出**:
- 话题分析报告
- 创作建议列表
- 潜在受众分析

**代码示例**:
```python
from src.core.workflow import TopicCluster

cluster = TopicCluster()
result = cluster.analyze(topics, user_interest)
print(result.recommendations)
```

### 阶段3: 素材收集

**目标**: 多源素材自动聚合

**功能**:
- 搜索引擎素材抓取
- 权威资料库检索
- 相关文章摘要

**产出**:
- 素材库（带来源标注）
- 关键信息摘要
- 引用建议

**代码示例**:
```python
from src.tools.spider_adapter import SpiderAdapter

adapter = SpiderAdapter()
materials = adapter.collect(topic="AI医疗", sources=["wiki", "news"])
```

### 阶段4: 智能写作

**目标**: AI 驱动的内容生成

**功能**:
- 结构化大纲生成
- 内容智能填充
- 风格适配

**产出**:
- 文章草稿
- 多个版本选择
- 质量预评分

**代码示例**:
```python
from src.core.workflow import SevenStageWorkflow

workflow = SevenStageWorkflow()
result = workflow.execute(
    topic="人工智能",
    platform="wechat",
    min_length=800,
    max_length=3000
)
```

### 阶段5: 内容优化

**目标**: 去AI化、质量审计

**功能**:
- AI 痕迹消除
- E-E-A-T 质量评估
- SEO 优化建议

**产出**:
- 优化后文章
- 质量评分报告
- 改进建议清单

**代码示例**:
```python
from src.tools.humanizer import Humanizer
from src.tools.auditor import Auditor

humanizer = Humanizer()
optimized = humanizer.process(original_article)

auditor = Auditor()
report = auditor.audit(optimized)
```

### 阶段6: 多模分发

**目标**: 适配多平台格式

**功能**:
- 平台格式转换
- 内容结构调整
- 多版本生成

**产出**:
- 公众号版本
- 小红书版本
- 知乎版本

**代码示例**:
```python
from src.publishers.wechat import WechatPublisher
from src.publishers.xiaohongshu import XiaohongshuPublisher

wechat = WechatPublisher()
wechat_version = wechat.format(article)

xiaohongshu = XiaohongshuPublisher()
xhs_version = xiaohongshu.format(article)
```

### 阶段7: 发布监控

**目标**: 效果追踪与优化

**功能**:
- 自动发布
- 数据追踪
- 效果分析

**产出**:
- 发布报告
- 数据分析
- 优化建议

## 阶段配置

每个阶段都可以独立配置：

```yaml
stages:
  stage1_trends:
    enabled: true
    sources: [weibo, zhihu, douyin]
    limit: 20

  stage2_cluster:
    enabled: true
    min_similarity: 0.7

  stage3_materials:
    enabled: true
    sources: [search, wiki, news]

  stage4_writing:
    enabled: true
    model: deepseek-v3
    temperature: 0.7

  stage5_optimize:
    enabled: true
    humanize: true
    audit: true

  stage6_distribute:
    enabled: true
    platforms: [wechat, xiaohongshu, zhihu]

  stage7_monitor:
    enabled: true
    track_days: 7
```

## 性能优化

### 并行执行

某些阶段可以并行执行以提高效率：

```python
# 并行执行素材收集
import asyncio

async def parallel_collect(topic):
    tasks = [
        collect_from_weibo(topic),
        collect_from_zhihu(topic),
        collect_from_news(topic)
    ]
    results = await asyncio.gather(*tasks)
    return merge_results(results)
```

### 缓存策略

热点数据默认缓存 1 小时：

```yaml
cache:
  trends:
    ttl: 3600  # 1 hour
  materials:
    ttl: 7200  # 2 hours
```

## 错误处理

每个阶段都有完善的错误处理机制：

```python
try:
    result = stage.execute(input_data)
except TrendCrawlError:
    # 使用缓存数据
    result = get_cached_trends()
except WritingError:
    # 降级到简单模式
    result = simple_write(topic)
```

---

*本文档是 AIWriteX 参考文档的一部分。*
