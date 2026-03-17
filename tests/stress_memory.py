#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stress Test: AIWriteX Working Buffer & Recovery
"""

import sys
import os
import shutil
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.memory_system import get_memory_system

def stress_test():
    test_dir = Path(__file__).parent.parent / "data" / "stress_test"
    if test_dir.exists():
        shutil.rmtree(test_dir)
    test_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("Starting Memory System Stress Test")
    print("=" * 70)
    
    try:
        mm = get_memory_system(test_dir)
        hot = mm.hot_ram
        
        # 1. Simulate heavy engagement to trigger Danger Zone
        print("\n[Stage 1] Filling Hot RAM to trigger Danger Zone (>10KB)...")
        for i in range(100):
            hot.remember("Stress Category", f"key_{i}", "x" * 150)
            if i % 20 == 0:
                print(f"  Inserted {i} entries...")
        
        file_size = hot.session_file.stat().st_size
        print(f"  SESSION_STATE.md size: {file_size} bytes")
        
        if file_size > 10240:
            print("  [SUCCESS] Danger Zone triggered successfully.")
        else:
            print("  [FAILURE] Danger Zone NOT triggered. Adjusting threshold...")

        # 2. Add some WAL signals (Corrections/Decisions)
        print("\n[Stage 2] Recording WAL signals...")
        hot.wal_record("correction", "The previous style was too informal.")
        hot.wal_record("decision", "Switching to technical deep dive mode.")
        
        # 3. Simulate Context Flush (Emptying SESSION_STATE.md but keeping Working Buffer)
        print("\n[Stage 3] Simulating Context Flush (Compaction)...")
        # Manually clear SESSION_STATE.md content but keep the file
        hot.session_file.write_text("# SESSION_STATE.md\n\n## Recent Context\n- Placeholder\n", encoding='utf-8')
        
        # Re-initialize memory system to trigger recovery
        print("  Re-initializing Memory Manager...")
        from src.core.memory_system import MemoryManager
        new_mm = MemoryManager(test_dir)
        new_hot = new_mm.hot_ram
        
        # 4. Verify Recovery
        print("\n[Stage 4] Verifying Recovery...")
        recovered_context = new_hot.state.get("Recent Context", [])
        print(f"  Recovered context items: {len(recovered_context)}")
        
        found_corr = False
        found_dec = False
        for item in recovered_context:
            if "too informal" in item: found_corr = True
            if "technical deep dive" in item: found_dec = True
            
        if found_corr and found_dec:
            print("  [SUCCESS] Compaction Recovery successful!")
        else:
            print("  [FAILURE] Compaction Recovery failed to find signals.")
            print(f"  Items found: {recovered_context}")

    finally:
        # shutil.rmtree(test_dir)
        print("\n" + "=" * 70)
        print(f"Result directory: {test_dir}")
        print("Stress test completed.")
        print("=" * 70)

if __name__ == "__main__":
    stress_test()
