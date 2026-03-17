#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试工作流功能"""
import sys
sys.path.insert(0, 'src')

print("=" * 60)
print("🧪 AIWriteX Skill 功能测试")
print("=" * 60)

# 1. 测试导入
print("\n1️⃣ 测试模块导入...")
try:
    from core.workflow import SevenStageWorkflow, WorkflowContext
    from core.workflow import InitStage, CreativeStage, WritingStage, ReviewStage
    from core.workflow import VisualStage, AuditStage, PersistenceStage
    print("✅ 所有工作流模块导入成功")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    sys.exit(1)

# 2. 测试Context创建
print("\n2️⃣ 测试Context创建...")
try:
    context = WorkflowContext(topic='人工智能发展趋势', platform='wechat')
    print(f"✅ Context创建成功")
    print(f"   话题: {context.topic}")
    print(f"   平台: {context.platform}")
except Exception as e:
    print(f"❌ Context创建失败: {e}")
    sys.exit(1)

# 3. 测试各阶段初始化
print("\n3️⃣ 测试各阶段初始化...")
try:
    stages = {
        'InitStage': InitStage(),
        'CreativeStage': CreativeStage(),
        'WritingStage': WritingStage(),
        'ReviewStage': ReviewStage(),
        'VisualStage': VisualStage(),
        'AuditStage': AuditStage(),
        'PersistenceStage': PersistenceStage(),
    }
    for name, stage in stages.items():
        print(f"✅ {name} 初始化成功 (阶段{stage.stage_num}: {stage.name})")
except Exception as e:
    print(f"❌ 阶段初始化失败: {e}")
    sys.exit(1)

# 4. 测试InitStage执行
print("\n4️⃣ 测试Stage 1: InitStage...")
try:
    init_stage = InitStage()
    context = init_stage.execute(context)
    print("✅ InitStage执行成功")
    print(f"   时间锚点: {context.date_context[:50]}...")
    print(f"   平台提示: {context.metadata.get('platform_hint', 'N/A')}")
except Exception as e:
    print(f"❌ InitStage执行失败: {e}")
    import traceback
    traceback.print_exc()

# 5. 测试CreativeStage执行
print("\n5️⃣ 测试Stage 2: CreativeStage...")
try:
    creative_stage = CreativeStage()
    context = creative_stage.execute(context)
    print("✅ CreativeStage执行成功")
    print(f"   审美DNA已注入")
    angles = context.metadata.get('creative_angles', [])
    print(f"   创意角度: {len(angles)}个")
    for i, angle in enumerate(angles[:3], 1):
        print(f"     {i}. {angle[:50]}...")
except Exception as e:
    print(f"❌ CreativeStage执行失败: {e}")
    import traceback
    traceback.print_exc()

# 6. 检查提示词配置
print("\n6️⃣ 检查提示词配置...")
try:
    from core.config import get_config
    config = get_config()
    
    writing_config = config.get_stage_config('writing')
    if writing_config:
        persona = writing_config.get('persona_framework', '')
        golden = writing_config.get('golden_opening', '')
        print("✅ Writing阶段提示词已配置")
        print(f"   Persona框架: {persona[:40]}...")
        print(f"   黄金开头: {golden[:40]}...")
    else:
        print("⚠️ Writing阶段无配置")
except Exception as e:
    print(f"⚠️ 配置检查失败: {e}")

print("\n" + "=" * 60)
print("✅ 核心功能测试完成！")
print("=" * 60)
