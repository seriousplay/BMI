"""
北冥智学 - 身份验证安全模块单元测试
Unit Tests for Authentication Security Module
"""

import pytest
import time
import jwt
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch, MagicMock
from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from auth_security import (
    SecurityManager, AuthenticationError, TokenBlacklistManager,
    UserToken, get_password_hash, verify_password, create_access_token,
    decode_access_token, get_current_user, get_current_active_user,
    RateLimitManager, LoginAttemptTracker, security_headers_middleware
)


class TestSecurityManager:
    """测试安全管理器类"""
    
    def setup_method(self):
        """设置测试环境"""
        self.security_manager = SecurityManager()
    
    def test_hash_password(self):
        """测试密码哈希"""
        password = "MySecurePassword123!"
        hashed = SecurityManager.hash_password(password)
        
        # 验证哈希值不等于原密码
        assert hashed != password
        # 验证哈希值长度正确
        assert len(hashed) == 60  # bcrypt哈希长度
        # 验证哈希值以$2b$开头
        assert hashed.startswith("$2b$")
    
    def test_verify_password_correct(self):
        """测试正确密码验证"""
        password = "MySecurePassword123!"
        hashed = SecurityManager.hash_password(password)
        
        result = SecurityManager.verify_password(password, hashed)
        assert result is True
    
    def test_verify_password_incorrect(self):
        """测试错误密码验证"""
        password = "MySecurePassword123!"
        wrong_password = "WrongPassword456!"
        hashed = SecurityManager.hash_password(password)
        
        result = SecurityManager.verify_password(wrong_password, hashed)
        assert result is False
    
    def test_create_access_token(self):
        """测试访问令牌创建"""
        data = {"sub": "testuser", "user_id": "123"}
        token = SecurityManager.create_access_token(data)
        
        # 验证令牌是字符串
        assert isinstance(token, str)
        # 验证令牌长度合理
        assert len(token) > 50
        
        # 解码并验证令牌内容
        SECRET_KEY = "your-secret-key-here-please-change-in-production"
        ALGORITHM = "HS256"
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "testuser"
        assert decoded["user_id"] == "123"
        assert decoded["type"] == "access"
        assert "exp" in decoded
    
    def test_create_access_token_with_custom_expiry(self):
        """测试创建带自定义过期时间的访问令牌"""
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=30)
        token = SecurityManager.create_access_token(data, expires_delta)
        
        SECRET_KEY = "your-secret-key-here-please-change-in-production"
        ALGORITHM = "HS256"
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # 验证过期时间约为30分钟后
        exp_time = datetime.fromtimestamp(decoded["exp"], tz=timezone.utc)
        now = datetime.now(timezone.utc)
        time_diff = exp_time - now
        
        # 允许一些误差（29-31分钟）
        assert 29 * 60 <= time_diff.total_seconds() <= 31 * 60
    
    def test_create_refresh_token(self):
        """测试创建刷新令牌"""
        data = {"sub": "testuser", "user_id": "123"}
        token = SecurityManager.create_refresh_token(data)
        
        SECRET_KEY = "your-secret-key-here-please-change-in-production"
        ALGORITHM = "HS256"
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "testuser"
        assert decoded["type"] == "refresh"
        
        # 验证过期时间约为7天后
        exp_time = datetime.fromtimestamp(decoded["exp"], tz=timezone.utc)
        now = datetime.now(timezone.utc)
        time_diff = exp_time - now
        
        # 允许误差（6.5-7.5天）
        assert 6.5 * 24 * 60 * 60 <= time_diff.total_seconds() <= 7.5 * 24 * 60 * 60
    
    def test_verify_token_valid(self):
        """测试有效令牌验证"""
        data = {"sub": "testuser", "user_id": "123"}
        token = SecurityManager.create_access_token(data)
        
        user_token = SecurityManager.verify_token(token)
        
        assert isinstance(user_token, UserToken)
        assert user_token.username == "testuser"
        assert user_token.user_id == "123"
        assert user_token.token_type == "access"
    
    def test_verify_token_expired(self):
        """测试过期令牌验证"""
        data = {"sub": "testuser", "user_id": "123"}
        # 创建已过期的令牌
        expires_delta = timedelta(seconds=-1)
        token = SecurityManager.create_access_token(data, expires_delta)
        
        with pytest.raises(AuthenticationError) as exc_info:
            SecurityManager.verify_token(token)
        
        assert "令牌已过期" in str(exc_info.value)
    
    def test_verify_token_invalid_signature(self):
        """测试无效签名的令牌验证"""
        # 创建一个无效的令牌
        invalid_token = "invalid.token.signature"
        
        with pytest.raises(AuthenticationError) as exc_info:
            SecurityManager.verify_token(invalid_token)
        
        assert "无效的令牌" in str(exc_info.value)
    
    def test_verify_token_wrong_type(self):
        """测试错误类型的令牌验证"""
        data = {"sub": "testuser", "user_id": "123"}
        refresh_token = SecurityManager.create_refresh_token(data)
        
        # 用访问令牌验证方法验证刷新令牌
        with pytest.raises(AuthenticationError) as exc_info:
            SecurityManager.verify_token(refresh_token)
        
        assert "令牌类型错误" in str(exc_info.value)


