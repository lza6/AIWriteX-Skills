#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 Phase 12 Verification Script
Testing Knowledge Synthesis & Recursive Research
"""

import os
import sys
import json
from pathlib import Path

# 添加项目根目录和 src 目录到路径
root_dir = Path(__file__).parent.parent
sys.path.append(str(root_dir))
sys.path.append(str(root_dir / "src"))

from src.core.workflow import create_workflow
from src.core.content_memory import get_content_memory
from src.core.learning_engine import get_learning_engine
from src.core.reflection_system import get_reflection_system

def test_v31_knowledge_synthesis():
    print("🧪 Starting Phase 12 Verification: Knowledge Synthesis & Recursive Research")
    print("=" * 70)
    
    # 1. Setup
    workflow = create_workflow(with_scraper=False, with_publisher=False)
    memory = get_content_memory()
    
    # 2. Run Workflow with a complex topic (triggers Recursive Research)
    topic = "Quantum Computing and its impact on modern cryptography"
    platform = "zhihu"
    
    print(f"🚀 Running workflow for topic: {topic}")
    result = workflow.execute(
        topic=topic,
        platform=platform,
        min_length=500,
        max_length=1000
    )
    
    if not result['success']:
        print(f"❌ Workflow failed: {result.get('error')}")
        return

    print(f"✅ Workflow completed. Title: {result['title']}")
    
    # 3. Verify Recursive Research logs
    # We check the logs in the console output usually, but here we can check if research_findings were captured
    findings = result.get('metadata', {}).get('research_findings', [])
    print(f"🔍 Research Findings Captured: {len(findings)}")
    for f in findings[:2]:
        print(f"   - {f}")
    
    # 4. Verify Episodic Memory (Quality Details)
    print("\n📊 Verifying Episodic Memory...")
    history = memory.get_topic_history(platform=platform)
    latest = history[0] if history else None
    
    if latest and hasattr(latest, 'quality_details') and latest.quality_details:
        print(f"✅ Quality Details found in memory: {json.dumps(latest.quality_details, ensure_ascii=False)}")
    else:
        # Check raw json if dataclass attribute access fails (it might be a dict depending on how it was loaded)
        if isinstance(latest, dict):
             qd = latest.get('quality_details')
        else:
             qd = getattr(latest, 'quality_details', None)
        
        if qd:
            print(f"✅ Quality Details found (attribute/dict): {qd}")
        else:
            print("❌ Quality Details MISSING in episodic memory")

    # 5. Verify Reflection -> Learning Bridge
    print("\n🧠 Verifying Reflection -> Learning Bridge...")
    rs = get_reflection_system()
    reflections = rs.get_reflections()
    print(f"📝 Total Reflections recorded: {len(reflections)}")
    
    le = get_learning_engine()
    # Check if there are any 'correction' type records in WAL
    wal_files = list(memory.wal_dir.glob("learning_*.log"))
    correction_found = False
    for wf in wal_files:
        with open(wf, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if data.get('type') == 'correction':
                correction_found = True
                print(f"✅ Learning captured from reflection: {data.get('summary')}")
                break
    
    if not correction_found:
        print("⚠️ No correction learning record found in WAL (might be due to '无需改进' skip)")

    # 6. Verify Hook Selection improvement
    from src.core.optimization import get_hook_optimizer
    optimizer = get_hook_optimizer()
    best_mode = optimizer.select_best_mode(topic, platform)
    print(f"🔥 Optimized Hook Mode selected: {best_mode}")

    print("\n" + "=" * 70)
    print("🎉 Phase 12 Verification Completed!")

if __name__ == "__main__":
    test_v31_knowledge_synthesis()
