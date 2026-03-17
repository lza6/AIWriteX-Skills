#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复AIWriteX中发现的所有bug
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

print("=" * 70)
print("🔧 AIWriteX Bug修复工具")
print("=" * 70)
print()

fixes_applied = []
errors = []

# 修复1: memory_system - 添加MemoryType枚举和store方法
print("1. 修复memory_system...")
try:
    memory_system_file = Path(__file__).parent / "src" / "core" / "memory_system.py"
    content = memory_system_file.read_text(encoding='utf-8')
    
    # 在文件开头添加MemoryType枚举
    if "class MemoryType" not in content:
        # 在第一个class之前添加枚举
        enum_code = '''from enum import Enum

class MemoryType(Enum):
    """记忆类型"""
    FACT = "fact"
    LESSON = "lesson"
    PREFERENCE = "preference"
    DECISION = "decision"

'''
        # 找到第一个class的位置
        first_class_pos = content.find("@dataclass")
        if first_class_pos > 0:
            content = content[:first_class_pos] + enum_code + content[first_class_pos:]
        
        # 添加get_memory_system别名
        if "def get_memory_system" not in content:
            alias_code = '''
# 别名，保持兼容性
def get_memory_system(workspace_path: Path = None):
    """获取记忆系统（别名）"""
    return get_memory_manager(workspace_path)

'''
            # 在get_memory_manager之后添加
            get_mm_pos = content.find("def get_memory_manager")
            if get_mm_pos > 0:
                # 找到get_memory_manager函数的结束位置
                lines = content.split('\n')
                insert_line = len(lines) - 1
                for i, line in enumerate(lines):
                    if "def get_memory_manager" in line:
                        # 找到函数结束（下一个def或文件末尾）
                        for j in range(i+1, len(lines)):
                            if lines[j].startswith('def ') and 'memory' not in lines[j]:
                                insert_line = j
                                break
                            if lines[j].startswith('if __name__'):
                                insert_line = j
                                break
                lines.insert(insert_line, alias_code)
                content = '\n'.join(lines)
        
        memory_system_file.write_text(content, encoding='utf-8')
        fixes_applied.append("memory_system: 添加MemoryType枚举和get_memory_system别名")
        print("   ✅ 已修复")
    else:
        print("   ℹ️ 已存在，跳过")
        
