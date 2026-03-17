#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整工作流端到端测试 - 生成最终成品
"""
import os
import sys
import io
import json
from datetime import datetime
from pathlib import Path

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 设置测试环境变量
os.environ['AIWRITE_API_URL'] = 'https://api.kilo.ai/api/gateway/chat/completions'
os.environ['AIWRITE_API_KEY'] = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbnYiOiJwcm9kdWN0aW9uIiwia2lsbFVzZXJJZCI6Im9hdXRoL2dvb2dsZToxMDIyMzM4NzE5MjY3NzIyMjQwODkiLCJhcGlUb2tlblBlcHBlciI6bnVsbCwidmVyc2lvbiI6MywiaWF0IjoxNzczNzE2Njc1LCJleHAiOjE5MzEzOTY2NzV9.eRX7Szu7zn1xrW4A26vv-GJitXA86NjBCEfmK2ERI7Y'
os.environ['AIWRITE_MODEL'] = 'kilo-auto/free'
os.environ['COMFYUI_HOST'] = '127.0.0.1:8000'

# 输出目录
OUTPUT_DIR = Path(__file__).parent / 'test_output'
OUTPUT_DIR.mkdir(exist_ok=True)

print('='*70)
print('AIWriteX 完整工作流端到端测试')
print('='*70)
print(f'输出目录: {OUTPUT_DIR}')
print()

# 收集所有结果
results = {
    'test_time': datetime.now().isoformat(),
    'modules': {},
    'outputs': []
}

# ============================================================
# 步骤 1: 测试 LLM 客户端
# ============================================================
print('[步骤 1/6] 测试 LLM 客户端...')
print('-'*50)

try:
    from core.llm_client import LLMClient
    
    client = LLMClient()
    
    # 生成一篇文章
    messages = [
        {'role': 'system', 'content': '''你是一位资深公众号主笔，擅长创作极具深度、高信息密度的专业长文。
要求：
1. 语气：专业、通透、且具亲和力
2. 前100字必须具'核爆级'钩子
3. 绝对去水印：严禁使用'总而言之'、'综上所述'等套话
4. 段落控制在60-150字'''},
        {'role': 'user', 'content': '请写一篇关于"人工智能对职场影响"的文章，字数800-1500字'}
    ]
    
    print('  正在生成文章...')
    response = client.chat(messages)
    
    article_content = response.content
    
    print(f'  文章长度: {len(article_content)} 字符')
    print(f'  LLM 响应: {response.content[:100]}...')
    
    results['modules']['llm_client'] = {
        'status': 'success',
        'content_length': len(article_content),
        'model': client.model
    }
    
except Exception as e:
    print(f'  [错误] {e}')
    results['modules']['llm_client'] = {'status': 'error', 'error': str(e)}
    article_content = None

# ============================================================
# 步骤 2: 生成标题
# ============================================================
print('\n[步骤 2/6] 生成标题...')
print('-'*50)

try:
    from tools.title_generator import generate_titles
    
    # 生成标题
    titles = generate_titles('人工智能对职场影响', count=5)
    
    print(f'  生成标题数量: {len(titles)}')
    for i, title in enumerate(titles[:3], 1):
        print(f'    {i}. {title}')
    
    article_title = titles[0] if titles else '人工智能对职场影响：机遇与挑战'
    results['modules']['title_generator'] = {
        'status': 'success',
        'titles': titles
    }
    
except Exception as e:
    print(f'  [错误] {e}')
    article_title = '人工智能对职场影响：机遇与挑战'
    results['modules']['title_generator'] = {'status': 'error', 'error': str(e)}

# ============================================================
# 步骤 3: HTML 打包
# ============================================================
print('\n[步骤 3/6] HTML 打包...')
print('-'*50)

try:
    from tools.html_packager import package_article
    
    # 打包成 HTML
    html_content = package_article(
        article_content or '# 测试内容',
        title=article_title,
        theme='modern'
    )
    
    # 保存 HTML 文件
    html_output = OUTPUT_DIR / 'article_output.html'
    html_output.write_text(html_content, encoding='utf-8')
    
    print(f'  HTML 文件: {html_output}')
    print(f'  HTML 长度: {len(html_content)} 字符')
    
    results['modules']['html_packager'] = {
        'status': 'success',
        'output_path': str(html_output),
        'html_length': len(html_content)
    }
    
except Exception as e:
    print(f'  [错误] {e}')
    results['modules']['html_packager'] = {'status': 'error', 'error': str(e)}

# ============================================================
# 步骤 4: 测试记忆系统
# ============================================================
print('\n[步骤 4/6] 测试记忆系统...')
print('-'*50)

try:
    from core.memory_system import MemoryManager
    
    workspace = Path(__file__).parent
    mm = MemoryManager(workspace)
    
    print(f'  记忆系统初始化成功')
    print(f'  工作空间: {workspace}')
    
    results['modules']['memory_system'] = {
        'status': 'success',
        'workspace': str(workspace)
    }
    
except Exception as e:
    print(f'  [错误] {e}')
    results['modules']['memory_system'] = {'status': 'error', 'error': str(e)}

# ============================================================
# 步骤 5: 测试工作流
# ============================================================
print('\n[步骤 5/6] 测试工作流...')
print('-'*50)

try:
    from core.workflow import SevenStageWorkflow
    
    wf = SevenStageWorkflow()
    
    print(f'  工作流创建成功')
    print(f'  阶段数量: {len(wf.stages)}')
    
    for i, stage in enumerate(wf.stages, 1):
        print(f'    阶段 {i}: {stage.name}')
    
    results['modules']['workflow'] = {
        'status': 'success',
        'stages': [s.name for s in wf.stages]
    }
    
except Exception as e:
    print(f'  [错误] {e}')
    results['modules']['workflow'] = {'status': 'error', 'error': str(e)}

# ============================================================
# 步骤 6: 生成测试报告
# ============================================================
print('\n[步骤 6/6] 生成测试报告...')
print('-'*50)

# 保存结果报告
report_file = OUTPUT_DIR / 'test_report.json'
with open(report_file, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f'  报告文件: {report_file}')

# 生成 Markdown 报告
md_report = f"""# AIWriteX 完整工作流测试报告

