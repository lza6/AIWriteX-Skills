#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31 Master Verification Script
验证视觉生成、爆款钩子引擎与 CLI 健壮性
"""

import sys
import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# 确保导入路径正确
sys.path.append(str(Path(__file__).parent.parent / "src"))

from core.workflow import WorkflowContext, SevenStageWorkflow, VisualStage
from core.optimization import get_hook_optimizer
from tools.image_generator import generate_cover_prompt, STYLE_TEMPLATES

class TestV31Upgrades(unittest.TestCase):
    
    def setUp(self):
        self.context = WorkflowContext(
            topic="人工智能的未来",
            platform="xiaohongshu",
            min_length=500,
            max_length=1000
        )
        self.context.title = "AI改变世界"
        self.context.final_content = "这是一个关于人工智能未来的长篇大论，探讨了它对社会、经济和个人的深远影响。"

    def test_visual_prompt_engineering(self):
        """验证视觉方案生成的准确性"""
        plan = generate_cover_prompt(self.context.title, self.context.final_content, self.context.platform)
        
        print(f"\n[Visual Plan] Platform: {self.context.platform}")
        print(f"Style: {plan['style']}")
        print(f"Prompt: {plan['prompt']}")
        
        self.assertIn('style', plan)
        self.assertIn('prompt', plan)
        # 针对 AI 主题，逻辑应该返回 3d 风格
        self.assertEqual(plan['style'], '3d')

    def test_style_templates(self):
        """验证风格模板是否存在"""
        self.assertIn('photography', STYLE_TEMPLATES)
        self.assertIn('cyberpunk', STYLE_TEMPLATES)
        self.assertIn('{top_keywords}', STYLE_TEMPLATES['photography'])

    def test_hook_optimization_logic(self):
        """验证钩子优化引擎"""
        optimizer = get_hook_optimizer()
        mode = optimizer.select_best_mode(self.context.topic, self.context.platform)
        
        print(f"\n[Hook Optimization] Topic: {self.context.topic}")
        print(f"Mode: {mode}")
        
        self.assertEqual(mode, 'curiosity') # 小红书默认为 curiosity
        
        prompt = optimizer.get_hook_prompt("原始开头", mode, self.context.platform)
        self.assertIn("好奇心鸿沟", prompt)
        self.assertIn("xiaohongshu", prompt)

    @patch('core.workflow.generate_images')
    @patch('core.workflow.get_hook_optimizer')
    def test_workflow_integration(self, mock_optimizer, mock_gen_images):
        """验证工作流集成"""
        # 准备 Mock
        mock_opt_instance = MagicMock()
        mock_optimizer.return_value = mock_opt_instance
        mock_opt_instance.select_best_mode.return_value = "curiosity"
        mock_opt_instance.get_hook_prompt.return_value = "Optimized Hook Prompt"
        
        mock_gen_images.return_value = [Path("./output/images/verify_v31.png")]
        
        # 验证 VisualStage
        stage = VisualStage()
        updated_context = stage.execute(self.context)
        
        self.assertTrue(updated_context.cover_image.endswith("verify_v31.png"))
        self.assertIn("![封面图]", updated_context.final_content)
        self.assertIn("<img src=", updated_context.html_content)
        print("\n✅ VisualStage 集成验证通过")

def run_verification():
    print("🧪 开始 AIWriteX V31 全链路验证...")
    suite = unittest.TestLoader().loadTestsFromTestCase(TestV31Upgrades)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    
    if result.wasSuccessful():
        print("\n🏆 V31 升级验证全部通过！系统已进入 Hyper-Visual & Viral 状态。")
    else:
        print("\n❌ 验证失败，请检查逻辑实现。")
        sys.exit(1)

if __name__ == "__main__":
    run_verification()
