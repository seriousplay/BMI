"""
北冥智学 - 安全演示服务器集成测试
Integration Tests for Secure Demo Server
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
from fastapi import status
import time

# Import the secure server components
from secure_demo_server import app
from auth_security import SecurityManager, get_password_hash
from cache_manager import cache_manager, clear_cache
from input_validation import validator
from i18n_messages import set_language, get_message


class TestSecureServerAuthentication:
    """测试安全服务器认证功能"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()  # 清空缓存
        set_language("zh")  # 设置中文语言
    
    def test_health_check_endpoint(self):
        """测试健康检查端点"""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert "security_features" in data
    
    def test_register_new_user(self):
        """测试用户注册"""
        user_data = {
            "username": "testuser123",
            "email": "test@example.com",
            "password": "SecurePassword123!",
            "role": "student"
        }
        
        response = self.client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert data["role"] == user_data["role"]
        assert "user_id" in data
        assert "password" not in data  # 密码不应该返回
    
    def test_register_duplicate_user(self):
        """测试重复用户注册"""
        user_data = {
            "username": "duplicate_user",
            "email": "duplicate@example.com",
            "password": "SecurePassword123!",
            "role": "student"
        }
        
        # 第一次注册
        response1 = self.client.post("/api/v1/auth/register", json=user_data)
        assert response1.status_code == 201
        
        # 第二次注册相同用户
        response2 = self.client.post("/api/v1/auth/register", json=user_data)
        assert response2.status_code == 400
        
        data = response2.json()
        assert "已存在" in data["detail"] or "already exists" in data["detail"]
    
    def test_register_invalid_data(self):
        """测试无效数据注册"""
        invalid_users = [
            # 用户名太短
            {"username": "ab", "email": "test@example.com", "password": "SecurePassword123!", "role": "student"},
            # 无效邮箱
            {"username": "testuser", "email": "invalid-email", "password": "SecurePassword123!", "role": "student"},
            # 密码太弱
            {"username": "testuser", "email": "test@example.com", "password": "weak", "role": "student"},
            # 无效角色
            {"username": "testuser", "email": "test@example.com", "password": "SecurePassword123!", "role": "invalid_role"}
        ]
        
        for invalid_user in invalid_users:
            response = self.client.post("/api/v1/auth/register", json=invalid_user)
            assert response.status_code == 400, f"Should reject invalid user: {invalid_user}"
    
    def test_login_valid_credentials(self):
        """测试有效凭据登录"""
        # 先注册用户
        user_data = {
            "username": "logintest",
            "email": "logintest@example.com",
            "password": "LoginPassword123!",
            "role": "student"
        }
        self.client.post("/api/v1/auth/register", json=user_data)
        
        # 登录
        login_data = {
            "username": "logintest",
            "password": "LoginPassword123!"
        }
        response = self.client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert "user_info" in data
    
    def test_login_invalid_credentials(self):
        """测试无效凭据登录"""
        # 先注册用户
        user_data = {
            "username": "logintest2",
            "email": "logintest2@example.com",
            "password": "LoginPassword123!",
            "role": "student"
        }
        self.client.post("/api/v1/auth/register", json=user_data)
        
        # 使用错误密码登录
        login_data = {
            "username": "logintest2",
            "password": "WrongPassword123!"
        }
        response = self.client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        data = response.json()
        assert "用户名或密码错误" in data["detail"] or "Invalid credentials" in data["detail"]
    
    def test_login_nonexistent_user(self):
        """测试不存在的用户登录"""
        login_data = {
            "username": "nonexistent",
            "password": "Password123!"
        }
        response = self.client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
    
    def test_access_protected_endpoint_with_token(self):
        """测试使用令牌访问受保护端点"""
        # 注册并登录用户
        user_data = {
            "username": "protectedtest",
            "email": "protectedtest@example.com",
            "password": "ProtectedPassword123!",
            "role": "student"
        }
        self.client.post("/api/v1/auth/register", json=user_data)
        
        login_data = {
            "username": "protectedtest",
            "password": "ProtectedPassword123!"
        }
        login_response = self.client.post("/api/v1/auth/login", json=login_data)
        token = login_response.json()["access_token"]
        
        # 访问受保护端点
        headers = {"Authorization": f"Bearer {token}"}
        response = self.client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "protectedtest"
        assert data["role"] == "student"
    
    def test_access_protected_endpoint_without_token(self):
        """测试不使用令牌访问受保护端点"""
        response = self.client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
        data = response.json()
        assert "需要登录" in data["detail"] or "authentication required" in data["detail"].lower()
    
    def test_access_protected_endpoint_with_invalid_token(self):
        """测试使用无效令牌访问受保护端点"""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = self.client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401


