# AIWriteX 工作流详细说明

## 7阶段认知工作流

AIWriteX 采用7阶段认知工作流，从话题研究到文章发布全流程自动化。

---

## 阶段 1: Logic Deep Dive - 话题研究

### 功能
- 深度话题研究
- 素材收集与整理
- 竞品分析
- 关键词提取

### 执行命令
```bash
bash scripts/aiwritex.sh generate "主题" --stage logic
```

### 输出
- 话题研究摘要
- 关键素材列表
- 目标受众分析
- 关键词建议

---

## 阶段 2: Creative Blueprint - 创意构思

### 功能
- 标题优化
- 大纲设计
- 角度选择
- 风格定位

### 执行命令
```bash
bash scripts/aiwritex.sh generate "主题" --stage creative
```

### 输出
- 5个备选标题
- 详细文章大纲
- 核心观点提炼
- 风格建议

---

## 阶段 3: Writing - 内容撰写

### 功能
- 初稿生成
- 段落扩展
- 案例嵌入
- 金句点缀

### 执行命令
```bash
bash scripts/aiwritex.sh generate "主题" --stage writing
```

### 输出
- Markdown 格式初稿
- 字数统计
- 段落结构分析

---

## 阶段 4: Review - 质量审查

### 功能
- 内容审核
- 逻辑检查
- 可读性评估
- 改进建议

### 执行命令
```bash
bash scripts/aiwritex.sh generate "主题" --stage review
```

### 输出
- 质量评分 (0-100)
- 问题清单
- 改进建议列表

---

## 阶段 5: Visual - 视觉设计

### 功能
- HTML 美化
- 配图建议
- 排版优化
- 平台适配

### 执行命令
```bash
bash scripts/aiwritex.sh html article.md --theme glassmorphism
```

### 输出
- HTML 文件
- CSS 样式
- 配图建议

---

## 阶段 6: Audit - SEO 审计

### 功能
- SEO 评分
- E-E-A-T 评估
- 关键词密度检查
- 可读性分析

### 执行命令
```bash
bash scripts/aiwritex.sh audit article.md --strict
```

### 输出
- SEO 评分报告
- CORE-EEAT 评分
- 优化建议

---

## 阶段 7: Persistence - 保存发布

### 功能
- 文件保存
- 历史记录
- 记忆归档
- 发布就绪

### 执行命令
```bash
bash scripts/aiwritex.sh publish article.md --platform wechat
```

### 输出
- 保存到 output 目录
- 更新历史记录
- 记忆系统归档

---

## 完整工作流示例

```bash
# 方式1: 一键完整生成
bash scripts/aiwritex.sh generate "AI发展趋势" --platform wechat

# 方式2: 分阶段生成
bash scripts/aiwritex.sh generate "AI发展趋势" --stage logic
bash scripts/aiwritex.sh generate "AI发展趋势" --stage creative
bash scripts/aiwritex.sh generate "AI发展趋势" --stage writing
bash scripts/aiwritex.sh generate "AI发展趋势" --stage review
bash scripts/aiwritex.sh html output/article.md --platform wechat
bash scripts/aiwritex.sh audit output/article.md
bash scripts/aiwritex.sh publish output/article.html --platform wechat
```

---

## 工作流配置

在 `config.yaml` 中配置工作流：

```yaml
workflow:
  # 自动执行所有阶段
  auto_complete: true
  
  # 跳过的阶段
  skip_stages: []
  
  # 每个阶段的超时时间（秒）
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
```
