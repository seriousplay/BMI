"""
北冥智学 - 输入验证中间件单元测试
Unit Tests for Input Validation Middleware
"""

import pytest
import json
from unittest.mock import Mock, AsyncMock, patch
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import urllib.parse

from input_validation import (
    InputValidator, validator, input_validation_middleware,
    validate_input, sanitize_filename, validate_file_upload,
    validate_security_config
)


class TestInputValidator:
    """测试输入验证器类"""
    
    def setup_method(self):
        """设置测试环境"""
        self.validator = InputValidator()
    
    def test_validator_initialization(self):
        """测试验证器初始化"""
        assert len(self.validator.compiled_dangerous_patterns) == len(InputValidator.DANGEROUS_PATTERNS)
        assert len(self.validator.compiled_suspicious_patterns) == len(InputValidator.SUSPICIOUS_CHARS)
    
    def test_validate_string_safe_input(self):
        """测试安全字符串验证"""
        result = self.validator.validate_string("Hello World", "general")
        
        assert result["is_valid"] is True
        assert "Hello World" in result["sanitized_value"]
        assert len(result["threats_found"]) == 0
    
    def test_validate_string_sql_injection(self):
        """测试SQL注入检测"""
        malicious_inputs = [
            "SELECT * FROM users WHERE id = 1",
            "1' OR '1'='1",
            "'; DROP TABLE users; --",
            "UNION SELECT password FROM admin",
            "1 OR 1=1",
            "admin'/**/OR/**/1=1#"
        ]
        
        for malicious_input in malicious_inputs:
            result = self.validator.validate_string(malicious_input, "general")
            assert result["is_valid"] is False, f"Failed to detect SQL injection: {malicious_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_xss_attacks(self):
        """测试XSS攻击检测"""
        xss_inputs = [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src=x onerror=alert('XSS')>",
            "<iframe src='javascript:alert(\"XSS\")'></iframe>",
            "vbscript:msgbox('XSS')",
            "<object data='data:text/html,<script>alert(1)</script>'></object>",
            "<link rel=stylesheet href='javascript:alert(1)'>",
            "<meta http-equiv=refresh content='0;url=javascript:alert(1)'>"
        ]
        
        for xss_input in xss_inputs:
            result = self.validator.validate_string(xss_input, "general")
            assert result["is_valid"] is False, f"Failed to detect XSS: {xss_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_command_injection(self):
        """测试命令注入检测"""
        command_inputs = [
            "; ls -la",
            "| cat /etc/passwd",
            "&& rm -rf /",
            "$(whoami)",
            "`id`",
            "; curl malicious.com"
        ]
        
        for cmd_input in command_inputs:
            result = self.validator.validate_string(cmd_input, "general")
            assert result["is_valid"] is False, f"Failed to detect command injection: {cmd_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_path_traversal(self):
        """测试路径遍历攻击检测"""
        path_inputs = [
            "../../../etc/passwd",
            "..\\..\\..\\Windows\\System32",
            "/etc/passwd",
            "/proc/version",
            "C:\\Windows\\System32"
        ]
        
        for path_input in path_inputs:
            result = self.validator.validate_string(path_input, "general")
            assert result["is_valid"] is False, f"Failed to detect path traversal: {path_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_ldap_injection(self):
        """测试LDAP注入检测"""
        ldap_inputs = [
            "(|(cn=*))",
            "(& (cn=*)(userPassword=*))",
            "*)(&(cn=*"
        ]
        
        for ldap_input in ldap_inputs:
            result = self.validator.validate_string(ldap_input, "general")
            assert result["is_valid"] is False, f"Failed to detect LDAP injection: {ldap_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_nosql_injection(self):
        """测试NoSQL注入检测"""
        nosql_inputs = [
            "$where: function() { return true }",
            "$ne: null",
            "$gt: ''",
            "$regex: '^.*'"
        ]
        
        for nosql_input in nosql_inputs:
            result = self.validator.validate_string(nosql_input, "general")
            assert result["is_valid"] is False, f"Failed to detect NoSQL injection: {nosql_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_dangerous_functions(self):
        """测试危险函数检测"""
        dangerous_inputs = [
            "eval('alert(1)')",
            "exec('import os')",
            "system('ls')",
            "shell_exec('whoami')",
            "file_get_contents('/etc/passwd')",
            "include('/malicious/file.php')"
        ]
        
        for dangerous_input in dangerous_inputs:
            result = self.validator.validate_string(dangerous_input, "general")
            assert result["is_valid"] is False, f"Failed to detect dangerous function: {dangerous_input}"
            assert len(result["threats_found"]) > 0
    
    def test_validate_string_field_types(self):
        """测试字段类型验证"""
        # 测试用户名格式
        valid_username = "user123"
        result = self.validator.validate_string(valid_username, "username")
        assert result["is_valid"] is True
        
        invalid_username = "user@#$%"
        result = self.validator.validate_string(invalid_username, "username")
        assert result["is_valid"] is False
        
        # 测试邮箱格式
        valid_email = "test@example.com"
        result = self.validator.validate_string(valid_email, "email")
        assert result["is_valid"] is True
        
        invalid_email = "not-an-email"
        result = self.validator.validate_string(invalid_email, "email")
        assert result["is_valid"] is False
        
        # 测试密码格式
        valid_password = "MyPassword123!"
        result = self.validator.validate_string(valid_password, "password")
        assert result["is_valid"] is True
        
        # 测试中文姓名
        valid_name = "张三"
        result = self.validator.validate_string(valid_name, "name")
        assert result["is_valid"] is True
        
        # 测试聊天消息
        valid_message = "你好，我想问个数学问题。"
        result = self.validator.validate_string(valid_message, "message")
        assert result["is_valid"] is True
    
    def test_validate_string_length_limit(self):
        """测试字符串长度限制"""
        # 超长输入
        long_input = "A" * 10001
        result = self.validator.validate_string(long_input, "general")
        
        assert result["is_valid"] is False
        assert "输入长度超过限制" in result["threats_found"]
    
    def test_validate_string_non_string_input(self):
        """测试非字符串输入"""
        result = self.validator.validate_string(123, "general")
        
        assert result["is_valid"] is False
        assert "非字符串输入" in result["threats_found"]
    
    def test_validate_string_sanitization(self):
        """测试字符串消毒"""
        malicious_input = "<script>alert('XSS')</script>"
        result = self.validator.validate_string(malicious_input, "general")
        
        # 检查HTML实体编码
        sanitized = result["sanitized_value"]
        assert "&lt;script&gt;" in sanitized or "%3Cscript%3E" in sanitized
    
    def test_validate_dict(self):
        """测试字典验证"""
        test_data = {
            "username": "testuser",
            "email": "test@example.com",
            "message": "Hello world"
        }
        
        field_mapping = {
            "username": "username",
            "email": "email",
            "message": "message"
        }
        
        result = self.validator.validate_dict(test_data, field_mapping)
        
        assert result["is_valid"] is True
        assert len(result["field_results"]) == 3
        assert "sanitized_data" in result
    
    def test_validate_dict_with_malicious_data(self):
        """测试包含恶意数据的字典验证"""
        malicious_data = {
            "username": "admin'; DROP TABLE users; --",
            "email": "test@example.com",
            "message": "<script>alert('XSS')</script>"
        }
        
        field_mapping = {
            "username": "username",
            "email": "email",
            "message": "message"
        }
        
        result = self.validator.validate_dict(malicious_data, field_mapping)
        
        assert result["is_valid"] is False
        assert len(result["overall_threats"]) > 0
    
    def test_validate_dict_nested(self):
        """测试嵌套字典验证"""
        nested_data = {
            "user": {
                "name": "张三",
                "email": "zhangsan@example.com"
            },
            "preferences": {
                "subject": "数学"
            }
        }
        
        result = self.validator.validate_dict(nested_data)
        
        assert result["is_valid"] is True
        assert "sanitized_data" in result
        assert "user" in result["sanitized_data"]
        assert "preferences" in result["sanitized_data"]
    
    def test_validate_json_valid(self):
        """测试有效JSON验证"""
        valid_json = '{"username": "testuser", "email": "test@example.com"}'
        result = self.validator.validate_json(valid_json)
        
        assert result["is_valid"] is True
    
    def test_validate_json_invalid(self):
        """测试无效JSON验证"""
        invalid_json = '{"username": "testuser", "email": invalid}'
        result = self.validator.validate_json(invalid_json)
        
        assert result["is_valid"] is False
        assert "无效的JSON格式" in result["overall_threats"]
    
    def test_validate_json_malicious(self):
        """测试包含恶意代码的JSON验证"""
        malicious_json = '{"script": "<script>alert(1)</script>", "sql": "1 OR 1=1"}'
        result = self.validator.validate_json(malicious_json)
        
        assert result["is_valid"] is False
        assert len(result["overall_threats"]) > 0


