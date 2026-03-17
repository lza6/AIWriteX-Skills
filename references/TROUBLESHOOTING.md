# AIWriteX 故障排除指南

## 常见问题

---

### 1. API 连接问题

#### 问题：API 请求超时

**症状**：
```
Error: API request timeout after 120s
```

**解决方案**：
1. 检查网络连接
2. 增加超时配置：
   ```yaml
   ai:
     timeout: 300
   ```
3. 尝试使用代理

---

#### 问题：API 密钥无效

**症状**：
```
Error: Invalid API key
```

**解决方案**：
1. 验证 API 密钥正确
2. 检查环境变量：
   ```bash
   echo $AIWRITE_API_KEY
   ```
3. 在 [OpenAI](https://platform.openai.com) 检查密钥状态

---

#### 问题：API 配额不足

**症状**：
```
Error: Insufficient quota
```

**解决方案**：
1. 检查 API 使用量
2. 升级 API 套餐
3. 优化提示词减少 token 使用

---

### 2. 平台发布问题

#### 问题：微信公众号发布失败

**症状**：
```
Error: WeChat publish failed - access_token expired
```

**解决方案**：
1. 刷新 access_token
2. 检查 AppID 和 Secret
3. 确保已开通微信公众号权限

---

#### 问题：小红书发布失败

**症状**：
```
Error: Xiaohongshu publish failed - cookie expired
```

**解决方案**：
1. 重新登录小红书获取 Cookie
2. 更新配置文件中的 Cookie
3. 检查 XSS Token 是否有效

---

### 3. 记忆系统问题

#### 问题：记忆数据无法保存

**症状**：
```
Error: Failed to save memory
```

**解决方案**：
1. 检查数据目录权限
2. 清理旧记忆：
   ```bash
   python src/main.py memory cleanup
   ```
3. 重建记忆数据库：
   ```bash
   python src/main.py memory rebuild
   ```

---

#### 问题：记忆检索失败

**症状**：
```
Error: Memory search failed
```

**解决方案**：
1. 检查 SQLite 数据库完整性
2. 重建索引：
   ```bash
   python src/main.py memory reindex
   ```
3. 查看日志获取详细信息

---

### 4. 任务队列问题

#### 问题：任务无法执行

**症状**：
```
Error: Task execution failed
```

**解决方案**：
1. 检查任务格式是否正确
2. 验证任务优先级
3. 查看任务日志：
   ```bash
   cat tasks/QUEUE.md
   ```

---

### 5. 输出问题

#### 问题：HTML 渲染错误

**症状**：
```
Error: HTML render failed
```

**解决方案**：
1. 检查 Markdown 语法
2. 验证模板文件存在
3. 尝试使用其他主题：
   ```bash
   bash scripts/aiwritex.sh html article.md --theme minimal
   ```

---

### 6. 心跳问题

#### 问题：心跳未触发

**症状**：
- 任务队列未自动处理
- 热点未自动扫描

**解决方案**：
1. 验证心跳配置：
   ```bash
   python src/main.py config get heartbeat.enabled
   ```
2. 手动测试心跳：
   ```bash
   bash scripts/heartbeat.sh
   ```
3. 检查 OpenClaw 心跳设置

---

## 诊断命令

### 1. 完整诊断

```bash
# 运行诊断
python src/main.py diagnose
```

### 2. API 测试

```bash
# 测试 API 连接
python src/main.py test api

# 测试指定 API
python src/main.py test api --model gpt-4
```

### 3. 配置验证

```bash
# 验证配置
python src/main.py config validate

# 查看配置状态
python src/main.py config status
```

### 4. 日志分析

```bash
# 查看最近错误
tail -n 100 logs/aiwritex.log | grep ERROR

# 实时日志
python src/main.py logs --follow
```

---

## 日志级别

| 级别 | 说明 | 使用场景 |
|------|------|----------|
| DEBUG | 详细调试信息 | 排查问题 |
| INFO | 一般信息 | 正常运行时 |
| WARNING | 警告 | 需要注意 |
| ERROR | 错误 | 需要处理 |

---

## 获取帮助

### 1. 查看帮助文档

```bash
# 查看命令帮助
python src/main.py --help

# 查看具体命令帮助
python src/main.py generate --help
```

### 2. 提交问题

如遇到无法解决的问题，请提交 Issue：
- GitHub: https://github.com/iniwap/AIWriteX/issues

### 3. 社区支持

- 中文社区: https://clawd.org.cn
- 官方文档: https://docs.openclaw.ai
