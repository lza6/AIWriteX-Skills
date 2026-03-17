# AIWriteX Release Notes

## v33.1.0 - 2026-03-17

### 🧪 测试验证更新

#### 全面功能测试 (19/19 通过)

| 测试项 | 状态 | 说明 |
|--------|------|------|
| 配置加载 | ✅ PASS | API URL、Key、Model 全部正确加载 |
| LLM API 连接 | ✅ PASS | 成功连接到 kilo.ai API，响应正常 |
| 深度研究系统 | ✅ PASS | 生成5个子问题，研究规划正常 |
| ComfyUI 图像生成 | ✅ PASS | **ComfyUI 正在运行**，成功生成图片 |
| 任务队列 | ✅ PASS | 添加/获取/列出任务全部正常 |
| 内容日历 | ✅ PASS | 生成5条周计划，获取近期内容正常 |
| Cron 定时任务 | ✅ PASS | 调度任务正常，支持自然语言时间表达式 |
| 记忆系统 | ✅ PASS | 存储和检索记忆正常 |
| 工作流系统 | ✅ PASS | 7阶段工作流加载正常 |

#### 测试脚本
- 新增 `test_full_system.py` - 全功能测试套件

### v33.0.0 - 2026-03-17 (上一版本)

### ✨ 新特性

#### OpenClaw 深度集成
- **Trigger 关键词优化**：18个触发关键词 + 4个正则模式
- **心跳机制完善**：支持主动执行任务队列
- **任务队列增强**：priority 排序逻辑优化
- **分层记忆系统**：Hot RAM / Warm Store / Cold Store

#### 7阶段认知工作流
1. **Logic Deep Dive** - 话题研究与素材收集
2. **Creative Blueprint** - 创意构思与大纲设计
3. **Writing** - 内容撰写
4. **Review** - 质量审查与优化
5. **Visual** - 视觉设计与HTML包装
6. **Audit** - E-E-A-T SEO审计
7. **Persistence** - 保存发布与记忆归档

#### 多平台支持
- 微信公众号 (wechat)
- 小红书 (xiaohongshu)
- 知乎 (zhihu)
- 抖音 (douyin)
- 头条 (toutiao)
- 百家号 (baijiahao)

### 📂 文档体系

#### 新增文件
- `references/WORKFLOW_DETAILS.md` - 7阶段工作流详解
- `references/PLATFORM_GUIDES.md` - 6大平台发布指南
- `references/CONFIG_REFERENCE.md` - 完整配置参考
- `references/TROUBLESHOOTING.md` - 故障排除指南
- `references/QUICK_START.md` - 快速开始指南
- `references/TEMPLATES.md` - 模板使用说明

#### 模板系统
- `templates/article_formats/wechat_long.md` - 公众号长文模板
- `templates/article_formats/xiaohongshu_short.md` - 小红书短内容模板
- `templates/hooks/question_hook.md` - 提问式开篇
- `templates/hooks/story_hook.md` - 故事式开篇
- `templates/cta/subscribe.yaml` - 关注引导
- `templates/cta/comment.yaml` - 评论引导

### 🐛 Bug 修复

- ✅ 修复 `task_queue.py` priority 类型错误（字符串无法进行负数运算）
- ✅ 修复 `config.yaml` 重复 model 字段
- ✅ 修复 `deep_research.py` API URL (kilo.ai)

### 🧪 测试验证

| 功能 | 状态 |
|------|------|
| API 连接 | ✅ 成功 |
| 文章生成 | ✅ 成功 |
| 热点获取 | ✅ 成功 |
| 心跳检查 | ✅ 成功 |
| 配置状态 | ✅ 成功 |
| 任务队列 | ✅ 成功 |
| 统计信息 | ✅ 成功 |

### 📦 依赖

```
requests>=2.28.0
pyyaml>=6.0
jinja2>=3.1.0
```

### 🚀 快速开始

```bash
# 安装
git clone https://github.com/lza6/AIWriteX-Skills.git
cd AIWriteX-Skills/aiwritex

# 配置 API Key
export AIWRITE_API_KEY="your_api_key"

# 生成文章
python src/main.py generate "AI发展" --platform wechat

# 获取热点
python src/main.py trend --limit 10

# 质量审计
python src/main.py audit article.md
```

### 📖 相关链接

- GitHub: https://github.com/lza6/AIWriteX-Skills
- OpenClaw: https://openclaw.ai/
- 文档: https://docs.openclaw.ai/

---

**感谢使用 AIWriteX！**
