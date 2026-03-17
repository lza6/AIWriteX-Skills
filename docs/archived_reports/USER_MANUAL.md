# AIWriteX V29 - 用户使用手册

## 📦 安装方式

### 方式1：OpenClaw Skill安装（推荐）

```bash
# 复制到OpenClaw技能目录
cp -r skills/aiwritex ~/.openclaw/skills/

# 或者使用绝对路径（Windows）
xcopy /E /I skills\aiwritex %USERPROFILE%\.openclaw\skills\aiwritex
```

### 方式2：ClawHub安装（未来支持）

```bash
clawhub install aiwritex
```

### 方式3：独立使用

```bash
# 解压到任意目录
cd aiwritex
./run.sh --help
```

---

## 🎯 使用方式

### 在OpenClaw中使用（推荐）

安装后直接在对话中使用自然语言：

```
用户: 帮我写一篇关于人工智能医疗应用的文章
AI: 好的，我将为您生成一篇关于人工智能医疗应用的文章。
     [执行7阶段工作流...]
     文章已生成！保存位置: output/20260313_120000_AI医疗应用.html

用户: 获取今天微博Top10热点
AI: 正在爬取微博热点...
     1. AI诊断系统获批临床应用
     2. 字节跳动发布新AI模型
     ...

用户: 把这篇文章转成微信公众号格式
AI: 已转换为微信公众号HTML格式。
     保存位置: output/article_wechat.html
```

### 命令行使用

#### Windows
```cmd
cd aiwritex
run.bat generate "人工智能医疗应用"
```

#### Mac/Linux
```bash
cd aiwritex
./run.sh generate "人工智能医疗应用"
```

---

## 📝 详细指令说明

### 1. 文章生成

#### 基础用法
```bash
# 生成文章（使用7阶段工作流）
bash {baseDir}/run.sh generate "话题"

# 完整参数
bash {baseDir}/run.sh generate "话题" \
  --platform wechat \
  --min-length 800 \
  --max-length 2000 \
  --output ./output/
```

#### 自然语言示例
```
"帮我写一篇关于远程办公利弊的文章"
"用小红书风格写篇关于旅行的短文，500字左右"
"基于今天热点生成一篇科技评论文章"
```

#### 支持的参数
| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--platform` | 目标平台 | wechat |
| `--min-length` | 最小字数 | 800 |
| `--max-length` | 最大字数 | 3000 |
| `--output` | 输出目录 | ./output |

### 2. 热点爬取

#### 获取全网热点
```bash
# 获取Top 10热点
bash {baseDir}/run.sh trend --limit 10

# 生成文章
bash {baseDir}/run.sh trend --generate --platform wechat
```

#### 抓取指定平台
```bash
# 抓取微博
bash {baseDir}/run.sh scrape --source weibo --limit 20

# 抓取所有平台
bash {baseDir}/run.sh scrape --all
```

#### 自然语言示例
```
"看看今天微博有什么热门话题"
"获取知乎Top10讨论"
"爬取全网热点并生成文章"
```

### 3. HTML转换

```bash
# 转换为微信公众号格式
bash {baseDir}/run.sh html article.md --platform wechat

# 转换为小红书格式
bash {baseDir}/run.sh html article.md --platform xiaohongshu

# 转换为知乎格式
bash {baseDir}/run.sh html article.md --platform zhihu
```

### 4. 质量优化

```bash
# 文章去AI化
bash {baseDir}/run.sh humanize article.md

# 质量审计
bash {baseDir}/run.sh audit article.md

# 优化标题
bash {baseDir}/run.sh audit article.md --optimize-title
```

#### 自然语言示例
```
"让这篇文章读起来更自然"
"去除AI写作痕迹"
"给这篇文章起个吸引人的标题"
```

### 5. 链式执行

```bash
# 爬热点 + 生成文章 + 转HTML
bash {baseDir}/run.sh chain "trend:--limit 5|generate:--platform wechat|html:--platform wechat"
```

---

## ⚙️ 配置指南

### 配置文件位置
`{baseDir}/config.yaml`

### 完整配置示例

```yaml
# AI配置
ai:
  api_key: ""                           # API密钥（可选）
  api_url: "https://api.openai.com/v1/chat/completions"  # API地址
  model: "gpt-4"                        # 模型名称
  timeout: 120                          # 超时时间（秒）
  max_retries: 3                        # 最大重试次数

# 内容配置
content:
  default_platform: "wechat"            # 默认平台
  min_length: 800                       # 最小字数
  max_length: 3000                      # 最大字数
  auto_publish: false                   # 自动发布
  save_source: true                     # 保存源文件

# 各阶段配置
stages:
  init:
    enable_swarm: true
    swarm_agents: 4
  writing:
    persona_framework: ""               # 写作人设
    golden_opening: ""                  # 黄金开头要求
  review:
    max_iterations: 3                   # 最大反思迭代次数
    enable_anti_ai: true                # 启用去AI化

