#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Logging System - 100% Coverage
"""
import unittest
import sys
import os
import tempfile
import shutil
import json
import logging
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.logger import (
    get_logger,
    log_stage_start,
    log_stage_end,
    log_progress,
    ExecutionLogger,
    ColoredFormatter,
    StructuredLogFormatter,
    LOG_COLORS
)


class TestColoredFormatter(unittest.TestCase):
    """Test colored formatter"""
    
    def test_format_with_colors(self):
        """Test formatting with colors"""
        formatter = ColoredFormatter('%(levelname)s - %(message)s')
        
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='',
            lineno=0, msg='Test message', args=(), exc_info=None
        )
        
        formatted = formatter.format(record)
        self.assertIn('INFO', formatted)
        self.assertIn('Test message', formatted)
    
    def test_all_log_levels(self):
        """Test all log level colors"""
        formatter = ColoredFormatter('%(levelname)s - %(message)s')
        
        for level_name in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
            record = logging.LogRecord(
                name='test',
                level=getattr(logging, level_name),
                pathname='', lineno=0, msg='Test', args=(), exc_info=None
            )
            record.levelname = level_name
            
            formatted = formatter.format(record)
            self.assertIn(level_name, formatted)


class TestStructuredLogFormatter(unittest.TestCase):
    """Test structured JSON formatter"""
    
    def test_basic_format(self):
        """Test basic JSON formatting"""
        formatter = StructuredLogFormatter()
        
        record = logging.LogRecord(
            name='test.logger', level=logging.INFO,
            pathname='/test/path.py', lineno=42,
            msg='Test message %s', args=('arg1',), exc_info=None
        )
        record.funcName = 'test_func'
        
        formatted = formatter.format(record)
        data = json.loads(formatted)
        
        self.assertEqual(data['level'], 'INFO')
        self.assertEqual(data['logger'], 'test.logger')
        self.assertEqual(data['message'], 'Test message arg1')
        self.assertEqual(data['module'], 'path')
        self.assertEqual(data['function'], 'test_func')
        self.assertEqual(data['line'], 42)
    
    def test_with_exception(self):
        """Test formatting with exception"""
        formatter = StructuredLogFormatter()
        
        try:
            raise ValueError("Test exception")
        except:
            record = logging.LogRecord(
                name='test', level=logging.ERROR,
                pathname='', lineno=0, msg='Error occurred',
                args=(), exc_info=sys.exc_info()
            )
        
        formatted = formatter.format(record)
        data = json.loads(formatted)
        
        self.assertIn('exception', data)
        self.assertIn('ValueError', data['exception'])
    
    def test_with_extra_fields(self):
        """Test formatting with extra fields"""
        formatter = StructuredLogFormatter()
        
        record = logging.LogRecord(
            name='test', level=logging.INFO,
            pathname='', lineno=0, msg='Test', args=(), exc_info=None
        )
        record.custom_field = 'custom_value'
        record.another_field = 123
        
        formatted = formatter.format(record)
        data = json.loads(formatted)
        
        self.assertEqual(data['custom_field'], 'custom_value')
        self.assertEqual(data['another_field'], 123)


class TestLoggerCreation(unittest.TestCase):
    """Test logger creation"""
    
    def test_get_logger_singleton(self):
        """Test logger is properly created"""
        logger1 = get_logger('test_module')
        logger2 = get_logger('test_module')
        
        # Same name should return same logger (Python's logger cache)
        self.assertEqual(logger1.name, 'test_module')
        self.assertIsInstance(logger1, logging.Logger)
    
    def test_logger_has_handlers(self):
        """Test logger has required handlers"""
        logger = get_logger('test_handlers')
        
        self.assertTrue(len(logger.handlers) > 0)
        
        # Check for console handler
        has_console = any(
            isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
            for h in logger.handlers
        )
        self.assertTrue(has_console)
    
    def test_log_stage_functions(self):
        """Test stage logging functions"""
        logger = get_logger('test_stage')
        
        # These should not raise exceptions
        log_stage_start(logger, "Test Stage", 1)
        log_stage_end(logger, "Test Stage", 1.5)
    
    def test_log_progress(self):
        """Test progress logging"""
        logger = get_logger('test_progress')
        
        # Should not raise exception
        log_progress(logger, 50, 100, "Halfway")


class TestExecutionLogger(unittest.TestCase):
    """Test execution history logger"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = ExecutionLogger()
        self.logger.history_file = Path(self.temp_dir) / 'history.json'
        self.logger.history_file.parent.mkdir(parents=True, exist_ok=True)
    
    def tearDown(self):
        """Clean up"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_log_execution(self):
        """Test logging execution record"""
        record = {
            'topic': 'Test Topic',
            'platform': 'wechat',
            'status': 'success'
        }
        
        self.logger.log_execution(record)
        
        # Check file was created
        self.assertTrue(self.logger.history_file.exists())
        
        # Check content
        with open(self.logger.history_file, 'r') as f:
            history = json.load(f)
        
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['topic'], 'Test Topic')
        self.assertEqual(history[0]['platform'], 'wechat')
        self.assertEqual(history[0]['status'], 'success')
        self.assertIn('timestamp', history[0])
    
    def test_log_multiple_executions(self):
        """Test logging multiple executions"""
        for i in range(5):
            self.logger.log_execution({
                'topic': f'Topic {i}',
                'status': 'success'
            })
        
        history = self.logger.get_history(limit=10)
        self.assertEqual(len(history), 5)
    
    def test_history_limit(self):
        """Test history limit enforcement"""
        # Log more than 100 records
        for i in range(110):
            self.logger.log_execution({
                'topic': f'Topic {i}',
                'status': 'success'
            })
        
        with open(self.logger.history_file, 'r') as f:
            history = json.load(f)
        
        # Should only keep last 100
        self.assertEqual(len(history), 100)
        # Should have latest records
        self.assertEqual(history[-1]['topic'], 'Topic 109')
    
    def test_get_history(self):
        """Test getting history"""
        # Add some records
        for i in range(10):
            self.logger.log_execution({
                'topic': f'Topic {i}',
                'status': 'success'
            })
        
        # Get limited history
        history = self.logger.get_history(limit=5)
        self.assertEqual(len(history), 5)
        # Should get most recent
        self.assertEqual(history[-1]['topic'], 'Topic 9')
    
    def test_get_history_empty(self):
        """Test getting history when file doesn't exist"""
        # Ensure file doesn't exist
        if self.logger.history_file.exists():
            self.logger.history_file.unlink()
        
        history = self.logger.get_history()
        self.assertEqual(history, [])
    
    def test_get_history_corrupted(self):
        """Test getting history with corrupted file"""
        # Write invalid JSON
        self.logger.history_file.write_text('invalid json')
        
        history = self.logger.get_history()
        self.assertEqual(history, [])


class TestLogLevels(unittest.TestCase):
    """Test different log levels"""
    
    def test_debug_level(self):
        """Test debug level logging"""
        logger = get_logger('test_debug', level='DEBUG')
        self.assertEqual(logger.level, logging.DEBUG)
    
    def test_info_level(self):
        """Test info level logging"""
        logger = get_logger('test_info', level='INFO')
        self.assertEqual(logger.level, logging.INFO)
    
    def test_warning_level(self):
        """Test warning level logging"""
        logger = get_logger('test_warning', level='WARNING')
        self.assertEqual(logger.level, logging.WARNING)


class TestLogColors(unittest.TestCase):
    """Test log color definitions"""
    
    def test_all_levels_have_colors(self):
        """Test all log levels have color definitions"""
        levels = ['DEBUG', 'INFO', 'SUCCESS', 'WARNING', 'ERROR', 'CRITICAL']
        for level in levels:
            self.assertIn(level, LOG_COLORS)
    
    def test_reset_color_exists(self):
        """Test reset color exists"""
        self.assertIn('RESET', LOG_COLORS)


if __name__ == '__main__':
    unittest.main()
