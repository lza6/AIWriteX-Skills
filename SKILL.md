---
name: aiwritex
description: 智能内容创作平台。7阶段认知工作流生成高质量文章，支持全网热点爬取、多平台适配、质量审计。零配置开箱即用，完美适配 OpenClaw 心跳与任务队列。
version: 33.0.0
author: lza6
homepage: https://github.com/iniwap/AIWriteX
keywords: [content-creation, writing, article-generator, hot-trends, wechat, xiaohongshu, zhihu, openclaw-skill, seo-optimization, quality-audit]
metadata:
  openclaw:
    emoji: "✍️"
    category: content-creation
    requires:
      bins: ["python3"]
      env: ["AIWRITE_API_KEY"]
    optional:
      env: ["AIWRITE_API_URL", "AIWRITE_MODEL", "WECHAT_APPID", "WECHAT_SECRET", "IMG_API_KEY"]
    primaryEnv: AIWRITE_API_KEY
    heartbeat: true
    taskQueue: true
    memory: true
    always: false
    trigger:
      keywords:
        - "写一篇"
        - "帮我写"
        - "生成文章"
        - "创作"
        - "热点"
        - "热搜"
        - "热门"
        - "公众号"
        - "小红书"
        - "知乎"
        - "去AI化"
        - "优化质量"
        - "审计"
        - "发布到"
        - "转成HTML"
        - "AIWriteX"
        - "内容创作"
      patterns:
        - ".*写.*文章.*"
        - ".*生成.*内容.*"
        - ".*热点.*"
        - ".*热搜.*"
---

# AIWriteX ✍️

智能内容创作平台。从热点发现到文章发布的全流程自动化。

---

## 🎯 When to Use

**触发条件**：当用户请求创作文章、获取热点、多平台适配、质量优化时触发。

### 完整触发关键词列表

| 类别 | 关键词 | 示例 |
|------|--------|------|
| **文章生成** | 写一篇、帮我写、生成文章、创作 | "帮我写一篇关于AI的文章" |
| **热点获取** | 热点、热搜、热门、微博热门、知乎热搜 | "今天有什么热点" |
| **格式转换** | 转成HTML、公众号格式、转小红书 | "转成微信公众号格式" |
| **质量优化** | 去AI化、优化质量、审计 | "帮我去AI化" |
| **平台发布** | 发布到、发送到、发到 | "发布到微信公众号" |
| **批量任务** | 批量生成、创建定时任务 | "批量生成5篇" |
| **管理功能** | 管理看板、配置、状态 | "打开AIWriteX管理看板" |

### 不触发场景

❌ 以下场景不应触发此 Skill：
- 简单问答
- 代码编写
- 数学计算
- 文件整理
- 短回复（少于50字）

### 工作流图

```mermaid
graph TD
    A[用户请求] --> B{意图识别}
    
    B -->|生成文章| C[7阶段创作工作流]
    B -->|获取热点| D[热点爬取]
    B -->|格式转换| E[HTML封装]
    B -->|去AI化| F[Humanize处理]
    B -->|质量审计| G[审计系统]
    B -->|配置向导| H[配置管理]
    
    C --> C1[Logic Deep Dive]
    C1 --> C2[Creative Blueprint]
    C2 --> C3[Writing]
    C3 --> C4[Review]
    C4 --> C5[Visual]
    C5 --> C6[Audit]
    C6 --> C7[Persistence]
    C7 --> I[输出文章]
    
    D --> D1{是否生成}
    D1 -->|是| C
    D1 -->|否| J[展示热点列表]
    
    E --> K[平台适配]
    F --> L[AI痕迹消除]
    G --> M[质量评分]
    H --> N[参数配置]
    
    I --> O[发布到平台]
    J --> O
    K --> O
    L --> O
    M --> O
```

### 触发示例

