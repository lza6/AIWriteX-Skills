"""
AIWriteX 核心模块
整合优秀开源技能的智能内容创作系统
"""

from .memory_system import MemoryManager, get_memory_manager
from .reflection_system import ReflectionSystem, get_reflection_system
from .context_compressor import ContextCompressor, SessionContextManager
from .deep_research import DeepResearchEngine, ResearchCache
from .proactive_workflow import ProactiveWorkflow, TaskQueue, get_workflow
from .user_profile import UserProfileManager, get_user_manager, UserConfig, UserProfile, FeatureStatus
from .onboarding import OnboardingAssistant, check_first_use, get_setup_status, auto_config_from_message
from .chat_handler import ChatHandler, get_chat_handler, handle_user_message

__all__ = [
    'MemoryManager',
    'get_memory_manager',
    'ReflectionSystem',
    'get_reflection_system',
    'ContextCompressor',
    'SessionContextManager',
    'DeepResearchEngine',
    'ResearchCache',
    'ProactiveWorkflow',
    'TaskQueue',
    'get_workflow',
    # V31.7 新增
    'UserProfileManager',
    'get_user_manager',
    'UserConfig',
    'UserProfile',
    'FeatureStatus',
    'OnboardingAssistant',
    'check_first_use',
    'get_setup_status',
    'auto_config_from_message',
    'ChatHandler',
    'get_chat_handler',
    'handle_user_message'
]

__version__ = '2.0.0'