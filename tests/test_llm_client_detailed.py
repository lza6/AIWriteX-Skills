#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Detailed LLM Client Tests - 100% Coverage
"""
import unittest
import sys
import json
import time
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from io import BytesIO

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.llm_client import (
    LLMClient,
    Message,
    LLMResponse,
    quick_chat,
    stream_chat
)
from core.exceptions import APIError, RateLimitError, TimeoutError


class TestMessage(unittest.TestCase):
    """Test Message dataclass"""
    
    def test_message_creation_all_roles(self):
        """Test message creation with all roles"""
        roles = ['system', 'user', 'assistant']
        
        for role in roles:
            with self.subTest(role=role):
                msg = Message(role=role, content=f'Test {role}')
                self.assertEqual(msg.role, role)
                self.assertEqual(msg.content, f'Test {role}')
    
    def test_message_to_dict(self):
        """Test message to dict conversion"""
        msg = Message(role='user', content='Hello world')
        d = msg.to_dict()
        
        self.assertIsInstance(d, dict)
        self.assertEqual(d['role'], 'user')
        self.assertEqual(d['content'], 'Hello world')
    
    def test_message_with_special_chars(self):
        """Test message with special characters"""
        content = "Hello! 你好！🎉 \\n \\t \"quoted\""
        msg = Message(role='user', content=content)
        
        d = msg.to_dict()
        self.assertEqual(d['content'], content)


class TestLLMResponse(unittest.TestCase):
    """Test LLMResponse dataclass"""
    
    def test_response_creation(self):
        """Test response creation"""
        response = LLMResponse(
            content="Test content",
            usage={'prompt_tokens': 100, 'completion_tokens': 50},
            model="gpt-test",
            finish_reason="stop",
            raw_response={'choices': []}
        )
        
        self.assertEqual(response.content, "Test content")
        self.assertEqual(response.model, "gpt-test")
        self.assertEqual(response.finish_reason, "stop")
    
    def test_response_with_empty_usage(self):
        """Test response with empty usage"""
        response = LLMResponse(
            content="Test",
            usage={},
            model="test",
            finish_reason="stop",
            raw_response={}
        )
        
        self.assertEqual(response.usage, {})


class TestLLMClientInitialization(unittest.TestCase):
    """Test LLM client initialization"""
    
    @patch('core.llm_client.get_config')
    def test_default_initialization(self, mock_get_config):
        """Test client initialization with defaults"""
        mock_config = Mock()
        mock_config.api_key = 'test-key'
        mock_config.api_url = 'https://test.com'
        mock_config.model = 'gpt-test'
        mock_config.timeout = 120
        mock_config.max_retries = 3
        mock_config.retry_delay = 1.0
        mock_get_config.return_value.get_ai_config.return_value = mock_config
        
        client = LLMClient()
        
        self.assertEqual(client.api_key, 'test-key')
        self.assertEqual(client.api_url, 'https://test.com')
        self.assertEqual(client.model, 'gpt-test')
        self.assertEqual(client.timeout, 120)
        self.assertEqual(client.max_retries, 3)
    
    def test_custom_initialization(self):
        """Test client with custom parameters"""
        client = LLMClient(
            api_key='custom-key',
            api_url='https://custom.com',
            model='custom-model'
        )
        
        self.assertEqual(client.api_key, 'custom-key')
        self.assertEqual(client.api_url, 'https://custom.com')
        self.assertEqual(client.model, 'custom-model')
    
    def test_session_headers(self):
        """Test session headers are set correctly"""
        client = LLMClient(api_key='test-key')
        
        self.assertEqual(
            client.session.headers['Authorization'],
            'Bearer test-key'
        )
        self.assertEqual(
            client.session.headers['Content-Type'],
            'application/json'
        )


class TestLLMClientChat(unittest.TestCase):
    """Test LLM client chat methods"""
    
    def setUp(self):
        """Set up test client"""
        self.client = LLMClient(
            api_key='test-key',
            api_url='https://test.com',
            model='test-model'
        )
    
    @patch.object(LLMClient, '_make_request')
    def test_chat_success(self, mock_make_request):
        """Test successful chat completion"""
        mock_make_request.return_value = {
            'choices': [{
                'message': {'content': 'Test response'},
                'finish_reason': 'stop'
            }],
            'usage': {'prompt_tokens': 10, 'completion_tokens': 20},
            'model': 'test-model'
        }
        
        messages = [
            Message(role='system', content='You are helpful'),
            Message(role='user', content='Hello')
        ]
        
        response = self.client.chat(messages)
        
        self.assertEqual(response.content, 'Test response')
        self.assertEqual(response.model, 'test-model')
        self.assertEqual(response.finish_reason, 'stop')
        self.assertEqual(response.usage['prompt_tokens'], 10)
    
    @patch.object(LLMClient, '_make_request')
    def test_chat_with_custom_params(self, mock_make_request):
        """Test chat with custom parameters"""
        mock_make_request.return_value = {
            'choices': [{'message': {'content': 'Test'}, 'finish_reason': 'stop'}],
            'usage': {},
            'model': 'test'
        }
        
        messages = [Message(role='user', content='Test')]
        response = self.client.chat(
            messages,
            temperature=0.5,
            max_tokens=100
        )
        
        # Verify _make_request was called with correct params
        call_args = mock_make_request.call_args
        self.assertEqual(call_args[1]['temperature'], 0.5)
        self.assertEqual(call_args[1]['max_tokens'], 100)
    
    @patch.object(LLMClient, '_make_request')
    def test_chat_invalid_response(self, mock_make_request):
        """Test chat with invalid API response"""
        mock_make_request.return_value = {
            'invalid': 'response'
        }
        
        messages = [Message(role='user', content='Test')]
        
        with self.assertRaises(APIError):
            self.client.chat(messages)
    
    @patch.object(LLMClient, '_make_request')
    def test_chat_empty_choices(self, mock_make_request):
        """Test chat with empty choices"""
        mock_make_request.return_value = {
            'choices': [],
            'usage': {},
            'model': 'test'
        }
        
        messages = [Message(role='user', content='Test')]
        
        with self.assertRaises(APIError):
            self.client.chat(messages)


class TestLLMClientSimpleChat(unittest.TestCase):
    """Test simple chat interface"""
    
    def setUp(self):
        """Set up"""
        self.client = LLMClient(api_key='test')
    
    @patch.object(LLMClient, 'chat')
    def test_simple_chat_without_system(self, mock_chat):
        """Test simple chat without system prompt"""
        mock_chat.return_value = LLMResponse(
            content='Response',
            usage={},
            model='test',
            finish_reason='stop',
            raw_response={}
        )
        
        response = self.client.simple_chat('Hello')
        
        self.assertEqual(response, 'Response')
        
        # Verify chat was called with user message only
        call_messages = mock_chat.call_args[0][0]
        self.assertEqual(len(call_messages), 1)
        self.assertEqual(call_messages[0].role, 'user')
        self.assertEqual(call_messages[0].content, 'Hello')
    
    @patch.object(LLMClient, 'chat')
    def test_simple_chat_with_system(self, mock_chat):
        """Test simple chat with system prompt"""
        mock_chat.return_value = LLMResponse(
            content='Response',
            usage={},
            model='test',
            finish_reason='stop',
            raw_response={}
        )
        
        response = self.client.simple_chat(
            'Hello',
            system_prompt='You are helpful'
        )
        
        call_messages = mock_chat.call_args[0][0]
        self.assertEqual(len(call_messages), 2)
        self.assertEqual(call_messages[0].role, 'system')
        self.assertEqual(call_messages[1].role, 'user')


class TestLLMClientMakeRequest(unittest.TestCase):
    """Test internal request method"""
    
    def setUp(self):
        """Set up"""
        # LLMClient doesn't accept max_retries/retry_delay in __init__
        # Set them after creation
        self.client = LLMClient(
            api_key='test',
            api_url='https://test.com'
        )
        self.client.max_retries = 2
        self.client.retry_delay = 0.1
    
    @patch('core.llm_client.requests.Session.post')
    def test_successful_request(self, mock_post):
        """Test successful API request"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'result': 'success'}
        mock_post.return_value = mock_response
        
        result = self.client._make_request(
            [{'role': 'user', 'content': 'Test'}]
        )
        
        self.assertEqual(result, {'result': 'success'})
    
    @patch('core.llm_client.requests.Session.post')
    def test_rate_limit_error(self, mock_post):
        """Test rate limit handling"""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {'Retry-After': '60'}
        mock_post.return_value = mock_response
        
        with self.assertRaises(RateLimitError) as ctx:
            self.client._make_request([{'role': 'user', 'content': 'Test'}])
        
        self.assertEqual(ctx.exception.retry_after, 60)
    
    @patch('core.llm_client.requests.Session.post')
    def test_server_error_with_retry(self, mock_post):
        """Test server error with retry"""
        # First call fails, second succeeds
        mock_error = Mock()
        mock_error.status_code = 500
        mock_error.text = 'Server Error'
        
        mock_success = Mock()
        mock_success.status_code = 200
        mock_success.json.return_value = {'result': 'success'}
        
        mock_post.side_effect = [mock_error, mock_success]
        
        result = self.client._make_request(
            [{'role': 'user', 'content': 'Test'}]
        )
        
        self.assertEqual(result, {'result': 'success'})
        self.assertEqual(mock_post.call_count, 2)
    
    @patch('core.llm_client.requests.Session.post')
    def test_timeout_error(self, mock_post):
        """Test timeout error"""
        import requests
        mock_post.side_effect = requests.exceptions.Timeout()
        
        with self.assertRaises(TimeoutError):
            self.client._make_request([{'role': 'user', 'content': 'Test'}])
    
    @patch('core.llm_client.requests.Session.post')
    def test_all_retries_fail(self, mock_post):
        """Test when all retries fail"""
        import requests
        mock_post.side_effect = requests.exceptions.ConnectionError("Network error")
        
        with self.assertRaises(APIError) as ctx:
            self.client._make_request([{'role': 'user', 'content': 'Test'}])
        
        self.assertEqual(mock_post.call_count, 2)  # max_retries


