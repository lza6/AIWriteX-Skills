# AIWriteX 命令详细参考

## 全局选项

所有命令都支持以下选项：

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--platform` | 目标平台 | `wechat` |
| `--min-length` | 最小字数 | `800` |
| `--max-length` | 最大字数 | `3000` |
| `--style` | 写作风格 | `professional` |
| `--output` | 输出文件 | 自动生成 |

---

## 命令详解

### `generate` - 生成文章

**用法：**
```bash
run.sh generate "文章主题" [选项]
```

**示例：**
```bash
# 基础用法
run.sh generate "人工智能在医疗领域的应用"

# 指定平台
run.sh generate "远程办公趋势" --platform xiaohongshu

# 指定字数
run.sh generate "数字化转型" --min-length 1000 --max-length 2000

# 指定风格
run.sh generate "创业心得" --style casual
```

**选项：**
- `--platform {wechat,xiaohongshu,zhihu,douyin,toutiao,baijiahao}`
- `--min-length N`: 最小字数
- `--max-length N`: 最大字数  
- `--style {professional,casual,academic,story}`: 写作风格
- `--from-hot`: 基于热点生成
- `--hot-source {weibo,zhihu,douyin,...}`: 热点来源

---

### `trend` - 获取热点

**用法：**
```bash
run.sh trend [选项]
```

**示例：**
```bash
# 获取Top 10热点
run.sh trend --limit 10

# 获取并生成文章
run.sh trend --generate --platform wechat

# 指定平台热点
run.sh trend --source weibo --limit 20
```

**选项：**
- `--limit N`: 热点数量限制
- `--source {weibo,zhihu,douyin,bilibili,...}`: 指定来源
- `--all`: 获取所有平台
- `--generate`: 基于热点生成文章
- `--platform`: 生成文章的平台

---

### `scrape` - 抓取指定平台

**用法：**
```bash
run.sh scrape --source <平台> [选项]
```

**示例：**
```bash
# 抓取微博
run.sh scrape --source weibo --limit 20

# 抓取知乎
run.sh scrape --source zhihu --limit 10

# 抓取所有平台
run.sh scrape --all
```

**支持的平台：**
- `weibo`: 微博热搜
- `zhihu`: 知乎热榜
- `douyin`: 抖音热点
- `bilibili`: B站热门
- `baidu`: 百度热搜
- `toutiao`: 头条热点
- 共支持31个平台

---

### `html` - HTML格式转换

**用法：**
```bash
run.sh html <输入文件> [选项]
```

**示例：**
```bash
# 基础转换
run.sh html article.md

# 指定平台格式
run.sh html article.md --platform xiaohongshu

# 输出到指定文件
run.sh html article.md --platform wechat --output output.html
```

**选项：**
- `--platform`: 目标平台格式
- `--output`: 输出文件路径
- `--preview`: 预览模式（不保存）

---

### `humanize` - 去AI化

**用法：**
```bash
run.sh humanize <输入文件> [选项]
```

**示例：**
```bash
# 基础去AI化
run.sh humanize article.md

# 指定强度
run.sh humanize article.md --intensity aggressive

# 输出到新文件
run.sh humanize article.md --output humanized.md
```

**选项：**
- `--intensity {gentle,medium,aggressive}`: 处理强度
- `--output`: 输出文件路径

---

### `audit` - 质量审计

**用法：**
```bash
run.sh audit <输入文件> [选项]
```

**示例：**
```bash
# 基础审计
run.sh audit article.md

# 生成报告
run.sh audit article.md --report audit-report.md

# 自动修复
run.sh audit article.md --fix
```

**审计维度：**
- 标题优化度
- 内容原创性
- 结构清晰度
- 关键词密度
- 可读性评分

---

### `chain` - 链式执行

**用法：**
```bash
run.sh chain "命令1|命令2|命令3"
```

**示例：**
```bash
# 爬热点 + 生成 + 转换
run.sh chain "trend:--limit 5|generate:--platform wechat|html:--platform wechat"

# 生成 + 去AI化 + 审计
run.sh chain "generate:AI应用|humanize:|audit:--fix"
```

---

### `stage` - 执行单阶段

**用法：**
```bash
run.sh stage <阶段名> [选项]
```

**示例：**
```bash
# 只执行Logic Deep Dive阶段
run.sh stage logic --topic "人工智能"

# 只执行Writing阶段
run.sh stage writing --outline outline.json
```

**可用阶段：**
1. `logic`: Logic Deep Dive
2. `blueprint`: Creative Blueprint
3. `writing`: Writing
4. `review`: Review
5. `visual`: Visual
6. `audit`: Audit
7. `persistence`: Persistence

---

## 退出代码

| 代码 | 含义 |
|------|------|
| 0 | 成功 |
| 1 | 一般错误 |
| 2 | 配置错误 |
| 3 | 网络错误 |
| 4 | API错误 |
| 5 | 输入验证错误 |

---

## 环境变量

| 变量名 | 说明 | 是否必需 |
|--------|------|----------|
| `AIWRITE_API_URL` | API地址 | 否 |
| `AIWRITE_API_KEY` | API密钥 | 否 |
| `AIWRITE_MODEL` | 模型名称 | 否 |
| `AIWRITE_LOG_LEVEL` | 日志级别 | 否 |
| `AIWRITE_OUTPUT_DIR` | 输出目录 | 否 |

---

## 更多帮助

- 查看具体命令帮助：`run.sh <命令> --help`
- 查看版本信息：`run.sh --version`
- 运行测试：`run.sh test --all`
