# AIWriteX 快速开始指南

## 5 分钟入门

### 第 1 步：安装

```bash
# 克隆项目
git clone https://github.com/iniwap/AIWriteX.git
cd AIWriteX

# 安装依赖
pip install -r requirements.txt

# 或者使用项目内的脚本
bash scripts/setup_embedded.sh
```

---

### 第 2 步：配置 API

```bash
# 方式 1：设置环境变量
export AIWRITE_API_KEY="your-api-key"

# 方式 2：运行配置向导
python src/main.py config wizard
```

---

### 第 3 步：生成第一篇文章

```bash
# 生成一篇公众号文章
bash scripts/aiwritex.sh generate "AI发展趋势" --platform wechat

# 查看输出
ls output/
```

---

## 常用命令

### 文章生成

```bash
# 基础生成
aiwritex gen "主题"                    # 简短
aiwritex gen "主题" -p wechat          # 指定平台
aiwritex gen "主题" -p xiaohongshu    # 小红书

# 带参数
aiwritex gen "主题" -p wechat -s casual -l long
```

### 热点获取

```bash
# 获取热点
aiwritex trend
aiwritex trend --source weibo
aiwritex trend --limit 5
```

### HTML 转换

```bash
# 转换为 HTML
aiwritex html article.md
aiwritex html article.md -p wechat --theme modern
```

### 去 AI 化

```bash
# 去 AI 化处理
aiwritex humanize article.md
aiwritex humanize article.md --intensity high
```

### 质量审计

```bash
# 审计文章
aiwritex audit article.md
aiwritex audit article.md --strict
```

---

## 零配置使用

在 OpenClaw 中直接对话：

```
"帮我写一篇关于AI的公众号文章"
"今天微博有什么热点？生成小红书"
"审计一下这篇文章"
"打开 AIWriteX 管理看板"
```

---

## OpenClaw 集成

### 心跳配置

在 OpenClaw 的 `HEARTBEAT.md` 中添加：

```markdown
## AIWriteX
Run `bash {baseDir}/scripts/heartbeat.sh`
```

### 任务队列

在 `tasks/QUEUE.md` 添加任务：

```markdown
## Ready
- [ ] 主题: AI发展趋势 | 平台: wechat | 优先级: high
- [ ] 主题: 热点解读 | 平台: zhihu | 优先级: medium
```

---

## 下一步

- 阅读 [工作流详解](WORKFLOW_DETAILS.md)
- 查看 [平台指南](PLATFORM_GUIDES.md)
- 使用 [模板](TEMPLATES.md)
- 配置 [参数](CONFIG_REFERENCE.md)
