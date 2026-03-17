#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
源项目兼容性shim
用于解决原项目使用`from src.ai_write_x...`导入的问题
"""

import sys
import types
from pathlib import Path

# 找到原项目根目录
POSSIBLE_ROOTS = [
    Path("C:/Users/Administrator.DESKTOP-EGNE9ND/Desktop/AIWriteX-skills/src"),
    Path(__file__).parent.parent.parent.parent / "src",
]

PROJECT_ROOT = None
for root in POSSIBLE_ROOTS:
    if root.exists():
        PROJECT_ROOT = root
        break

if PROJECT_ROOT:
    # 将src目录添加到Python路径
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    
    # 创建src模块（如果原项目需要）
    if 'src' not in sys.modules:
        src_module = types.ModuleType('src')
        src_module.__path__ = [str(PROJECT_ROOT)]
        sys.modules['src'] = src_module
        
        # 创建src.ai_write_x别名指向ai_write_x
        try:
            import ai_write_x
            src_module.ai_write_x = ai_write_x
            sys.modules['src.ai_write_x'] = ai_write_x
        except ImportError:
            pass
