#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - Structured Logging System
Comprehensive logging with rotation, formatting, and level management
"""
import logging
import logging.handlers
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Optional
import json

# Log directory setup - 项目内logs目录
LOG_DIR = Path.cwd() / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log levels with colors for console output
LOG_COLORS = {
    'DEBUG': '\033[36m',      # Cyan
    'INFO': '\033[34m',       # Blue
    'SUCCESS': '\033[32m',    # Green
    'WARNING': '\033[33m',    # Yellow
    'ERROR': '\033[31m',      # Red
    'CRITICAL': '\033[35m',   # Magenta
    'RESET': '\033[0m'        # Reset
}


class ColoredFormatter(logging.Formatter):
    """Formatter with color support for console output"""
    
    def format(self, record: logging.LogRecord) -> str:
        # Add color to level name
        levelname = record.levelname
        if levelname in LOG_COLORS:
            record.levelname = f"{LOG_COLORS[levelname]}{levelname}{LOG_COLORS['RESET']}"
        
        return super().format(record)


class StructuredLogFormatter(logging.Formatter):
    """JSON structured formatter for file output"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Add extra fields
        for key, value in record.__dict__.items():
            if key not in ['timestamp', 'level', 'logger', 'message', 'module', 
                          'function', 'line', 'exc_info', 'args', 'created',
                          'filename', 'levelno', 'msecs', 'pathname', 'process',
                          'processName', 'relativeCreated', 'stack_info', 'thread', 'threadName']:
                log_data[key] = value
        
        return json.dumps(log_data, ensure_ascii=False)


class ProgressHandler(logging.Handler):
    """Custom handler for progress updates"""
    
    def __init__(self, callback=None):
        super().__init__()
        self.callback = callback
    
    def emit(self, record: logging.LogRecord):
        if hasattr(record, 'progress'):
            if self.callback:
                self.callback(record.progress)


def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    Get a configured logger instance
    
    Args:
        name: Logger name (typically __name__)
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Set level
    log_level = level or os.environ.get('AIWRITE_LOG_LEVEL', 'INFO')
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Console handler with fallback for emojis on Windows
    # Force UTF-8 for console output if possible
    try:
        if hasattr(sys.stdout, 'encoding') and sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
            import codecs
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    except Exception:
        pass

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    # Use simple format for console
    console_format = '%(levelname)s - %(message)s'
    console_formatter = ColoredFormatter(console_format)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation (structured JSON)
    log_file = LOG_DIR / 'aiwritex.log'
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_formatter = StructuredLogFormatter()
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Error file handler (separate file for errors)
    error_file = LOG_DIR / 'errors' / f'error_{datetime.now():%Y%m%d}.log'
    error_file.parent.mkdir(exist_ok=True)
    error_handler = logging.handlers.RotatingFileHandler(
        error_file,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_formatter)
    logger.addHandler(error_handler)
    
    # Don't propagate to root logger
    logger.propagate = False
    
    return logger


def log_stage_start(logger: logging.Logger, stage_name: str, stage_num: int):
    """Log stage start with clear visual marker"""
    logger.info("")
    logger.info("=" * 60)
    logger.info(f" STAGE {stage_num}/7: {stage_name.upper()}")
    logger.info("=" * 60)


def log_stage_end(logger: logging.Logger, stage_name: str, duration: float):
    """Log stage completion"""
    logger.info(f" DONE - STAGE COMPLETE: {stage_name} ({duration:.1f}s)")
    logger.info("-" * 60)


def log_progress(logger: logging.Logger, current: int, total: int, message: str = ""):
    """Log progress percentage"""
    percentage = (current / total) * 100 if total > 0 else 0
    bar_length = 30
    filled = int(bar_length * current / total) if total > 0 else 0
    bar = '█' * filled + '░' * (bar_length - filled)
    
    logger.info(f"\rProgress: [{bar}] {percentage:.1f}% {message}")


class ExecutionLogger:
    """Logger for execution history tracking"""
    
    def __init__(self):
        self.history_file = LOG_DIR / 'execution' / 'history.json'
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log_execution(self, record: dict):
        """Log an execution record"""
        history = []
        
        # Load existing history
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except (json.JSONDecodeError, IOError):
                history = []
        
        # Add timestamp
        record['timestamp'] = datetime.now().isoformat()
        
        # Append new record
        history.append(record)
        
        # Keep only last 100 records
        history = history[-100:]
        
        # Save
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    
    def get_history(self, limit: int = 10) -> list:
        """Get execution history"""
        if not self.history_file.exists():
            return []
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            return history[-limit:]
        except (json.JSONDecodeError, IOError):
            return []


# Convenience function for quick logging
def quick_log(message: str, level: str = 'INFO'):
    """Quick log without setting up full logger"""
    logger = get_logger('quick')
    getattr(logger, level.lower())(message)


if __name__ == '__main__':
    # Test logging
    logger = get_logger(__name__, 'DEBUG')
    
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    
    log_stage_start(logger, "Test Stage", 1)
    log_stage_end(logger, "Test Stage", 1.5)
    
    execution_logger = ExecutionLogger()
    execution_logger.log_execution({
        'topic': 'Test',
        'platform': 'wechat',
        'status': 'success'
    })
    
    print(f"\nLog files location: {LOG_DIR}")
