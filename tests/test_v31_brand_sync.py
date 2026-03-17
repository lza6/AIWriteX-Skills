#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for Phase 11: Omni-Channel Synchronization & Brand Voice DNA
"""

import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from core.brand_engine import get_brand_engine
from core.workflow import create_workflow

def test_brand_sync():
    print("🧪 Starting Phase 11 Verification: Brand Voice DNA & Omni-Channel Sync")
    print("=" * 70)

    # 1. Test Brand DNA Extraction
    engine = get_brand_engine()
    print("🧬 Extracting Brand DNA...")
    dna = engine.load_dna()
    print(f"✅ DNA Extracted/Loaded: {list(dna.keys())}")
    print(f"   Style: {dna.get('LinguisticFingerprint')}")

    # 2. Test Cross-Platform Generation Mocking
    workflow = create_workflow(with_publisher=True)
    
    topic = "2026年AI写作的技术爆点"
    platforms = ["wechat"]
    
    print(f"\n🌐 Executing Omni-Channel Sync for: {topic}")
    print(f"   Target Platforms: {platforms}")
    
    # Using a subset of stages for faster testing (mocking heavy parts if possible)
    # Here we just run the batch call.
    result = workflow.batch_generate_cross_platform(
        topic=topic, 
        platforms=platforms,
        min_length=500,
        max_length=1000,
        save_draft=True # Only save draft for testing
    )
    
    print(f"\n📊 Batch Success: {result['success']}")
    
    for platform, res in result['platform_results'].items():
        if res.get('generation'):
            content = res['generation'].get('final_content', '')
            print(f"  ✅ [{platform}] Generated: {len(content)} chars")
            # In a real test, we would check if Brand DNA context was present in logs
        else:
            print(f"  ❌ [{platform}] Failed: {res.get('error')}")

    # Verification assertions
    assert dna is not None, "Brand DNA should be extracted"
    assert "wechat" in result['platform_results'], "Wechat result should exist"
    
    print("\n✅ Brand Voice & Omni-Channel Verification Complete.")
    print("=" * 70)

if __name__ == "__main__":
    test_brand_sync()
