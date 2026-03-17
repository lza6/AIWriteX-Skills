#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EvolutionPatcher
Safely applies evolution suggestions to system config
"""

import os
import yaml
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from .logger import get_logger
from .config import get_config

logger = get_logger(__name__)

class EvolutionPatcher:
    """
    负责将进化建议应用到物理配置文件
    支持备份与回滚逻辑
    """
    
    def __init__(self, base_dir: Optional[str] = None):
        self.config_manager = get_config()
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.patch_log_path = self.base_dir / "data/evolution/patch_history.json"
        self.patch_log_path.parent.mkdir(parents=True, exist_ok=True)
        
    def apply_suggestions(self, suggestions: List[Any]) -> int:
        """
        批量应用进化建议
        返回成功应用的数量
        """
        if not suggestions:
            return 0
            
        applied_count = 0
        for suggestion in suggestions:
            if self._apply_single_patch(suggestion):
                applied_count += 1
                
        return applied_count

    def _apply_single_patch(self, suggestion: Any) -> bool:
        """应用单条补丁"""
        try:
            target = suggestion.target_param
            new_val = suggestion.new_value
            reason = suggestion.reason
            
            # 1. 记录原始值
            old_val = self.config_manager.get(target)
            
            if old_val == new_val:
                logger.debug(f"ℹ️ [Evolution] Skip: {target} is already {new_val}")
                return False
                
            # 2. 执行物理修改 (带锚点校验)
            context = suggestion.metadata.get('patch_context') if hasattr(suggestion, 'metadata') else None
            
            if context and not self._verify_context(target, context):
                logger.warning(f"⚠️ [Evolution] Patch rejected: Context mismatch for {target}")
                return False

            logger.info(f"🧬 [Evolution] Patching {target}: {old_val} -> {new_val} (Reason: {reason})")
            self.config_manager.set(target, new_val)
            
            # 3. 记录日志
            self._log_patch(target, old_val, new_val, reason)
            return True
            
        except Exception as e:
            logger.error(f"❌ [Evolution] Failed to patch suggestion: {e}")
            return False

    def _verify_context(self, target: str, expected_context: Any) -> bool:
        """验证配置上下文是否匹配锚点"""
        current_val = self.config_manager.get(target)
        # 简单比对当前值是否与记录补丁时的原始值(或上下文)一致
        return current_val == expected_context

    def _log_patch(self, target: str, old: Any, new: Any, reason: str):
        """持久化记录补丁历史"""
        history = []
        if self.patch_log_path.exists():
            try:
                with open(self.patch_log_path, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except:
                pass
                
        history.append({
            "timestamp": datetime.now().isoformat(),
            "target": target,
            "old_value": old,
            "new_value": new,
            "reason": reason,
            "status": "applied"
        })
        
        # 仅保留最近 50 条
        with open(self.patch_log_path, 'w', encoding='utf-8') as f:
            json.dump(history[-50:], f, indent=2, ensure_ascii=False)

    def revert_last_patch(self) -> bool:
        """回滚最近一次生效的补丁（用于安全恢复）"""
        if not self.patch_log_path.exists():
            return False
            
        try:
            with open(self.patch_log_path, 'r', encoding='utf-8') as f:
                history = json.load(f)
                
            if not history:
                return False
                
            last = history[-1]
            if last["status"] == "reverted":
                return False
                
            logger.warning(f"🔙 [Evolution] Reverting {last['target']} to {last['old_value']}")
            self.config_manager.set(last["target"], last["old_value"])
            
            last["status"] = "reverted"
            last["revert_time"] = datetime.now().isoformat()
            
            with open(self.patch_log_path, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
                
            return True
        except Exception as e:
            logger.error(f"❌ [Evolution] Revert failed: {e}")
            return False

    def update_yaml_value(self, file_path: str, target: str, value: Any):
        """兼容旧版接口的直接更新方法"""
        logger.info(f"🧬 [Evolution] Direct YAML patch: {target} -> {value}")
        self.config_manager.set(target, value)

_patcher = None

def get_evolution_patcher(base_dir: Optional[str] = None) -> EvolutionPatcher:
    global _patcher
    if _patcher is None:
        _patcher = EvolutionPatcher(base_dir=base_dir)
    return _patcher

# Alias for backward compatibility
get_patcher = get_evolution_patcher
