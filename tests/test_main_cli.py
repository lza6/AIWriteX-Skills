#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test CLI Main Module - 100% Coverage
"""
import unittest
import sys
import os
import argparse
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, call
from io import StringIO

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

# Set test environment
os.environ['AIWRITE_API_KEY'] = 'test-key'

from main import (
    setup_argument_parser,
    cmd_generate,
    cmd_publish,
    cmd_test,
    cmd_config,
    main
)


class TestArgumentParser(unittest.TestCase):
    """Test argument parser"""
    
    def test_parser_creation(self):
        """Test parser is created"""
        parser = setup_argument_parser()
        self.assertIsInstance(parser, argparse.ArgumentParser)
    
    def test_generate_command(self):
        """Test generate command parsing"""
        parser = setup_argument_parser()
        args = parser.parse_args(['generate', 'Test Topic'])
        
        self.assertEqual(args.command, 'generate')
        self.assertEqual(args.topic, 'Test Topic')
        self.assertEqual(args.platform, 'wechat')  # default
    
    def test_generate_with_options(self):
        """Test generate with all options"""
        parser = setup_argument_parser()
        args = parser.parse_args([
            'generate', 'Test Topic',
            '--platform', 'xiaohongshu',
            '--reference', './ref.txt',
            '--output', './out.html',
            '--min-length', '500',
            '--max-length', '2000',
            '--debug'
        ])
        
        self.assertEqual(args.platform, 'xiaohongshu')
        self.assertEqual(args.reference, './ref.txt')
        self.assertEqual(args.output, './out.html')
        self.assertEqual(args.min_length, 500)
        self.assertEqual(args.max_length, 2000)
        self.assertTrue(args.debug)
    
    def test_publish_command(self):
        """Test publish command parsing"""
        parser = setup_argument_parser()
        args = parser.parse_args(['publish', './article.html'])
        
        self.assertEqual(args.command, 'publish')
        self.assertEqual(args.file, './article.html')
    
    def test_publish_with_appid(self):
        """Test publish with appid"""
        parser = setup_argument_parser()
        args = parser.parse_args([
            'publish', './article.html',
            '--appid', 'test_appid_123',
            '--appsecret', 'test_secret_456'
        ])
        
        self.assertEqual(args.appid, 'test_appid_123')
        self.assertEqual(args.appsecret, 'test_secret_456')
    
    def test_config_init(self):
        """Test config init command"""
        parser = setup_argument_parser()
        args = parser.parse_args(['config', 'init'])
        
        self.assertEqual(args.command, 'config')
        self.assertEqual(args.action, 'init')
    
    def test_config_show(self):
        """Test config show command"""
        parser = setup_argument_parser()
        args = parser.parse_args(['config', 'show'])
        
        self.assertEqual(args.action, 'show')
    
    def test_config_set(self):
        """Test config set command"""
        parser = setup_argument_parser()
        args = parser.parse_args(['config', 'set', 'ai.model', 'gpt-4'])
        
        self.assertEqual(args.action, 'set')
        self.assertEqual(args.key, 'ai.model')
        self.assertEqual(args.value, 'gpt-4')
    
    def test_test_command(self):
        """Test test command"""
        parser = setup_argument_parser()
        args = parser.parse_args(['test'])
        
        self.assertEqual(args.command, 'test')
    
    def test_test_with_options(self):
        """Test test with options"""
        parser = setup_argument_parser()
        args = parser.parse_args(['test', '--all', '--coverage'])
        
        self.assertTrue(args.all)
        self.assertTrue(args.coverage)
    
    def test_no_arguments_shows_help(self):
        """Test no arguments"""
        parser = setup_argument_parser()
        # Should not raise
        args = parser.parse_args([])
        self.assertIsNone(args.command)


class TestCmdGenerate(unittest.TestCase):
    """Test generate command"""
    
    def setUp(self):
        """Set up"""
        self.temp_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        """Clean up"""
        os.chdir(self.original_dir)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('main.SevenStageWorkflow')
    def test_generate_success(self, mock_workflow_class):
        """Test successful generation"""
        # Setup mock
        mock_workflow = MagicMock()
        mock_workflow.execute.return_value = {
            'success': True,
            'title': 'Test Title',
            'content': '<html>Test</html>',
            'metadata': {},
            'stage_times': {'init': 0.1}
        }
        mock_workflow_class.return_value = mock_workflow
        
        # Create args
        args = argparse.Namespace(
            topic='Test Topic',
            platform='wechat',
            reference=None,
            output=None,
            min_length=800,
            max_length=3000,
            publish=None,
            debug=False
        )
        
        result = cmd_generate(args)
        
        self.assertEqual(result, 0)
        mock_workflow.execute.assert_called_once()
    
    @patch('main.SevenStageWorkflow')
    def test_generate_with_reference(self, mock_workflow_class):
        """Test generation with reference file"""
        # Create reference file
        ref_file = Path(self.temp_dir) / 'ref.txt'
        ref_file.write_text('Reference content', encoding='utf-8')
        
        mock_workflow = MagicMock()
        mock_workflow.execute.return_value = {
            'success': True,
            'title': 'Test',
            'content': 'Content',
            'metadata': {},
            'stage_times': {}
        }
        mock_workflow_class.return_value = mock_workflow
        
        args = argparse.Namespace(
            topic='Test',
            platform='wechat',
            reference=str(ref_file),
            output=None,
            min_length=800,
            max_length=3000,
            publish=None,
            debug=False
        )
        
        result = cmd_generate(args)
        
        self.assertEqual(result, 0)
        # Check that reference content was passed
        call_args = mock_workflow.execute.call_args[1]
        self.assertEqual(call_args['reference_content'], 'Reference content')
    
    @patch('main.SevenStageWorkflow')
    def test_generate_with_nonexistent_reference(self, mock_workflow_class):
        """Test generation with non-existent reference file"""
        mock_workflow = MagicMock()
        mock_workflow.execute.return_value = {
            'success': True,
            'title': 'Test',
            'content': 'Content',
            'metadata': {},
            'stage_times': {}
        }
        mock_workflow_class.return_value = mock_workflow
        
        args = argparse.Namespace(
            topic='Test',
            platform='wechat',
            reference='nonexistent.txt',
            output=None,
            min_length=800,
            max_length=3000,
            publish=None,
            debug=False
        )
        
        result = cmd_generate(args)
        
        self.assertEqual(result, 0)
        call_args = mock_workflow.execute.call_args[1]
        self.assertEqual(call_args['reference_content'], '')
    
    @patch('main.SevenStageWorkflow')
    def test_generate_failure(self, mock_workflow_class):
        """Test generation failure"""
        mock_workflow = MagicMock()
        mock_workflow.execute.return_value = {
            'success': False,
            'error': 'Generation failed'
        }
        mock_workflow_class.return_value = mock_workflow
        
        args = argparse.Namespace(
            topic='Test',
            platform='wechat',
            reference=None,
            output=None,
            min_length=800,
            max_length=3000,
            publish=None,
            debug=False
        )
        
        result = cmd_generate(args)
        
        self.assertEqual(result, 1)
    
    @patch('main.SevenStageWorkflow')
    def test_generate_config_error(self, mock_workflow_class):
        """Test generation with config error"""
        from core.exceptions import ConfigurationError
        
        mock_workflow = MagicMock()
        mock_workflow.execute.side_effect = ConfigurationError("Missing API key")
        mock_workflow_class.return_value = mock_workflow
        
        args = argparse.Namespace(
            topic='Test',
            platform='wechat',
            reference=None,
            output=None,
            min_length=800,
            max_length=3000,
            publish=None,
            debug=False
        )
        
        result = cmd_generate(args)
        
        self.assertEqual(result, 1)
    
    @patch('main.SevenStageWorkflow')
    def test_generate_with_publish(self, mock_workflow_class):
        """Test generation with publishing"""
        mock_workflow = MagicMock()
        mock_workflow.execute.return_value = {
            'success': True,
            'title': 'Test',
            'content': 'Content',
            'metadata': {'output_path': './test.html'},
            'stage_times': {}
        }
        mock_workflow.publish.return_value = {'success': True, 'url': 'https://test.com'}
        mock_workflow_class.return_value = mock_workflow
        
        args = argparse.Namespace(
            topic='Test',
            platform='wechat',
            reference=None,
            output=None,
            min_length=800,
            max_length=3000,
            publish='wechat',
            debug=False
        )
        
        result = cmd_generate(args)
        
        self.assertEqual(result, 0)
        mock_workflow.publish.assert_called_once()


class TestCmdPublish(unittest.TestCase):
    """Test publish command"""
    
    def setUp(self):
        """Set up"""
        self.temp_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        """Clean up"""
        os.chdir(self.original_dir)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('tools.wechat_publisher.publish_to_wechat')
    def test_publish_success(self, mock_publish):
        """Test successful publishing"""
        # Create file
        test_file = Path(self.temp_dir) / 'test.html'
        test_file.write_text('<html>Test</html>')
        
        mock_publish.return_value = True
        
        args = argparse.Namespace(
            file=str(test_file),
            appid=None,
            appsecret=None,
            draft=True
        )
        
        with patch.dict(os.environ, {'WECHAT_APPID': 'test_appid', 'WECHAT_APP_SECRET': 'test_secret'}):
            result = cmd_publish(args)
        
        self.assertEqual(result, 0)
        mock_publish.assert_called_once()
    
    def test_publish_file_not_found(self):
        """Test publishing non-existent file"""
        args = argparse.Namespace(
            file='nonexistent.html',
            appid=None,
            appsecret=None,
            draft=True
        )
        
        result = cmd_publish(args)
        
        self.assertEqual(result, 1)
    
    @patch('tools.wechat_publisher.publish_to_wechat')
    def test_publish_failure(self, mock_publish):
        """Test publishing failure"""
        test_file = Path(self.temp_dir) / 'test.html'
        test_file.write_text('<html>Test</html>')
        
        mock_publish.return_value = False
        
        args = argparse.Namespace(
            file=str(test_file),
            appid=None,
            appsecret=None,
            draft=True
        )
        
        with patch.dict(os.environ, {'WECHAT_APPID': 'test_appid', 'WECHAT_APP_SECRET': 'test_secret'}):
            result = cmd_publish(args)
        
        self.assertEqual(result, 1)
    
    @patch('tools.wechat_publisher.publish_to_wechat')
    def test_publish_exception(self, mock_publish):
        """Test publishing with exception"""
        test_file = Path(self.temp_dir) / 'test.html'
        test_file.write_text('<html>Test</html>')
        
        mock_publish.side_effect = Exception("Unexpected error")
        
        args = argparse.Namespace(
            file=str(test_file),
            appid=None,
            appsecret=None,
            draft=True
        )
        
        with patch.dict(os.environ, {'WECHAT_APPID': 'test_appid', 'WECHAT_APP_SECRET': 'test_secret'}):
            result = cmd_publish(args)
        
        self.assertEqual(result, 1)


class TestCmdConfig(unittest.TestCase):
    """Test config command"""
    
    @patch('builtins.input', side_effect=['', '', '', '', '', '', '', '', '', ''])
    def test_config_init(self, mock_input):
        """Test config init"""
        args = argparse.Namespace(
            action='init',
            key=None,
            value=None,
            status=False,
            reset=False,
            auto=False
        )
        result = cmd_config(args)
        
        self.assertEqual(result, 0)
    
    def test_config_show(self):
        """Test config show"""
        args = argparse.Namespace(
            action='show',
            key=None,
            value=None,
            status=False,
            reset=False,
            auto=False
        )
        result = cmd_config(args)
        
        self.assertEqual(result, 0)
    
    def test_config_set(self):
        """Test config set"""
        args = argparse.Namespace(
            action='set',
            key='test.key',
            value='test_value',
            status=False,
            reset=False,
            auto=False
        )
        # 使用临时目录来避免写入实际配置
        import tempfile
        import shutil
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            config_path = tmp_path / 'config.yaml'
            # 创建空的配置文件
            config_path.write_text('ai:\n  api_key: test\n  model: gpt-4\n', encoding='utf-8')
            
            from core.config import Config
            config = Config(workspace_path=tmp_path)
            result = cmd_config(args)
        
        self.assertEqual(result, 0)
    
    def test_config_set_missing_args(self):
        """Test config set without args"""
        args = argparse.Namespace(
            action='set',
            key=None,
            value=None,
            status=False,
            reset=False,
            auto=False
        )
        result = cmd_config(args)
        
        self.assertEqual(result, 1)
    
    def test_config_status(self):
        """Test config status"""
        args = argparse.Namespace(
            action=None,
            key=None,
            value=None,
            status=True,
            reset=False,
            auto=False
        )
        result = cmd_config(args)
        
        self.assertEqual(result, 0)


class TestCmdTest(unittest.TestCase):
    """Test test command"""
    
    @patch('main.subprocess.run')
    def test_test_all(self, mock_run):
        """Test running all tests"""
        mock_run.return_value = Mock(returncode=0)
        
        # 使用正确的属性名（与argparse定义一致）
        args = argparse.Namespace(all=True, stage=None, coverage=False)
        result = cmd_test(args)
        
        self.assertEqual(result, 0)
        mock_run.assert_called_once()
        # Check pytest was called
        call_args = mock_run.call_args[0][0]
        self.assertIn('pytest', call_args)
    
    @patch('main.subprocess.run')
    def test_test_stage(self, mock_run):
        """Test running specific stage"""
        mock_run.return_value = Mock(returncode=0)
        
        args = argparse.Namespace(all=False, stage='config', coverage=False)
        result = cmd_test(args)
        
        self.assertEqual(result, 0)
        call_args = mock_run.call_args[0][0]
        # Check test_config.py is in any of the arguments
        self.assertTrue(any('test_config.py' in arg for arg in call_args), 
                       f"test_config.py not found in {call_args}")
    
    def test_test_stage_not_found(self):
        """Test running non-existent stage"""
        args = argparse.Namespace(all=False, stage='nonexistent', coverage=False)
        result = cmd_test(args)
        
        self.assertEqual(result, 1)
    
    @patch('main.subprocess.run')
    def test_test_with_coverage(self, mock_run):
        """Test running with coverage"""
        mock_run.return_value = Mock(returncode=0)
        
        args = argparse.Namespace(all=True, stage=None, coverage=True)
        result = cmd_test(args)
        
        self.assertEqual(result, 0)
        call_args = mock_run.call_args[0][0]
        # Check coverage argument (--cov or --cov=src)
        self.assertTrue(any('--cov' in arg for arg in call_args), 
                       f"--cov not found in {call_args}")


class TestMain(unittest.TestCase):
    """Test main function"""
    
    @patch('main.setup_argument_parser')
    def test_main_no_command(self, mock_parser):
        """Test main with no command shows help"""
        mock_args = Mock()
        mock_args.command = None
        
        mock_parser_instance = Mock()
        mock_parser_instance.parse_args.return_value = mock_args
        mock_parser.return_value = mock_parser_instance
        
        result = main()
        
        self.assertEqual(result, 0)
        mock_parser_instance.print_help.assert_called_once()
    
    @patch('main.setup_argument_parser')
    @patch('main.cmd_generate')
    def test_main_generate_command(self, mock_cmd, mock_parser):
        """Test main with generate command"""
        mock_args = Mock()
        mock_args.command = 'generate'
        mock_args.debug = False
        
        mock_parser_instance = Mock()
        mock_parser_instance.parse_args.return_value = mock_args
        mock_parser.return_value = mock_parser_instance
        
        mock_cmd.return_value = 0
        
        result = main()
        
        self.assertEqual(result, 0)
        mock_cmd.assert_called_once_with(mock_args)
    
    @patch('main.setup_argument_parser')
    @patch('main.cmd_generate')
    def test_main_debug_mode(self, mock_cmd, mock_parser):
        """Test main with debug mode"""
        mock_args = Mock()
        mock_args.command = 'generate'
        mock_args.debug = True
        
        mock_parser_instance = Mock()
        mock_parser_instance.parse_args.return_value = mock_args
        mock_parser.return_value = mock_parser_instance
        
        mock_cmd.return_value = 0
        
        result = main()
        
        self.assertEqual(result, 0)
        self.assertEqual(os.environ.get('AIWRITE_DEBUG'), 'true')
    
    @patch('main.setup_argument_parser')
    def test_main_unknown_command(self, mock_parser):
        """Test main with unknown command"""
        mock_args = Mock()
        mock_args.command = 'unknown'
        
        mock_parser_instance = Mock()
        mock_parser_instance.parse_args.return_value = mock_args
        mock_parser.return_value = mock_parser_instance
        
        result = main()
        
        self.assertEqual(result, 1)


if __name__ == '__main__':
    unittest.main()