class TestLLMClientStreamChat(unittest.TestCase):
    """Test streaming chat"""
    
    def setUp(self):
        """Set up"""
        self.client = LLMClient(api_key='test')
    
    @patch.object(LLMClient, '_make_request')
    def test_streaming_success(self, mock_make_request):
        """Test successful streaming"""
        # Mock streaming response
        mock_response = Mock()
        mock_response.iter_lines.return_value = [
            b'data: {"choices":[{"delta":{"content":"Hello"}}]}',
            b'data: {"choices":[{"delta":{"content":" World"}}]}',
            b'data: [DONE]'
        ]
        mock_make_request.return_value = mock_response
        
        messages = [Message(role='user', content='Test')]
        chunks = list(self.client.stream_chat(messages))
        
        self.assertEqual(chunks, ['Hello', ' World'])
    
    @patch.object(LLMClient, '_make_request')
    def test_streaming_with_empty_delta(self, mock_make_request):
        """Test streaming with empty delta"""
        mock_response = Mock()
        mock_response.iter_lines.return_value = [
            b'data: {"choices":[{"delta":{}}]}',
            b'data: {"choices":[{"delta":{"content":"Only"}}]}',
            b'data: [DONE]'
        ]
        mock_make_request.return_value = mock_response
        
        messages = [Message(role='user', content='Test')]
        chunks = list(self.client.stream_chat(messages))
        
        self.assertEqual(chunks, ['Only'])
    
    @patch.object(LLMClient, '_make_request')
    def test_streaming_invalid_json(self, mock_make_request):
        """Test streaming with invalid JSON"""
        mock_response = Mock()
        mock_response.iter_lines.return_value = [
            b'invalid json',
            b'data: {"choices":[{"delta":{"content":"Valid"}}]}',
            b'data: [DONE]'
        ]
        mock_make_request.return_value = mock_response
        
        messages = [Message(role='user', content='Test')]
        chunks = list(self.client.stream_chat(messages))
        
        # Should skip invalid lines
        self.assertEqual(chunks, ['Valid'])


class TestConvenienceFunctions(unittest.TestCase):
    """Test convenience functions"""
    
    @patch('core.llm_client.HybridLLMClient')
    def test_quick_chat(self, mock_client_class):
        """Test quick_chat function"""
        mock_client = Mock()
        mock_client.chat.return_value = 'Quick response'
        mock_client_class.return_value = mock_client
        
        result = quick_chat('Hello', system_prompt='You are helpful')
        
        self.assertEqual(result, 'Quick response')
        mock_client.chat.assert_called_once()
    
    @patch('core.llm_client.LLMClient')
    def test_stream_chat(self, mock_client_class):
        """Test stream_chat function"""
        mock_client = Mock()
        mock_client.stream_chat.return_value = iter(['Chunk1', 'Chunk2'])
        mock_client_class.return_value = mock_client
        
        result = list(stream_chat('Hello'))
        
        self.assertEqual(result, ['Chunk1', 'Chunk2'])


if __name__ == '__main__':
    unittest.main()
