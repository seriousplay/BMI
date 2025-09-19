"""
北冥智学 - 输入验证中间件
Input Validation Middleware for Bei Ming Intelligence

防止SQL注入、XSS攻击、命令注入等安全威胁
"""

import re
import json
from typing import Any, Dict, List, Optional, Union
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
import html
import urllib.parse

class InputValidator:
    """输入验证器类"""
    
    # 危险模式列表
    DANGEROUS_PATTERNS = [
        # SQL注入模式
        r"(\bUNION\b|\bSELECT\b|\bINSERT\b|\bUPDATE\b|\bDELETE\b|\bDROP\b|\bCREATE\b|\bALTER\b)",
        r"(\bOR\b|\bAND\b)\s*\d+\s*=\s*\d+",
        r"'\s*(OR|AND)\s*'[^']*'\s*=\s*'",
        r"--\s*\w+",
        r"/\*[\s\S]*\*/",
        
        # XSS攻击模式
        r"<\s*script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script\s*>",
        r"javascript\s*:",
        r"vbscript\s*:",
        r"on\w+\s*=",
        r"data\s*:\s*text\/html",
        r"<\s*iframe\b",
        r"<\s*object\b",
        r"<\s*embed\b",
        r"<\s*link\b",
        r"<\s*meta\b",
        
        # 命令注入模式
        r";\s*\w+",
        r"\|\s*\w+",
        r"&&\s*\w+",
        r"\$\(\s*\w+",
        r"`\s*\w+",
        
        # 路径遍历模式
        r"\.\.\/",
        r"\.\.\\",
        r"\/etc\/passwd",
        r"\/proc\/",
        r"C:\\Windows\\",
        
        # LDAP注入模式
        r"\(\s*\|\s*\(",
        r"\(\s*&\s*\(",
        r"\*\s*\)\s*\(",
        
        # NoSQL注入模式
        r"\$where\s*:",
        r"\$ne\s*:",
        r"\$gt\s*:",
        r"\$regex\s*:",
        
        # 其他危险模式
        r"eval\s*\(",
        r"exec\s*\(",
        r"system\s*\(",
        r"shell_exec\s*\(",
        r"passthru\s*\(",
        r"file_get_contents\s*\(",
        r"fopen\s*\(",
        r"include\s*\(",
        r"require\s*\(",
    ]
    
    # 可疑字符模式
    SUSPICIOUS_CHARS = [
        r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]",  # 控制字符
        r"[<>\"'&]",  # HTML特殊字符
        r"[\(\)\[\]\{\}]",  # 括号字符
        r"[;|&`$]",  # 命令分隔符
    ]
    
    # 白名单模式
    SAFE_PATTERNS = {
        'username': r"^[a-zA-Z0-9_\-\.@]{3,50}$",
        'password': r"^[a-zA-Z0-9!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]{6,128}$",
        'email': r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
        'name': r"^[\u4e00-\u9fa5a-zA-Z\s]{2,50}$",  # 中文和英文姓名
        'subject': r"^[\u4e00-\u9fa5a-zA-Z0-9\s]{2,100}$",  # 学科名称
        'message': r"^[\u4e00-\u9fa5a-zA-Z0-9\s\.\,\?\!\:\;\(\)\[\]\{\}\"\']{1,2000}$",  # 聊天消息
        'id': r"^[a-zA-Z0-9\-]{1,50}$",  # ID格式
        'url': r"^https?://[a-zA-Z0-9\-\.]+(/[a-zA-Z0-9\-\./_]*)?$",  # URL格式
    }
    
    def __init__(self):
        """初始化验证器"""
        self.compiled_dangerous_patterns = [
            re.compile(pattern, re.IGNORECASE | re.MULTILINE) 
            for pattern in self.DANGEROUS_PATTERNS
        ]
        self.compiled_suspicious_patterns = [
            re.compile(pattern, re.IGNORECASE) 
            for pattern in self.SUSPICIOUS_CHARS
        ]
        
    def validate_string(self, value: str, field_type: str = "general") -> Dict[str, Any]:
        """
        验证字符串输入
        
        Args:
            value: 待验证的字符串
            field_type: 字段类型 ('username', 'password', 'email', etc.)
            
        Returns:
            Dict containing validation result and details
        """
        result = {
            "is_valid": True,
            "sanitized_value": value,
            "threats_found": [],
            "warnings": []
        }
        
        if not isinstance(value, str):
            result["is_valid"] = False
            result["threats_found"].append("非字符串输入")
            return result
        
        # 检查长度
        if len(value) > 10000:  # 防止过长输入
            result["is_valid"] = False
            result["threats_found"].append("输入长度超过限制")
            return result
        
        # 检查危险模式
        for pattern in self.compiled_dangerous_patterns:
            if pattern.search(value):
                result["is_valid"] = False
                result["threats_found"].append(f"检测到危险模式: {pattern.pattern[:50]}...")
        
        # 检查白名单模式
        if field_type in self.SAFE_PATTERNS:
            safe_pattern = re.compile(self.SAFE_PATTERNS[field_type])
            if not safe_pattern.match(value):
                if field_type in ['username', 'password', 'email']:
                    result["is_valid"] = False
                    result["threats_found"].append(f"不符合{field_type}格式要求")
                else:
                    result["warnings"].append(f"格式可能不符合{field_type}要求")
        
        # 基础消毒
        sanitized = html.escape(value, quote=True)  # HTML实体编码
        sanitized = urllib.parse.quote_plus(sanitized, safe=' ')  # URL编码危险字符
        result["sanitized_value"] = sanitized
        
        return result
    
    def validate_dict(self, data: Dict[str, Any], field_mapping: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        验证字典数据
        
        Args:
            data: 待验证的字典
            field_mapping: 字段类型映射 {'field_name': 'field_type'}
            
        Returns:
            Dict containing validation results for all fields
        """
        results = {
            "is_valid": True,
            "field_results": {},
            "sanitized_data": {},
            "overall_threats": []
        }
        
        if field_mapping is None:
            field_mapping = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                field_type = field_mapping.get(key, "general")
                field_result = self.validate_string(value, field_type)
                
                results["field_results"][key] = field_result
                results["sanitized_data"][key] = field_result["sanitized_value"]
                
                if not field_result["is_valid"]:
                    results["is_valid"] = False
                    results["overall_threats"].extend(field_result["threats_found"])
                    
            elif isinstance(value, (dict, list)):
                # 递归验证嵌套数据
                if isinstance(value, dict):
                    nested_result = self.validate_dict(value)
                    if not nested_result["is_valid"]:
                        results["is_valid"] = False
                        results["overall_threats"].extend(nested_result["overall_threats"])
                    results["sanitized_data"][key] = nested_result["sanitized_data"]
                else:  # list
                    results["sanitized_data"][key] = value  # 简化处理
            else:
                results["sanitized_data"][key] = value
        
        return results
    
    def validate_json(self, json_str: str) -> Dict[str, Any]:
        """验证JSON字符串"""
        try:
            data = json.loads(json_str)
            return self.validate_dict(data)
        except json.JSONDecodeError:
            return {
                "is_valid": False,
                "field_results": {},
                "sanitized_data": {},
                "overall_threats": ["无效的JSON格式"]
            }

# 全局验证器实例
validator = InputValidator()

# 中间件函数
async def input_validation_middleware(request: Request, call_next):
    """输入验证中间件"""
    
    # 跳过静态资源和健康检查
    skip_paths = ["/health", "/docs", "/redoc", "/openapi.json", "/favicon.ico"]
    if any(request.url.path.startswith(path) for path in skip_paths):
        return await call_next(request)
    
    # 验证请求体
    if request.method in ["POST", "PUT", "PATCH"]:
        try:
            # 获取请求体
            body = await request.body()
            if body:
                content_type = request.headers.get("content-type", "")
                
                if "application/json" in content_type:
                    body_str = body.decode('utf-8')
                    validation_result = validator.validate_json(body_str)
                    
                    if not validation_result["is_valid"]:
                        return JSONResponse(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            content={
                                "detail": "输入数据包含不安全内容",
                                "threats": validation_result["overall_threats"][:5],  # 只显示前5个威胁
                                "code": "INPUT_VALIDATION_FAILED"
                            }
                        )
                    
                    # 重新构建请求体（可选：使用消毒后的数据）
                    # 注意：这里为了保持兼容性，不修改原始请求体
                    
        except Exception as e:
            # 如果验证过程出错，记录错误但不阻断请求
            print(f"输入验证中间件错误: {e}")
    
    # 验证查询参数
    for key, value in request.query_params.items():
        if isinstance(value, str):
            result = validator.validate_string(value, "general")
            if not result["is_valid"]:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={
                        "detail": f"查询参数 '{key}' 包含不安全内容",
                        "threats": result["threats_found"][:3],
                        "code": "QUERY_VALIDATION_FAILED"
                    }
                )
    
    # 继续处理请求
    response = await call_next(request)
    return response

# 装饰器版本的验证函数
def validate_input(**field_types):
    """
    输入验证装饰器
    
    使用方式:
    @validate_input(username='username', message='message')
    async def some_endpoint(data: dict):
        # 数据已经过验证
        pass
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # 查找Request对象
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            
            if request and hasattr(request, '_json'):
                # 验证JSON数据
                validation_result = validator.validate_dict(request._json, field_types)
                if not validation_result["is_valid"]:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail={
                            "message": "输入数据验证失败",
                            "threats": validation_result["overall_threats"],
                            "code": "INPUT_VALIDATION_FAILED"
                        }
                    )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

