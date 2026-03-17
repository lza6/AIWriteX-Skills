# AIWriteX 创作任务队列

> 参考: Agent Autonomy Kit 任务队列最佳实践
> 将被动等待转变为主动工作

---

## 🚀 Ready (可执行)

任何智能体都可以拾取这些任务。

### 高优先级
- [ ] 人工智能在医疗领域的应用 | 平台: wechat | 字数: 1500-2500 | 截止: 2026-03-20
- [ ] 远程办公趋势分析 | 平台: xiaohongshu | 字数: 500-800 | 截止: 2026-03-18

### 中优先级
- [ ] 2024年科技行业回顾 | 平台: zhihu | 字数: 2000-3000
- [ ] 数字化转型指南 | 平台: toutiao | 字数: 1000-2000

### 低优先级
- [ ] 个人效率提升技巧 | 平台: douyin | 字数: 300-500
- [ ] 读书笔记: 《原则》 | 平台: wechat | 字数: 800-1500

---

## 🔄 In Progress (执行中)

<!-- 执行时自动更新: 标记 @agentname 表示谁在执行 -->
- [ ] @aiwritex: 生成人工智能医疗应用文章 (开始: 2026-03-15 10:00)

---

## 🚧 Blocked (阻塞)

<!-- 等待外部资源 -->
- [ ] 需要 API Key 配置 | 等待: 用户配置 IMAGE_API_KEY
- [ ] 微信公众号发布 | 等待: 用户认证

---

## ✅ Done Today (今日完成)

<!-- 自动归档 -->
- [x] 2026-03-15 09:30: 抓取今日微博热点
- [x] 2026-03-15 09:45: 生成热点分析报告

---

## 📝 任务格式规范

```markdown
- [ ] 任务标题 | 平台: {wechat|xiaohongshu|zhihu|douyin|toutiao} | 字数: MIN-MAX | 截止: YYYY-MM-DD
```

**平台选项**:
- `wechat` - 微信公众号
- `xiaohongshu` - 小红书
- `zhihu` - 知乎
- `douyin` - 抖音
- `toutiao` - 今日头条
- `baijiahao` - 百家号

**优先级标记**:
- 🔴 高优先级 - 截止日临近或重要内容
- 🟡 中优先级 - 常规内容
- 🟢 低优先级 - 可选内容

---

## 🤖 执行规则

1. **任何智能体都可以拾取 Ready 任务**
2. **执行时标记自己**: `@agentname: 任务标题`
3. **完成时移动到 Done Today**
4. **发现新任务时添加到 Ready**

---

## 💡 批量创作模式

要批量处理队列中的所有任务:

```bash
# 处理所有 Ready 任务
python run.sh queue process-all

# 处理特定数量的任务
python run.sh queue process --limit 5

# 按优先级处理
python run.sh queue process --priority high
```

---

## 📊 队列统计

```bash
# 查看队列统计
python run.sh queue stats

# 预期输出:
# Ready: 5 (高: 2, 中: 2, 低: 1)
# In Progress: 1
# Blocked: 2
# Done Today: 2
```

---

## 🔄 自动化工作流

在 `HEARTBEAT.md` 中配置自动处理:

```markdown
### 任务队列处理
运行: `python -m src.core.task_queue`
- 检查 `tasks/QUEUE.md` 中的 Ready 任务
- 每次最多处理 3 个
- 更新状态并记录进度
```

每次心跳时自动执行队列中的任务，无需人工干预。

---

## 🎯 自然语言触发

作为用户，你可以直接说:

| 需求 | 示例 |
|------|------|
| 添加任务 | "添加任务: 写一篇关于AI的文章" |
| 查看队列 | "查看任务队列" / "有什么待办" |
| 批量创作 | "批量处理队列" / "执行所有任务" |
| 清空完成 | "清空已完成的任务" |

---

**记住**: 任务队列是主动工作的基础。保持队列中有足够的任务，让 AI 持续创造价值！
