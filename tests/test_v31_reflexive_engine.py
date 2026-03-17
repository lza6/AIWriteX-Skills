#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for Reflexive Engine (Phase 7)
"""

import os
import sys
import shutil
from pathlib import Path
from datetime import datetime

# Setup Paths
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from src.core.content_memory import get_content_memory
from src.core.quality_assessor import get_quality_assessor
from src.core.reflection_system import get_reflection_system, ReflectionType
from src.core.learning_engine import get_learning_engine
from src.core.optimization import get_hook_optimizer
from src.core.memory_system import get_memory_manager

def test_reflexive_engine():
    print("🧪 Starting Phase 7 Verification: Reflexive Engine & Viral Hooks")
    
    # 1. Setup Mock Memory Environment
    test_dir = Path("data/test_phase7_memory")
    if test_dir.exists():
        shutil.rmtree(test_dir)
    test_dir.mkdir(parents=True, exist_ok=True)
    
    # Force memory to use test dir
    os.environ["AIWRITEX_MEMORY_DIR"] = str(test_dir / "memory")
    memory = get_content_memory()
    manager = get_memory_manager()
    
    # 2. Test HookOptimizer Memory Querying
    print("\n[Test 1] HookOptimizer Memory Integration")
    optimizer = get_hook_optimizer()
    
    # Record a successful curiosity hook in history
    memory.record_article("Success Story", "wechat", 1000, tags=["curiosity", "published"])
    
    mode = optimizer.select_best_mode("New Topic", "wechat")
    print(f"  Selected hook mode: {mode} (Expected: curiosity derived from memory)")
    
    # 3. Test QualityAssessor decision logging
    print("\n[Test 2] QualityAssessor Decision Logging")
    assessor = get_quality_assessor()
    content = "This is a test content that is quite short but has some structure.\n\nIt might receive a low score."
    report = assessor.assess(content, platform="wechat", title="Test", topic="Testing")
    
    session_content = manager.hot_ram.session_file.read_text(encoding='utf-8')
    if "Quality assessed" in session_content:
        print(f"  ✅ Quality assessment decision ({report.overall_score}) logged to WAL.")
    else:
        print("  ❌ Quality assessment decision logging failed.")

    # 4. Test Reflection-to-Learning Bridge
    print("\n[Test 3] Reflection-to-Learning Bridge")
    rs = get_reflection_system(test_dir)
    le = get_learning_engine()
    le.memory_dir = test_dir / "learning"
    le.candidates_file = le.memory_dir / "candidates.jsonl"
    le.memory_dir.mkdir(parents=True, exist_ok=True)
    
    # Create and APPLY a reflection
    reflection = rs.record_reflection(
        ReflectionType.QUALITY,
        trigger="Low Score",
        observation="Paragraphs are too long",
        action="Split paragraphs into 3-line chunks"
    )
    
    # Mark as applied to trigger the bridge
    rs.apply_reflection(reflection.id)
    
    # Check if a candidate was added to the learning engine
    learning_logs = list(le.memory.wal_dir.glob("learning_*.log"))
    found = False
    for log_file in learning_logs:
        content = log_file.read_text(encoding='utf-8')
        if "Split paragraphs" in content:
            found = True
            break
            
    if found:
        print("  ✅ Reflection action correctly promoted to Learning WAL.")
    else:
        print("  ❌ Reflection-to-Learning promotion failed.")

    print("\n✅ Phase 7 Verification Complete.")

if __name__ == "__main__":
    test_reflexive_engine()
