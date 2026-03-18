#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX 调试工具集
借鉴 debug-pro-1.0.0 + capability-evolver
提供系统化的调试和问题诊断功能
"""

import time
import json
import traceback
import subprocess
import sys
import os
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from enum import Enum
import logging


class ErrorType(Enum):
    """错误类型"""
    API_ERROR = "api_error"
    NETWORK_ERROR = "network_error"
    PARSE_ERROR = "parse_error"
    FILE_ERROR = "file_error"
    CONFIG_ERROR = "config_error"
    UNKNOWN = "unknown"


@dataclass
class ErrorPattern:
    """错误模式"""
    error_type: ErrorType
    pattern: str
    causes: List[str]
    fixes: List[str]


@dataclass
class DebugSession:
    """调试会话"""
    id: str
    start_time: str
    end_time: Optional[str] = None
    issue: str = ""
    steps: List[Dict] = field(default_factory=list)
    findings: List[str] = field(default_factory=list)
    solution: Optional[str] = None
    status: str = "active"  # active, resolved, failed


class DiagnosticCommands:
    """
    [V34] 诊断命令集合
    参考 debug-pro 的快速诊断命令
    """
    
    @staticmethod
    def check_port(port: int) -> Dict[str, Any]:
        """检查端口占用情况"""
        try:
            if sys.platform == "win32":
                result = subprocess.run(
                    f"netstat -ano | findstr :{port}",
                    shell=True, capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    f"lsof -i :{port}",
                    shell=True, capture_output=True, text=True
                )
            return {"success": True, "output": result.stdout, "port": port}
        except Exception as e:
            return {"success": False, "error": str(e), "port": port}
    
    @staticmethod
    def check_process(name: str) -> Dict[str, Any]:
        """检查进程信息"""
        try:
            if sys.platform == "win32":
                result = subprocess.run(
                    f"tasklist | findstr {name}",
                    shell=True, capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    f"ps aux | grep {name}",
                    shell=True, capture_output=True, text=True
                )
            return {"success": True, "output": result.stdout, "process": name}
        except Exception as e:
            return {"success": False, "error": str(e), "process": name}
    
    @staticmethod
    def check_disk_usage(path: str = ".") -> Dict[str, Any]:
        """检查磁盘使用情况"""
        try:
            if sys.platform == "win32":
                result = subprocess.run(
                    f"wmic logicaldisk get size,freespace,caption",
                    shell=True, capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    f"df -h {path}",
                    shell=True, capture_output=True, text=True
                )
            return {"success": True, "output": result.stdout}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def check_network_connectivity(host: str = "8.8.8.8") -> Dict[str, Any]:
        """检查网络连通性"""
        try:
            if sys.platform == "win32":
                result = subprocess.run(
                    f"ping -n 1 {host}",
                    shell=True, capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    f"ping -c 1 {host}",
                    shell=True, capture_output=True, text=True
                )
            connected = result.returncode == 0
            return {"success": True, "connected": connected, "output": result.stdout}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def check_dns(domain: str) -> Dict[str, Any]:
        """检查DNS解析"""
        try:
            if sys.platform == "win32":
                result = subprocess.run(
                    f"nslookup {domain}",
                    shell=True, capture_output=True, text=True
                )
            else:
                result = subprocess.run(
                    f"dig {domain}",
                    shell=True, capture_output=True, text=True
                )
            return {"success": True, "output": result.stdout, "domain": domain}
        except Exception as e:
            return {"success": False, "error": str(e), "domain": domain}
    
    @staticmethod
    def check_api_endpoint(url: str, method: str = "GET") -> Dict[str, Any]:
        """检查API端点"""
        try:
            import urllib.request
            req = urllib.request.Request(url, method=method)
            with urllib.request.urlopen(req, timeout=10) as response:
                return {
                    "success": True,
                    "status_code": response.status,
                    "url": url,
                    "method": method
                }
        except urllib.error.HTTPError as e:
            return {
                "success": False,
                "error": f"HTTP {e.code}: {e.reason}",
                "url": url,
                "method": method
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "url": url,
                "method": method
            }
    
    @staticmethod
    def get_system_resources() -> Dict[str, Any]:
        """获取系统资源使用情况"""
        try:
            import psutil
            return {
                "success": True,
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_percent": psutil.disk_usage('/').percent,
                "cpu_count": psutil.cpu_count()
            }
        except ImportError:
            # psutil 未安装，使用基础方法
            return {
                "success": False,
                "error": "psutil not installed",
                "note": "Install psutil for detailed system info"
            }
    
    @staticmethod
    def check_file_permissions(path: str) -> Dict[str, Any]:
        """检查文件权限"""
        try:
            p = Path(path)
            if not p.exists():
                return {"success": False, "error": "Path does not exist", "path": path}
            
            stat = p.stat()
            return {
                "success": True,
                "path": path,
                "is_file": p.is_file(),
                "is_dir": p.is_dir(),
                "size": stat.st_size,
                "mode": oct(stat.st_mode),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            }
        except Exception as e:
            return {"success": False, "error": str(e), "path": path}


class ErrorType(Enum):
    """错误类型"""
    API_ERROR = "api_error"
    NETWORK_ERROR = "network_error"
    PARSE_ERROR = "parse_error"
    FILE_ERROR = "file_error"
    CONFIG_ERROR = "config_error"
    UNKNOWN = "unknown"


@dataclass
class ErrorPattern:
    """错误模式"""
    error_type: ErrorType
    pattern: str
    causes: List[str]
    fixes: List[str]


@dataclass
class DebugSession:
    """调试会话"""
    id: str
    start_time: str
    end_time: Optional[str] = None
    issue: str = ""
    steps: List[Dict] = field(default_factory=list)
    findings: List[str] = field(default_factory=list)
    solution: Optional[str] = None
    status: str = "active"  # active, resolved, failed


class ErrorPatternLibrary:
    """错误模式库"""
    
    PATTERNS = [
        # API错误
        ErrorPattern(
            error_type=ErrorType.API_ERROR,
            pattern=r"(401|403|429|500|502|503)",
            causes=["认证失败", "权限不足", "频率限制", "服务器错误"],
            fixes=["检查API密钥", "降低请求频率", "等待后重试", "查看API状态页面"]
        ),
        ErrorPattern(
            error_type=ErrorType.API_ERROR,
            pattern=r"(timeout|timed out)",
            causes=["网络延迟", "API响应慢", "请求超时设置太短"],
            fixes=["增加超时时间", "检查网络连接", "重试请求"]
        ),
        
        # 网络错误
        ErrorPattern(
            error_type=ErrorType.NETWORK_ERROR,
            pattern=r"(Connection refused|Connection reset)",
            causes=["服务未启动", "防火墙阻止", "网络中断"],
            fixes=["检查服务状态", "检查防火墙设置", "检查网络连接"]
        ),
        
        # 解析错误
        ErrorPattern(
            error_type=ErrorType.PARSE_ERROR,
            pattern=r"(JSON|json).*(decode|parse|invalid)",
            causes=["JSON格式错误", "响应不是JSON", "编码问题"],
            fixes=["检查响应格式", "添加错误处理", "验证JSON"]
        ),
        ErrorPattern(
            error_type=ErrorType.PARSE_ERROR,
            pattern=r"(yaml|yml).*(parse|error)",
            causes=["YAML语法错误", "缩进问题", "特殊字符"],
            fixes=["使用YAML验证器", "检查缩进", "检查特殊字符"]
        ),
        
        # 文件错误
        ErrorPattern(
            error_type=ErrorType.FILE_ERROR,
            pattern=r"(No such file|FileNotFoundError)",
            causes=["文件不存在", "路径错误", "权限不足"],
            fixes=["检查文件路径", "创建目录", "检查权限"]
        ),
        ErrorPattern(
            error_type=ErrorType.FILE_ERROR,
            pattern=r"(Permission denied)",
            causes=["权限不足", "文件被占用", "只读文件系统"],
            fixes=["检查文件权限", "关闭占用程序", "使用管理员权限"]
        ),
        
        # 配置错误
        ErrorPattern(
            error_type=ErrorType.CONFIG_ERROR,
            pattern=r"(KeyError|key).*(not found|missing)",
            causes=["配置项缺失", "键名错误", "配置文件未加载"],
            fixes=["检查配置项", "添加默认值", "验证配置文件"]
        ),
    ]
    
    @classmethod
    def match_error(cls, error_message: str) -> List[ErrorPattern]:
        """匹配错误模式"""
        import re
        matches = []
        for pattern in cls.PATTERNS:
            if re.search(pattern.pattern, error_message, re.IGNORECASE):
                matches.append(pattern)
        return matches


class DebugTools:
    """
    调试工具集
    提供系统化的调试支持
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace = workspace_path
        self.debug_dir = self.workspace / "data" / "debug"
        self.debug_dir.mkdir(parents=True, exist_ok=True)
        
        self.sessions: Dict[str, DebugSession] = {}
        self.setup_logging()
    
    def setup_logging(self):
        """设置日志"""
        log_file = self.debug_dir / "debug.log"
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def start_debug_session(self, issue: str) -> DebugSession:
        """开始调试会话"""
        import hashlib
        session_id = hashlib.md5(f"{issue}{datetime.now()}".encode()).hexdigest()[:8]
        
        session = DebugSession(
            id=session_id,
            start_time=datetime.now().isoformat(),
            issue=issue,
            status="active"
        )
        
        self.sessions[session_id] = session
        self.logger.info(f"开始调试会话: {session_id} - {issue}")
        
        return session
    
    def log_step(self, session_id: str, step_name: str, 
                 result: str, details: Dict = None):
        """记录调试步骤"""
        if session_id not in self.sessions:
            return
        
        session = self.sessions[session_id]
        step = {
            "timestamp": datetime.now().isoformat(),
            "name": step_name,
            "result": result,
            "details": details or {}
        }
        session.steps.append(step)
        
        self.logger.debug(f"步骤: {step_name} - {result}")
    
    def analyze_error(self, error_message: str, error_traceback: str = "") -> Dict[str, Any]:
        """
        分析错误
        返回可能的错误类型、原因和修复方案
        """
        # 匹配错误模式
        patterns = ErrorPatternLibrary.match_error(error_message)
        
        analysis = {
            "error_message": error_message,
            "error_type": ErrorType.UNKNOWN.value,
            "possible_causes": [],
            "suggested_fixes": [],
            "patterns_matched": []
        }
        
        if patterns:
            # 使用第一个匹配的模式
            pattern = patterns[0]
            analysis["error_type"] = pattern.error_type.value
            analysis["possible_causes"] = pattern.causes
            analysis["suggested_fixes"] = pattern.fixes
            analysis["patterns_matched"] = [p.pattern for p in patterns]
        
        # 分析堆栈跟踪
        if error_traceback:
            analysis["traceback_summary"] = self._analyze_traceback(error_traceback)
        
        return analysis
    
    def _analyze_traceback(self, tb: str) -> Dict[str, Any]:
        """分析堆栈跟踪"""
        lines = tb.strip().split('\n')
        
        # 提取关键信息
        files = []
        for line in lines:
            if 'File "' in line:
                parts = line.split('", ')
                if len(parts) >= 2:
                    file_path = parts[0].replace('File "', '')
                    line_no = parts[1].replace('line ', '')
                    files.append({"file": file_path, "line": line_no})
        
        return {
            "error_line": lines[-1] if lines else "",
            "files_involved": files,
            "depth": len([l for l in lines if l.strip().startswith('File ')])
        }
    
    def get_debug_guide(self, error_type: ErrorType) -> List[str]:
        """获取调试指南"""
        guides = {
            ErrorType.API_ERROR: [
                "1. 检查API密钥是否正确",
                "2. 确认API端点是否可用",
                "3. 检查请求频率限制",
                "4. 查看API状态页面",
                "5. 使用curl测试API连通性"
            ],
            ErrorType.NETWORK_ERROR: [
                "1. 检查网络连接",
                "2. 确认目标服务是否运行",
                "3. 检查防火墙设置",
                "4. 验证DNS解析",
                "5. 尝试ping目标地址"
            ],
            ErrorType.PARSE_ERROR: [
                "1. 验证数据格式",
                "2. 检查编码是否正确",
                "3. 使用在线验证工具",
                "4. 查看原始响应内容",
                "5. 添加try-except捕获"
            ],
            ErrorType.FILE_ERROR: [
                "1. 检查文件路径",
                "2. 确认文件存在",
                "3. 检查文件权限",
                "4. 验证目录结构",
                "5. 检查磁盘空间"
            ],
            ErrorType.CONFIG_ERROR: [
                "1. 检查配置文件路径",
                "2. 验证配置项名称",
                "3. 检查配置格式",
                "4. 添加默认值处理",
                "5. 使用配置验证工具"
            ],
            ErrorType.UNKNOWN: [
                "1. 查看完整错误信息",
                "2. 检查相关日志",
                "3. 简化测试用例",
                "4. 查阅文档",
                "5. 寻求帮助"
            ]
        }
        return guides.get(error_type, guides[ErrorType.UNKNOWN])
    
    def end_session(self, session_id: str, solution: str = None, 
                   status: str = "resolved"):
        """结束调试会话"""
        if session_id not in self.sessions:
            return
        
        session = self.sessions[session_id]
        session.end_time = datetime.now().isoformat()
        session.solution = solution
        session.status = status
        
        # 保存会话
        self._save_session(session)
        
        self.logger.info(f"调试会话结束: {session_id} - {status}")
    
    def _save_session(self, session: DebugSession):
        """保存调试会话"""
        file_path = self.debug_dir / f"session_{session.id}.json"
        
        data = {
            "id": session.id,
            "start_time": session.start_time,
            "end_time": session.end_time,
            "issue": session.issue,
            "steps": session.steps,
            "findings": session.findings,
            "solution": session.solution,
            "status": session.status
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        import sys
        import platform
        
        info = {
            "python_version": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "workspace": str(self.workspace),
            "debug_dir": str(self.debug_dir),
            "active_sessions": len([s for s in self.sessions.values() if s.status == "active"])
        }
        
        return info


# 便捷函数
_debug_tools = None


def get_debug_tools(workspace_path: Path = None) -> DebugTools:
    """获取调试工具"""
    global _debug_tools
    if _debug_tools is None:
        if workspace_path is None:
            workspace_path = Path.cwd()
        _debug_tools = DebugTools(workspace_path)
    return _debug_tools


def analyze_error(error_message: str, traceback_str: str = "") -> Dict[str, Any]:
    """分析错误"""
    tools = get_debug_tools()
    return tools.analyze_error(error_message, traceback_str)


def get_error_guide(error_type: str) -> List[str]:
    """获取错误调试指南"""
    try:
        et = ErrorType(error_type)
    except ValueError:
        et = ErrorType.UNKNOWN
    
    tools = get_debug_tools()
    return tools.get_debug_guide(et)