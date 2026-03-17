# AIWriteX 创作任务队列

任务队列用于管理批量内容创作。OpenClaw 心跳会自动检查并执行待处理任务。

## 任务格式

```
- [ ] 主题 | 平台 | 优先级
```

- **主题**: 文章主题或标题
- **平台**: wechat, xiaohongshu, zhihu, douyin, toutiao, baijiahao
- **优先级**: high, medium, low

## Ready (待处理)

- [ ] 人工智能在医疗领域的应用 | wechat | high
- [ ] 远程办公趋势分析 | xiaohongshu | medium
- [ ] 2024年科技行业回顾 | zhihu | high

## In Progress (执行中)

<!-- 系统自动更新，无需手动编辑 -->

## Blocked (阻塞)

<!-- 需要外部资源或人工介入的任务 -->

## Done (已完成)

<!-- 自动归档，保留最近20条 -->

## 任务管理命令

```bash
# 查看任务列表
bash {baseDir}/scripts/aiwritex.sh task list

# 添加新任务
bash {baseDir}/scripts/aiwritex.sh task add --topic "主题" --platform wechat --priority high

# 查看下一个任务
bash {baseDir}/scripts/aiwritex.sh task next

# 标记当前任务完成
bash {baseDir}/scripts/aiwritex.sh task done

# 清空已完成任务
bash {baseDir}/scripts/aiwritex.sh task clear
```

## 自动执行

OpenClaw 心跳会自动：
1. 每小时检查此队列
2. 按优先级排序待处理任务
3. 执行高优先级任务
4. 更新任务状态
5. 记录执行日志到 `output/task_log.jsonl`
