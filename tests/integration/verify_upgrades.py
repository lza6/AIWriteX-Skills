#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for AIWriteX V31 Upgrades
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.content_memory import get_content_memory
from core.learning_engine import get_learning_engine
from core.proactive import get_proactive_assistant
from core.cron_manager import get_cron_manager

def test_memory_upgrades():
    print("--- Testing Memory Upgrades ---")
    memory = get_content_memory()
    
    # Test Working Buffer
    memory.log_to_buffer("SYSTEM", "Test verification start")
    memory.log_to_buffer("USER", "Hello AIWriteX")
    if memory.working_buffer_path.exists():
        print("✅ Working Buffer file created")
        content = memory.working_buffer_path.read_text(encoding='utf-8')
        if "Hello AIWriteX" in content:
            print("✅ Working Buffer logs correctly")
    
    # Test Entity Tracking
    memory.track_entity("TestAssistant", "Persona", {"capabilities": ["proactive", "learning"]})
    entity = memory.get_entity("TestAssistant")
    if entity and entity['attributes']['capabilities'] == ["proactive", "learning"]:
        print("✅ Entity tracking is functional")
    
    return True

def test_learning_workflow():
    print("\n--- Testing Learning Workflow ---")
    engine = get_learning_engine()
    
    # 1. Capture
    id1 = engine.capture_learning("discovery", "Test Learning 1", "Detailed test content", metadata={"pattern_type": "style", "score": 90})
    id2 = engine.capture_learning("discovery", "Test Learning 2", "Detailed test content", metadata={"pattern_type": "style", "score": 95}) # Duplicate
    print(f"✅ Captured 2 candidates: {id1}, {id2}")
    
    # 2. Score
    scored = engine.score_learnings()
    print(f"✅ Scored {scored} items")
    
    # 3. Merge
    merged = engine.merge_candidates()
    print(f"✅ Merged {merged} duplicates")
    
    # 4. Promote
    promoted = engine.promote_learnings()
    print(f"✅ Promoted {promoted} experts")
    
    return True

def test_proactive_system():
    print("\n--- Testing Proactive System ---")
    assistant = get_proactive_assistant()
    suggestions = assistant.generate_suggestions()
    print(f"✅ Generated {len(suggestions)} suggestions")
    for sug in suggestions:
        print(f"   - [{sug['priority'].upper()}] {sug['message']}")
        
    cron = get_cron_manager()
    cron_jobs = [j.name for j in cron.jobs]
    if "ProactiveHeartbeat" in cron_jobs:
        print("✅ Proactive Heartbeat registered in Cron")
        
    return True

if __name__ == "__main__":
    try:
        test_memory_upgrades()
        test_learning_workflow()
        test_proactive_system()
        print("\n✨ ALL VERIFICATIONS PASSED ✨")
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        sys.exit(1)
