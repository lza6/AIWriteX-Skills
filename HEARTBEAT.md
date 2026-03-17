# AIWriteX Heartbeat

AIWriteX 心跳配置。每小时触发一次，执行待处理任务和维护操作。

## Quick Check

```bash
bash {baseDir}/scripts/heartbeat.sh
```

## How It Works

```
Heartbeat (60m) → Agent reads HEARTBEAT.md → Runs heartbeat.sh
                                              │
                                    ┌─────────┴─────────┐
                                    ▼                   ▼
                                   OK              TASKS_PENDING
                                    │                   │
                               Continue            Auto-execute
                                                       │
                                              Check QUEUE.md → Execute
```

## Response

| 状态 | 含义 | 操作 |
|------|------|------|
| OK | 无待处理任务 | 继续常规操作 |
| TASKS_PENDING | 有待处理任务 | 已自动执行 |
| NEEDS_CONFIG | 需要配置 | 运行 config-wizard |

## OpenClaw Config

确保 `~/.openclaw/openclaw.json` 启用心跳：

```json
{
  "agents": {
    "defaults": {
      "heartbeat": {
        "every": "60m",
        "activeHours": { "start": "06:00", "end": "23:00" }
      }
    }
  }
}
```

## Manual Trigger

```bash
# 标准模式
bash {baseDir}/scripts/aiwritex.sh heartbeat

# 静默模式
bash {baseDir}/scripts/aiwritex.sh heartbeat --quiet
```