## 测试时间
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 测试结果

### 1. LLM 客户端
- **状态**: {results['modules'].get('llm_client', {}).get('status', 'unknown')}
- **模型**: {results['modules'].get('llm_client', {}).get('model', 'N/A')}
- **生成内容长度**: {results['modules'].get('llm_client', {}).get('content_length', 0)} 字符

### 2. 标题生成器
- **状态**: {results['modules'].get('title_generator', {}).get('status', 'unknown')}
- **生成标题数**: {len(results['modules'].get('title_generator', {}).get('titles', []))}

### 3. HTML 打包器
- **状态**: {results['modules'].get('html_packager', {}).get('status', 'unknown')}
- **输出文件**: {results['modules'].get('html_packager', {}).get('output_path', 'N/A')}
- **HTML 长度**: {results['modules'].get('html_packager', {}).get('html_length', 0)} 字符

### 4. 记忆系统
- **状态**: {results['modules'].get('memory_system', {}).get('status', 'unknown')}

### 5. 工作流
- **状态**: {results['modules'].get('workflow', {}).get('status', 'unknown')}
- **阶段数**: {len(results['modules'].get('workflow', {}).get('stages', []))}

## 输出文件列表

| 文件 | 路径 |
|------|------|
| HTML 文章 | `{html_output}` |
| 测试报告 | `{report_file}` |
"""

md_report_file = OUTPUT_DIR / 'test_report.md'
md_report_file.write_text(md_report, encoding='utf-8')

print(f'  Markdown 报告: {md_report_file}')

# ============================================================
# 完成
# ============================================================
print('\n' + '='*70)
print('测试完成！')
print('='*70)
print()
print('输出文件列表:')
print(f'  1. HTML 文章: {html_output}')
print(f'  2. JSON 报告: {report_file}')
print(f'  3. MD 报告:   {md_report_file}')
print()
print('您可以在浏览器中打开 HTML 文件查看生成的文章。')
