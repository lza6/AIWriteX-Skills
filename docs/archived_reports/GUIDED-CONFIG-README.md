# AIWriteX 引导式配置系统

## ✨ 新功能概览

### 🎯 引导式配置向导 (`scripts/config_wizard.py`)

通过对话一问一答完成配置，**无需手动编辑配置文件**。

#### 特色功能

1. **智能输入识别**
   - 直接粘贴 API Key → 自动识别为密钥
   - 直接粘贴 URL → 自动识别为API地址
   - 输入模型名称 → 自动识别并推荐相关配置

2. **自动模型推荐**
   - 根据URL自动检测提供商（OpenAI、DeepSeek、Anthropic等）
   - 推荐该平台的流行模型
   - 支持自定义模型输入

3. **交互式问答流程**
   ```
   📌 步骤 1: API 配置
   AIWriteX 支持两种方式：
     1️⃣  使用外部 API（更快更稳定）
     2️⃣  使用 OpenClaw 内置 AI（零配置）

   请选择 (1/2/跳过): 1

   💡 提示：您可以随时粘贴 API Key 或 URL，我会自动识别

   请提供以下任一项（我会自动识别）：
     • API Key（如：sk-...）
     • API URL（如：https://api.xxx.com/v1）
     • 模型名称（如：deepseek-v3）

   📝 请粘贴: sk-xxxxxxxxxxxxxxxx
     ✅ 识别到 API Key
   ```

4. **配置预览与确认**
   - 保存前显示配置摘要
   - 确认后一键保存
   - 支持随时取消

#### 使用方法

```bash
# 启动配置向导
python scripts/config_wizard.py

# 查看当前配置状态
python scripts/config_wizard.py --status

# 重置配置到默认值
python scripts/config_wizard.py --reset
```

#### 智能识别支持

| 输入内容 | 自动识别 | 处理方式 |
|---------|---------|---------|
| `https://api.deepseek.com/v1` | API URL | 推荐DeepSeek模型列表 |
| `sk-abc123...` | API Key | 询问URL并推荐模型 |
| `deepseek-v3` | 模型名称 | 询问URL和Key |
| `gpt-4` | 模型名称 | 推荐OpenAI配置 |

---

### 🖥️ 交互式创作中心 (`scripts/interactive_cli.py`)

提供友好的菜单式界面，替代传统命令行参数。

#### 功能菜单

```
📋 主菜单
  1️⃣  📝 开始创作文章
  2️⃣  🔥 获取热点话题
  3️⃣  📊 查看趋势分析
  4️⃣  🎨 转换文章格式
  5️⃣  ⚙️  配置向导
  6️⃣  📖 使用帮助
  0️⃣  🚪 退出
```

#### 创作流程示例

```
📌  开始创作文章
──────────────────────────────────
💭 请输入文章主题/话题: 人工智能在医疗领域的应用

📝 选择发布平台:
  1. 微信公众号 (wechat)
  2. 小红书 (xiaohongshu)
  3. 知乎 (zhihu)
  ...

请选择 (1-7): 1

📏 选择文章长度:
  1. 短文 (~500字)
  2. 标准 (~1000字)
  3. 长文 (~2000字)
  ...

请选择 (1-5): 3

📋 创作参数:
  主题: 人工智能在医疗领域的应用
  平台: wechat
  字数: 1600 - 2400

确认开始创作? (Y/n): Y

🚀 开始创作...
[AI开始生成文章...]
```

---

### 🚀 快速启动脚本 (`aiwritex.bat` / `aiwritex.sh`)

一键启动交互式界面，无需记忆命令。

#### Windows 使用

```bash
aiwritex.bat
```

#### Mac/Linux 使用

```bash
./aiwritex.sh
```

#### 快捷功能

- 直接输入主题 → 快速开始创作
- 数字选择 → 进入对应功能
- 0 → 退出

---

## 📚 使用场景对比

### 场景1：首次使用

**传统方式：**
1. 编辑 config.yaml
2. 查找API文档
3. 手动填写配置项
4. 容易出错

**引导式配置：**
1. 运行 `aiwritex.bat` 或 `python scripts/config_wizard.py`
2. 粘贴 API Key
3. 选择推荐选项
4. 完成！

### 场景2：快速创作

**传统方式：**
```bash
run.bat generate "主题" --platform wechat --min-length 800 --max-length 2000
```

**交互式方式：**
1. 运行 `aiwritex.bat`
2. 选择 `3` (快速创作)
3. 输入主题
4. 选择平台和字数
5. 完成！

### 场景3：查看热点

**传统方式：**
```bash
run.bat trend --limit 10
```

**交互式方式：**
1. 运行 `aiwritex.bat`
2. 选择 `4` (查看热点)
3. 选择热点来源
4. 完成！

---

## 🎨 设计灵感来源

引导式配置系统参考了以下优秀skills的设计理念：

1. **easy-openclaw-1.0.0**
   - 分层轮次配置（第1轮、第2轮、第3轮）
   - 先问后执行原则
   - 固定格式用户回复

2. **ping-me-1.0.2**
   - 自然语言解析
   - 自动检测输入类型
   - 简洁的用户确认

3. **feishu-drive-1.0.0**
   - 快速启动指南
   - 步骤化配置流程
   - 冒烟测试验证

---

## 🔧 技术实现

### 输入类型检测算法

```python
def detect_input_type(self, user_input: str) -> Tuple[str, str]:
    """智能识别用户输入类型"""
    user_input = user_input.strip()
    
    # 检查是否是URL
    if user_input.startswith(('http://', 'https://')):
        return ('api_url', user_input)
    
    # 检查是否是API Key
    for pattern, key_type in self.KEY_PATTERNS:
        if re.match(pattern, user_input):
            return ('api_key', user_input)
    
    # 检查是否是模型名称
    for model_id, model_name, _ in self.POPULAR_MODELS:
        if user_input.lower() in [model_id.lower(), model_name.lower()]:
            return ('model', model_id)
    
    return ('unknown', user_input)
```

### 模型推荐算法

```python
def suggest_model(self, api_url: str) -> List[Tuple[str, str]]:
    """根据API URL推荐模型"""
    provider = self.detect_api_provider(api_url)
    
    suggestions = []
    for model_id, model_name, url_pattern in self.POPULAR_MODELS:
        if provider in url_pattern.lower():
            suggestions.append((model_id, model_name))
    
    return suggestions
```

---

## ✅ 更新清单

- [x] 创建 `scripts/config_wizard.py` - 交互式配置向导
- [x] 创建 `scripts/interactive_cli.py` - 交互式创作中心
- [x] 创建 `aiwritex.bat` - Windows快速启动脚本
- [x] 创建 `aiwritex.sh` - Linux/Mac快速启动脚本
- [x] 更新 `SKILL.md` - 添加引导式配置说明
- [x] 更新 `README.md` - 添加新功能介绍
- [x] 智能识别 API Key、URL、模型名称
- [x] 根据URL自动推荐模型列表
- [x] 一问一答式配置流程

---

## 🚀 下一步计划

1. **语音交互** - 支持语音输入配置
2. **历史记录** - 记住用户的常用配置
3. **模板推荐** - 根据主题自动推荐文章模板
4. **智能纠错** - 配置错误时自动建议修复方案

---

**让配置像对话一样简单！** 🎉
