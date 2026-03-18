# 配置参考

本文档详细介绍 AIWriteX 的所有配置选项。

## 配置文件位置

AIWriteX 使用以下配置文件（按优先级）：

1. `config.yaml` - 主配置文件
2. `~/.aiwritex/config.yaml` - 用户级配置
3. 环境变量 - 最高优先级

## 完整配置示例

```yaml
# AIWriteX 配置文件

# AI 配置
ai:
  api_key: ${AIWRITE_API_KEY}      # API 密钥
  api_url: ${AIWRITE_API_URL}       # API 地址
  model: deepseek-v3                # 使用模型
  temperature: 0.7                   # 生成温度
  max_tokens: 4000                  # 最大 token 数

# 内容配置
content:
  default_platform: wechat          # 默认平台
  min_length: 800                   # 最小字数
  max_length: 3000                  # 最大字数
  quality_threshold: 80             # 质量阈值

# 阶段配置
stages:
  writing:
    persona_framework: "设定：你是一位拥有10年经验的资深主编..."
    golden_opening: "前100字必须具'核爆级'钩子..."
    value_rules: "1. 绝对去水印..."
  
  audit:
    enable_eeat: true               # 启用 E-E-A-T 评估
    enable_seo: true                # 启用 SEO 检查
    enable_humanize: true           # 启用人机优化

# 心跳配置
heartbeat:
  enabled: true
  every: 60m                       # 运行间隔
  active_hours:
    start: "06:00"
    end: "23:00"

# 任务队列配置
task_queue:
  enabled: true
  max_retries: 3
  timeout: 300

# 记忆系统配置
memory:
  enabled: true
  type: tiered
  layers:
    hot:
      max_size: 1000               # 热存储大小
    warm:
      max_size: 5000               # 温存储大小
    cold:
      max_size: 50000              # 冷存储大小

# 缓存配置
cache:
  enabled: true
  ttl: 3600                        # 缓存时间（秒）
  max_size: 100                    # 最大缓存数

# 平台配置
platforms:
  wechat:
    enabled: true
    appid: ${WECHAT_APPID}
    secret: ${WECHAT_SECRET}
  
  xiaohongshu:
    enabled: true
  
  zhihu:
    enabled: true

# 日志配置
logging:
  level: INFO                      # 日志级别
  file: logs/aiwritex.log         # 日志文件
  max_size: 10MB                  # 单文件大小限制
  backup_count: 5                  # 备份文件数
```

## 环境变量

| 变量名 | 必需 | 默认值 | 说明 |
|--------|------|--------|------|
| `AIWRITE_API_KEY` | ❌ | - | API 密钥，不配置则使用 OpenClaw AI |
| `AIWRITE_API_URL` | ❌ | kilo.ai | API 地址 |
| `AIWRITE_MODEL` | ❌ | deepseek-v3 | 使用模型 |
| `WECHAT_APPID` | ❌ | - | 微信公众号 AppID |
| `WECHAT_SECRET` | ❌ | - | 微信公众号 Secret |
| `IMG_API_KEY` | ❌ | - | 图像生成 API |

## 配置项详解

### AI 配置

```yaml
ai:
  api_key: ${AIWRITE_API_KEY}
  api_url: ${AIWRITE_API_URL}
  model: deepseek-v3
  temperature: 0.7      # 0.0-1.0，越高越有创意
  max_tokens: 4000       # 最大生成 token 数
```

### 内容配置

```yaml
content:
  default_platform: wechat   # wechat/xiaohongshu/zhihu/douyin/toutiao
  min_length: 800           # 最小字数
  max_length: 3000          # 最大字数
  quality_threshold: 80     # 质量阈值 0-100
```

### 阶段配置

```yaml
stages:
  writing:
    persona_framework: |      # 人设框架
      设定：你是一位拥有10年经验的资深主编...
    golden_opening: |       # 黄金开头
      前100字必须具'核爆级'钩子...
    value_rules: |          # 价值规则
      1. 绝对去水印...
      2. 提供实操价值...
```

### 记忆系统配置

```yaml
memory:
  enabled: true
  type: tiered              # tiered/simple
  layers:
    hot:                   # 热存储（内存）
      max_size: 1000
    warm:                  # 温存储（SSD）
      max_size: 5000
    cold:                  # 冷存储（HDD）
      max_size: 50000
```

### 平台配置

```yaml
platforms:
  wechat:
    enabled: true
    appid: ${WECHAT_APPID}
    secret: ${WECHAT_SECRET}
    template_id:           # 公众号模板 ID
```

## 配置优先级

配置按以下优先级生效（高 → 低）：

1. 环境变量
2. 命令行参数
3. 用户级配置 `~/.aiwritex/config.yaml`
4. 项目级配置 `config.yaml`
5. 默认值

## 配置验证

```bash
# 验证配置
python src/main.py config validate

# 查看当前配置
python src/main.py config show

# 配置向导
python src/main.py config wizard
```

---

*本文档是 AIWriteX 参考文档的一部分。*
