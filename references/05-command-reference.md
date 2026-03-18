# 命令参考

本文档详细介绍 AIWriteX 的所有命令用法。

## 命令概览

| 命令 | 说明 | 示例 |
|------|------|------|
| `generate` | 生成文章 | `aiwritex generate "主题" --platform wechat` |
| `trend` | 获取热点 | `aiwritex trend --limit 10` |
| `scrape` | 抓取内容 | `aiwritex scrape --source weibo --limit 10` |
| `html` | HTML封装 | `aiwritex html article.md --platform wechat` |
| `humanize` | 去AI化 | `aiwritex humanize article.md` |
| `audit` | 质量审计 | `aiwritex audit article.md` |
| `publish` | 发布文章 | `aiwritex publish article.html --platform xiaohongshu` |
| `task` | 任务队列 | `aiwritex task --list` |
| `config` | 配置管理 | `aiwritex config --status` |
| `heartbeat` | 心跳检查 | `aiwritex heartbeat` |

## 详细命令

### generate - 生成文章

```bash
# 基本用法
python src/main.py generate "人工智能医疗应用"

# 指定平台
python src/main.py generate "AI医疗" --platform wechat

# 指定长度
python src/main.py generate "AI医疗" --min-length 1000 --max-length 2000

# 完整示例
python src/main.py generate \
  "人工智能医疗应用" \
  --platform wechat \
  --min-length 800 \
  --max-length 3000 \
  --style professional \
  --output article.md
```

**参数说明**：

| 参数 | 简写 | 默认值 | 说明 |
|------|------|--------|------|
| `--platform` | `-p` | wechat | 目标平台 |
| `--min-length` | `-m` | 800 | 最小字数 |
| `--max-length` | `-M` | 3000 | 最大字数 |
| `--style` | `-s` | - | 写作风格 |
| `--output` | `-o` | stdout | 输出文件 |

### trend - 获取热点

```bash
# 基本用法
python src/main.py trend

# 指定数量
python src/main.py trend --limit 20

# 指定来源
python src/main.py trend --source weibo

# 完整示例
python src/main.py trend \
  --limit 20 \
  --source weibo \
  --sort hot \
  --output trends.json
```

**参数说明**：

| 参数 | 简写 | 默认值 | 说明 |
|------|------|--------|------|
| `--limit` | `-l` | 10 | 返回数量 |
| `--source` | `-s` | all | 数据来源 |
| `--sort` | `-S` | hot | 排序方式 |

### scrape - 抓取内容

```bash
# 基本用法
python src/main.py scrape --source weibo --keyword "AI"

# 完整示例
python src/main.py scrape \
  --source weibo \
  --keyword "AI医疗" \
  --limit 10 \
  --output results.json
```

### html - HTML封装

```bash
# 基本用法
python src/main.py html article.md

# 指定平台样式
python src/main.py html article.md --platform wechat

# 完整示例
python src/main.py html article.md \
  --platform wechat \
  --output article.html \
  --theme modern
```

### humanize - 去AI化

```bash
# 基本用法
python src/main.py humanize article.md

# 指定强度
python src/main.py humanize article.md --level high

# 完整示例
python src/main.py humanize article.md \
  --level high \
  --output humanized.md
```

**参数说明**：

| 参数 | 简写 | 默认值 | 说明 |
|------|------|--------|------|
| `--level` | `-l` | medium | 优化级别 low/medium/high |

### audit - 质量审计

```bash
# 基本用法
python src/main.py audit article.md

# 详细报告
python src/main.py audit article.md --detailed

# 完整示例
python src/main.py audit article.md \
  --detailed \
  --output report.json
```

### publish - 发布文章

```bash
# 基本用法
python src/main.py publish article.html --platform wechat

# 完整示例
python src/main.py publish \
  article.html \
  --platform wechat \
  --title "AI医疗发展" \
  --draft
```

**参数说明**：

| 参数 | 简写 | 默认值 | 说明 |
|------|------|--------|------|
| `--platform` | `-p` | - | 目标平台 |
| `--title` | `-t` | - | 文章标题 |
| `--draft` | `-d` | false | 是否存为草稿 |

### task - 任务队列

```bash
# 查看任务
python src/main.py task --list

# 添加任务
python src/main.py task --add "AI医疗" --platform wechat

# 完整示例
python src/main.py task \
  --add "AI医疗" \
  --platform wechat \
  --priority high \
  --schedule "2026-03-20 10:00"
```

**参数说明**：

| 参数 | 简写 | 默认值 | 说明 |
|------|------|--------|------|
| `--list` | `-l` | - | 列出任务 |
| `--add` | `-a` | - | 添加任务 |
| `--priority` | `-p` | normal | 优先级 |
| `--schedule` | `-s` | now | 计划时间 |

### config - 配置管理

```bash
# 查看状态
python src/main.py config --status

# 编辑配置
python src/main.py config --edit

# 配置向导
python src/main.py config wizard
```

### heartbeat - 心跳检查

```bash
# 运行心跳
python src/main.py heartbeat

# 详细输出
python src/main.py heartbeat --verbose
```

## Shell 脚本命令

除了 Python CLI，还可以使用 shell 脚本：

```bash
# 生成文章
bash scripts/aiwritex.sh generate "AI医疗" --platform wechat

# 获取热点
bash scripts/aiwritex.sh trend --limit 20

# 质量审计
bash scripts/aiwritex.sh audit article.md
```

---

*本文档是 AIWriteX 参考文档的一部分。*
