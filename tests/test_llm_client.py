#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test LLM Client
"""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.llm_client import LLMClient, Message


class TestMessage(unittest.TestCase):
    """Test Message dataclass"""
    
    def test_message_creation(self):
        """Test message creation"""
        msg = Message(role='user', content='Hello')
        
        self.assertEqual(msg.role, 'user')
        self.assertEqual(msg.content, 'Hello')
    
    def test_message_to_dict(self):
        """Test message conversion to dict"""
        msg = Message(role='assistant', content='Hi there')
        d = msg.to_dict()
        
        self.assertEqual(d, {'role': 'assistant', 'content': 'Hi there'})


class TestLLMClient(unittest.TestCase):
    """Test LLM Client"""
    
    def test_client_initialization(self):
        """Test client initializes with config"""
        client = LLMClient()
        
        self.assertIsNotNone(client.api_key)
        self.assertIsNotNone(client.api_url)
        self.assertIsNotNone(client.model)
        self.assertGreater(client.timeout, 0)
    
    def test_client_custom_params(self):
        """Test client with custom parameters"""
        client = LLMClient(
            api_key='test-key',
            api_url='https://test.com',
            model='test-model'
        )
        
        self.assertEqual(client.api_key, 'test-key')
        self.assertEqual(client.api_url, 'https://test.com')
        self.assertEqual(client.model, 'test-model')
    
    @unittest.skip("Requires real API - run manually")
    def test_simple_chat(self):
        """Test simple chat completion"""
        client = LLMClient()
        
        response = client.simple_chat(
            "Say 'hello' and nothing else",
            system_prompt="You are a helpful assistant."
        )
        
        self.assertIsInstance(response, str)
        self.assertTrue(len(response) > 0)
    
    @unittest.skip("Requires real API - run manually")
    def test_chat_with_messages(self):
        """Test chat with message objects"""
        client = LLMClient()
        
        messages = [
            Message(role='system', content='You are helpful.'),
            Message(role='user', content='Say hi')
        ]
        
        response = client.chat(messages)
        
        self.assertIsNotNone(response.content)
        self.assertIsNotNone(response.usage)
        self.assertIsNotNone(response.model)
    
    @unittest.skip("Requires real API - run manually")
    def test_stream_chat(self):
        """Test streaming chat"""
        client = LLMClient()
        
        messages = [
            Message(role='user', content='Count from 1 to 5')
        ]
        
        chunks = []
        for chunk in client.stream_chat(messages):
            chunks.append(chunk)
        
        self.assertTrue(len(chunks) > 0)
        full_response = ''.join(chunks)
        self.assertTrue(len(full_response) > 0)


if __name__ == '__main__':
    unittest.main()
