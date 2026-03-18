# AIWriteX MCP 集成指南

本文档介绍如何为 AIWriteX 集成 MCP (Model Context Protocol) 服务，增强内容创作能力。

## 什么是 MCP

MCP (Model Context Protocol) 是一个开放协议，允许 AI 模型与外部工具和服务进行标准化交互。通过 MCP 集成，AIWriteX 可以：

- 抓取网页内容并转换为 Markdown
- 访问浏览器自动化能力
- 使用外部知识库
- 调用各种 MCP 工具

## 支持的 MCP 服务

### 1. 网页抓取服务 (mcp-server-fetch)

将 HTML 网页转换为 Markdown 格式，便于 AI 处理。

**安装**:
```bash
uvx mcp-server-fetch
```

**使用场景**:
- 抓取竞争对手文章
- 收集参考资料
- 提取网页数据

### 2. 浏览器自动化 (Playwright)

通过 Playwright 控制浏览器，执行复杂的网页操作。

**安装**:
```bash
npx @playwright/mcp@latest
```

**使用场景**:
- 自动化登录平台
- 抓取动态内容
- 表单自动填写

### 3. 记忆服务 (memory)

持久化存储和检索信息。

**安装**:
```bash
# 参考 mcp-memory 官方文档
```

**使用场景**:
- 存储用户偏好
- 记住历史交互
- 跨会话记忆

### 4. 中国热点服务 (pulse-cn-mcp)

获取中国互联网实时热门内容。

**安装**:
```bash
npx -y pulse-cn-mcp
```

**支持平台**:
- 微博热搜
- 今日头条
- 澎湃新闻
- 知乎
- 等等 18 个平台

## OpenClaw 中配置 MCP

### 方式 1: 通过配置文件

在 OpenClaw 配置文件中添加 MCP 服务：

```json
{
  "mcpServers": {
    "fetch": {
      "command": "uvx",
      "args": ["mcp-server-fetch"]
    },
    "pulse-cn": {
      "command": "npx",
      "args": ["-y", "pulse-cn-mcp"]
    }
  }
}
```

### 方式 2: 通过环境变量

```bash
# MCP 服务配置
export MCP_FETCH_ENABLED=true
export MCP_BROWSER_ENABLED=true
```

## MCP 工具在 AIWriteX 中的应用

### 1. 热点发现增强

使用 `pulse-cn-mcp` 获取更全面的热点数据：

```python
# 示例：调用中国热点 MCP
from mcp_tools import PulseCNMCP

# 获取微博热搜
trending = await pulse_cn.get_weibo_trending()
```

### 2. 素材收集增强

使用 `mcp-server-fetch` 抓取参考文章：

```python
# 示例：抓取网页内容
from mcp_tools import WebFetchTool

# 抓取指定 URL
content = await web_fetch.fetch("https://example.com/article")
```

### 3. 内容验证

使用浏览器自动化验证内容：

```python
# 示例：检查链接有效性
from mcp_tools import BrowserTool

# 检查文章中的链接
results = await browser.check_links(article_links)
```

## MCP 服务状态检查

### 检查 MCP 服务状态

```bash
python src/main.py mcp status
```

输出示例：

```
🔌 MCP 服务状态

✅ fetch: 已连接
❌ memory: 未连接
✅ pulse-cn: 已连接
⏳ playwright: 启动中
```

### 重启 MCP 服务

```bash
# 重启单个服务
python src/main.py mcp restart fetch

# 重启所有服务
python src/main.py mcp restart all
```

## 故障排除

### 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| MCP 服务无法启动 | 缺少依赖 | 运行 `pip install` 安装依赖 |
| 服务连接失败 | 端口被占用 | 检查端口或更换端口 |
| 工具调用超时 | 网络问题 | 检查网络连接 |
| 权限不足 | 需要配置认证 | 配置相应的 API 密钥 |

### 日志查看

```bash
# 查看 MCP 日志
tail -f logs/mcp.log
```

## 高级配置

### 自定义 MCP 服务

如果需要添加自定义 MCP 服务：

1. 创建 MCP 服务配置文件
2. 实现服务接口
3. 注册到 AIWriteX

```python
# 自定义 MCP 服务示例
class MyCustomMCP:
    name = "my_custom_service"
    description = "自定义服务描述"
    
    async def execute(self, params):
        # 实现逻辑
        pass

# 注册服务
mcp_registry.register(MyCustomMCP)
```

### MCP 代理配置

在企业环境中，可能需要通过代理访问 MCP 服务：

```bash
export HTTP_PROXY=http://proxy.example.com:8080
export HTTPS_PROXY=http://proxy.example.com:8080
```

## 性能优化

### 连接池

对于频繁调用的 MCP 服务，启用连接池：

```python
# 配置连接池
mcp_config = {
    "connection_pool": {
        "max_connections": 10,
        "timeout": 30
    }
}
```

### 缓存策略

对不经常变化的数据启用缓存：

```python
# 启用缓存
cache_config = {
    "enabled": True,
    "ttl": 3600,  # 1小时
    "max_size": 100
}
```

## 安全注意事项

1. **敏感信息**: 不要在配置文件中明文存储 API 密钥
2. **网络隔离**: 建议在隔离网络中运行 MCP 服务
3. **权限控制**: 限制 MCP 服务的文件访问权限
4. **审计日志**: 记录所有 MCP 调用以便审计

## 相关文档

- [MCP 官方文档](https://modelcontextprotocol.io/)
- [OpenClaw MCP 集成](https://docs.openclaw.ai/mcp)
- [01-trigger-rules.md](01-trigger-rules.md) - 触发规则详解
- [08-step-by-step.md](08-step-by-step.md) - 详细步骤指南
