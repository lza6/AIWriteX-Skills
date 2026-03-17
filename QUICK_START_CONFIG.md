# AIWriteX V31.7 智能配置快速指南

## 🚀 新特性概览

V31.7 引入了**智能配置引导系统**，支持：
- ✅ **自动检测模型列表** - 无需手动输入模型名称
- ✅ **交互式模型选择** - 输入数字即可选择
- ✅ **配置自动测试** - 实时验证 API 连接
- ✅ **详细状态报告** - 响应时间、状态码一目了然
- ✅ **图片 API 测试** - 同样支持测试和验证

---

## 💬 对话式配置流程

### 步骤 1: 启动配置
用户输入以下任意一种方式：
```
帮我配置
配置向导
setup
怎么配置
```

### 步骤 2: 提供配置信息
直接发送 API 信息（支持自然语言）：
```
我的 API Key 是 sk-1df10e72ec86d26d7a603957da34229f，
URL 是 https://apis.iflow.cn/v1/chat/completions
```

系统自动提取：
- ✅ API Key: `sk-1df10e72ec86d26d7a603957da34229f`
- ✅ API URL: `https://apis.iflow.cn/v1/chat/completions`

### 步骤 3: 选择模型
系统显示可用模型列表：
```
🔍 正在获取可用模型列表...
📚 检测到以下可用模型：

1. DeepSeek Chat - 通用对话模型
2. DeepSeek Coder - 代码生成模型
3. GPT-4 - OpenAI GPT-4
4. GPT-3.5 Turbo - 快速经济模型
5. 通义千问 Turbo - 阿里通义千问
6. 文心一言 - 百度文心一言

请回复数字选择模型（例如：输入 1 选择第一个模型）
或直接输入模型名称（如：deepseek-chat）
```

用户输入：
```
1
```

### 步骤 4: 自动测试
系统自动测试配置：
```
🔍 正在测试 API 配置...

✅ 配置测试通过！

📊 测试详情：
  • 响应时间: 0.76 秒
  • 状态码: 200
  • 测试方法: chat_completion

📝 配置信息：
  • API URL: https://apis.iflow.cn/v1/chat/completions
  • 模型: deepseek-chat

💡 配置已生效，可以开始创作了！
```

---

## 🎨 图片 API 配置

### 配置图片生成
```
配置图片 API，Key 是 ms-xxxx
```

或：
```
我的图片 API Key 是 ms-yyyy，提供商是 modelscope
```

### 测试图片 API
```
测试图片 API
```

系统将：
1. 测试 API 连接
2. 显示可用模型
3. 生成示例图片（如成功）
4. 显示测试结果

---

## 📊 查看配置状态

### 检查配置
```
python src/main.py setup
```

输出示例：
```
🔍 正在检查 AIWriteX 配置状态...

📊 环境检测:
  • OpenClaw 模式: ❌ 否
  • 首次使用: ✅ 是

⚙️  配置状态:
  • API Key: ✅ 已配置
  • API URL: ✅ 已配置
  • Model: ✅ 已配置 (deepseek-chat)
  • 图片 API: ❌ 未配置
  • 微信配置: ❌ 未配置（可选）

✨ 功能可用性:
  ✅ 文章生成 - 已就绪
  ⚠️  AI配图 - 需要配置图片 API
  ⚠️  微信发布 - 需要配置微信公众号
  ✅ 热点爬取 - 已就绪
  ✅ 内容日历 - 已就绪
```

### 查看详细报告
```
python src/main.py setup --report
```

---

## 🧪 测试命令

### 测试文本 API
```
测试 API
```

或：
```
python src/main.py setup --test
```

### 测试图片 API
```
测试图片 API
```

---

## 📁 配置文件位置

所有配置存储在：
```
aiwritex/
└── data/user/
    ├── config.json          # API 配置
    ├── profile.json         # 用户档案
    └── chat_history.jsonl   # 聊天历史
```

### config.json 示例
```json
{
  "api_key": "sk-xxx",
  "api_url": "https://api.example.com/v1",
  "model": "deepseek-chat",
  "image_api_key": "ms-yyy",
  "image_api_url": "https://api.modelscope.cn",
  "image_provider": "modelscope"
}
```

---

## 🔄 热重载

**无需重启！** 配置修改后立即生效：

1. 用户发送新配置
2. 系统自动保存到 `config.json`
3. 立即同步到环境变量
4. 下一请求使用新配置

---

## 🎯 零配置模式

在 OpenClaw 环境中，无需任何配置即可使用：
- ✅ 自动检测 `OPENCLAW_SESSION`
- ✅ 使用内置 AI
- ✅ 提示可选配置

---

## 💡 常见问题

### Q: 如何重新配置？
直接发送新的 API Key 或 URL，系统会自动更新。

### Q: 配置错了怎么办？
发送正确的配置信息即可覆盖，或运行：
```bash
python src/main.py setup --reset
```

### Q: 如何查看聊天记录？
```bash
type data/user/chat_history.jsonl
```

### Q: 支持哪些 API 提供商？
- DeepSeek
- OpenAI
- 通义千问 (阿里)
- 文心一言 (百度)
- 任何 OpenAI 兼容 API

---

## 🎉 开始使用

配置完成后，直接说：
```
帮我写一篇关于人工智能的文章
```

或：
```
获取今天微博热点
```

享受 AIWriteX 的智能创作体验！
