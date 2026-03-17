---
name: aiwritex
version: 29.0.0
description: |
  智能内容创作平台，7阶段认知工作流生成高质量文章。
  
  **触发场景**：
  - 用户说"帮我写一篇文章关于..."
  - "生成一篇关于XXX的内容"
  - "写一篇XXX风格的推文/公众号/小红书"
  - "获取今天微博/知乎/抖音热点"
  - "把这篇文章转成HTML格式"
  - "优化这篇文章的质量"
  
  **关键词**：写文章、生成内容、热点爬取、格式转换、质量审计、
  公众号、小红书、知乎、微博热点、去AI化

metadata:
  openclaw:
    emoji: "✍️"
    category: content-creation
    homepage: "https://github.com/lza6/AIWriteX-main"
    requires:
      bins: ["python"]
      env: ["AIWRITE_API_KEY", "AIWRITE_API_URL", "AIWRITE_MODEL"]
    always: false
---

# AIWriteX V29 - 智能内容创作平台

完整7阶段认知工作流，从热点发现到文章发布的全流程自动化内容创作。

---

## 🎯 快速开始

### 方式1：零配置使用（推荐）

直接对话即可，无需配置API：

```
"帮我写一篇关于人工智能医疗应用的文章"
"获取今天微博Top10热点"
"将这篇文章转成微信公众号格式"
```

### 方式2：使用外部API（更快更稳定）

配置环境变量：
```bash
export AIWRITE_API_URL="https://apis.iflow.cn/v1/chat/completions"
export AIWRITE_API_KEY="your-api-key"
export AIWRITE_MODEL="deepseek-v3"
```

---

## 📋 命令索引

| 命令 | 说明 | 示例 |
|------|------|------|
| `generate` | 生成完整文章 | `{baseDir}/run.sh generate "话题"` |
| `trend` | 获取全网热点 | `{baseDir}/run.sh trend --limit 10` |
| `scrape` | 抓取指定平台 | `{baseDir}/run.sh scrape --source weibo` |
| `html` | 格式转换 | `{baseDir}/run.sh html article.md --platform wechat` |
| `humanize` | 去AI化 | `{baseDir}/run.sh humanize article.md` |
| `audit` | 质量审计 | `{baseDir}/run.sh audit article.md` |
| `chain` | 链式执行 | `{baseDir}/run.sh chain "trend:\|generate:\|html:"` |

**详细命令参考**: `{baseDir}/references/command-reference.md`

---

## 🔄 7阶段认知工作流

```
Logic Deep Dive → Creative Blueprint → Writing → Review → Visual → Audit → Persistence
```

| 阶段 | 目的 | 输出 |
|------|------|------|
| 1. Logic Deep Dive | 深度理解话题 | 研究摘要 |
| 2. Creative Blueprint | 创意构思 | 大纲+角度 |
| 3. Writing | 内容创作 | 初稿 |
| 4. Review | 质量审查 | 修改建议 |
| 5. Visual | 视觉优化 | 配图建议 |
| 6. Audit | 合规审计 | 优化版本 |
| 7. Persistence | 保存发布 | 最终文件 |

**工作流详情**: `{baseDir}/references/workflow-stages.md`

---

## 🎨 平台适配支持

| 平台 | 命令 | 特点 |
|------|------|------|
| 微信公众号 | `--platform wechat` | 专业排版，支持封面 |
| 小红书 | `--platform xiaohongshu` | 短内容，表情符号 |
| 知乎 | `--platform zhihu` | 知识性，结构化 |
| 抖音 | `--platform douyin` | 短视频脚本 |
| 头条 | `--platform toutiao` | 新闻风格 |
| 百家号 | `--platform baijiahao` | 搜索引擎优化 |

---

## 💡 自然语言使用示例

### 生成文章
```
"帮我写一篇关于远程办公的文章"
"用知乎风格写一篇关于AI的文章，1500字左右"
"基于今天微博热点生成一篇文章"
```

### 爬取热点
```
"看看今天微博有什么热点"
"获取知乎Top10话题"
"爬取全网热门话题"
```

### 格式转换
```
"把这篇文章转成微信公众号格式"
"生成小红书风格的版本"
"优化排版"
```

---

## ✅ 成功标准

| 结果类型 | 成功标准 | 失败标准 |
|---------|---------|---------|
| **文章生成** | 用户收到完整文章，内容符合要求 | 内容不完整或偏离主题 |
| **热点爬取** | 成功获取指定平台热点数据 | 爬取失败或数据为空 |
| **格式转换** | 生成符合平台规范的HTML/文本 | 格式错误或内容丢失 |
| **质量审计** | 提供具体优化建议并应用 | 无法识别问题或建议无效 |

---

## 📁 资源参考

- **完整用户手册**: `{baseDir}/USER_MANUAL.md`
- **命令详细参考**: `{baseDir}/references/command-reference.md`
- **工作流详解**: `{baseDir}/references/workflow-stages.md`
- **平台适配指南**: `{baseDir}/references/platform-guide.md`
- **写作风格库**: `{baseDir}/references/writing-styles/`

---

## 🔧 故障排除

### 环境验证
```bash
# 验证环境
{baseDir}/embedded_python/python.exe scripts/validate_env.py
```

### 测试运行
```bash
# 运行测试
{baseDir}/embedded_python/python.exe scripts/run_tests.py
```

### 常见问题

**Q: 提示缺少模块？**  
A: 运行 `{baseDir}/embedded_python/python.exe -m pip install -r requirements.txt`

**Q: API调用失败？**  
A: 检查环境变量配置，或使用零配置模式

---

## 📊 性能指标

| 操作 | 耗时 | 备注 |
|------|------|------|
| 7阶段完整工作流 | 2-5分钟 | 取决于文章长度 |
| 热点爬取 | 10-30秒 | 31个平台并行 |
| HTML转换 | 1-3秒 | 本地处理 |

---

**版本**: 29.0.0 | **更新日期**: 2026-03-13