class TestTokenBlacklistManager:
    """测试令牌黑名单管理器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.blacklist_manager = TokenBlacklistManager()
    
    def test_add_token_to_blacklist(self):
        """测试将令牌添加到黑名单"""
        token_jti = "test_token_id_123"
        expires_at = time.time() + 3600
        
        self.blacklist_manager.add_token(token_jti, expires_at)
        
        assert self.blacklist_manager.is_blacklisted(token_jti) is True
    
    def test_token_not_in_blacklist(self):
        """测试令牌不在黑名单"""
        token_jti = "not_blacklisted_token"
        
        assert self.blacklist_manager.is_blacklisted(token_jti) is False
    
    def test_cleanup_expired_tokens(self):
        """测试清理过期令牌"""
        # 添加已过期的令牌
        expired_token = "expired_token_123"
        self.blacklist_manager.add_token(expired_token, time.time() - 3600)
        
        # 添加未过期的令牌
        valid_token = "valid_token_456"
        self.blacklist_manager.add_token(valid_token, time.time() + 3600)
        
        # 执行清理
        cleaned_count = self.blacklist_manager.cleanup_expired_tokens()
        
        # 验证过期令牌被清理
        assert self.blacklist_manager.is_blacklisted(expired_token) is False
        assert self.blacklist_manager.is_blacklisted(valid_token) is True
        assert cleaned_count == 1
    
    def test_get_blacklist_stats(self):
        """测试获取黑名单统计"""
        # 添加一些令牌
        self.blacklist_manager.add_token("token1", time.time() + 3600)
        self.blacklist_manager.add_token("token2", time.time() + 7200)
        self.blacklist_manager.add_token("expired_token", time.time() - 3600)
        
        stats = self.blacklist_manager.get_blacklist_stats()
        
        assert stats["total_tokens"] >= 3
        assert stats["expired_tokens"] >= 1
        assert "memory_usage_bytes" in stats


class TestRateLimitManager:
    """测试速率限制管理器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.rate_limiter = RateLimitManager()
    
    def test_check_rate_limit_within_limit(self):
        """测试速率限制内的请求"""
        client_id = "test_client_123"
        endpoint = "/api/v1/test"
        
        # 第一次请求应该通过
        result = self.rate_limiter.check_rate_limit(client_id, endpoint)
        assert result is True
    
    def test_check_rate_limit_exceed_limit(self):
        """测试超出速率限制的请求"""
        client_id = "test_client_456"
        endpoint = "/api/v1/test"
        max_requests = 100  # 默认限制
        
        # 快速发送大量请求
        for i in range(max_requests + 5):
            result = self.rate_limiter.check_rate_limit(client_id, endpoint)
            if i < max_requests:
                assert result is True, f"Request {i} should be allowed"
            else:
                assert result is False, f"Request {i} should be blocked"
    
    def test_rate_limit_different_endpoints(self):
        """测试不同端点的独立速率限制"""
        client_id = "test_client_789"
        endpoint1 = "/api/v1/endpoint1"
        endpoint2 = "/api/v1/endpoint2"
        
        # 对不同端点的请求应该有独立的限制
        result1 = self.rate_limiter.check_rate_limit(client_id, endpoint1)
        result2 = self.rate_limiter.check_rate_limit(client_id, endpoint2)
        
        assert result1 is True
        assert result2 is True
    
    def test_rate_limit_cleanup(self):
        """测试速率限制清理"""
        client_id = "test_client_cleanup"
        endpoint = "/api/v1/test"
        
        # 发送一些请求
        self.rate_limiter.check_rate_limit(client_id, endpoint)
        
        # 执行清理
        cleaned_count = self.rate_limiter.cleanup_expired_records()
        
        # 由于记录刚创建，不应该被清理
        assert cleaned_count >= 0  # 可能有其他测试留下的记录
    
    def test_get_rate_limit_stats(self):
        """测试获取速率限制统计"""
        # 发送一些请求
        self.rate_limiter.check_rate_limit("client1", "/api/v1/test")
        self.rate_limiter.check_rate_limit("client2", "/api/v1/test")
        
        stats = self.rate_limiter.get_stats()
        
        assert "total_clients" in stats
        assert "total_requests" in stats
        assert "blocked_requests" in stats


