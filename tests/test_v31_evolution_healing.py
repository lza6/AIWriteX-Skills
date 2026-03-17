#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for Phase 9: Evolutionary Self-Healing & Hygiene
"""

import sys
import os
import json
import shutil
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from core.proactive import get_proactive_assistant
from core.config import get_config
from core.content_memory import EvolutionLog

def test_evolution_and_hygiene():
    print("🧪 Starting Phase 9 Verification: Evolutionary Self-Healing & Hygiene")
    print("=" * 70)

    config = get_config()
    assistant = get_proactive_assistant()
    
    # 1. Test Hygiene: Create a dummy temp directory
    print("\n[Test 1] Proactive Hygiene Cleanup")
    tmp_test_dir = Path(".test_memory_dummy")
    tmp_test_dir.mkdir(exist_ok=True)
    # Set mtime to 2 hours ago
    back_then = datetime.now().timestamp() - 7200
    os.utime(tmp_test_dir, (back_then, back_then))
    
    print(f"  📂 Created dummy temp dir: {tmp_test_dir}")
    assistant.heartbeat() # Trigger hygiene
    
    if not tmp_test_dir.exists():
        print("  ✅ Hygiene Subagent successfully cleaned up dummy temp dir.")
    else:
        print("  ❌ Hygiene Subagent failed to clean up dummy temp dir.")
        shutil.rmtree(tmp_test_dir, ignore_errors=True)

    # 2. Test Evolution Patcher
    print("\n[Test 2] Evolutionary Self-Healing (Config Patching)")
    # Mock some evolution suggestions
    mock_suggestions = [
        EvolutionLog(
            timestamp=datetime.now().isoformat(),
            target_param="stages.review.max_iterations",
            old_value=3,
            new_value=5,
            reason="Simulated: Low quality scores in recent history",
            evidence_score=0.9
        )
    ]
    
    # Manually trigger patcher for verification (heartbeat does this too but we want to be explicit)
    print("  💊 Applying mock evolution suggestion: stages.review.max_iterations -> 5")
    assistant.patcher.apply_suggestions(mock_suggestions)
    
    current_val = config.get("stages.review.max_iterations")
    if current_val == 5:
        print(f"  ✅ Evolution Patcher successfully updated config: {current_val}")
    else:
        print(f"  ❌ Evolution Patcher failed to update config. Current: {current_val}")

    # 3. Test Patch History
    print("\n[Test 3] Evolution Patch History")
    history_file = Path("data/evolution/patch_history.json")
    if history_file.exists():
        with open(history_file, 'r', encoding='utf-8') as f:
            history = json.load(f)
        if len(history) > 0 and history[-1]['target'] == "stages.review.max_iterations":
            print(f"  ✅ Patch history recorded correctly: {history[-1]['reason']}")
        else:
            print("  ❌ Patch history record mismatch.")
    else:
        print("  ❌ Patch history file not found.")

    # Reset config for safety
    config.set("stages.review.max_iterations", 3)
    print("\n[Cleanup] Config reset to default values.")
    print("=" * 70)
    print("✅ Phase 9 Verification Complete.")

if __name__ == "__main__":
    test_evolution_and_hygiene()
