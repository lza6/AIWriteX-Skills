#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for Phase 10: Swarm Critique & Collective Refinement
"""

import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from core.critique_swarm import get_critique_swarm
from core.workflow import WorkflowContext

def test_swarm_critique():
    print("🧪 Starting Phase 10 Verification: Swarm Critique & Collective Refinement")
    print("=" * 70)

    swarm = get_critique_swarm()
    
    sample_content = """
这篇文章主要讨论了人工智能在写作领域的应用。人工智能可以帮助我们写出更好的文章。
首先，它可以提供灵感。其次，它可以检查语法错误。最后，它可以自动生成内容。
但是，AI也有局限性。它可能缺乏创造力。所以我们需要人类编辑。
总之，AI和人类的结合是未来的趋势。
"""
    topic = "AI写作的未来"
    platform = "wechat"
    
    print(f"🕵️  Executing Swarm Critique on sample content...")
    report = swarm.conduct_critique(sample_content, platform, topic)
    
    print(f"\n📊 Consensus Score: {report.consensus_score}/100")
    print(f"🔄 Needs Revision: {report.needs_revision}")
    
    print("\n🧐 Individual Expert Feedbacks:")
    for critique in report.individual_critiques:
        print(f"  - [{critique.persona}] Score: {critique.score}")
        for fb in critique.feedback[:2]:
            print(f"    * {fb}")

    print("\n📜 Consolidated Refinement Plan:")
    for step in report.consolidated_plan[:5]:
        print(f"  {step}")
        
    # Verification assertions
    assert len(report.individual_critiques) == 4, "Critique Swarm should have 4 personas"
    assert 0 <= report.consensus_score <= 100, "Consensus score should be between 0 and 100"
    
    print("\n✅ Swarm Critique Verification Complete.")
    print("=" * 70)

if __name__ == "__main__":
    test_swarm_critique()
