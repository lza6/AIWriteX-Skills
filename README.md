# AIWriteX ✍️

智能内容创作平台，完美适配 OpenClaw v1.0.0+。

## ⭐ 特性

- **7阶段认知工作流**：Logic Deep Dive → Creative Blueprint → Writing → Review → Visual → Audit → Persistence
- **全网热点爬取**：微博、知乎、抖音、头条热搜一键获取
- **多平台适配**：微信公众号、小红书、知乎、抖音、头条、百家号
- **质量审计系统**：E-E-A-T SEO 评分与优化建议
- **去AI化处理**：消除AI痕迹，内容更自然
- **OpenClaw 深度集成**：心跳机制、任务队列、分层记忆

## 🚀 快速开始

### 安装

```bash
# ClawHub 安装（推荐）
clawhub install aiwritex

# 或手动克隆
git clone https://github.com/lza6/AIWriteX-Skills.git
cd AIWriteX-Skills
```

### 零配置使用

在 OpenClaw 中直接对话：

```
"帮我写一篇关于AI发展的公众号文章"
"今天有什么热点？生成一篇小红书"
"审计一下这篇文章的质量"
"打开AIWriteX管理看板"
```

### 命令行工具

```bash
# Python CLI
cd aiwritex
python src/main.py generate "主题" --platform wechat
python src/main.py trend --limit 10
python src/main.py audit article.md

# 或使用脚本
bash scripts/aiwritex.sh generate "主题" --platform wechat
bash scripts/aiwritex.sh trend --generate --platform xiaohongshu
```

## 🧠 OpenClaw 深度集成

### 心跳机制 (Heartbeat)

AIWriteX 深度响应 OpenClaw 心跳调度，触发时自动：
1. 检查任务队列并执行待办任务
2. 进行自省，根据反馈迭代 Prompt
3. 扫描全网热点，标记值得创作的主题

### 任务队列 (Task Queue)

支持任务队列管理：
```bash
python src/main.py task          # 查看任务
python src/main.py task --add "主题" --platform wechat --priority high
```

### 记忆系统 (Memory)

分层记忆系统：
- **Hot RAM**: 当前会话上下文
- **Warm Store**: 用户写作偏好
- **Cold Store**: 历史文章与经验积累

## 📋 命令参考

| 命令 | 说明 | 示例 |
|------|------|------|
| `generate` | 生成文章 | `python src/main.py generate "AI发展" --platform wechat` |
| `trend` | 获取热点 | `python src/main.py trend --limit 10` |
| `html` | HTML封装 | `python src/main.py html article.md --platform wechat` |
| `humanize` | 去AI化 | `python src/main.py humanize article.md` |
| `audit` | 质量审计 | `python src/main.py audit article.md` |
| `config` | 配置管理 | `python src/main.py config --status` |
| `heartbeat` | 心跳检查 | `python src/main.py heartbeat` |

## 📁 项目结构

```
aiwritex/
├── SKILL.md              # OpenClaw Skill 定义
├── _meta.json           # Skill 元数据
├── config.yaml           # 配置文件
├── src/
│   └── main.py          # CLI 入口
├── scripts/             # 脚本工具
├── templates/           # 文章模板
├── references/          # 参考文档
└── data/               # 数据存储
```

## 📖 文档导航

| 文档 | 说明 |
|------|------|
| [SKILL.md](SKILL.md) | OpenClaw 触发定义与完整指令参考 |
| [HEARTBEAT.md](HEARTBEAT.md) | 自动化心跳配置 |
| [references/](references/) | 完整参考文档目录 |
| - WORKFLOW_DETAILS.md | 7阶段工作流详解 |
| - PLATFORM_GUIDES.md | 6大平台发布指南 |
| - CONFIG_REFERENCE.md | 完整配置参考 |
| - TROUBLESHOOTING.md | 故障排除指南 |
| - QUICK_START.md | 快速开始指南 |

## 🛠️ 配置

### 环境变量

| 变量 | 必填 | 说明 |
|------|------|------|
| `AIWRITE_API_KEY` | ✅ | AI 引擎密钥 |
| `AIWRITE_API_URL` | - | API 地址（默认 kilo.ai） |
| `AIWRITE_MODEL` | - | 模型名称 |
| `WECHAT_APPID` | - | 微信 AppID |
| `WECHAT_SECRET` | - | 微信 Secret |

### 配置文件

编辑 `config.yaml`：
```yaml
ai:
  api_key: ${AIWRITE_API_KEY}
  api_url: ${AIWRITE_API_URL}
  model: ${AIWRITE_MODEL}

content:
  default_platform: wechat
  quality_threshold: 80
```

## 📜 版本历史

- **v33.0.0** - 当前版本，7阶段认知工作流，OpenClaw深度集成
- 详细版本记录见 [V31_7_RELEASE_NOTES.md](V31_7_RELEASE_NOTES.md)

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 License

MIT License
