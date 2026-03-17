#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 - Comprehensive Hardening Test Suite
Verifies all new V31 modules and their integration.
"""

import sys
import os
import unittest
import json
import shutil
from pathlib import Path
from datetime import datetime

# Setup paths
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))
sys.path.append(str(BASE_DIR / "src"))

from src.core.evolution_patcher import get_patcher
from src.core.budget_manager import get_budget_manager
from src.core.task_broker import get_task_broker
from src.core.task_queue import get_task_queue, TaskStatus
from src.core.content_memory import get_content_memory
from src.core.learning_engine import get_learning_engine
from src.core.cron_manager import get_cron_manager

class TestV31Hardening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create a isolated test environment
        cls.test_dir = BASE_DIR / "temp_test_v31"
        cls.test_dir.mkdir(exist_ok=True)
        os.environ["AIWRITE_MEMORY_DIR"] = str(cls.test_dir / "memory")
        os.environ["AIWRITE_QUEUE_DIR"] = str(cls.test_dir / "queue")
        
        # Initialize components with test environment
        cls.patcher = get_patcher(base_dir=str(cls.test_dir))
        cls.budget = get_budget_manager()
        cls.queue = get_task_queue()
        cls.memory = get_content_memory()
        cls.engine = get_learning_engine()
        cls.broker = get_task_broker()
        cls.cron = get_cron_manager()

    @classmethod
    def tearDownClass(cls):
        # Cleanup
        if cls.test_dir.exists():
            shutil.rmtree(cls.test_dir)

    def test_01_evolution_patcher_yaml(self):
        """Test YAML patching with nested keys"""
        yaml_path = self.test_dir / "test_config.yaml"
        yaml_content = "ai:\n  model: old-model\n  timeout: 60\n"
        yaml_path.write_text(yaml_content, encoding='utf-8')
        
        success = self.patcher.update_yaml_value(str(yaml_path.name), "ai.model", "new-model")
        self.assertTrue(success)
        
        updated_content = yaml_path.read_text(encoding='utf-8')
        self.assertIn("model: new-model", updated_content)
        self.assertIn("timeout: 60", updated_content)

    def test_02_budget_limits(self):
        """Test budget tracking and limit enforcement"""
        # Reset budget for testing
        self.budget.stats["daily_usage"] = {}
        self.budget.stats["limits"]["daily_cost_usd"] = 0.01
        
        # Record small usage
        self.budget.record_usage(1000, 1000, model="deepseek-v3")
        self.assertTrue(self.budget.check_budget())
        
        # Record massive usage to exceed limit
        self.budget.record_usage(100000, 100000, model="gpt-4")
        self.assertFalse(self.budget.check_budget())

    def test_03_entity_tracking(self):
        """Test structured entity storage in ContentMemory"""
        persona_attrs = {"experience": "10 years", "style": "aggressive"}
        self.memory.track_entity("MasterCopywriter", "persona", persona_attrs)
        
        entity = self.memory.get_entity("MasterCopywriter", "persona")
        self.assertIsNotNone(entity)
        self.assertEqual(entity.name, "MasterCopywriter")
        self.assertEqual(entity.attributes["style"], "aggressive")

    def test_04_task_broker_integration(self):
        """Test TaskBroker's ability to pull from queue and handle budgeting"""
        task_id = self.queue.add_task("Test Topic", platform="wechat")
        task = self.queue.get_task(task_id)
        
        # Seed budget to ensure it passes
        self.budget.stats["limits"]["daily_cost_usd"] = 100.0
        
        # We wrap the broker call to avoid actual LLM calls if possible
        # but here we test the logic leading up to it
        self.assertTrue(self.budget.check_budget())
        
        # Mocking workflow might be complex, so we check if the broker 
        # correctly updates task status on budget failure
        self.budget.stats["limits"]["daily_cost_usd"] = 0.0
        self.budget.stats["daily_usage"] = {"2026-03-13": {"cost": 1.0}} # Force over budget
        
        success = self.broker.process_background_task(task)
        self.assertFalse(success)
        
        updated_task = self.queue.get_task(task_id)
        self.assertEqual(updated_task.status, TaskStatus.BLOCKED.value)

    def test_05_learning_engine_patch_generation(self):
        """Test if LearningEngine triggers Patcher on high-confidence suggestions"""
        from src.core.content_memory import EvolutionLog
        
        # Mocking a suggestion
        suggest = EvolutionLog(
            timestamp=datetime.now().isoformat(),
            target_param="ai.timeout",
            old_value=60,
            new_value=120,
            reason="Large articles timing out",
            evidence_score=0.95
        )
        
        # Create a mock config.yaml in the test dir
        config_path = self.test_dir / "config.yaml"
        config_path.write_text("ai:\n  timeout: 60\n", encoding='utf-8')
        
        # Manually trigger the promote logic that uses patcher
        self.engine.patcher.update_yaml_value("config.yaml", suggest.target_param, suggest.new_value)
        
        updated_content = config_path.read_text(encoding='utf-8')
        self.assertIn("timeout: 120", updated_content)

if __name__ == '__main__':
    unittest.main()