| 场景 | 示例 |
|------|------|
| 生成文章 | "帮我写一篇关于XXX的文章", "生成文章..." |
| 获取热点 | "今天热点", "微博热门", "知乎热搜" |
| 格式转换 | "转成HTML", "公众号格式", "转小红书" |
| 质量优化 | "去AI化", "优化质量", "审计这篇文章" |
| 平台发布 | "发布到微信公众号", "发到知乎" |
| 批量任务 | "批量生成5篇", "创建定时任务" |

---

## ⚡ Quick Commands

```bash
# 生成完整文章
bash {baseDir}/scripts/aiwritex.sh generate "主题" --platform wechat

# 获取热点列表
bash {baseDir}/scripts/aiwritex.sh trend --limit 10

# 热点文章一键生成
bash {baseDir}/scripts/aiwritex.sh trend --generate --platform wechat

# HTML美化封装
bash {baseDir}/scripts/aiwritex.sh html article.md --platform wechat

# 去AI化处理
bash {baseDir}/scripts/aiwritex.sh humanize article.md

# 质量审计
bash {baseDir}/scripts/aiwritex.sh audit article.md

# 心跳检查（OpenClaw 自动调用）
bash {baseDir}/scripts/heartbeat.sh
```

---

## 📋 Command Reference

### generate - 文章生成

| 参数 | 说明 | 示例 |
|------|------|------|
| `主题` | 文章主题 | `"AI发展趋势"` |
| `--platform` | 目标平台 | `wechat/xiaohongshu/zhihu/douyin/toutiao` |
| `--style` | 写作风格 | `formal/casual/humor/professional` |
| `--length` | 文章长度 | `short/medium/long` |

### trend - 热点获取

| 参数 | 说明 | 示例 |
|------|------|------|
| `--limit` | 返回数量 | `10` |
| `--source` | 数据来源 | `weibo/zhihu/toutiao` |
| `--generate` | 自动生成文章 | `--generate --platform wechat` |

### html - HTML封装

| 参数 | 说明 | 示例 |
|------|------|------|
| `file` | Markdown源文件 | `article.md` |
| `--platform` | 目标平台样式 | `wechat/xiaohongshu` |
| `--theme` | 主题风格 | `modern/glassmorphism/minimal` |

### humanize - 去AI化

| 参数 | 说明 | 示例 |
|------|------|------|
| `file` | 待处理文件 | `article.md` |
| `--intensity` | 处理强度 | `low/medium/high` |

### audit - 质量审计

| 参数 | 说明 | 示例 |
|------|------|------|
| `file` | 审计文件 | `article.md` |
| `--platform` | 目标平台 | `wechat/xiaohongshu/zhihu` |
| `--strict` | 严格模式 | `--strict` |

---

## 🔄 Workflow Stages

| 阶段 | 名称 | 功能 |
|------|------|------|
| 1 | Logic Deep Dive | 话题研究与素材收集 |
| 2 | Creative Blueprint | 创意构思与大纲设计 |
| 3 | Writing | 内容撰写 |
| 4 | Review | 质量审查与优化 |
| 5 | Visual | 视觉设计与HTML包装 |
| 6 | Audit | CORE-EEAT SEO审计 |
| 7 | Persistence | 保存发布与记忆归档 |

---

## 📱 Supported Platforms

| 平台 | 标识符 | 特点 |
|------|--------|------|
| 微信公众号 | wechat | 富文本、图文混排 |
| 小红书 | xiaohongshu | 短内容、emoji友好 |
| 知乎 | zhihu | 专业长文、Markdown |
| 抖音 | douyin | 短视频文案 |
| 头条 | toutiao | 新闻资讯风格 |
| 百家号 | baijiahao | SEO友好 |

---

## 🦞 OpenClaw Integration

### Heartbeat 心跳机制

AIWriteX 深度响应 OpenClaw 心跳调度：

```bash
# 在 HEARTBEAT.md 添加：
## AIWriteX
Run `bash {baseDir}/scripts/heartbeat.sh`
```

心跳触发时自动执行：
1. 检查 `tasks/QUEUE.md` 并处理待办任务
2. 根据反馈进行 Prompt 迭代优化
3. 扫描全网热点，标记值得创作的主题

### Task Queue 任务队列

