# AIWriteX 模板系统

## 目录结构

```
templates/
├── README.md                    # 本文件
├── article_formats/            # 文章格式模板
│   ├── wechat_long.md
│   ├── xiaohongshu_short.md
│   ├── zhihu_analysis.md
│   └── douyin_script.md
├── writing_styles/             # 写作风格模板
│   ├── formal.yaml
│   ├── casual.yaml
│   ├── humorous.yaml
│   └── professional.yaml
├── hooks/                     # Hook 模板
│   ├── question_hook.md
│   ├── story_hook.md
│   ├── data_hook.md
│   └── emotion_hook.md
└── cta/                      # CTA 模板
    ├── subscribe.yaml
    ├── share.yaml
    └── comment.yaml
```

## 使用方法

### 命令行使用

```bash
# 使用模板生成
aiwritex gen "主题" --template wechat_long
aiwritex gen "主题" --hook question --cta subscribe
```

### 配置默认模板

```yaml
templates:
  default:
    format: wechat_long
    style: casual
    hook: question
    cta: comment
```

## 模板语法

使用 Jinja2 语法：

```jinja2
{{ title }}
{{ content }}
{% for item in items %}
{{ item }}
{% endfor %}
```
