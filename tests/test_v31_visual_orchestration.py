#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for Phase 8: Multi-Modal Visual Orchestration
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from core.workflow import InitStage, CreativeStage, VisualStage, WorkflowContext
from core.aesthetic_manager import get_aesthetic_manager
from core.llm_client import LLMClient

def test_visual_orchestration():
    print("🧪 Starting Phase 8 Verification: Multi-Modal Visual Orchestration")
    print("=" * 60)

    # 1. Test AestheticManager Blueprint Generation
    print("\n[Test 1] AestheticManager Blueprint Generation")
    am = get_aesthetic_manager()
    blueprint = am.generate_blueprint("Future of Quantum Computing", "wechat", "professional")
    
    expected_fields = ['primary_color', 'accent_color', 'bg_color', 'font_family', 'layout_mode']
    missing = [f for f in expected_fields if f not in blueprint]
    
    if not missing:
        print(f"  ✅ Blueprint generated with all core fields: {blueprint.get('layout_mode')}")
        print(f"  🎨 Primary Color: {blueprint.get('primary_color')}")
    else:
        print(f"  ❌ Blueprint missing fields: {missing}")

    # 2. Test InitStage with Research
    print("\n[Test 2] InitStage with Swarm Research")
    context = WorkflowContext(topic="Space Exploration in 2030", platform="wechat")
    stage1 = InitStage()
    context = stage1.execute(context)
    
    if 'research_findings' in context.metadata and len(context.metadata['research_findings']) > 0:
        print(f"  ✅ Swarm Research triggered and findings extracted: {len(context.metadata['research_findings'])} items")
    else:
        # Check if it's because of missing API key (mock mode should still provide something)
        if "ResearchReport" in context.reference_content:
             print("  ✅ Swarm Research (Mock Mode) completed and formatted.")
        else:
             print("  ❌ Swarm Research failed or was not triggered.")

    # 3. Test Visual Dimension (Layout Generation)
    print("\n[Test 3] VisualStage with Dynamic Styles")
    context.title = "The New Space Race"
    context.final_content = "This is a test article about space. [[V-SCENE: A futuristic space station]]\n\nMore content here."
    context.visual_blueprint = blueprint
    
    stage5 = VisualStage()
    context = stage5.execute(context)
    
    if "<div" in context.html_content and blueprint.get('primary_color') in context.html_content:
        print("  ✅ HTML Packaging successful with dynamic styling.")
        # Check for glassmorphism if enabled
        if blueprint.get('glassmorphism') and 'backdrop-filter' in context.html_content:
            print("  ✨ Glassmorphism effect detected in HTML.")
    else:
        print("  ❌ HTML Packaging failed or styles not applied.")

    print("\n✅ Phase 8 Verification Complete.")

if __name__ == "__main__":
    test_visual_orchestration()