class TestInputValidationMiddleware:
    """测试输入验证中间件"""
    
    @pytest.mark.asyncio
    async def test_middleware_skip_paths(self):
        """测试中间件跳过特定路径"""
        skip_paths = ["/health", "/docs", "/redoc", "/openapi.json", "/favicon.ico"]
        
        for path in skip_paths:
            # 创建模拟请求
            request = Mock(spec=Request)
            request.url.path = path
            request.method = "GET"
            
            # 创建模拟的call_next函数
            async def mock_call_next(req):
                return JSONResponse(content={"status": "ok"})
            
            # 调用中间件
            response = await input_validation_middleware(request, mock_call_next)
            
            # 验证请求被正常处理
            assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_middleware_valid_json_body(self):
        """测试中间件处理有效JSON请求体"""
        # 创建模拟请求
        request = Mock(spec=Request)
        request.url.path = "/api/v1/test"
        request.method = "POST"
        request.headers = {"content-type": "application/json"}
        
        valid_json = '{"username": "testuser", "message": "Hello"}'
        
        async def mock_body():
            return valid_json.encode('utf-8')
        
        request.body = mock_body
        
        async def mock_call_next(req):
            return JSONResponse(content={"status": "success"})
        
        # 调用中间件
        response = await input_validation_middleware(request, mock_call_next)
        
        # 验证请求被正常处理
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_middleware_malicious_json_body(self):
        """测试中间件阻止恶意JSON请求体"""
        # 创建模拟请求
        request = Mock(spec=Request)
        request.url.path = "/api/v1/test"
        request.method = "POST"
        request.headers = {"content-type": "application/json"}
        
        malicious_json = '{"script": "<script>alert(1)</script>", "sql": "DROP TABLE users"}'
        
        async def mock_body():
            return malicious_json.encode('utf-8')
        
        request.body = mock_body
        
        async def mock_call_next(req):
            return JSONResponse(content={"status": "success"})
        
        # 调用中间件
        response = await input_validation_middleware(request, mock_call_next)
        
        # 验证请求被阻止
        assert response.status_code == 400
        
        # 检查响应内容
        if hasattr(response, 'body'):
            body = response.body
            if isinstance(body, bytes):
                content = json.loads(body.decode('utf-8'))
                assert "输入数据包含不安全内容" in content["detail"]
                assert "INPUT_VALIDATION_FAILED" in content["code"]
    
    @pytest.mark.asyncio
    async def test_middleware_malicious_query_params(self):
        """测试中间件阻止恶意查询参数"""
        # 创建模拟请求
        request = Mock(spec=Request)
        request.url.path = "/api/v1/test"
        request.method = "GET"
        request.query_params = {"search": "<script>alert(1)</script>", "filter": "normal"}
        
        async def mock_call_next(req):
            return JSONResponse(content={"status": "success"})
        
        # 调用中间件
        response = await input_validation_middleware(request, mock_call_next)
        
        # 验证请求被阻止
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_middleware_exception_handling(self):
        """测试中间件异常处理"""
        # 创建会导致异常的模拟请求
        request = Mock(spec=Request)
        request.url.path = "/api/v1/test"
        request.method = "POST"
        request.headers = {"content-type": "application/json"}
        
        # 模拟body方法抛出异常
        async def mock_body_error():
            raise Exception("Body parsing error")
        
        request.body = mock_body_error
        
        async def mock_call_next(req):
            return JSONResponse(content={"status": "success"})
        
        # 调用中间件
        response = await input_validation_middleware(request, mock_call_next)
        
        # 验证中间件正常处理异常，不阻断请求
        assert response.status_code == 200


