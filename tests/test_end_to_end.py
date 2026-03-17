#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
End-to-End Integration Tests
Full workflow testing with mocked dependencies
"""
import unittest
import sys
import os
import tempfile
import shutil
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

# Set test environment
os.environ['AIWRITE_API_KEY'] = 'test-api-key'
os.environ['AIWRITE_API_URL'] = 'https://test.api.com'
os.environ['AIWRITE_MODEL'] = 'test-model'

from core.workflow import SevenStageWorkflow, WorkflowContext
from core.config import Config
from core.exceptions import ConfigurationError, APIError


class MockLLMResponse:
    """Mock LLM response for testing"""
    
    def __init__(self, content, model='test-model'):
        self.content = content
        self.model = model
        self.usage = {'prompt_tokens': 100, 'completion_tokens': 200}
        self.finish_reason = 'stop'
        self.raw_response = {'choices': [{'message': {'content': content}}]}


class TestEndToEndWorkflow(unittest.TestCase):
    """End-to-end workflow tests with mocked LLM"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.temp_dir)
        
        # Create mock LLM responses
        self.mock_writing_response = """# 人工智能在医疗诊断中的应用前景

人工智能正在彻底改变医疗行业。

## 诊断的精准化

AI系统可以分析医学影像，检测人类医生难以察觉的细微病变。

## 效率的提升

自动化诊断流程大大缩短了患者等待时间。

## 未来展望

随着技术不断进步，AI将在更多医疗领域发挥作用。
"""
        
        self.mock_review_response = """# 人工智能在医疗诊断中的应用前景

AI正在彻底改变医疗行业，这是不争的事实。

## 诊断精准化

AI系统可以分析医学影像，检测细微病变，准确率超过95%。

## 效率提升

自动化流程让患者等待时间从数小时缩短到几分钟。

## 未来展望

技术持续进步，AI将在更多领域发挥重要作用。
"""
        
        self.mock_title_response = """AI医疗诊断：精准与效率的革命
AI正在如何改变医疗诊断
人工智能医疗应用的三大突破
"""
    
    def tearDown(self):
        """Clean up"""
        os.chdir(self.original_dir)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('core.workflow.LLMClient')
    def test_complete_workflow_success(self, mock_llm_class):
        """Test complete workflow with successful execution"""
        # Setup mock
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        
        # Configure mock responses
        def mock_chat(*args, **kwargs):
            messages = args[0] if args else kwargs.get('messages', [])
            prompt = messages[-1].content if messages else ''
            
            if '生成3个独特的切入角度' in prompt:
                return MockLLMResponse("""1. 从诊断精准度提升角度：AI如何超越人类医生的识别能力
2. 从医疗资源均衡角度：AI让偏远地区享受专家级诊断
3. 从成本效益角度：AI诊断如何降低医疗支出""")
            elif '审查以下文章' in prompt:
                return MockLLMResponse("无需改进")
            elif '为以下文章生成3个优化的标题' in prompt:
                return MockLLMResponse(self.mock_title_response)
            else:
                return MockLLMResponse(self.mock_writing_response)
        
        mock_llm.chat = mock_chat
        mock_llm.simple_chat = lambda prompt, **kwargs: mock_chat([MagicMock(content=prompt)])
        
        # Execute workflow
        workflow = SevenStageWorkflow()
        result = workflow.execute(
            topic="人工智能在医疗诊断中的应用前景",
            platform="wechat",
            min_length=500,
            max_length=2000
        )
        
        # Verify result
        self.assertTrue(result['success'], f"Workflow failed: {result.get('error')}")
        self.assertIn('title', result)
        self.assertIn('content', result)
        self.assertIn('markdown', result)
        self.assertIn('stage_times', result)
        
        # Verify stage times were recorded
        stage_times = result['stage_times']
        self.assertIn('init', stage_times)
        self.assertIn('creative', stage_times)
        self.assertIn('persistence', stage_times)
        
        # Verify output file was created
        output_files = list(Path(self.temp_dir).glob('output/*.html'))
        self.assertTrue(len(output_files) > 0, "Output HTML file not created")
    
    @patch('core.workflow.LLMClient')
    def test_workflow_with_reference_content(self, mock_llm_class):
        """Test workflow with reference content"""
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        
        def mock_chat(*args, **kwargs):
            return MockLLMResponse("# 测试文章\n\n参考素材内容...")
        
        mock_llm.chat = mock_chat
        mock_llm.simple_chat = lambda prompt, **kwargs: mock_chat()
        
        workflow = SevenStageWorkflow()
        reference = """
        最新研究显示，AI在医学影像诊断中的准确率已经达到95%以上。
        斯坦福大学的研究团队开发了一个可以诊断皮肤癌的AI系统。
        """
        
        result = workflow.execute(
            topic="AI医疗诊断",
            platform="wechat",
            reference_content=reference,
            min_length=300,
            max_length=1000
        )
        
        self.assertTrue(result['success'])
    
    @patch('core.workflow.LLMClient')
    def test_workflow_different_platforms(self, mock_llm_class):
        """Test workflow with different platforms"""
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        mock_llm.chat.return_value = MockLLMResponse("# 测试\n\n内容")
        mock_llm.simple_chat.return_value = "测试标题"
        
        platforms = ['wechat', 'xiaohongshu', 'zhihu', 'douyin', 'toutiao', 'baijiahao']
        
        for platform in platforms:
            with self.subTest(platform=platform):
                workflow = SevenStageWorkflow()
                result = workflow.execute(
                    topic="测试主题",
                    platform=platform,
                    min_length=200,
                    max_length=500
                )
                
                self.assertTrue(result['success'], f"Failed for platform {platform}")
                self.assertEqual(result['platform'], platform)
    
    def test_workflow_missing_api_key(self):
        """Test workflow fails with missing API key"""
        # Temporarily clear API key
        original_key = os.environ.get('AIWRITE_API_KEY', '')
        os.environ['AIWRITE_API_KEY'] = ''
        
        try:
            workflow = SevenStageWorkflow()
            result = workflow.execute(topic="测试主题")
            
            self.assertFalse(result['success'])
            self.assertIn('Configuration error', result['error'])
        finally:
            os.environ['AIWRITE_API_KEY'] = original_key
    
    @patch('core.workflow.LLMClient')
    def test_workflow_api_error_recovery(self, mock_llm_class):
        """Test workflow handles API errors"""
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        
        # Simulate API error
        mock_llm.chat.side_effect = APIError("API Error", 500)
        
        workflow = SevenStageWorkflow()
        result = workflow.execute(topic="测试主题")
        
        # Should fail gracefully
        self.assertFalse(result['success'])
    
    @patch('core.workflow.LLMClient')
    def test_workflow_stage_error_handling(self, mock_llm_class):
        """Test workflow handles stage-specific errors"""
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        
        # Make creative stage fail
        call_count = 0
        def failing_chat(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 2:  # Creative stage
                raise Exception("Creative stage failed")
            return MockLLMResponse("# 测试")
        
        mock_llm.chat = failing_chat
        mock_llm.simple_chat = lambda prompt, **kwargs: failing_chat()
        
        workflow = SevenStageWorkflow()
        result = workflow.execute(topic="测试主题")
        
        # Should report failure
        self.assertFalse(result['success'])
        self.assertIn('error', result)


class TestWorkflowContext(unittest.TestCase):
    """Test workflow context management"""
    
    def test_context_creation(self):
        """Test context creation with all fields"""
        context = WorkflowContext(
            topic="测试主题",
            platform="wechat",
            reference_content="参考内容",
            min_length=500,
            max_length=1000
        )
        
        self.assertEqual(context.topic, "测试主题")
        self.assertEqual(context.platform, "wechat")
        self.assertEqual(context.reference_content, "参考内容")
        self.assertEqual(context.min_length, 500)
        self.assertEqual(context.max_length, 1000)
        
        # Check default values
        self.assertEqual(context.date_context, '')
        self.assertEqual(context.draft_content, '')
        self.assertEqual(context.final_content, '')
        self.assertEqual(context.stage_times, {})
        self.assertEqual(context.metadata, {})
    
    def test_context_stage_tracking(self):
        """Test stage time tracking"""
        context = WorkflowContext(topic="测试")
        
        context.stage_times['init'] = 0.5
        context.stage_times['writing'] = 2.0
        
        self.assertEqual(context.stage_times['init'], 0.5)
        self.assertEqual(context.stage_times['writing'], 2.0)
        self.assertEqual(sum(context.stage_times.values()), 2.5)


class TestExecutionHistory(unittest.TestCase):
    """Test execution history tracking"""
    
    def setUp(self):
        """Set up"""
        self.temp_dir = tempfile.mkdtemp()
        self.original_home = os.environ.get('HOME')
        os.environ['HOME'] = self.temp_dir
    
    def tearDown(self):
        """Clean up"""
        if self.original_home:
            os.environ['HOME'] = self.original_home
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('core.workflow.LLMClient')
    def test_execution_record_saved(self, mock_llm_class):
        """Test execution record is saved"""
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        mock_llm.chat.return_value = MockLLMResponse("# 测试")
        mock_llm.simple_chat.return_value = "测试标题"
        
        workflow = SevenStageWorkflow()
        result = workflow.execute(topic="测试主题")
        
        # Save execution record
        if result['success']:
            workflow.save_execution_record({
                'topic': '测试主题',
                'platform': 'wechat',
                'title': result['title'],
                'output_path': result.get('metadata', {}).get('output_path', ''),
                'duration': sum(result['stage_times'].values()),
                'status': 'success'
            })
        
        self.assertTrue(result['success'])


class TestConfigurationIntegration(unittest.TestCase):
    """Test configuration integration"""
    
    def test_config_validation_success(self):
        """Test config validation with valid config"""
        os.environ['AIWRITE_API_KEY'] = 'valid-key'
        os.environ['WECHAT_APPID'] = ''  # Not required for generation
        
        config = Config()
        is_valid, errors = config.validate()
        
        # Should be valid for generation (only needs API key)
        self.assertTrue(is_valid, f"Validation failed: {errors}")
    
    def test_config_validation_missing_api_key(self):
        """Test config validation fails without API key"""
        original = os.environ.get('AIWRITE_API_KEY', '')
        os.environ['AIWRITE_API_KEY'] = ''
        
        try:
            config = Config()
            is_valid, errors = config.validate()
            
            self.assertFalse(is_valid)
            self.assertTrue(any('API_KEY' in err for err in errors))
        finally:
            os.environ['AIWRITE_API_KEY'] = original
    
    def test_config_platform_styles(self):
        """Test all platform styles are defined"""
        config = Config()
        writing_config = config.get_stage_config('writing')
        
        platforms = ['wechat', 'xiaohongshu', 'zhihu', 'douyin', 'toutiao', 'baijiahao']
        for platform in platforms:
            style_key = f'style_{platform}'
            self.assertIn(style_key, writing_config, f"Missing style for {platform}")
            self.assertTrue(len(writing_config[style_key]) > 0, f"Empty style for {platform}")


if __name__ == '__main__':
    unittest.main()
