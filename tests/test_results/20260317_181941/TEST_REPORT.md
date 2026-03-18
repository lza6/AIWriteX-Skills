# AIWriteX 测试报告

**测试时间**: 2026-03-17T18:19:41.094404

## 测试摘要

| 指标 | 数值 |
|------|------|
| 总测试数 | 8 |
| 通过 | 4 |
| 失败 | 1 |
| 跳过 | 3 |

## 测试详情

### ✅ config_loading

- **状态**: passed
- **消息**: 配置加载成功
- **时间**: 2026-03-17T18:19:42.246211

### ✅ llm_connection

- **状态**: passed
- **消息**: API连接成功
- **时间**: 2026-03-17T18:19:49.048363

### ❌ article_generation

- **状态**: failed
- **消息**: [API_ERROR] Request failed: HTTPSConnectionPool(host='api.kilo.ai', port=443): Max retries exceeded with url: /api/gateway/chat/completions (Caused by ProxyError('Unable to connect to proxy', NewConnectionError('<urllib3.connection.HTTPSConnection object at 0x00000246B08C2390>: Failed to establish a new connection: [WinError 10061] 由于目标计算机积极拒绝，无法连接。'))) - Details: {'status_code': None, 'response': None}
- **时间**: 2026-03-17T18:20:31.050198

### ⏭️ quality_audit

- **状态**: skipped
- **消息**: 没有测试文章
- **时间**: 2026-03-17T18:20:32.056552

### ⏭️ humanize

- **状态**: skipped
- **消息**: 没有测试文章
- **时间**: 2026-03-17T18:20:33.077418

### ⏭️ html_package

- **状态**: skipped
- **消息**: 没有测试文章
- **时间**: 2026-03-17T18:20:34.092202

### ✅ context_health

- **状态**: passed
- **消息**: 上下文健康检查成功
- **时间**: 2026-03-17T18:20:35.116773

### ✅ image_generation

- **状态**: passed
- **消息**: ComfyUI 连接成功
- **时间**: 2026-03-17T18:20:36.448424


## 生成的文件

- 测试日志: `test_log.txt`
- 测试报告: `test_report.json`
- 生成的测试文章: `test_article.md`
- 去AI化文章: `humanized_article.md`
- HTML封装: `article_wechat.html`
- 审计报告: `audit_report.json`

---
*测试由 AIWriteX 自动生成*