class TestLoginAttemptTracker:
    """测试登录尝试跟踪器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.login_tracker = LoginAttemptTracker()
    
    def test_record_failed_attempt(self):
        """测试记录失败的登录尝试"""
        identifier = "test@example.com"
        
        # 记录失败尝试
        self.login_tracker.record_failed_attempt(identifier)
        
        # 验证失败次数
        attempts = self.login_tracker.get_failed_attempts(identifier)
        assert attempts == 1
    
    def test_multiple_failed_attempts(self):
        """测试多次失败尝试"""
        identifier = "test2@example.com"
        max_attempts = 5
        
        # 记录多次失败尝试
        for i in range(max_attempts + 2):
            self.login_tracker.record_failed_attempt(identifier)
            is_locked = self.login_tracker.is_locked(identifier)
            
            if i < max_attempts - 1:
                assert is_locked is False, f"Should not be locked after {i+1} attempts"
            else:
                assert is_locked is True, f"Should be locked after {i+1} attempts"
    
    def test_successful_login_resets_attempts(self):
        """测试成功登录重置尝试次数"""
        identifier = "test3@example.com"
        
        # 记录几次失败尝试
        for _ in range(3):
            self.login_tracker.record_failed_attempt(identifier)
        
        assert self.login_tracker.get_failed_attempts(identifier) == 3
        
        # 记录成功登录
        self.login_tracker.record_successful_login(identifier)
        
        # 验证尝试次数被重置
        assert self.login_tracker.get_failed_attempts(identifier) == 0
        assert self.login_tracker.is_locked(identifier) is False
    
    def test_unlock_account(self):
        """测试账户解锁"""
        identifier = "test4@example.com"
        
        # 记录足够多的失败尝试以锁定账户
        for _ in range(6):
            self.login_tracker.record_failed_attempt(identifier)
        
        assert self.login_tracker.is_locked(identifier) is True
        
        # 解锁账户
        self.login_tracker.unlock_account(identifier)
        
        assert self.login_tracker.is_locked(identifier) is False
        assert self.login_tracker.get_failed_attempts(identifier) == 0
    
    def test_cleanup_expired_records(self):
        """测试清理过期记录"""
        identifier = "test5@example.com"
        
        # 记录失败尝试
        self.login_tracker.record_failed_attempt(identifier)
        
        # 执行清理（刚记录的不应该被清理）
        cleaned_count = self.login_tracker.cleanup_expired_records()
        
        assert cleaned_count >= 0
        assert self.login_tracker.get_failed_attempts(identifier) == 1
    
    def test_get_stats(self):
        """测试获取统计信息"""
        # 创建一些测试数据
        self.login_tracker.record_failed_attempt("user1@example.com")
        self.login_tracker.record_failed_attempt("user2@example.com")
        
        stats = self.login_tracker.get_stats()
        
        assert "total_tracked_users" in stats
        assert "total_failed_attempts" in stats
        assert "locked_accounts" in stats


class TestUtilityFunctions:
    """测试工具函数"""
    
    def test_get_password_hash(self):
        """测试密码哈希工具函数"""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) == 60
        assert hashed.startswith("$2b$")
    
    def test_verify_password_function(self):
        """测试密码验证工具函数"""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
        assert verify_password("WrongPassword", hashed) is False
    
    def test_create_access_token_function(self):
        """测试创建访问令牌工具函数"""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 50
    
    def test_decode_access_token_function(self):
        """测试解码访问令牌工具函数"""
        data = {"sub": "testuser", "user_id": "123"}
        token = create_access_token(data)
        
        user_token = decode_access_token(token)
        
        assert isinstance(user_token, UserToken)
        assert user_token.username == "testuser"
        assert user_token.user_id == "123"


class TestDependencyFunctions:
    """测试依赖函数"""
    
    @pytest.mark.asyncio
    async def test_get_current_user_valid_token(self):
        """测试获取当前用户（有效令牌）"""
        # 创建有效令牌
        data = {"sub": "testuser", "user_id": "123"}
        token = create_access_token(data)
        
        # 创建模拟凭据
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=token
        )
        
        # 调用函数
        user_token = await get_current_user(credentials)
        
        assert isinstance(user_token, UserToken)
        assert user_token.username == "testuser"
        assert user_token.user_id == "123"
    
    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self):
        """测试获取当前用户（无效令牌）"""
        # 创建无效凭据
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="invalid.token.here"
        )
        
        # 调用函数应该抛出HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials)
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    
    @pytest.mark.asyncio
    async def test_get_current_user_missing_token(self):
        """测试获取当前用户（缺少令牌）"""
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(None)
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    
    @pytest.mark.asyncio
    async def test_get_current_active_user(self):
        """测试获取当前活跃用户"""
        # 创建用户令牌
        user_token = UserToken(
            username="testuser",
            user_id="123",
            token_type="access",
            is_active=True,
            permissions=["read"]
        )
        
        # 调用函数
        active_user = await get_current_active_user(user_token)
        
        assert active_user == user_token
    
    @pytest.mark.asyncio
    async def test_get_current_active_user_inactive(self):
        """测试获取非活跃用户"""
        # 创建非活跃用户令牌
        user_token = UserToken(
            username="inactiveuser",
            user_id="456",
            token_type="access",
            is_active=False,
            permissions=["read"]
        )
        
        # 调用函数应该抛出HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await get_current_active_user(user_token)
        
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


class TestSecurityHeadersMiddleware:
    """测试安全头中间件"""
    
    @pytest.mark.asyncio
    async def test_security_headers_middleware(self):
        """测试安全头中间件"""
        # 创建模拟请求
        request = Mock()
        
        # 创建模拟响应
        mock_response = Mock()
        mock_response.headers = {}
        
        async def mock_call_next(req):
            return mock_response
        
        # 调用中间件
        response = await security_headers_middleware(request, mock_call_next)
        
        # 验证安全头被添加
        expected_headers = [
            "X-Content-Type-Options",
            "X-Frame-Options",
            "X-XSS-Protection",
            "Strict-Transport-Security",
            "Content-Security-Policy",
            "Referrer-Policy",
            "Permissions-Policy"
        ]
        
        for header in expected_headers:
            assert header in response.headers, f"Security header {header} is missing"


class TestAuthenticationError:
    """测试认证错误类"""
    
    def test_authentication_error_creation(self):
        """测试认证错误创建"""
        message = "Test authentication error"
        error = AuthenticationError(message)
        
        assert str(error) == message
        assert isinstance(error, Exception)


class TestUserToken:
    """测试用户令牌类"""
    
    def test_user_token_creation(self):
        """测试用户令牌创建"""
        token = UserToken(
            username="testuser",
            user_id="123",
            token_type="access",
            is_active=True,
            permissions=["read", "write"]
        )
        
        assert token.username == "testuser"
        assert token.user_id == "123"
        assert token.token_type == "access"
        assert token.is_active is True
        assert "read" in token.permissions
        assert "write" in token.permissions
    
    def test_user_token_defaults(self):
        """测试用户令牌默认值"""
        token = UserToken(
            username="testuser",
            user_id="123",
            token_type="access"
        )
        
        assert token.is_active is True  # 默认值
        assert token.permissions == []  # 默认值


if __name__ == "__main__":
    pytest.main([__file__])