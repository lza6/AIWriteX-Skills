# AIWriteX 测试套件

本文档说明AIWriteX项目的测试结构和如何运行测试。

## 目录结构

```
tests/
├── README.md                 # 本文件
├── run_tests.py             # 统一测试运行器
├── __init__.py              # 测试包初始化
│
├── unit/                    # 单元测试
│   ├── test_logger.py
│   ├── test_config.py
│   ├── test_exceptions.py
│   └── ...
│
├── integration/             # 集成测试
│   ├── comprehensive_test.py       # 全面测试套件
│   ├── test_actual_api.py          # 实际API测试
│   ├── test_new_features.py        # 新功能测试
│   ├── test_v2.1_features.py       # V2.1功能测试
│   └── verify_upgrades.py          # 升级验证
│
├── e2e/                     # 端到端测试
│   ├── test_end_to_end.py
│   ├── test_workflow.py
│   ├── test_api_integration.py
│   └── ...
│
├── scripts/                 # 测试脚本和工具
│   ├── stress_test.py
│   ├── debug_lessons.py
│   └── fix_bugs.py
│
└── reports/                 # 测试报告
    ├── FINAL_TEST_REPORT.md
    ├── TEST_REPORT.md
    ├── UPGRADE_REPORT_V2.1.md
    ├── COMPREHENSIVE_TEST_REPORT.json
    └── ...
```

## 使用方法

### 运行所有测试
```bash
python tests/run_tests.py --all
```

### 运行特定类型的测试
```bash
# 单元测试
python tests/run_tests.py --unit

# 集成测试
python tests/run_tests.py --integration

# 端到端测试
python tests/run_tests.py --e2e
```

### 列出所有可用测试
```bash
python tests/run_tests.py --list
```

### 生成测试报告
```bash
python tests/run_tests.py --report
```

## 测试分类说明

### 单元测试 (unit/)
测试单个函数或类的功能，不依赖外部服务。
- 日志系统测试
- 配置管理测试
- 异常处理测试

### 集成测试 (integration/)
测试多个模块协同工作的功能。
- 记忆系统测试
- 反思系统测试
- 质量检查测试
- 风格管理测试
- 安全检查测试
- 检查清单测试
- Cron调度测试
- 调试工具测试

### 端到端测试 (e2e/)
测试完整的工作流程，可能依赖外部API。
- 完整工作流测试
- API集成测试
- 微信发布测试

### 测试脚本 (scripts/)
辅助测试的工具和脚本。
- 压力测试
- Bug修复工具
- 调试辅助

## 报告说明

测试报告保存在 `tests/reports/` 目录：

| 报告文件 | 说明 |
|---------|------|
| FINAL_TEST_REPORT.md | 最终全面测试报告 |
| UPGRADE_REPORT_V2.1.md | V2.1升级报告 |
| COMPREHENSIVE_TEST_REPORT.json | JSON格式详细报告 |

## 添加新测试

1. 根据测试类型选择目录（unit/integration/e2e）
2. 命名规范：`test_<功能>.py`
3. 导入路径：`from core.xxx import xxx`
4. 运行测试：`python tests/run_tests.py --<类型>`

## 注意事项

- 测试文件不要放在项目根目录，统一放在tests/
- API测试需要配置正确的API密钥
- 端到端测试可能需要较长时间
