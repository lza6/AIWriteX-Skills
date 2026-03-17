# AIWriteX 配置参考

## 配置文件位置

AIWriteX 使用 YAML 格式配置文件：

- **全局配置**: `~/.aiwritex/config.yaml`
- **项目配置**: `{skill_dir}/config.yaml`
- **环境变量**: 优先级高于配置文件

---

## 完整配置示例

```yaml
# AIWriteX 配置文件

# ==================== AI 配置 ====================
ai:
  # API 配置
  api_key: ${AIWRITE_API_KEY}
  api_url: ${AIWRITE_API_URL:-https://api.openai.com/v1}
  model: ${AIWRITE_MODEL:-gpt-4}
  
  # API 参数
  temperature: 0.7
  max_tokens: 4000
  top_p: 1.0
  frequency_penalty: 0.0
  presence_penalty: 0.0
  
  # 请求设置
  timeout: 120
  retry: 3
  retry_delay: 2

# ==================== 平台配置 ====================
platforms:
  # 微信公众号
  wechat:
    enabled: true
    appid: ${WECHAT_APPID}
    secret: ${WECHAT_SECRET}
    template_id: ""
    auto_publish: false
    
  # 小红书
  xiaohongshu:
    enabled: true
    cookie: ""
    xsec_token: ""
    
  # 知乎
  zhihu:
    enabled: true
    cookie: ""
    
  # 抖音
  douyin:
    enabled: false
    
  # 头条
  toutiao:
    enabled: false
    
  # 百家号
  baijiahao:
    enabled: false

# ==================== 内容配置 ====================
content:
  # 默认设置
  default_platform: wechat
  default_style: modern
  default_length: medium
  
  # 质量设置
  quality_threshold: 80
  min_quality_score: 60
  auto_audit: true
  
  # 长度设置
  length:
    short: 800
    medium: 2000
    long: 5000
    
  # 风格设置
  style:
    formal:
      emoji: false
      first_person: false
    casual:
      emoji: true
      first_person: true
    professional:
      emoji: false
      first_person: false
    humorous:
      emoji: true
      first_person: true

# ==================== 工作流配置 ====================
workflow:
  # 自动执行
  auto_complete: true
  
  # 跳过阶段
  skip_stages: []
  
  # 超时设置（秒）
  timeout:
    logic: 60
    creative: 30
    writing: 120
    review: 30
    visual: 30
    audit: 30
    persistence: 10
    
  # 质量阈值
  quality_threshold: 80

# ==================== 记忆系统配置 ====================
memory:
  # 启用记忆
  enabled: true
  
  # 分层设置
  tiers:
    hot:
      max_items: 50
      ttl: 3600  # 秒
    warm:
      max_items: 100
      ttl: 86400  # 秒
    cold:
      max_items: 500
      ttl: 2592000  # 秒
      
  # 自动清理
  auto_cleanup: true
  cleanup_interval: 3600  # 秒

# ==================== 心跳配置 ====================
heartbeat:
  # 启用心跳
  enabled: true
  
  # 间隔
  every: 60m
  
  # 活跃时间
  active_hours:
    start: "06:00"
    end: "23:00"
    
  # 心跳任务
  tasks:
    - check_queue
    - scan_trends
    - cleanup_memory

# ==================== 任务队列配置 ====================
task_queue:
  # 队列文件
  file: tasks/QUEUE.md
  
  # 最大并发
  max_concurrent: 3
  
  # 失败重试
  max_retries: 3
  retry_delay: 300
  
  # 优先级
  priority:
    high: 1
    medium: 2
    low: 3

# ==================== 输出配置 ====================
output:
  # 输出目录
  dir: output
  
  # 文件格式
  format:
    source: markdown
    html: true
    
  # 文件命名
  naming:
    prefix: "${date}_${time}_"
    include_platform: true
    
  # 自动清理
  auto_cleanup: true
  keep_days: 30

# ==================== 日志配置 ====================
logging:
  # 日志级别
  level: INFO  # DEBUG, INFO, WARNING, ERROR
  
  # 日志文件
  file: logs/aiwritex.log
  max_size: 10485760  # 10MB
  backup_count: 5
  
  # 控制台输出
  console: true

# ==================== 代理配置 ====================
proxy:
  # 启用代理
  enabled: false
  
  # 代理地址
  http: ""
  https: ""
  
  # 认证
  username: ""
  password: ""
```

---

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `AIWRITE_API_KEY` | AI API 密钥 | - |
| `AIWRITE_API_URL` | API 地址 | https://api.openai.com/v1 |
| `AIWRITE_MODEL` | 模型名称 | gpt-4 |
| `WECHAT_APPID` | 微信 AppID | - |
| `WECHAT_SECRET` | 微信 Secret | - |
| `IMG_API_KEY` | 图片 API 密钥 | - |

---

## 配置优先级

1. **环境变量** (最高)
2. **命令行参数**
3. **项目配置** (`{skill_dir}/config.yaml`)
4. **全局配置** (`~/.aiwritex/config.yaml`)
5. **默认值** (最低)

---

## 配置命令

```bash
# 查看当前配置
python src/main.py config status

# 交互式配置向导
python src/main.py config wizard

# 设置配置项
python src/main.py config set ai.model gpt-4
python src/main.py config set content.default_platform wechat

# 验证配置
python src/main.py config validate

# 导出配置
python src/main.py config export

# 导入配置
python src/main.py config import config.yaml
```