# 工具函数
def sanitize_filename(filename: str) -> str:
    """清理文件名，防止路径遍历攻击"""
    # 移除危险字符
    sanitized = re.sub(r'[<>:"/\\|?*]', '', filename)
    # 移除路径分隔符
    sanitized = sanitized.replace('..', '')
    # 限制长度
    return sanitized[:255]

def validate_file_upload(filename: str, content: bytes, max_size: int = 10*1024*1024) -> Dict[str, Any]:
    """验证文件上传"""
    result = {"is_valid": True, "errors": []}
    
    # 验证文件名
    if not filename or len(filename) > 255:
        result["is_valid"] = False
        result["errors"].append("文件名无效")
        return result
    
    # 验证文件大小
    if len(content) > max_size:
        result["is_valid"] = False
        result["errors"].append(f"文件大小超过限制({max_size // (1024*1024)}MB)")
    
    # 验证文件类型（基于扩展名）
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx', '.txt']
    if not any(filename.lower().endswith(ext) for ext in allowed_extensions):
        result["is_valid"] = False
        result["errors"].append("不支持的文件类型")
    
    # 验证文件内容（简单的魔数检查）
    dangerous_signatures = [
        b'\x4D\x5A',  # PE executable
        b'\x7F\x45\x4C\x46',  # ELF executable
        b'#!/bin/sh',  # Shell script
        b'#!/bin/bash',  # Bash script
        b'<?php',  # PHP script
        b'<script',  # JavaScript
    ]
    
    for signature in dangerous_signatures:
        if content.startswith(signature):
            result["is_valid"] = False
            result["errors"].append("检测到可执行文件或脚本内容")
            break
    
    return result

# 安全配置验证
def validate_security_config():
    """验证安全配置"""
    print("🛡️  输入验证中间件已加载")
    print(f"   - 危险模式检测: {len(InputValidator.DANGEROUS_PATTERNS)} 种")
    print(f"   - 字段类型验证: {len(InputValidator.SAFE_PATTERNS)} 种")
    print(f"   - 文件上传保护: 启用")
    print(f"   - JSON注入防护: 启用")
    print(f"   - 查询参数验证: 启用")

# 初始化时验证配置
validate_security_config()