# 日志配置
logging:
  level: "INFO"                         # 日志级别
  console_output: true                  # 控制台输出
  file_output: true                     # 文件输出
```

### 环境变量（优先级高于配置文件）

```bash
# Linux/Mac
export AIWRITE_API_URL="https://apis.iflow.cn/v1/chat/completions"
export AIWRITE_API_KEY="sk-47bd0f1fe1c68029bb9661274b89a938"
export AIWRITE_MODEL="deepseek-v3"
export AIWRITE_LOG_LEVEL="DEBUG"

# Windows
set AIWRITE_API_URL=https://apis.iflow.cn/v1/chat/completions
set AIWRITE_API_KEY=sk-47bd0f1fe1c68029bb9661274b89a938
set AIWRITE_MODEL=deepseek-v3
```

---

## 🔧 开发测试

### 运行测试

```bash
# 运行所有测试
bash {baseDir}/run.sh test --all

# 运行特定测试
bash {baseDir}/run.sh test --unit
bash {baseDir}/run.sh test --integration
```

### 查看日志

```bash
# 实时查看日志
tail -f {baseDir}/logs/aiwritex.log

# 查看最近100行
tail -n 100 {baseDir}/logs/aiwritex.log
```

### 调试模式

```bash
# 启用调试日志
export AIWRITE_LOG_LEVEL=DEBUG
bash {baseDir}/run.sh generate "测试话题"
```

---

## 📂 文件结构

```
aiwritex/
├── SKILL.md                 # OpenClaw Skill定义 ⭐
├── run.sh / run.bat         # 启动脚本 ⭐
├── config.yaml              # 配置文件
├── embedded_python/         # 内置Python（可选）
│   ├── python.exe
│   └── Lib/site-packages/
├── src/                     # 源代码
│   ├── core/               # 核心模块
│   │   ├── workflow.py     # 7阶段工作流
│   │   ├── llm_client.py   # LLM客户端
│   │   ├── openclaw_adapter.py  # OpenClaw适配器
│   │   └── logger.py       # 日志系统
│   ├── tools/              # 工具模块
│   │   └── spider_adapter.py    # 爬虫适配器
│   └── main.py             # 主入口
├── scripts/                 # 脚本
│   └── aiwritex.sh         # 核心执行脚本
├── output/                  # 输出目录 ⭐
│   └── *.html / *.md
├── logs/                    # 日志目录 ⭐
│   └── aiwritex.log
└── tests/                   # 测试文件
    └── test_*.py
```

---

## 🐛 故障排除

### 常见问题

#### Q1: 提示"Python未找到"
**原因**: 系统没有Python且未使用内置Python
**解决**: 
- 确保 `embedded_python/` 目录存在
- 使用 `./run.sh` 而不是直接调用Python

#### Q2: API调用失败
**原因**: API配置错误或网络问题
**解决**:
1. 检查API密钥和URL
2. 使用 `export AIWRITE_LOG_LEVEL=DEBUG` 查看详细日志
3. 切换到OpenClaw内置AI模式（不配置API即可）

#### Q3: 爬虫无法加载
**原因**: 依赖缺失或网络问题
**解决**:
- 自动回退到内置简化爬虫，不影响基本使用
- 查看日志了解具体错误

#### Q4: 生成内容为空或报错
**原因**: API返回错误或工作流异常
**解决**:
1. 查看日志文件 `logs/aiwritex.log`
2. 检查API配置是否正确
3. 尝试简化请求参数

#### Q5: 在OpenClaw中无法识别
**原因**: 技能路径不正确
**解决**:
- 确保复制到 `~/.openclaw/skills/aiwritex/`
- 重启OpenClaw会话
- 检查SKILL.md文件是否存在

---

## 📊 性能指标

| 操作 | 耗时 | 说明 |
|------|------|------|
| 7阶段完整工作流 | 2-5分钟 | 取决于文章长度和API响应 |
| 热点爬取 | 10-30秒 | 取决于网络和目标平台 |
| HTML转换 | 1-3秒 | 本地处理 |
| 质量审计 | 30-60秒 | 取决于文章长度 |

---

## 🔒 安全说明

1. **API密钥**: 存储在本地config.yaml，不会被上传到任何地方
2. **日志文件**: 可能包含生成的内容，注意保护敏感信息
3. **爬虫**: 遵守目标网站的robots.txt和使用条款
4. **内置Python**: 完全本地运行，不会与系统Python冲突

---

## 📞 支持与反馈

- **GitHub**: https://github.com/lza6/AIWriteX-main
- **Issues**: 提交Bug报告和功能建议
- **文档**: 查看SKILL.md获取最新使用说明

---

## 📜 更新日志

### V29 (2026-03-13)
- ✅ 完整7阶段认知工作流
- ✅ 31个平台爬虫支持
- ✅ 内置Python环境
- ✅ OpenClaw内置AI适配
- ✅ HTML美化包装
- ✅ 质量审计系统

---

**🎉 现在你可以开始使用AIWriteX了！**
