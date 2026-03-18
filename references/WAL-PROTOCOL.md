# WAL 协议记忆系统

> AIWriteX 采用 WAL（Write-Ahead Log）协议实现持久化记忆系统，确保重要信息不丢失。

## 概述

WAL（Write-Ahead Log）协议是一种确保数据持久性的技术，AIWriteX 将其应用于记忆系统，确保：

1. **数据不丢失** - 先写日志再执行操作，确保崩溃后可恢复
2. **状态一致** - 分层记忆结构，支持快速查询和长期归档
3. **高效同步** - 增量同步，减少网络开销

## 架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Memory System                           │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    │
│  │     HOT     │    │    WARM     │    │    COLD     │    │
│  │  SESSION    │───▶│   PREFERENCES│───▶│   ARCHIVES   │    │
│  │   STATE     │    │    & STYLE   │    │              │    │
│  └─────────────┘    └─────────────┘    └─────────────┘    │
│        │                  │                   │             │
│        ▼                  ▼                   ▼             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              WAL Log (持久化层)                      │   │
│  │   - write_ahead_log.json                            │   │
│  │   - checkpoint/*.json                                │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 分层结构

### Hot Memory (热内存) - SESSION-STATE.md

当前会话状态，频繁读写

```markdown
# Session State

## Current Context
- topic: 人工智能医疗应用
- platform: wechat
- stage: writing

## User Preferences (Session)
- tone: professional
- length: medium

## Recent Operations
- [14:30] Generated outline
- [14:32] Approved outline
- [14:35] Writing section 1

## Active Tasks
- task_id: task_123
- progress: 60%
```

**文件位置**: `memory/SESSION-STATE.md`

**刷新频率**: 每次操作后

### Warm Memory (温内存) - memory/user-preferences.md

用户偏好和写作风格，长期保持

```markdown
# User Preferences

## Author Profile
- name: 张三
- expertise: [科技, 医疗, AI]
- style: 专业但易懂

## Writing Style
- tone: 严谨、亲切
- length: 1500-2000字
- structure: 故事+数据+结论

## Platform Preferences
- wechat: 
  - format: markdown
  - emoji: 适量
- xiaohongshu:
  - format: html
  - emoji: 大量
  - tags: 3-5个

## Topics of Interest
- AI医疗
- 科技创新
- 行业趋势

## Feedback History
- 2024-01-15: 喜欢数据驱动的文章
- 2024-02-20: 建议增加案例
```

**文件位置**: `memory/user-preferences.md`

**刷新频率**: 用户偏好变化时

### Cold Memory (冷内存) - memory/archives/

长期归档和经验积累

```
memory/archives/
├── 2024/
│   ├── Q1/
│   │   ├── articles/
│   │   └── learnings/
│   └── Q2/
│       ├── articles/
│       └── learnings/
└── patterns/
    ├── successful-topics.json
    └── engagement-metrics.json
```

**文件位置**: `memory/archives/`

**刷新频率**: 定期归档（每周/每月）

## WAL 协议实现

### 日志结构

```json
{
  "version": "1.0.0",
  "log_id": "wal_20240315_143000_001",
  "timestamp": "2024-03-15T14:30:00Z",
  "operations": [
    {
      "op_id": "op_001",
      "type": "UPDATE_PREFERENCE",
      "target": "user-preferences.md",
      "changes": {
        "field": "tone",
        "old_value": "professional",
        "new_value": "casual"
      },
      "status": "COMMITTED"
    }
  ],
  "checkpoint": {
    "id": "ckpt_20240315_143000",
    "memory_state": {
      "session": "active",
      "preferences_synced": true,
      "archives_count": 156
    }
  }
}
```

### 核心操作

#### 1. 写前日志 (Write-Ahead)

```python
# 伪代码示例
async def update_preference(key, value):
    # 1. 先写 WAL 日志
    await wal_log.write({
        "op": "UPDATE_PREFERENCE",
        "key": key,
        "new_value": value,
        "timestamp": now()
    })
    
    # 2. 等待日志刷新到磁盘
    await wal_log.flush()
    
    # 3. 执行实际更新
    await memory.update(key, value)
    
    # 4. 标记操作完成
    await wal_log.mark_committed()
```

#### 2. 检查点 (Checkpoint)

```python
async def create_checkpoint():
    # 创建一致性检查点
    checkpoint = {
        "id": generate_id(),
        "timestamp": now(),
        "memory_state": await get_memory_snapshot()
    }
    
    # 保存检查点
    await save_checkpoint(checkpoint)
    
    # 清理已完成的 WAL 日志
    await wal_log.cleanup()
```

#### 3. 恢复 (Recovery)

```python
async def recover():
    # 1. 找到最后一个有效检查点
    checkpoint = await find_latest_checkpoint()
    
    # 2. 恢复到检查点状态
    await restore_from_checkpoint(checkpoint)
    
    # 3. 重放未完成的 WAL 操作
    await replay_wal_from(checkpoint)
```

## 使用方法

### 命令行接口

```bash
# 查看当前记忆状态
python src/main.py memory status

# 更新用户偏好
python src/main.py memory update --key tone --value casual

# 同步记忆（强制写入磁盘）
python src/main.py memory sync

# 查看记忆历史
python src/main.py memory history --days 7

# 导出记忆
python src/main.py memory export --format json

# 清理旧记忆
python src/main.py memory cleanup --older-than 90d
```

### 编程接口

```python
from src.memory.wal import WALMemory

# 初始化记忆系统
memory = WALMemory(
    base_path="./memory",
    wal_enabled=True,
    sync_interval="5m"
)

# 更新偏好
await memory.update_preference("tone", "professional")

# 获取偏好
preferences = await memory.get_preferences()

# 同步到磁盘
await memory.sync()

# 获取历史
history = await memory.get_history(days=7)
```

## 与 OpenClaw 集成

AIWriteX 的记忆系统与 OpenClaw 的生命周期管理集成：

```json
{
  "openclaw": {
    "memory": {
      "type": "wal",
      "layers": [
        {
          "name": "hot",
          "file": "SESSION-STATE.md",
          "ttl": "session"
        },
        {
          "name": "warm",
          "file": "memory/user-preferences.md",
          "ttl": "90d"
        },
        {
          "name": "cold",
          "file": "memory/archives/",
          "ttl": "unlimited"
        }
      ],
      "syncInterval": "5m",
      "walEnabled": true
    },
    "lifecycle": {
      "enabled": true,
      "stages": [
        "init",
        "planning", 
        "execution",
        "validation",
        "learning",
        "cleanup"
      ]
    }
  }
}
```

## 学习捕获机制

AIWriteX 支持从每次创作中学习：

### 捕获流程

```
创作完成 → 提取模式 → 评分 → 归档
    │         │        │      │
    └─────────┴────────┴──────┘
              学习循环
```

### 捕获内容

```python
class LearningCapture:
    """学习捕获"""
    
    async def capture(self, context):
        # 1. 提取成功模式
        patterns = await self.extract_patterns(context)
        
        # 2. 评分
        score = await self.score(patterns)
        
        # 3. 保存到归档
        if score > threshold:
            await self.archive(patterns)
        
        # 4. 更新用户偏好
        await self.update_preferences(context)
```

### 应用场景

1. **用户反馈学习**: 用户修改内容 → 记住修改模式
2. **成功案例学习**: 高质量文章 → 提取写作模式
3. **平台适配学习**: 发布成功 → 记住平台偏好

## 最佳实践

1. **定期同步**: 设置合适的同步间隔（默认5分钟）
2. **检查点恢复**: 定期创建检查点，便于恢复
3. **归档策略**: 及时归档旧记忆，保持系统性能
4. **隐私保护**: 敏感信息加密存储
5. **容量监控**: 监控记忆存储容量，避免溢出

## 相关文档

- [CORE-EEAT 质量标准](CORE-EEAT.md) - 质量评估
- [工作流详情](02-workflow-details.md) - 7阶段创作流程
- [配置参考](04-configuration.md) - 记忆系统配置
