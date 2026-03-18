# 故障排除指南

本文档介绍常见问题的排查和解决方法。

## 常见问题

### 1. API 调用失败

**症状**：
```
Error: API request failed
```

**排查步骤**：

1. 检查 API 密钥配置
```bash
echo $AIWRITE_API_KEY
```

2. 测试 API 连接
```bash
python -c "from src.core.llm_client import LLMClient; c = LLMClient(); print(c.test())"
```

3. 检查网络连接
```bash
ping api.example.com
```

**解决方案**：
- 确认 API 密钥正确
- 检查网络是否可达
- 尝试更换 API 地址

### 2. 内容生成失败

**症状**：
```
Error: Failed to generate content
```

**排查步骤**：

1. 检查日志
```bash
tail -f logs/aiwritex.log
```

2. 验证输入参数
```bash
python src/main.py generate "测试" --verbose
```

**解决方案**：
- 检查主题是否为空
- 调整内容长度限制
- 查看详细错误日志

### 3. 平台发布失败

**症状**：
```
Error: Failed to publish to wechat
```

**排查步骤**：

1. 检查平台配置
```bash
python src/main.py config show | grep wechat
```

2. 验证 AppID 和 Secret
```bash
python -c "from src.publishers.wechat import WechatPublisher; p = WechatPublisher(); print(p.test_auth())"
```

**解决方案**：
- 确认 AppID 和 Secret 正确
- 检查平台权限
- 查看平台 API 文档

### 4. 热点抓取失败

**症状**：
```
Error: Failed to crawl trends
```

**排查步骤**：

1. 检查爬虫配置
```bash
python src/main.py config show | grep scraper
```

2. 测试单个来源
```bash
python src/main.py scrape --source weibo --debug
```

**解决方案**：
- 检查网络访问
- 确认来源网站可访问
- 调整抓取频率

### 5. 记忆系统异常

**症状**：
```
Error: Memory system failed
```

**排查步骤**：

1. 检查数据库
```bash
python -c "from src.database.manager import DBManager; DBManager().health_check()"
```

2. 查看记忆日志
```bash
tail -f logs/memory.log
```

**解决方案**：
- 重建数据库索引
- 清理过期数据
- 调整存储大小

## 性能问题

### 响应速度慢

**排查**：
1. 检查 API 响应时间
2. 查看网络延迟
3. 分析缓存命中率

**优化建议**：
- 启用缓存
- 增加超时时间
- 优化内容长度

### 内存占用高

**排查**：
```bash
python src/main.py heartbeat --memory-profile
```

**优化建议**：
- 减少并发任务数
- 清理历史数据
- 调整缓存大小

## 日志分析

### 查看日志

```bash
# 实时日志
tail -f logs/aiwritex.log

# 错误日志
grep ERROR logs/aiwritex.log

# 最近 100 行
tail -n 100 logs/aiwritex.log
```

### 日志级别

```yaml
logging:
  level: DEBUG   # DEBUG/INFO/WARNING/ERROR
```

## 诊断工具

### 健康检查

```bash
# 运行健康检查
python src/main.py heartbeat --check

# 详细诊断
python src/main.py heartbeat --check --verbose
```

### 配置验证

```bash
# 验证配置
python src/main.py config validate

# 查看配置
python src/main.py config show
```

## 联系支持

如果问题仍未解决：

1. 收集日志：`python src/main.py debug --collect-logs`
2. 提交 Issue：https://github.com/iniwap/AIWriteX/issues
3. 加入社区：https://clawd.org.cn

---

*本文档是 AIWriteX 参考文档的一部分。*