class TestValidateInputDecorator:
    """测试输入验证装饰器"""
    
    @pytest.mark.asyncio
    async def test_decorator_with_valid_data(self):
        """测试装饰器处理有效数据"""
        @validate_input(username='username', message='message')
        async def test_endpoint(request: Mock):
            return {"status": "success"}
        
        # 创建模拟请求
        request = Mock(spec=Request)
        request._json = {
            "username": "testuser",
            "message": "Hello world"
        }
        
        # 调用装饰器函数
        result = await test_endpoint(request)
        
        assert result["status"] == "success"
    
    @pytest.mark.asyncio
    async def test_decorator_with_invalid_data(self):
        """测试装饰器处理无效数据"""
        @validate_input(username='username', message='message')
        async def test_endpoint(request: Mock):
            return {"status": "success"}
        
        # 创建包含恶意数据的模拟请求
        request = Mock(spec=Request)
        request._json = {
            "username": "admin'; DROP TABLE users; --",
            "message": "<script>alert(1)</script>"
        }
        
        # 调用装饰器函数，应该抛出HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await test_endpoint(request)
        
        assert exc_info.value.status_code == 400
    
    @pytest.mark.asyncio
    async def test_decorator_without_request(self):
        """测试装饰器处理没有Request对象的情况"""
        @validate_input(username='username')
        async def test_endpoint(data: dict):
            return {"status": "success"}
        
        # 调用装饰器函数，没有Request对象
        result = await test_endpoint({"username": "test"})
        
        # 应该正常执行
        assert result["status"] == "success"


