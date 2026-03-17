# Changelog

All notable changes to this project will be documented in this file.

## [33.0.0] - 2026-03-17

### Added
- OpenClaw trigger 关键词优化（18个关键词 + 4个正则模式）
- Mermaid 工作流图
- references/ 参考文档目录
- templates/ 模板系统
- RELEASE_NOTES.md 版本发布说明
- 分层记忆系统文档

### Fixed
- 修复 task_queue.py priority 类型错误
- 修复 config.yaml 重复 model 字段
- 修复 deep_research.py API URL

### Improved
- README.md 完善
- SKILL.md OpenClaw 规范适配
- _meta.json 规范字段完善
- 心跳检查稳定性

## [31.7.0] - 2026-XX-XX

### Added
- 7阶段认知工作流
- 多平台发布支持
- 质量审计系统
- 去AI化处理
- 热点爬取功能

## [31.6.0] - 2026-XX-XX

### Added
- CLI 命令行工具
- 任务队列系统
- 心跳机制

---

**迁移指南**: 旧版本用户请确保配置 AIWRITE_API_KEY 环境变量。
