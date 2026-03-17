
import sys
import os
import json
import time
import shutil
from pathlib import Path
from datetime import datetime
import unittest
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from src.core.content_memory import ContentMemory
from src.core.task_queue import WritingTaskQueue
from src.core.cron_manager import CronManager
from src.core.learning_engine import LearningEngine
from src.core.task_broker import TaskBroker
from src.core.exceptions import handle_exception, AIWriteXError

class TestV31Optimizations(unittest.TestCase):
    def setUp(self):
        # Use isolated directories for testing
        self.test_queue_dir = Path(".test_queue_opt").absolute()
        self.test_memory_dir = Path(".test_memory_opt").absolute()
        
        # Ensure clean state
        if self.test_queue_dir.exists():
            shutil.rmtree(self.test_queue_dir)
        if self.test_memory_dir.exists():
            shutil.rmtree(self.test_memory_dir)
            
        self.test_queue_dir.mkdir(exist_ok=True, parents=True)
        self.test_memory_dir.mkdir(exist_ok=True, parents=True)
        
        # Override environment
        os.environ["AIWRITE_QUEUE_DIR"] = str(self.test_queue_dir)
        os.environ["AIWRITE_MEMORY_DIR"] = str(self.test_memory_dir)
        
        # Instantiate test components
        self.queue = WritingTaskQueue(queue_dir=str(self.test_queue_dir))
        self.memory = ContentMemory(memory_dir=str(self.test_memory_dir))
        self.engine = LearningEngine(memory=self.memory)
        self.broker = TaskBroker()
        self.broker.queue = self.queue # Inject isolated queue
        
        # Force SYNCHRONOUS execution for tests
        self.broker.run_async = lambda task: self.broker.process_background_task(task)
        
        # Setup patches for getters
        self.patchers = [
            patch('src.core.task_queue.get_task_queue', return_value=self.queue),
            patch('src.core.content_memory.get_content_memory', return_value=self.memory),
            patch('src.core.learning_engine.get_learning_engine', return_value=self.engine),
            patch('src.core.task_broker.get_task_broker', return_value=self.broker)
        ]
        for p in self.patchers:
            p.start()

        self.cron = CronManager()
        self.cron.task_queue = self.queue
        self.cron.broker = self.broker

    def tearDown(self):
        for p in self.patchers:
            p.stop()
        if self.test_queue_dir.exists():
            shutil.rmtree(self.test_queue_dir)
        if self.test_memory_dir.exists():
            shutil.rmtree(self.test_memory_dir)

    def test_memory_atomic_write(self):
        """Pillar 1: Verify atomic session state write"""
        print("\n[Test] Verifying Pivot 1: Atomic Memory Write...")
        test_task = "Verification of Atomic Write " + datetime.now().isoformat()
        self.memory.update_session_state(task=test_task, actions=["Action 1", "Action 2"])
        
        content = self.memory.session_state_path.read_text(encoding='utf-8')
        self.assertIn(test_task, content)
        self.assertIn("Action 1", content)
        print("✅ Session State atomic write verified.")

    def test_error_capture(self):
        """Pillar 2: Verify error capturing in learning engine"""
        print("\n[Test] Verifying Pivot 2: Systematic Error Capture...")
        
        @handle_exception
        def fail_function():
            raise AIWriteXError("Simulated Failure for Verification", "VERIFY_ERROR")

        try:
            fail_function()
        except AIWriteXError:
            pass

        # Check WAL for error capture
        wal_logs = list(self.memory.wal_dir.glob("learning_*.log"))
        found = False
        for log_file in wal_logs:
            data = json.loads(log_file.read_text(encoding='utf-8'))
            if "Simulated Failure" in data.get("details", ""):
                found = True
                break
        
        self.assertTrue(found, "Error should be captured in WAL logs")
        print("✅ Error capture verified.")

    @patch('src.core.task_broker.SevenStageWorkflow')
    def test_task_queue_processing(self, mock_workflow_class):
        """Pillar 3: Verify proactive task queue processing"""
        print("\n[Test] Verifying Pivot 3: Proactive Task Queue...")
        
        # Setup mock workflow to finish immediately
        mock_workflow = MagicMock()
        mock_workflow.execute.return_value = {'success': True}
        mock_workflow_class.return_value = mock_workflow
        
        # Use a fresh QEUEU.md path for the test
        queue_path = Path("tasks/QUEUE.md").absolute()
        queue_path.parent.mkdir(exist_ok=True)
        
        # Create a mock queue
        queue_path.write_text("# Queue\n- [ ] Integration Test Task | wechat | priority: high\n", encoding='utf-8')
        
        # Run the sync and process (now synchronously)
        self.queue._sync_md_queue()
        self.cron._process_task_queue()
        
        # Verify it was completed in the Markdown file
        content = queue_path.read_text(encoding='utf-8')
        self.assertIn("- [x] Integration Test Task", content)
        print("✅ Task queue processing verified.")

if __name__ == '__main__':
    unittest.main()