class TestSecureServerInputValidation:
    """测试安全服务器输入验证"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()
    
    def test_input_validation_middleware_blocks_xss(self):
        """测试输入验证中间件阻止XSS攻击"""
        malicious_data = {
            "username": "<script>alert('XSS')</script>",
            "email": "test@example.com",
            "password": "Password123!",
            "role": "student"
        }
        
        response = self.client.post("/api/v1/auth/register", json=malicious_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "不安全内容" in data["detail"] or "unsafe content" in data["detail"].lower()
    
    def test_input_validation_middleware_blocks_sql_injection(self):
        """测试输入验证中间件阻止SQL注入"""
        malicious_data = {
            "username": "admin'; DROP TABLE users; --",
            "email": "test@example.com",
            "password": "Password123!",
            "role": "student"
        }
        
        response = self.client.post("/api/v1/auth/register", json=malicious_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "不安全内容" in data["detail"] or "unsafe content" in data["detail"].lower()
    
    def test_input_validation_query_parameters(self):
        """测试查询参数输入验证"""
        # 使用恶意查询参数
        response = self.client.get("/api/v1/recommendations?search=<script>alert('XSS')</script>")
        
        assert response.status_code == 400
        data = response.json()
        assert "查询参数" in data["detail"] or "query parameter" in data["detail"].lower()
    
    def test_safe_input_passes_validation(self):
        """测试安全输入通过验证"""
        safe_data = {
            "username": "safeuser123",
            "email": "safe@example.com",
            "password": "SafePassword123!",
            "role": "student"
        }
        
        response = self.client.post("/api/v1/auth/register", json=safe_data)
        
        assert response.status_code == 201


class TestSecureServerCaching:
    """测试安全服务器缓存功能"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()
        self.token = self._get_auth_token()
    
    def _get_auth_token(self):
        """获取认证令牌的辅助方法"""
        # 注册并登录用户
        user_data = {
            "username": "cachetest",
            "email": "cachetest@example.com", 
            "password": "CachePassword123!",
            "role": "student"
        }
        self.client.post("/api/v1/auth/register", json=user_data)
        
        login_data = {
            "username": "cachetest",
            "password": "CachePassword123!"
        }
        login_response = self.client.post("/api/v1/auth/login", json=login_data)
        return login_response.json()["access_token"]
    
    def test_api_response_caching(self):
        """测试API响应缓存"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        # 第一次请求（应该缓存）
        response1 = self.client.get("/api/v1/recommendations", headers=headers)
        assert response1.status_code == 200
        
        # 第二次请求（应该从缓存返回）
        response2 = self.client.get("/api/v1/recommendations", headers=headers)
        assert response2.status_code == 200
        
        # 响应应该一致（表示缓存工作）
        assert response1.json() == response2.json()
    
    def test_cache_stats_endpoint(self):
        """测试缓存统计端点"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        # 先发送一些请求以产生缓存数据
        self.client.get("/api/v1/recommendations", headers=headers)
        self.client.get("/api/v1/learning/dashboard", headers=headers)
        
        # 获取缓存统计
        response = self.client.get("/api/v1/system/cache-stats", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "memory_cache" in data
        assert "hit_rate" in data
        assert "total_hits" in data
        assert "total_sets" in data
    
    def test_cache_performance_endpoint(self):
        """测试缓存性能端点"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = self.client.get("/api/v1/system/cache-performance", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "cache_efficiency" in data
        assert "average_response_time" in data
        assert "cache_hit_ratio" in data
        assert "recommendations" in data


class TestSecureServerAPIEndpoints:
    """测试安全服务器API端点"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()
        self.token = self._get_auth_token()
    
    def _get_auth_token(self):
        """获取认证令牌的辅助方法"""
        user_data = {
            "username": "apitest",
            "email": "apitest@example.com",
            "password": "ApiPassword123!",
            "role": "student"
        }
        self.client.post("/api/v1/auth/register", json=user_data)
        
        login_data = {
            "username": "apitest",
            "password": "ApiPassword123!"
        }
        login_response = self.client.post("/api/v1/auth/login", json=login_data)
        return login_response.json()["access_token"]
    
    def test_recommendations_endpoint(self):
        """测试推荐端点"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = self.client.get("/api/v1/recommendations", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            recommendation = data[0]
            assert "id" in recommendation
            assert "title" in recommendation
            assert "description" in recommendation
    
    def test_recommendations_with_limit(self):
        """测试带限制的推荐端点"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = self.client.get("/api/v1/recommendations?limit=3", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 3
    
    def test_learning_dashboard_endpoint(self):
        """测试学习仪表板端点"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = self.client.get("/api/v1/learning/dashboard", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "progress" in data
        assert "recent_activities" in data
        assert "achievements" in data
    
    def test_agents_chat_endpoint(self):
        """测试AI对话端点"""
        headers = {"Authorization": f"Bearer {self.token}"}
        chat_data = {
            "message": "帮我解答一道数学题",
            "subject": "数学"
        }
        
        response = self.client.post("/api/v1/agents/chat", json=chat_data, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "agent_type" in data
        assert "confidence" in data
        assert isinstance(data["confidence"], (int, float))
        assert 0 <= data["confidence"] <= 1


class TestSecureServerSecurity:
    """测试安全服务器安全功能"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()
    
    def test_security_headers(self):
        """测试安全头"""
        response = self.client.get("/health")
        
        # 检查重要的安全头
        expected_headers = [
            "x-content-type-options",
            "x-frame-options", 
            "x-xss-protection",
            "strict-transport-security",
            "content-security-policy"
        ]
        
        for header in expected_headers:
            assert header in response.headers, f"Security header {header} is missing"
    
    def test_cors_headers(self):
        """测试CORS头"""
        # 模拟跨域预检请求
        headers = {
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type"
        }
        
        response = self.client.options("/api/v1/auth/login", headers=headers)
        
        assert "access-control-allow-origin" in response.headers
        assert "access-control-allow-methods" in response.headers
    
    def test_rate_limiting_protection(self):
        """测试速率限制保护（模拟测试）"""
        # 注意：这里只是测试端点存在，实际的速率限制测试需要更复杂的设置
        headers = {"Authorization": f"Bearer fake_token"}
        
        # 快速发送多个请求
        responses = []
        for i in range(10):
            response = self.client.get("/api/v1/recommendations", headers=headers)
            responses.append(response.status_code)
        
        # 至少应该有一些请求返回401（因为token无效）
        assert any(code == 401 for code in responses)
    
    def test_file_upload_security(self):
        """测试文件上传安全性"""
        # 测试上传恶意文件
        malicious_file_content = b"#!/bin/bash\nrm -rf /"
        files = {"file": ("malicious.sh", malicious_file_content, "text/plain")}
        
        response = self.client.post("/api/v1/upload", files=files)
        
        # 应该被阻止或返回错误
        assert response.status_code in [400, 403, 415, 422]


class TestSecureServerInternationalization:
    """测试安全服务器国际化功能"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()
    
    def test_chinese_language_responses(self):
        """测试中文语言响应"""
        set_language("zh")
        
        # 测试无效登录的中文错误消息
        login_data = {
            "username": "nonexistent",
            "password": "wrong"
        }
        response = self.client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        data = response.json()
        # 应该包含中文错误消息
        assert any(ord(char) > 127 for char in data["detail"])  # 包含中文字符
    
    def test_english_language_responses(self):
        """测试英文语言响应"""
        set_language("en")
        
        # 测试无效登录的英文错误消息
        login_data = {
            "username": "nonexistent", 
            "password": "wrong"
        }
        response = self.client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        data = response.json()
        # 应该是英文消息（主要由ASCII字符组成）
        assert data["detail"].isascii()
    
    def test_language_switching(self):
        """测试语言切换"""
        # 测试中文
        set_language("zh")
        message_zh = get_message("auth", "login_failed")
        assert "用户名或密码错误" in message_zh
        
        # 测试英文
        set_language("en") 
        message_en = get_message("auth", "login_failed")
        assert "Invalid credentials" in message_en


class TestSecureServerErrorHandling:
    """测试安全服务器错误处理"""
    
    def setup_method(self):
        """设置测试环境"""
        self.client = TestClient(app)
        clear_cache()
    
    def test_404_error_handling(self):
        """测试404错误处理"""
        response = self.client.get("/api/v1/nonexistent")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
    
    def test_405_method_not_allowed(self):
        """测试405方法不允许"""
        # GET请求到只允许POST的端点
        response = self.client.get("/api/v1/auth/login")
        
        assert response.status_code == 405
        data = response.json()
        assert "detail" in data
    
    def test_422_validation_error(self):
        """测试422验证错误"""
        # 发送格式错误的JSON
        invalid_data = {"incomplete": "data"}
        response = self.client.post("/api/v1/auth/register", json=invalid_data)
        
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data
    
    def test_500_server_error_handling(self):
        """测试500服务器错误处理"""
        # 这个测试比较难模拟，主要测试错误处理结构存在
        with patch('secure_demo_server.get_current_user') as mock_get_user:
            mock_get_user.side_effect = Exception("Simulated server error")
            
            token = "fake_token"
            headers = {"Authorization": f"Bearer {token}"}
            response = self.client.get("/api/v1/auth/me", headers=headers)
            
            # 应该返回某种错误状态
            assert response.status_code >= 400


if __name__ == "__main__":
    pytest.main([__file__, "-v"])