class TestUtilityFunctions:
    """测试工具函数"""
    
    def test_sanitize_filename(self):
        """测试文件名清理"""
        # 正常文件名
        clean_name = sanitize_filename("document.pdf")
        assert clean_name == "document.pdf"
        
        # 包含危险字符的文件名
        dangerous_name = "../../etc/passwd"
        clean_name = sanitize_filename(dangerous_name)
        assert ".." not in clean_name
        assert "/" not in clean_name
        
        # 包含特殊字符的文件名
        special_name = "file<name>with|special*chars"
        clean_name = sanitize_filename(special_name)
        assert "<" not in clean_name
        assert ">" not in clean_name
        assert "|" not in clean_name
        assert "*" not in clean_name
        
        # 超长文件名
        long_name = "a" * 300 + ".txt"
        clean_name = sanitize_filename(long_name)
        assert len(clean_name) <= 255
    
    def test_validate_file_upload_valid(self):
        """测试有效文件上传验证"""
        filename = "document.pdf"
        content = b"%PDF-1.4\n%content"
        
        result = validate_file_upload(filename, content)
        
        assert result["is_valid"] is True
        assert len(result["errors"]) == 0
    
    def test_validate_file_upload_invalid_filename(self):
        """测试无效文件名"""
        # 空文件名
        result = validate_file_upload("", b"content")
        assert result["is_valid"] is False
        assert "文件名无效" in result["errors"]
        
        # 过长文件名
        long_filename = "a" * 300 + ".txt"
        result = validate_file_upload(long_filename, b"content")
        assert result["is_valid"] is False
        assert "文件名无效" in result["errors"]
    
    def test_validate_file_upload_size_limit(self):
        """测试文件大小限制"""
        filename = "large_file.txt"
        large_content = b"a" * (11 * 1024 * 1024)  # 11MB
        
        result = validate_file_upload(filename, large_content, max_size=10*1024*1024)
        
        assert result["is_valid"] is False
        assert any("文件大小超过限制" in error for error in result["errors"])
    
    def test_validate_file_upload_extension(self):
        """测试文件扩展名验证"""
        filename = "malicious.exe"
        content = b"MZ\x90\x00"  # PE executable signature
        
        result = validate_file_upload(filename, content)
        
        assert result["is_valid"] is False
        assert "不支持的文件类型" in result["errors"]
    
    def test_validate_file_upload_dangerous_content(self):
        """测试危险文件内容检测"""
        dangerous_files = [
            ("script.exe", b"\x4D\x5A"),  # PE executable
            ("script.elf", b"\x7F\x45\x4C\x46"),  # ELF executable
            ("script.sh", b"#!/bin/sh"),  # Shell script
            ("script.bash", b"#!/bin/bash"),  # Bash script
            ("script.php", b"<?php"),  # PHP script
            ("script.js", b"<script"),  # JavaScript
        ]
        
        for filename, content in dangerous_files:
            # 添加允许的扩展名但保持危险内容
            safe_filename = filename.replace(".exe", ".txt").replace(".elf", ".txt").replace(".sh", ".txt").replace(".bash", ".txt").replace(".php", ".txt").replace(".js", ".txt")
            result = validate_file_upload(safe_filename, content)
            
            assert result["is_valid"] is False, f"Failed to detect dangerous content in {filename}"
            assert any("检测到可执行文件或脚本内容" in error for error in result["errors"])


class TestSecurityConfigValidation:
    """测试安全配置验证"""
    
    def test_validate_security_config(self):
        """测试安全配置验证函数"""
        # 这个函数主要是打印信息，我们测试它能正常运行
        try:
            validate_security_config()
            success = True
        except Exception:
            success = False
        
        assert success is True


class TestGlobalValidator:
    """测试全局验证器实例"""
    
    def test_global_validator_instance(self):
        """测试全局验证器实例"""
        from input_validation import validator
        
        assert isinstance(validator, InputValidator)
        assert len(validator.compiled_dangerous_patterns) > 0
        assert len(validator.compiled_suspicious_patterns) > 0
    
    def test_global_validator_functionality(self):
        """测试全局验证器功能"""
        from input_validation import validator
        
        # 测试安全输入
        result = validator.validate_string("Hello World", "general")
        assert result["is_valid"] is True
        
        # 测试危险输入
        result = validator.validate_string("<script>alert(1)</script>", "general")
        assert result["is_valid"] is False


if __name__ == "__main__":
    pytest.main([__file__])