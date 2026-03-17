#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Exception Handling - 100% Coverage
"""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.exceptions import (
    AIWriteXError,
    ConfigurationError,
    APIError,
    RateLimitError,
    ContentGenerationError,
    StageExecutionError,
    PublishingError,
    WeChatAPIError,
    ValidationError,
    TimeoutError,
    ResourceNotFoundError,
    handle_exception
)


class TestAIWriteXError(unittest.TestCase):
    """Test base exception"""
    
    def test_basic_error(self):
        """Test basic error creation"""
        error = AIWriteXError("Test error")
        self.assertEqual(error.message, "Test error")
        self.assertEqual(error.error_code, 'UNKNOWN')
        self.assertEqual(error.details, {})
    
    def test_error_with_code(self):
        """Test error with code"""
        error = AIWriteXError("Test error", 'CUSTOM_CODE')
        self.assertEqual(error.error_code, 'CUSTOM_CODE')
    
    def test_error_with_details(self):
        """Test error with details"""
        details = {'key': 'value', 'number': 123}
        error = AIWriteXError("Test error", 'CODE', details)
        self.assertEqual(error.details, details)
    
    def test_error_string_representation(self):
        """Test string representation"""
        error = AIWriteXError("Test message", 'TEST_CODE')
        str_repr = str(error)
        self.assertIn('TEST_CODE', str_repr)
        self.assertIn('Test message', str_repr)
    
    def test_error_string_with_details(self):
        """Test string representation with details"""
        error = AIWriteXError("Test", 'CODE', {'detail': 'info'})
        str_repr = str(error)
        self.assertIn('detail', str_repr)
        self.assertIn('info', str_repr)


class TestConfigurationError(unittest.TestCase):
    """Test configuration error"""
    
    def test_error_creation(self):
        """Test error creation"""
        error = ConfigurationError("Config failed")
        self.assertEqual(error.message, "Config failed")
        self.assertEqual(error.error_code, 'CONFIG_ERROR')
    
    def test_error_with_details(self):
        """Test error with details"""
        details = {'missing_key': 'api_key'}
        error = ConfigurationError("Missing config", details)
        self.assertEqual(error.details, details)


class TestAPIError(unittest.TestCase):
    """Test API error"""
    
    def test_basic_error(self):
        """Test basic API error"""
        error = APIError("API failed")
        self.assertEqual(error.message, "API failed")
        self.assertEqual(error.error_code, 'API_ERROR')
        self.assertIsNone(error.status_code)
    
    def test_error_with_status_code(self):
        """Test error with status code"""
        error = APIError("Server error", 500)
        self.assertEqual(error.status_code, 500)
        self.assertEqual(error.details['status_code'], 500)
    
    def test_error_with_response(self):
        """Test error with response"""
        response = '{"error": "details"}'
        error = APIError("Failed", 400, response)
        self.assertEqual(error.response, response)
        self.assertEqual(error.details['response'], response)


class TestRateLimitError(unittest.TestCase):
    """Test rate limit error"""
    
    def test_default_message(self):
        """Test default message"""
        error = RateLimitError()
        self.assertEqual(error.message, "Rate limit exceeded")
        self.assertEqual(error.error_code, 'RATE_LIMIT')
    
    def test_custom_message(self):
        """Test custom message"""
        error = RateLimitError("Custom limit")
        self.assertEqual(error.message, "Custom limit")
    
    def test_with_retry_after(self):
        """Test with retry after"""
        error = RateLimitError(retry_after=60)
        self.assertEqual(error.retry_after, 60)


class TestContentGenerationError(unittest.TestCase):
    """Test content generation error"""
    
    def test_basic_error(self):
        """Test basic error"""
        error = ContentGenerationError("Generation failed")
        self.assertEqual(error.message, "Generation failed")
        self.assertEqual(error.error_code, 'CONTENT_GEN_ERROR')
    
    def test_with_stage(self):
        """Test error with stage info"""
        error = ContentGenerationError("Failed", stage="writing")
        self.assertEqual(error.stage, "writing")
    
    def test_with_details(self):
        """Test error with details"""
        details = {'token_count': 1000}
        error = ContentGenerationError("Failed", details=details)
        self.assertEqual(error.details, details)


class TestStageExecutionError(unittest.TestCase):
    """Test stage execution error"""
    
    def test_error_creation(self):
        """Test error creation"""
        error = StageExecutionError("Stage failed", "InitStage")
        self.assertEqual(error.message, "Stage failed")
        self.assertEqual(error.stage_name, "InitStage")
        self.assertEqual(error.error_code, 'STAGE_ERROR')
    
    def test_with_details(self):
        """Test with details"""
        details = {'duration': 10.5}
        error = StageExecutionError("Failed", "TestStage", details)
        self.assertEqual(error.details, details)


class TestPublishingError(unittest.TestCase):
    """Test publishing error"""
    
    def test_basic_error(self):
        """Test basic error"""
        error = PublishingError("Publish failed")
        self.assertEqual(error.message, "Publish failed")
        self.assertEqual(error.error_code, 'PUBLISH_ERROR')
    
    def test_with_platform(self):
        """Test error with platform"""
        error = PublishingError("Failed", platform="wechat")
        self.assertEqual(error.platform, "wechat")


class TestWeChatAPIError(unittest.TestCase):
    """Test WeChat API error"""
    
    def test_known_error_code(self):
        """Test known error code"""
        error = WeChatAPIError(40001)
        self.assertEqual(error.errcode, 40001)
        self.assertEqual(error.error_code, 'WECHAT_40001')
        self.assertIn('AppSecret', str(error))
    
    def test_unknown_error_code(self):
        """Test unknown error code"""
        error = WeChatAPIError(99999)
        self.assertEqual(error.errcode, 99999)
        self.assertIn('未知错误', str(error))
    
    def test_with_errmsg(self):
        """Test with error message"""
        error = WeChatAPIError(40001, "Custom error message")
        self.assertIn("Custom error message", str(error))
    
    def test_all_error_codes_defined(self):
        """Test all WeChat error codes have messages"""
        # Test a few key error codes
        codes = [0, -1, 40001, 40013, 45002, 50001]
        for code in codes:
            error = WeChatAPIError(code)
            self.assertIsNotNone(str(error))
            self.assertNotEqual(str(error), '')


class TestValidationError(unittest.TestCase):
    """Test validation error"""
    
    def test_basic_error(self):
        """Test basic error"""
        error = ValidationError("Invalid input")
        self.assertEqual(error.message, "Invalid input")
        self.assertEqual(error.error_code, 'VALIDATION_ERROR')
    
    def test_with_field(self):
        """Test error with field"""
        error = ValidationError("Required", field="api_key")
        self.assertEqual(error.field, "api_key")
    
    def test_with_details(self):
        """Test with details"""
        details = {'expected_type': 'string'}
        error = ValidationError("Invalid", details=details)
        self.assertEqual(error.details, details)


class TestTimeoutError(unittest.TestCase):
    """Test timeout error"""
    
    def test_default_message(self):
        """Test default message"""
        error = TimeoutError()
        self.assertEqual(error.message, "Operation timed out")
        self.assertEqual(error.error_code, 'TIMEOUT_ERROR')
    
    def test_custom_message(self):
        """Test custom message"""
        error = TimeoutError("Custom timeout")
        self.assertEqual(error.message, "Custom timeout")
    
    def test_with_operation(self):
        """Test with operation"""
        error = TimeoutError(operation="API call")
        self.assertEqual(error.operation, "API call")
        self.assertEqual(error.details['operation'], "API call")


class TestResourceNotFoundError(unittest.TestCase):
    """Test resource not found error"""
    
    def test_basic_error(self):
        """Test basic error"""
        error = ResourceNotFoundError("File not found")
        self.assertEqual(error.message, "File not found")
        self.assertEqual(error.error_code, 'NOT_FOUND')
    
    def test_with_resource_info(self):
        """Test with resource info"""
        error = ResourceNotFoundError(
            "Not found",
            resource_type="file",
            resource_id="config.yaml"
        )
        self.assertEqual(error.details['resource_type'], "file")
        self.assertEqual(error.details['resource_id'], "config.yaml")


class TestHandleExceptionDecorator(unittest.TestCase):
    """Test exception handler decorator"""
    
    def test_passes_through_aiwritex_error(self):
        """Test AIWriteXError passes through"""
        @handle_exception
        def raise_aiwritex_error():
            raise ConfigurationError("Test")
        
        with self.assertRaises(ConfigurationError) as ctx:
            raise_aiwritex_error()
        
        self.assertEqual(ctx.exception.error_code, 'CONFIG_ERROR')
    
    def test_wraps_regular_exception(self):
        """Test regular exception is wrapped"""
        @handle_exception
        def raise_value_error():
            raise ValueError("Something went wrong")
        
        with self.assertRaises(AIWriteXError) as ctx:
            raise_value_error()
        
        self.assertEqual(ctx.exception.error_code, 'UNEXPECTED')
        self.assertIn('ValueError', ctx.exception.details['original_type'])
    
    def test_successful_execution(self):
        """Test successful execution"""
        @handle_exception
        def successful_function():
            return "success"
        
        result = successful_function()
        self.assertEqual(result, "success")


class TestExceptionInheritance(unittest.TestCase):
    """Test exception inheritance"""
    
    def test_all_inherit_base(self):
        """Test all exceptions inherit from AIWriteXError"""
        exceptions = [
            ConfigurationError("test"),
            APIError("test"),
            RateLimitError(),
            ContentGenerationError("test"),
            StageExecutionError("test", "stage"),
            PublishingError("test"),
            WeChatAPIError(0),
            ValidationError("test"),
            TimeoutError(),
            ResourceNotFoundError("test")
        ]
        
        for exc in exceptions:
            self.assertIsInstance(exc, AIWriteXError)
    
    def test_all_are_exception_subclass(self):
        """Test all are Python Exception subclasses"""
        exceptions = [
            AIWriteXError("test"),
            ConfigurationError("test"),
            APIError("test"),
        ]
        
        for exc in exceptions:
            self.assertIsInstance(exc, Exception)


if __name__ == '__main__':
    unittest.main()
