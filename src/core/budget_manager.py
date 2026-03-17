#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 - 资源与 Token 预算管理器
记录 Token 消耗、文件大小，并提供预算防护。
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from .logger import get_logger

logger = get_logger(__name__)

class BudgetManager:
    """
    预算管理器
    追踪跨会话的 Token 使用量和运营成本。
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        if storage_path is None:
            storage_path = Path("data/budget_stats.json")
        else:
            storage_path = Path(storage_path)
            
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logger
        self.stats = self._load_stats()

    def _load_stats(self) -> Dict:
        if self.storage_path.exists():
            try:
                return json.loads(self.storage_path.read_text(encoding='utf-8'))
            except:
                pass
        return {
            "daily_usage": {}, # "YYYY-MM-DD": {"prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0}
            "total_usage": {"prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0},
            "limits": {
                "daily_cost_usd": 5.0,
                "daily_tokens": 1000000
            }
        }

    def _save_stats(self):
        try:
            self.storage_path.write_text(json.dumps(self.stats, indent=2), encoding='utf-8')
        except Exception as e:
            self.logger.error(f"❌ 无法保存预算统计: {e}")

    def record_usage(self, prompt_tokens: int, completion_tokens: int, model: str = "default"):
        """记录 Token 使用量"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 简单估算成本 (每1M tokens) - 可根据 model 扩展
        price_per_1m = 0.5 # 默认 0.5 USD / 1M tokens
        if "deepseek" in model.lower():
            price_per_1m = 0.2
        elif "gpt-4" in model.lower():
            price_per_1m = 10.0
            
        cost = (prompt_tokens + completion_tokens) / 1000000 * price_per_1m
        
        if today not in self.stats["daily_usage"]:
            self.stats["daily_usage"][today] = {"prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0}
            
        # 更新日用量
        self.stats["daily_usage"][today]["prompt_tokens"] += prompt_tokens
        self.stats["daily_usage"][today]["completion_tokens"] += completion_tokens
        self.stats["daily_usage"][today]["cost"] += cost
        
        # 更新总用量
        self.stats["total_usage"]["prompt_tokens"] += prompt_tokens
        self.stats["total_usage"]["completion_tokens"] += completion_tokens
        self.stats["total_usage"]["cost"] += cost
        
        self._save_stats()
        self.logger.debug(f"💰 预算记录: +{prompt_tokens + completion_tokens} tokens, 累计当日花费: ${self.stats['daily_usage'][today]['cost']:.4f}")

    def check_budget(self) -> bool:
        """检查是否超出预算限制"""
        today = datetime.now().strftime("%Y-%m-%d")
        if today not in self.stats["daily_usage"]:
            return True
            
        daily = self.stats["daily_usage"][today]
        limits = self.stats["limits"]
        
        if daily["cost"] >= limits["daily_cost_usd"]:
            self.logger.warning(f"🚨 已达到今日金额限制: ${daily['cost']:.2f}")
            return False
            
        if (daily["prompt_tokens"] + daily["completion_tokens"]) >= limits["daily_tokens"]:
            self.logger.warning(f"🚨 已达到今日 Token 限制: {limits['daily_tokens']}")
            return False
            
        return True

# 全局实例
_budget_manager = None

def get_budget_manager() -> BudgetManager:
    global _budget_manager
    if _budget_manager is None:
        _budget_manager = BudgetManager()
    return _budget_manager
