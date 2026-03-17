# AIWriteX 详细指南

本文档包含 AIWriteX 的详细使用说明和高级功能。

## 目录

- [命令详解](#命令详解)
- [工作流程详解](#工作流程详解)
- [平台适配](#平台适配)
- [配置选项](#配置选项)
- [API 集成](#api-集成)

---

## 命令详解

### generate - 文章生成

```bash
bash {baseDir}/scripts/aiwritex.sh generate "主题" [选项]
```

**选项**：
- `--platform <平台>` - 指定目标平台
- `--style <风格>` - 写作风格 (formal/casual/professional)
- `--length <长度>` - 文章长度 (short/medium/long)
- `--no-audit` - 跳过质量审计

**示例**：
```bash
# 基础生成
bash {baseDir}/scripts/aiwritex.sh generate "人工智能的未来"

# 指定平台和风格
bash {baseDir}/scripts/aiwritex.sh generate "AI教育革命" --platform wechat --style professional

# 快速生成（跳过审计）
bash {baseDir}/scripts/aiwritex.sh generate "今日热点" --no-audit
```

### trend - 热点获取

```bash
bash {baseDir}/scripts/aiwritex.sh trend [选项]
```

**选项**：
- `--source <来源>` - 热点来源 (weibo/zhihu/douyin/all)
- `--limit <数量>` - 返回数量 (默认10)
- `--generate` - 自动生成文章

**示例**：
```bash
# 获取微博热点
bash {baseDir}/scripts/aiwritex.sh trend --source weibo --limit 5

# 热点自动生成
bash {baseDir}/scripts/aiwritex.sh trend --generate --platform xiaohongshu
```

### html - HTML转换

```bash
bash {baseDir}/scripts/aiwritex.sh html <文件> [选项]
```

**选项**：
- `--platform <平台>` - 目标平台格式
- `--theme <主题>` - HTML主题 (default/glassmorphism/minimal)
- `--output <目录>` - 输出目录

### humanize - 去AI化

```bash
bash {baseDir}/scripts/aiwritex.sh humanize <文件> [选项]
```

**选项**：
- `--intensity <强度>` - 处理强度 (light/medium/heavy)
- `--preserve-quotes` - 保留引用内容

### audit - 质量审计

```bash
bash {baseDir}/scripts/aiwritex.sh audit <文件> [选项]
```

**审计维度**：
- CORE-EEAT 评分
- SEO 关键词密度
- 可读性分析
- AI痕迹检测

---

## 工作流程详解

### Stage 1: Logic Deep Dive (深度研究)

**目标**：全面理解话题，收集素材

**步骤**：
1. 关键词扩展与语义分析
2. 多源信息检索
3. 观点提取与分类
4. 可信度评估

**输出**：研究素材库

### Stage 2: Creative Blueprint (创意蓝图)

**目标**：设计文章结构，规划创意方向

**步骤**：
1. 确定核心论点
2. 构建论证框架
3. 设计情感曲线
4. 规划视觉元素

**输出**：文章大纲

### Stage 3: Writing (撰写)

**目标**：高质量内容输出

**特点**：
- 分段写作
- 风格一致性检查
- 实时引用验证

### Stage 4: Review (审查)

**目标**：质量把控

**检查项**：
- 逻辑连贯性
- 事实准确性
- 语言流畅度
- 格式规范性

### Stage 5: Visual (视觉)

**目标**：视觉呈现优化

**内容**：
- HTML模板选择
- 图片位置规划
- 排版优化

### Stage 6: Audit (审计)

**目标**：SEO与质量评分

**评分体系**：
- CORE-EEAT: 满分100
- SEO: 满分100
- 可读性: A-F等级

### Stage 7: Persistence (持久化)

**目标**：保存与发布

**操作**：
- 文件保存
- 记忆归档
- 发布准备

---

## 平台适配

### 微信公众号 (wechat)

**特点**：
- 富文本支持
- 图文混排优化
- 引用样式美化

**限制**：
- 单篇最多20,000字符
- 图片需上传素材库

### 小红书 (xiaohongshu)

**特点**：
- 短内容友好
- Emoji自动适配
- 标签优化

**建议**：
- 控制在500-1000字
- 使用3-5个话题标签

### 知乎 (zhihu)

**特点**：
- 专业长文支持
- Markdown原生
- 引用规范

**建议**：
- 添加参考文献
- 使用专业术语

---

## 配置选项

### 环境变量

| 变量 | 必需 | 说明 |
|------|------|------|
| `AIWRITE_API_KEY` | ✅ | API密钥 |
| `AIWRITE_API_URL` | ❌ | API地址 |
| `AIWRITE_MODEL` | ❌ | 模型名称 |
| `WECHAT_APPID` | ❌ | 微信AppID |
| `WECHAT_SECRET` | ❌ | 微信Secret |

### config.yaml

```yaml
# API配置
api:
  key: ${AIWRITE_API_KEY}
  url: https://api.example.com
  model: gpt-4

# 平台配置
platforms:
  wechat:
    enabled: true
    appid: ${WECHAT_APPID}
  xiaohongshu:
    enabled: true

# 工作流配置
workflow:
  stages: [research, blueprint, write, review, visual, audit, save]
  audit_level: medium
```

---

## API 集成

### OpenClaw 心跳

在 `HEARTBEAT.md` 中配置：

```markdown
## AIWriteX
Run `bash {baseDir}/scripts/heartbeat.sh`
```

### 任务队列

在 `tasks/QUEUE.md` 中管理：

```markdown
# Task Queue

## Ready
- [ ] AI技术趋势 | wechat | high
- [ ] 今日热点 | xiaohongshu | medium

## In Progress
- [ ] @agent: 正在处理...

## Done
- [x] 已完成的文章...
```

### 记忆系统

自动归档到 `memory/` 目录：
- `memory/sessions/` - 会话记录
- `memory/lessons/` - 经验教训
- `memory/preferences/` - 用户偏好
