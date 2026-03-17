#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V29 - Custom Exceptions
Comprehensive exception hierarchy for error handling
"""


class AIWriteXError(Exception):
    """Base exception for AIWriteX"""
    
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or 'UNKNOWN'
        self.details = details or {}
    
    def __str__(self):
        if self.details:
            return f"[{self.error_code}] {self.message} - Details: {self.details}"
        return f"[{self.error_code}] {self.message}"


class ConfigurationError(AIWriteXError):
    """Configuration related errors"""
    
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, 'CONFIG_ERROR', details)


class APIError(AIWriteXError):
    """API call errors"""
    
    def __init__(self, message: str, status_code: int = None, response: str = None):
        details = {
            'status_code': status_code,
            'response': response
        }
        super().__init__(message, 'API_ERROR', details)
        self.status_code = status_code
        self.response = response


class RateLimitError(APIError):
    """API rate limit exceeded"""
    
    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = None):
        super().__init__(message, 429, None)
        self.error_code = 'RATE_LIMIT'
        self.retry_after = retry_after


class ContentGenerationError(AIWriteXError):
    """Content generation errors"""
    
    def __init__(self, message: str, stage: str = None, details: dict = None):
        super().__init__(message, 'CONTENT_GEN_ERROR', details)
        self.stage = stage


class StageExecutionError(AIWriteXError):
    """Stage execution errors"""
    
    def __init__(self, message: str, stage_name: str, details: dict = None):
        super().__init__(message, 'STAGE_ERROR', details)
        self.stage_name = stage_name


class PublishingError(AIWriteXError):
    """Publishing errors"""
    
    def __init__(self, message: str, platform: str = None, details: dict = None):
        super().__init__(message, 'PUBLISH_ERROR', details)
        self.platform = platform


class WeChatAPIError(PublishingError):
    """WeChat API specific errors"""
    
    ERROR_CODES = {
        -1: '系统繁忙，请稍后再试',
        0: '请求成功',
        40001: '获取access_token时AppSecret错误，或者access_token无效',
        40002: '不合法的凭证类型',
        40003: '不合法的OpenID',
        40004: '不合法的媒体文件类型',
        40005: '不合法的文件类型',
        40006: '不合法的文件大小',
        40007: '不合法的媒体文件id',
        40008: '不合法的消息类型',
        40009: '不合法的图片文件大小',
        40010: '不合法的语音文件大小',
        40011: '不合法的视频文件大小',
        40012: '不合法的缩略图文件大小',
        40013: '不合法的AppID',
        40014: '不合法的access_token',
        40015: '不合法的菜单类型',
        40016: '不合法的按钮个数',
        40017: '不合法的按钮类型',
        40018: '不合法的按钮名字长度',
        40019: '不合法的按钮KEY长度',
        40020: '不合法的按钮URL长度',
        40036: '不合法的template_id长度',
        40037: '不合法的template_id',
        40039: '不合法的url长度',
        45002: '内容大小超过限制',
        45009: '接口调用超过限制',
        46001: '不存在媒体数据',
        46002: '不存在的菜单版本',
        46003: '不存在的菜单数据',
        47001: '解析JSON/XML内容错误',
        50001: '用户未授权该api',
    }
    
    def __init__(self, errcode: int, errmsg: str = None):
        message = self.ERROR_CODES.get(errcode, f'未知错误 (code: {errcode})')
        if errmsg:
            message = f"{message} - {errmsg}"
        
        super().__init__(message, 'wechat', {'errcode': errcode, 'errmsg': errmsg})
        self.error_code = f'WECHAT_{errcode}'
        self.errcode = errcode


class ValidationError(AIWriteXError):
    """Input validation errors"""
    
    def __init__(self, message: str, field: str = None, details: dict = None):
        super().__init__(message, 'VALIDATION_ERROR', details)
        self.field = field


class TimeoutError(AIWriteXError):
    """Timeout errors"""
    
    def __init__(self, message: str = "Operation timed out", operation: str = None):
        super().__init__(message, 'TIMEOUT_ERROR', {'operation': operation})
        self.operation = operation


class ResourceNotFoundError(AIWriteXError):
    """Resource not found errors"""
    
    def __init__(self, message: str, resource_type: str = None, resource_id: str = None):
        details = {
            'resource_type': resource_type,
            'resource_id': resource_id
        }
        super().__init__(message, 'NOT_FOUND', details)


def handle_exception(func):
    """Decorator for consistent exception handling"""
    from functools import wraps
    from .logger import get_logger
    from .learning_engine import get_learning_engine
    
    logger = get_logger(__name__)
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except AIWriteXError as e:
            # Already our exception type, just log and re-raise
            logger.error(f"AIWriteX Error in {func.__name__}: {e}")
            try:
                get_learning_engine().capture_error(
                    str(e), 
                    stage=getattr(args[0], 'name', 'unknown') if args else 'unknown',
                    details={'error_code': e.error_code, 'details': e.details}
                )
            except: pass
            raise
        except Exception as e:
            # Convert to our exception type
            logger.exception(f"Unexpected error in {func.__name__}: {e}")
            try:
                get_learning_engine().capture_error(
                    str(e), 
                    stage=getattr(args[0], 'name', 'unknown') if args else 'unknown',
                    details={'original_type': type(e).__name__}
                )
            except: pass
            raise AIWriteXError(str(e), 'UNEXPECTED', {'original_type': type(e).__name__})
    
    return wrapper
