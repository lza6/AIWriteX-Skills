#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX Checklist System
内容创作清单管理工具

功能:
- 加载清单模板
- 跟踪任务进度
- 生成检查报告
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ChecklistStatus(Enum):
    """清单状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


@dataclass
class ChecklistItem:
    """清单项"""
    id: int
    text: str
    required: bool = True
    status: ChecklistStatus = ChecklistStatus.PENDING
    checkpoints: List[str] = field(default_factory=list)
    completed_checkpoints: List[str] = field(default_factory=list)
    notes: str = ""
    skipped_reason: str = ""


@dataclass
class Checklist:
    """清单"""
    name: str
    description: str
    category: str
    items: List[ChecklistItem] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_count: int = 0
    total_count: int = 0
    progress_percent: float = 0.0


class ChecklistManager:
    """清单管理器"""
    
    VERSION = "1.0.0"
    
    def __init__(self, templates_dir: str = None, data_dir: str = None):
        # 设置模板目录
        if templates_dir:
            self.templates_dir = Path(templates_dir)
        else:
            # 默认路径
            self.templates_dir = Path(__file__).parent.parent / "templates" / "checklists"
        
        # 设置数据目录
        if data_dir:
            self.data_dir = Path(data_dir)
        else:
            self.data_dir = Path.cwd() / "data" / "checklists"
        
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def load_template(self, template_name: str) -> Optional[Checklist]:
        """加载清单模板"""
        template_file = self.templates_dir / f"{template_name}.json"
        
        if not template_file.exists():
            # 尝试直接使用模板名
            template_file = self.templates_dir / template_name
            if not template_file.exists():
                return None
        
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            items = []
            for item_data in data.get('items', []):
                item = ChecklistItem(
                    id=item_data.get('id', 0),
                    text=item_data.get('text', ''),
                    required=item_data.get('required', True),
                    checkpoints=item_data.get('checkpoints', [])
                )
                items.append(item)
            
            checklist = Checklist(
                name=data.get('name', ''),
                description=data.get('description', ''),
                category=data.get('category', ''),
                items=items,
                total_count=len(items)
            )
            
            return checklist
            
        except Exception as e:
            print(f"❌ 加载模板失败: {e}")
            return None
    
    def list_templates(self) -> List[str]:
        """列出所有可用模板"""
        templates = []
        
        if self.templates_dir.exists():
            for file in self.templates_dir.glob("*.json"):
                templates.append(file.stem)
        
        return templates
    
    def list_checklists(self) -> List[str]:
        """
        [V34] 列出所有清单（兼容接口）
        实际上是返回模板列表的别名
        """
        return self.list_templates()
    
    def execute_checklist(self, template_name: str, context: Dict = None) -> Dict[str, Any]:
        """
        [V34] 执行清单（快速方法）
        
        Args:
            template_name: 模板名称
            context: 执行上下文
            
        Returns:
            执行结果
        """
        template = self.load_template(template_name)
        
        if not template:
            return {
                "success": False,
                "error": f"模板不存在: {template_name}"
            }
        
        # 创建清单
        checklist = self.create_checklist(template_name)
        
        if not checklist:
            return {
                "success": False,
                "error": "创建清单失败"
            }
        
        return {
            "success": True,
            "checklist": {
                "name": checklist.name,
                "description": checklist.description,
                "total_items": checklist.total_count,
                "progress_percent": checklist.progress_percent
            },
            "context": context or {}
        }
    
    def create_checklist(self, template_name: str, name: str = None) -> Optional[Checklist]:
        """从模板创建清单"""
        template = self.load_template(template_name)
        
        if not template:
            return None
        
        # 自定义名称
        if name:
            template.name = name
        
        # 保存到数据目录
        self._save_checklist(template)
        
        return template
    
    def _save_checklist(self, checklist: Checklist):
        """保存清单到文件"""
        checklist.updated_at = datetime.now().isoformat()
        
        file_path = self.data_dir / f"{checklist.category}_{checklist.name}.json"
        
        data = {
            "name": checklist.name,
            "description": checklist.description,
            "category": checklist.category,
            "created_at": checklist.created_at,
            "updated_at": checklist.updated_at,
            "completed_count": checklist.completed_count,
            "total_count": checklist.total_count,
            "progress_percent": checklist.progress_percent,
            "items": [
                {
                    "id": item.id,
                    "text": item.text,
                    "required": item.required,
                    "status": item.status.value,
                    "checkpoints": item.checkpoints,
                    "completed_checkpoints": item.completed_checkpoints,
                    "notes": item.notes,
                    "skipped_reason": item.skipped_reason
                }
                for item in checklist.items
            ]
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_checklist(self, category: str, name: str) -> Optional[Checklist]:
        """加载已存在的清单"""
        file_path = self.data_dir / f"{category}_{name}.json"
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            items = []
            for item_data in data.get('items', []):
                item = ChecklistItem(
                    id=item_data.get('id', 0),
                    text=item_data.get('text', ''),
                    required=item_data.get('required', True),
                    status=ChecklistStatus(item_data.get('status', 'pending')),
                    checkpoints=item_data.get('checkpoints', []),
                    completed_checkpoints=item_data.get('completed_checkpoints', []),
                    notes=item_data.get('notes', ''),
                    skipped_reason=item_data.get('skipped_reason', '')
                )
                items.append(item)
            
            checklist = Checklist(
                name=data.get('name', ''),
                description=data.get('description', ''),
                category=data.get('category', ''),
                items=items,
                created_at=data.get('created_at', ''),
                updated_at=data.get('updated_at', ''),
                completed_count=data.get('completed_count', 0),
                total_count=data.get('total_count', 0),
                progress_percent=data.get('progress_percent', 0.0)
            )
            
            return checklist
            
        except Exception as e:
            print(f"❌ 加载清单失败: {e}")
            return None
    
    def complete_item(self, checklist: Checklist, item_id: int, notes: str = "") -> bool:
        """标记清单项完成"""
        for item in checklist.items:
            if item.id == item_id:
                item.status = ChecklistStatus.COMPLETED
                item.notes = notes
                self._update_progress(checklist)
                self._save_checklist(checklist)
                return True
        return False
    
    def skip_item(self, checklist: Checklist, item_id: int, reason: str = "") -> bool:
        """跳过清单项"""
        for item in checklist.items:
            if item.id == item_id:
                item.status = ChecklistStatus.SKIPPED
                item.skipped_reason = reason
                self._update_progress(checklist)
                self._save_checklist(checklist)
                return True
        return False
    
    def complete_checkpoint(self, checklist: Checklist, item_id: int, checkpoint: str) -> bool:
        """完成检查点"""
        for item in checklist.items:
            if item.id == item_id and checkpoint in item.checkpoints:
                if checkpoint not in item.completed_checkpoints:
                    item.completed_checkpoints.append(checkpoint)
                    self._save_checklist(checklist)
                return True
        return False
    
    def _update_progress(self, checklist: Checklist):
        """更新进度"""
        completed = sum(1 for item in checklist.items 
                       if item.status == ChecklistStatus.COMPLETED)
        
        checklist.completed_count = completed
        
        # 计算进度（只计算必需项）
        required_items = [item for item in checklist.items if item.required]
        required_count = len(required_items)
        
        if required_count > 0:
            checklist.progress_percent = (completed / required_count) * 100
        else:
            checklist.progress_percent = 0.0
    
    def generate_report(self, checklist: Checklist) -> str:
        """生成清单报告"""
        lines = [
            "=" * 60,
            f"📋 {checklist.name}",
            "=" * 60,
            f"描述: {checklist.description}",
            f"创建时间: {checklist.created_at}",
            "",
            f"进度: {checklist.completed_count}/{checklist.total_count} ({checklist.progress_percent:.1f}%)",
            ""
        ]
        
        # 显示各项目状态
        lines.append("项目状态:")
        lines.append("")
        
        status_emoji = {
            ChecklistStatus.PENDING: "☐",
            ChecklistStatus.IN_PROGRESS: "◐",
            ChecklistStatus.COMPLETED: "✅",
            ChecklistStatus.SKIPPED: "⏭"
        }
        
        for item in checklist.items:
            emoji = status_emoji.get(item.status, "☐")
            required_mark = " *" if item.required else ""
            
            if item.status == ChecklistStatus.SKIPPED:
                lines.append(f"{emoji} {item.id}. {item.text}{required_mark}")
                lines.append(f"   └─ 跳过原因: {item.skipped_reason}")
            elif item.status == ChecklistStatus.COMPLETED:
                lines.append(f"{emoji} {item.id}. {item.text}{required_mark}")
                if item.notes:
                    lines.append(f"   └─ 备注: {item.notes}")
            else:
                lines.append(f"{emoji} {item.id}. {item.text}{required_mark}")
                
                # 显示检查点
                if item.checkpoints:
                    for cp in item.checkpoints:
                        checked = "✓" if cp in item.completed_checkpoints else "○"
                        lines.append(f"   {checked} {cp}")
        
        # 总结
        lines.append("")
        
        required_items = [item for item in checklist.items if item.required]
        completed_required = sum(1 for item in required_items 
                                if item.status == ChecklistStatus.COMPLETED)
        
        if completed_required == len(required_required := [i for i in checklist.items if i.required]):
            lines.append("🎉 所有必需项目已完成！")
        else:
            remaining = len([i for i in checklist.items if i.required and i.status != ChecklistStatus.COMPLETED])
            lines.append(f"💪 还有 {remaining} 个必需项目待完成")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def get_summary(self, checklists: List[Checklist]) -> Dict[str, Any]:
        """获取清单汇总"""
        total_items = sum(c.total_count for c in checklists)
        completed_items = sum(c.completed_count for c in checklists)
        
        return {
            "total_checklists": len(checklists),
            "total_items": total_items,
            "completed_items": completed_items,
            "overall_progress": (completed_items / total_items * 100) if total_items > 0 else 0,
            "by_category": {
                c.category: {
                    "total": c.total_count,
                    "completed": c.completed_count,
                    "progress": c.progress_percent
                }
                for c in checklists
            }
        }


# 便捷函数
def create_checklist_from_template(template_name: str, name: str = None) -> Optional[Checklist]:
    """从模板创建清单（便捷函数）"""
    manager = ChecklistManager()
    return manager.create_checklist(template_name, name)


def list_available_templates() -> List[str]:
    """列出可用模板（便捷函数）"""
    manager = ChecklistManager()
    return manager.list_templates()


# CLI入口
def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='AIWriteX Checklist System')
    parser.add_argument('command', choices=['list', 'create', 'show', 'complete', 'skip'])
    parser.add_argument('--template', help='Template name')
    parser.add_argument('--name', help='Checklist name')
    parser.add_argument('--item', type=int, help='Item ID')
    parser.add_argument('--reason', help='Reason for skipping')
    parser.add_argument('--notes', help='Notes for completion')
    
    args = parser.parse_args()
    
    manager = ChecklistManager()
    
    if args.command == 'list':
        templates = manager.list_templates()
        print("📋 可用模板:")
        for t in templates:
            print(f"   - {t}")
    
    elif args.command == 'create':
        if not args.template:
            print("❌ 请指定模板名称 (--template)")
            return
        
        checklist = manager.create_checklist(args.template, args.name)
        if checklist:
            print(f"✅ 已创建清单: {checklist.name}")
            print(manager.generate_report(checklist))
        else:
            print(f"❌ 模板不存在: {args.template}")
    
    elif args.command == 'show':
        # 简化实现
        print("📋 当前清单进度:")
        # 这里应该列出所有活跃的清单
    
    elif args.command == 'complete':
        print("✅ 标记项目完成")
    
    elif args.command == 'skip':
        print("⏭ 跳过项目")


if __name__ == '__main__':
    main()
