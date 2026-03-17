# AIWriteX 平台发布指南

## 支持的平台

| 平台 | 标识符 | 字数限制 | 特点 | 支持格式 |
|------|--------|----------|------|----------|
| 微信公众号 | wechat | 20000 | 富文本、图文混排 | HTML |
| 小红书 | xiaohongshu | 1000 | 短内容、emoji友好 | Markdown |
| 知乎 | zhihu | 无限制 | 专业长文、Markdown | Markdown |
| 抖音 | douyin | 2000 | 短视频文案 | 纯文本 |
| 头条 | toutiao | 无限制 | 新闻资讯风格 | HTML/Markdown |
| 百家号 | baijiahao | 无限制 | SEO友好 | HTML |

---

## 微信公众号 (WeChat)

### 特点
- 支持富文本格式
- 封面图要求：900x500 像素
- 摘要：120字以内
- 留言互动

### 发布命令
```bash
# 生成并发布到微信公众号
bash scripts/aiwritex.sh generate "主题" --platform wechat

# HTML 美化
bash scripts/aiwritex.sh html article.md --platform wechat --theme modern

# 发布
bash scripts/aiwritex.sh publish article.html --platform wechat
```

### 配置要求
```yaml
wechat:
  appid: ${WECHAT_APPID}
  secret: ${WECHAT_SECRET}
  template_id: your_template_id
```

---

## 小红书 (Xiaohongshu)

### 特点
- 短内容为主（1000字）
- emoji 友好
- 话题标签
- 9图封面

### 发布命令
```bash
# 生成小红书格式
bash scripts/aiwritex.sh generate "主题" --platform xiaohongshu --style casual

# 添加话题标签
bash scripts/aiwritex.sh html article.md --platform xiaohongshu --add-hashtags
```

### 内容技巧
- 开头使用 hook 吸引眼球
- 添加 3-5 个相关话题
- 配合表情符号
- 结尾添加互动 CTA

---

## 知乎 (Zhihu)

### 特点
- 专业长文
- Markdown 支持
- SEO 友好
- 回答排序算法

### 发布命令
```bash
# 生成知乎回答
bash scripts/aiwritex.sh generate "主题" --platform zhihu --style professional

# SEO 优化
bash scripts/aiwritex.sh audit article.md --platform zhihu --strict
```

### 内容技巧
- 使用层级标题
- 添加代码块支持
- 引用权威来源
- 结尾添加扩展阅读

---

## 抖音 (Douyin)

### 特点
- 短视频文案
- 简洁有力
- 节奏感强
- 行动号召

### 发布命令
```bash
# 生成抖音脚本
bash scripts/aiwritex.sh generate "主题" --platform douyin --length short

# 生成视频脚本
bash scripts/aiwritex.sh generate "主题" --platform douyin --format script
```

### 内容技巧
- 开头 3 秒抓注意力
- 每 5 秒一个转折
- 结尾强 CTA
- 配合热门BGM建议

---

## 头条 (Toutiao)

### 特点
- 算法推荐
- 新闻资讯风格
- SEO 友好
- 收益分成

### 发布命令
```bash
# 生成头条文章
bash scripts/aiwritex.sh generate "主题" --platform toutiao --seo

# 审核预览
bash scripts/aiwritex.sh audit article.md --platform toutiao
```

---

## 百家号 (Baijiahao)

### 特点
- SEO 优先
- 百度收录快
- 多平台分发
- 收益机制

### 发布命令
```bash
# 生成百家号文章
bash scripts/aiwritex.sh generate "主题" --platform baijiahao --seo-optimized

# 自动配图
bash scripts/aiwritex.sh html article.md --platform baijiahao --auto-cover
```

---

## 多平台分发

### 一键多平台发布
```bash
# 生成并发布到多个平台
bash scripts/aiwritex.sh generate "主题" \
  --platform wechat,xiaohongshu,zhihu \
  --distribute
```

### 配置多平台
```yaml
publish:
  platforms:
    - wechat
    - xiaohongshu
    - zhihu
  # 发布延迟（秒）
  delay: 60
  # 失败重试
  retry: 3
```

---

## 平台适配建议

| 平台 | 标题长度 | 摘要长度 | 配图建议 | 最佳发布时间 |
|------|----------|----------|----------|--------------|
| 微信 | 64字 | 120字 | 900x500 | 20:00-22:00 |
| 小红书 | 20字 | - | 1:1 方图 | 12:00-14:00 |
| 知乎 | 50字 | - | 16:9 | 周末 |
| 抖音 | 30字 | - | 9:16 | 18:00-21:00 |
| 头条 | 50字 | 100字 | 16:9 | 12:00 |
| 百家号 | 50字 | 100字 | 16:9 | 9:00 |