```bash
# 在 tasks/QUEUE.md 管理任务：
## Ready
- [ ] 主题: AI发展趋势 | 平台: wechat | 优先级: high
- [ ] 主题: 热点解读 | 平台: zhihu | 优先级: medium
```

### Memory 记忆系统

支持分层记忆：
- **Hot RAM**: 当前会话上下文
- **Warm Store**: 用户写作偏好
- **Cold Store**: 历史文章与经验积累

### Config Wizard 配置向导

```bash
# 交互式配置
python src/main.py config wizard

# 查看配置状态
python src/main.py config status
```

---

## ⚙️ Configuration

### 环境变量（推荐）

| 变量 | 必填 | 说明 |
|------|------|------|
| `AIWRITE_API_KEY` | ✅ | AI 引擎密钥 |
| `AIWRITE_API_URL` | - | API 地址（默认 OpenAI 兼容） |
| `AIWRITE_MODEL` | - | 模型名称 |
| `WECHAT_APPID` | - | 微信 AppID（发布用） |
| `WECHAT_SECRET` | - | 微信 Secret |
| `IMG_API_KEY` | - | 图片生成 API |

### 配置文件

位置：`{baseDir}/config.yaml`

```yaml
ai:
  api_key: ${AIWRITE_API_KEY}
  api_url: ${AIWRITE_API_URL}
  model: ${AIWRITE_MODEL}

wechat:
  appid: ${WECHAT_APPID}
  secret: ${WECHAT_SECRET}

content:
  default_platform: wechat
  default_style: modern
  quality_threshold: 80
```

---

## 📂 Output Structure

```
output/
├── YYYYMMDD_HHMMSS_标题.html      # 高级HTML（美化后）
├── YYYYMMDD_HHMMSS_标题.source.md # Markdown源文件
└── dashboard.html                  # 管理看板
```

---

## 💡 Usage Examples

### Example 1: 生成公众号文章

```
User: 帮我写一篇关于AI发展的公众号文章

AI: [Execute: bash scripts/aiwritex.sh generate "AI发展趋势" --platform wechat]

✅ 已生成文章：output/20260317_110000_AI发展趋势.html
📊 质量评分：85/100
✨ 已完成去AI化处理
```

### Example 2: 获取热点并生成

```
User: 今天微博有什么热点？生成一篇小红书

AI: [Execute: bash scripts/aiwritex.sh trend --source weibo --generate --platform xiaohongshu]

🔥 热点话题：
1. #AI发展里程碑#
2. #ChatGPT新功能#
...

✅ 已生成小红书笔记
```

### Example 3: 质量审计

```
User: 审计一下这篇文章

AI: [Execute: bash scripts/aiwritex.sh audit article.md]

📋 审计报告：
- 内容质量：88/100
- SEO优化：75/100
- 平台适配：92/100
- 可读性：85/100

⚠️ 建议改进：
- 增加关键词密度
- 优化开头hook
```

---

## 🎯 Best Practices

### 1. 写作风格一致性
使用记忆系统学习您的写作偏好，多次使用后会自动匹配您的风格。

### 2. 热点+定制组合
先获取热点，再指定平台和风格生成，效果最佳。

### 3. 质量审计前置
正式发布前先做审计，可以显著提升文章质量。

### 4. 定时任务自动化
配置 Cron 任务实现定时热点推送。

### 5. 多平台一键分发
一次生成，多平台适配发布。

---

## ⚠️ Important Notes

### 正确使用场景

✅ **适合使用**：
- 长文章创作
- 多平台内容适配
- 热点追踪创作
- SEO内容优化
- 质量审计改进

❌ **不适合使用**：
- 短回复/聊天
- 代码编写
- 数学计算
- 实时新闻报道

---

## 🔗 Related Skills

- **content-strategy** - 内容营销策略规划
- **copywriting** - 文案写作技巧
- **checklist** - 任务清单管理
- **deep-research** - 深度研究能力

---

## 📜 License

MIT License

---

*AIWriteX v33.0.0 - 适配 OpenClaw v1.0.0+*
