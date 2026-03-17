#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 Master Hardening & logic Verification Test
Comprehensive suite to ensure 100% operational readiness.
"""

import os
import sys
import time
import json
import unittest
import tracemalloc
from pathlib import Path
from datetime import datetime

# Add src and root to path
root_dir = Path(__file__).parent.parent
sys.path.append(str(root_dir))
sys.path.append(str(root_dir / "src"))

from src.core.workflow import create_workflow
from src.core.content_memory import get_content_memory
from src.core.learning_engine import get_learning_engine
from src.core.config import get_config

class MasterHardeningTest(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        print("\n" + "="*70)
        print("🚀 AIWriteX V31 Master Hardening Test Starting")
        print("="*70)
        tracemalloc.start()
        cls.start_time = time.time()
        
    @classmethod
    def tearDownClass(cls):
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        duration = time.time() - cls.start_time
        print("\n" + "="*70)
        print("📊 Hardening Summary:")
        print(f"   Total Duration: {duration:.1f}s")
        print(f"   Peak Memory: {peak / 10**6:.2f} MB")
        print("="*70 + "\n")

    def test_01_unit_suites(self):
        """Run all V31 individual tests"""
        print("\n🧪 [Stage 1] Running Unit Test Suite...")
        test_dir = Path(__file__).parent
        v31_tests = list(test_dir.glob("test_v31_*.py"))
        
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        
        for test_file in v31_tests:
            module_name = f"tests.{test_file.stem}"
            if module_name in sys.modules:
                del sys.modules[module_name]
            suite.addTests(loader.discover(str(test_dir), pattern=test_file.name))
        
        runner = unittest.TextTestRunner(verbosity=1)
        result = runner.run(suite)
        self.assertTrue(result.wasSuccessful(), "Unit tests failed")

    def test_02_full_e2e_workflow(self):
        """Run a full 7-stage workflow with real logic check"""
        print("\n🚀 [Stage 2] Running Full E2E Workflow Logic...")
        workflow = create_workflow(with_scraper=False, with_publisher=False)
        
        topic = "The Future of AI Agentic Coding with DeepSeek-V3"
        platform = "wechat"
        
        start = time.time()
        result = workflow.execute(
            topic=topic,
            platform=platform,
            min_length=600,
            max_length=1200
        )
        duration = time.time() - start
        
        self.assertTrue(result['success'], f"Workflow failed: {result.get('error')}")
        self.assertIn('title', result)
        self.assertIn('final_content', result)
        
        print(f"   ✅ Workflow completed in {duration:.1f}s")
        print(f"   ✨ Generated Title: {result['title']}")
        print(f"   📝 Content Length: {len(result['final_content'])} chars")

    def test_03_memory_and_learning_persistence(self):
        """Verify memory records and learning capture after e2e"""
        print("\n🧠 [Stage 3] Verifying Memory & Learning Persistence...")
        memory = get_content_memory()
        learning_engine = get_learning_engine()
        
        # Check episodic memory
        history = memory.get_topic_history(limit=5)
        self.assertGreater(len(history), 0, "No article records found in episodic memory")
        
        latest = history[0]
        # Depending on implementation, history[0] might be an ArticleRecord object or dict
        if hasattr(latest, 'quality_score'):
            score = latest.quality_score
        else:
            score = latest.get('quality_score', 0)
            
        print(f"   ✅ Latest Article Quality Score: {score}")
        
        # Check WAL for learning candidates
        wal_logs = list(memory.wal_dir.glob("learning_*.log"))
        print(f"   📥 WAL Learning Candidates: {len(wal_logs)}")
        
        # Process and promote
        promoted = learning_engine.promote_learnings()
        print(f"   🏆 Promoted Rules: {promoted}")
        
    def test_04_recursive_research_stress(self):
        """Test recursive research with a complex prompt"""
        print("\n🔍 [Stage 4] Recursive Research Stress Test...")
        from src.core.deep_research import DeepResearchEngine
        
        config = get_config().config.get('ai', {})
        engine = DeepResearchEngine(
            api_key=config.get('api_key'),
            api_url=config.get('api_url'),
            model=config.get('model')
        )
        
        # Set depth=2 for stress
        start = time.time()
        report = engine.research("Multimodal LLM architecture in 2026", depth=2)
        duration = time.monotonic() - start # Use monotonic for clean duration
        
        self.assertGreater(len(report.sources), 0)
        self.assertGreater(len(report.key_findings), 0)
        
        print(f"   ✅ Recursive Research (depth=2) finished in {time.time() - start:.1f}s")
        print(f"   📚 Sources found: {len(report.sources)}")

    def test_05_evolution_suggestions(self):
        """Verify that the engine can generate evolution suggestions"""
        print("\n🧬 [Stage 5] Evolution Trend Analysis Test...")
        learning_engine = get_learning_engine()
        suggestions = learning_engine.analyze_evolution_trends()
        
        print(f"   🧬 Evolution Suggestions Generated: {len(suggestions)}")
        for s in suggestions:
             print(f"      - [{s.target_param}] {s.reason}")

if __name__ == "__main__":
    unittest.main()

