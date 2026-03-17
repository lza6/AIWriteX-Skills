#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HygieneSubagent
Proactive data maintenance and system cleanup
"""

import os
import shutil
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any
from .logger import get_logger

logger = get_logger(__name__)

class HygieneSubagent:
    """
    负责系统自动清理与“减负”
    定期移除陈旧日志、缓存和冗余测试数据
    """
    
    def __init__(self, data_root: str = "data"):
        self.data_root = Path(data_root)
        
    def run_cleaning_cycle(self):
        """执行一个完整的清理周期"""
        logger.info("🧹 Hygiene Cycle: Cleaning debris and optimizing local state...")
        
        counts = {
            "tmp_dirs": self._cleanup_temp_memory_dirs(),
            "old_wal": self._cleanup_old_logs("wal", pattern="*.log", days=14),
            "evolution_logs": self._cleanup_old_logs("evolution", pattern="ev_*.json", days=30),
            "cache": self._cleanup_old_logs("cache", pattern="*", days=7)
        }
        
        # 汇报成果
        total = sum(counts.values())
        if total > 0:
            logger.info(f"✨ Hygiene Complete: Removed {total} items ({counts})")
        else:
            logger.info("✅ Hygiene Complete: System is already lean.")
            
        self._check_disk_usage()

    def _cleanup_temp_memory_dirs(self) -> int:
        """清理测试残留的内存目录 (e.g., .test_memory)"""
        removed = 0
        patterns = [".test_memory*", ".aiwritex_test*", "test_phase*"]
        
        for root in [self.data_root, Path.cwd()]:
            for pattern in patterns:
                for path in root.glob(pattern):
                    if path.is_dir():
                        try:
                            # 仅清理超过 1 小时的测试目录，防止误删正在进行的测试
                            if time.time() - path.stat().st_mtime > 3600:
                                logger.info(f"🗑️ [Hygiene] Removing temp dir: {path}")
                                shutil.rmtree(path)
                                removed += 1
                        except Exception as e:
                             logger.debug(f"Could not remove {path}: {e}")
        return removed

    def _cleanup_old_logs(self, sub_dir: str, pattern: str, days: int) -> int:
        """根据日期定期清理子目录中的文件"""
        target_dir = self.data_root / sub_dir
        if not target_dir.exists():
            return 0
            
        removed = 0
        cutoff = datetime.now() - timedelta(days=days)
        
        for file_path in target_dir.glob(pattern):
            if file_path.is_file():
                try:
                    mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if mtime < cutoff:
                        file_path.unlink()
                        removed += 1
                except Exception as e:
                    logger.debug(f"Could not remove {file_path}: {e}")
        return removed

    def _check_disk_usage(self):
        """监控数据目录大小"""
        total_size = sum(f.stat().st_size for f in self.data_root.rglob('*') if f.is_file())
        size_mb = total_size / (1024 * 1024)
        
        if size_mb > 500: # 500MB 预警
             logger.warning(f"⚠️ Data directory size is reaching {size_mb:.1f}MB. Consider manual archival.")
        else:
             logger.debug(f"📊 Current data footprint: {size_mb:.1f}MB")

_hygiene = None

def get_hygiene_subagent() -> HygieneSubagent:
    global _hygiene
    if _hygiene is None:
        _hygiene = HygieneSubagent()
    return _hygiene