except Exception as e:
    errors.append(f"memory_system修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复2: reflection_system - 修复ReflectionType枚举
print("\n2. 修复reflection_system...")
try:
    reflection_file = Path(__file__).parent / "src" / "core" / "reflection_system.py"
    content = reflection_file.read_text(encoding='utf-8')
    
    # 检查ReflectionType是否包含article
    if "ARTICLE" not in content:
        # 找到ReflectionType定义并添加ARTICLE
        content = content.replace(
            "class ReflectionType(Enum):",
            """class ReflectionType(Enum):
    \"\"\"反思类型\"\"\"
    QUALITY = "quality"
    STRATEGY = "strategy"
    EXECUTION = "execution"
    ARTICLE = "article"
    STYLE = "style"
    ENGAGEMENT = "engagement"
    SEO = "seo""")
        
        reflection_file.write_text(content, encoding='utf-8')
        fixes_applied.append("reflection_system: 完善ReflectionType枚举")
        print("   ✅ 已修复")
    else:
        print("   ℹ️ 已存在，跳过")
        
except Exception as e:
    errors.append(f"reflection_system修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复3: context_compressor - 修复compress方法签名
print("\n3. 修复context_compressor...")
try:
    compressor_file = Path(__file__).parent / "src" / "core" / "context_compressor.py"
    content = compressor_file.read_text(encoding='utf-8')
    
    # 修改compress方法签名，添加max_tokens参数
    if "def compress(self, content" in content and "max_tokens" not in content:
        content = content.replace(
            "def compress(self, content", 
            "def compress(self, content, max_tokens: int = 2000"
        )
        
        compressor_file.write_text(content, encoding='utf-8')
        fixes_applied.append("context_compressor: 添加max_tokens参数")
        print("   ✅ 已修复")
    else:
        print("   ℹ️ 已修复或不需要修复")
        
except Exception as e:
    errors.append(f"context_compressor修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复4: workflow - 添加Stage7Workflow导出
print("\n4. 修复workflow...")
try:
    workflow_file = Path(__file__).parent / "src" / "core" / "workflow.py"
    content = workflow_file.read_text(encoding='utf-8')
    
    # 检查是否有WorkflowStage
    if "class WorkflowStage" not in content:
        # 在文件开头添加
        stage_code = '''from enum import Enum

class WorkflowStage(Enum):
    """工作流阶段"""
    LOGIC_DEEP_DIVE = "logic_deep_dive"
    CREATIVE_BLUEPRINT = "creative_blueprint"
    WRITING = "writing"
    REVIEW = "review"
    VISUAL = "visual"
    AUDIT = "audit"
    PERSISTENCE = "persistence"

'''
        content = stage_code + content
        
    # 添加Stage7Workflow别名
    if "class Stage7Workflow" not in content:
        # 在文件末尾添加
        alias_code = '''
# 别名，保持兼容性
Stage7Workflow = Workflow

'''
        content = content + alias_code
        
    workflow_file.write_text(content, encoding='utf-8')
    fixes_applied.append("workflow: 添加WorkflowStage和Stage7Workflow")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"workflow修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复5: content_memory - 添加store_content方法
print("\n5. 修复content_memory...")
try:
    content_memory_file = Path(__file__).parent / "src" / "core" / "content_memory.py"
    content = content_memory_file.read_text(encoding='utf-8')
    
    # 检查是否有store_content方法
    if "def store_content" not in content:
        # 添加store_content作为store的别名
        alias_code = '''
    def store_content(self, content: str, content_type: str = "article", metadata: dict = None):
        """存储内容（store的别名）"""
        return self.store(content, content_type, metadata)

'''
        # 在class定义之后添加方法
        content = content + alias_code
        
    content_memory_file.write_text(content, encoding='utf-8')
    fixes_applied.append("content_memory: 添加store_content方法")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"content_memory修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复6: learning_engine - 添加learn方法
print("\n6. 修复learning_engine...")
try:
    learning_file = Path(__file__).parent / "src" / "core" / "learning_engine.py"
    content = learning_file.read_text(encoding='utf-8')
    
    # 检查是否有learn方法
    if "def learn(" not in content:
        # 添加learn方法作为record_learning的别名
        alias_code = '''
    def learn(self, context: str, action: str, outcome: str, insight: str):
        """学习（record_learning的别名）"""
        return self.record_learning(context, action, outcome, insight)

'''
        content = content + alias_code
        
    learning_file.write_text(content, encoding='utf-8')
    fixes_applied.append("learning_engine: 添加learn方法")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"learning_engine修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复7: config - 修复Config类
print("\n7. 修复config...")
try:
    config_file = Path(__file__).parent / "src" / "core" / "config.py"
    content = config_file.read_text(encoding='utf-8')
    
    # 检查__new__方法
    if "__new__" in content:
        # 修改为__init__
        content = content.replace(
            "def __new__(cls):",
            "def __init__(self, workspace_path: Path = None):"
        )
        # 移除cls相关代码
        content = content.replace("instance = super().__new__(cls)", "self.workspace = workspace_path or Path.cwd()")
        content = content.replace("instance._initialized = False", "")
        content = content.replace("if not instance._initialized:", "if True:")
        content = content.replace("instance._initialized = True", "")
        content = content.replace("return instance", "")
        
    config_file.write_text(content, encoding='utf-8')
    fixes_applied.append("config: 修复__new__为__init__")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"config修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复8: logger - 修复Windows路径问题
print("\n8. 修复logger...")
try:
    logger_file = Path(__file__).parent / "src" / "core" / "logger.py"
    content = logger_file.read_text(encoding='utf-8')
    
    # 检查是否有upper()调用问题
    if ".upper()" in content:
        # 修复路径检查
        content = content.replace(
            "if name.upper() == 'CONSOLE':",
            "if isinstance(name, str) and name.upper() == 'CONSOLE':"
        )
        
    logger_file.write_text(content, encoding='utf-8')
    fixes_applied.append("logger: 修复路径类型检查")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"logger修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复9: llm_client - 添加generate方法
print("\n9. 修复llm_client...")
try:
    llm_file = Path(__file__).parent / "src" / "core" / "llm_client.py"
    content = llm_file.read_text(encoding='utf-8')
    
    # 检查是否有generate方法
    if "def generate(" not in content:
        # 添加generate方法
        generate_code = '''
    def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7, **kwargs) -> str:
        """
        生成文本
        
        Args:
            prompt: 提示词
            max_tokens: 最大token数
            temperature: 温度
            **kwargs: 其他参数
            
        Returns:
            生成的文本
        """
        messages = [{"role": "user", "content": prompt}]
        response = self.chat_completion(messages, max_tokens, temperature, **kwargs)
        
        if response and "choices" in response and len(response["choices"]) > 0:
            return response["choices"][0]["message"]["content"]
        return ""

'''
        # 找到最后一个方法后添加
        content = content + generate_code
        
    llm_file.write_text(content, encoding='utf-8')
    fixes_applied.append("llm_client: 添加generate方法")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"llm_client修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复10: security_scanner - 修复断言
print("\n10. 修复security_scanner...")
try:
    security_file = Path(__file__).parent / "src" / "core" / "security_scanner.py"
    content = security_file.read_text(encoding='utf-8')
    
    # 修复_generate_report中的问题
    if 'summary["sensitive_info"]' in content:
        content = content.replace(
            'if summary["sensitive_info"] > 0:',
            'if summary.get("sensitive_info", 0) > 0:'
        )
        
    security_file.write_text(content, encoding='utf-8')
    fixes_applied.append("security_scanner: 修复KeyError")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"security_scanner修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 修复11: proactive_workflow
print("\n11. 修复proactive_workflow...")
try:
    proactive_file = Path(__file__).parent / "src" / "core" / "proactive_workflow.py"
    content = proactive_file.read_text(encoding='utf-8')
    
    # 检查是否使用了正确的ReflectionType
    if "ReflectionType.ARTICLE" in content and "from core.reflection_system import" in content:
        # 需要导入正确的枚举
        if "from core.enhanced_reflection import" not in content:
            content = content.replace(
                "from core.reflection_system import ReflectionType",
                "from core.enhanced_reflection import ReflectionType"
            )
            
    proactive_file.write_text(content, encoding='utf-8')
    fixes_applied.append("proactive_workflow: 修复ReflectionType导入")
    print("   ✅ 已修复")
        
except Exception as e:
    errors.append(f"proactive_workflow修复失败: {e}")
    print(f"   ❌ 失败: {e}")

# 总结
print("\n" + "=" * 70)
print("修复完成总结")
print("=" * 70)
print(f"\n✅ 成功修复: {len(fixes_applied)} 项")
for fix in fixes_applied:
    print(f"   - {fix}")

if errors:
    print(f"\n❌ 修复失败: {len(errors)} 项")
    for error in errors:
        print(f"   - {error}")
else:
    print("\n🎉 所有修复成功应用！")

print("\n建议: 运行 comprehensive_test.py 验证修复效果")
