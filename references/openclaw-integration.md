# OpenClaw 集成指南

本文档详细介绍 AIWriteX 与 OpenClaw 的集成方式。

## 环境变量

### 必需变量

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `AIWRITE_API_KEY` | API 密钥 | `sk-xxxxx` |

### 可选变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `AIWRITE_API_URL` | API 地址 | OpenClaw 内置 AI |
| `AIWRITE_MODEL` | 使用的大模型 | gpt-3.5-turbo |
| `WECHAT_APPID` | 微信公众号 AppID | - |
| `WECHAT_SECRET` | 微信公众号 Secret | - |
| `IMG_API_KEY` | 图像生成 API | - |
| `AIWRITE_FORCE_OPENCLAW` | 强制使用 OpenClaw AI | false |

### OpenClaw 环境变量

当运行在 OpenClaw 环境中时，以下变量会自动设置：

| 变量名 | 说明 |
|--------|------|
| `OPENCLAW_SESSION` | 会话 ID |
| `OPENCLAW_WORKSPACE` | 工作目录 |
| `CLAWDBOT_HOME` | Clawdbot 主目录 |
| `MOLTBOT_HOME` | Moltbot 主目录 |

## 适配器使用

### 基础用法

```python
from src.core.openclaw_adapter import HybridLLMClient, OpenClawAdapter

# 自动检测并使用合适的 AI
client = HybridLLMClient()

# 使用 OpenClaw 内置 AI
response = client.chat([
    {"role": "user", "content": "写一篇关于AI的文章"}
])
```

### 检测环境

```python
from src.core.openclaw_adapter import OpenClawAdapter

adapter = OpenClawAdapter()

# 检查是否在 OpenClaw 环境中
if adapter.is_available():
    print("运行在 OpenClaw 环境中")

# 获取环境信息
context = adapter.context
print(f"环境类型: {context.env_type}")
print(f"会话 ID: {context.session_id}")
print(f"工作目录: {context.workspace}")
```

## 心跳检测

### 手动运行

```bash
# 基本心跳
python scripts/heartbeat.py

# 静默模式
python scripts/heartbeat.py --quiet

# JSON 输出
python scripts/heartbeat.py --json
```

### OpenClaw 自动心跳

在 `_meta.json` 中配置：

```json
{
  "openclaw": {
    "heartbeat": true,
    "suggested": {
      "heartbeat": {
        "every": "60m",
        "activeHours": {
          "start": "06:00",
          "end": "23:00"
        }
      }
    }
  }
}
```

## A2A 协议

AIWriteX 支持 Agent-to-Agent (A2A) 协议进行通信：

```python
from src.core.openclaw_adapter import OpenClawAdapter

adapter = OpenClawAdapter()

# 生成 A2A 协议请求
a2a_request = adapter.get_a2a_protocol_request(
    messages=[
        {"role": "user", "content": "写一篇关于AI的文章"}
    ],
    task_type="chat"
)

print(json.dumps(a2a_request, indent=2))
```

### A2A 请求格式

```json
{
  "jsonrpc": "2.0",
  "id": "aiwritex_1234567890",
  "method": "tasks/send",
  "params": {
    "id": "session_xxx",
    "message": {
      "role": "user",
      "parts": [
        {
          "type": "text",
          "text": "【环境信息】\n你是AIWriteX..."
        }
      ]
    },
    "metadata": {
      "skill": "aiwritex",
      "version": "33.0.0",
      "task_type": "chat"
    }
  }
}
```

## 任务队列

### 提交任务

```python
from src.core.task_queue import TaskQueue

queue = TaskQueue()

# 添加新任务
task_id = queue.add_task({
    "topic": "人工智能医疗",
    "platform": "wechat",
    "min_length": 800,
    "max_length": 3000
})

print(f"任务已添加: {task_id}")
```

### 执行心跳时自动处理

```bash
# 心跳时会自动检查并执行待处理任务
python scripts/heartbeat.py
```

## 生命周期管理

### 启动服务

```python
from src.core.lifecycle_manager import LifecycleManager

manager = LifecycleManager()
manager.start()
```

### 获取状态

```python
status = manager.get_status()
print(f"状态: {status.state}")
print(f"运行时间: {status.uptime} 秒")
print(f"健康分数: {status.health_score}")
```

## 故障排除

### 问题：无法检测到 OpenClaw 环境

**解决方案**：确保设置了以下环境变量之一：
- `OPENCLAW_SESSION`
- `CLAWDBOT_HOME`
- `MOLTBOT_HOME`

### 问题：API 调用失败

**解决方案**：
1. 检查 `AIWRITE_API_KEY` 是否正确设置
2. 使用 `AIWRITE_FORCE_OPENCLAW=true` 强制使用 OpenClaw AI

### 问题：任务队列不执行

**解决方案**：
1. 运行 `python scripts/heartbeat.py` 手动检查
2. 查看日志 `data/logs/`
