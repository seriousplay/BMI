"""
认证系统单元测试
User Authentication Unit Tests
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_password, get_password_hash, create_access_token, verify_token
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository


class TestPasswordOperations:
    """密码操作测试"""
    
    def test_password_hash_and_verify(self):
        """测试密码哈希和验证"""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert verify_password(password, hashed)
        assert not verify_password("wrongpassword", hashed)
    
    def test_password_hash_different_every_time(self):
        """测试相同密码每次哈希结果不同"""
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        assert hash1 != hash2
        assert verify_password(password, hash1)
        assert verify_password(password, hash2)


class TestTokenOperations:
    """令牌操作测试"""
    
    def test_create_and_verify_token(self):
        """测试令牌创建和验证"""
        data = {"sub": "testuser"}
        token = create_access_token(data=data)
        
        assert token is not None
        payload = verify_token(token)
        assert payload["sub"] == "testuser"
    
    def test_invalid_token(self):
        """测试无效令牌"""
        payload = verify_token("invalid.token.here")
        assert payload is None
    
    def test_expired_token(self):
        """测试过期令牌"""
        from datetime import timedelta
        
        data = {"sub": "testuser"}
        token = create_access_token(data=data, expires_delta=timedelta(seconds=-1))
        
        payload = verify_token(token)
        assert payload is None


@pytest.mark.asyncio
class TestUserRepository:
    """用户仓库测试"""
    
    async def test_create_user(self, async_session: AsyncSession):
        """测试创建用户"""
        repo = UserRepository(async_session)
        
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "hashed_password": get_password_hash("password"),
            "real_name": "测试用户",
            "role": UserRole.STUDENT
        }
        
        user = await repo.create(user_data)
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.role == UserRole.STUDENT
    
    async def test_get_user_by_username(self, async_session: AsyncSession):
        """测试根据用户名获取用户"""
        repo = UserRepository(async_session)
        
        # 创建用户
        user_data = {
            "username": "testuser",
            "email": "test@example.com", 
            "hashed_password": get_password_hash("password"),
            "real_name": "测试用户",
            "role": UserRole.STUDENT
        }
        created_user = await repo.create(user_data)
        
        # 查询用户
        found_user = await repo.get_by_username("testuser")
        assert found_user is not None
        assert found_user.id == created_user.id
        assert found_user.username == "testuser"
        
        # 查询不存在的用户
        not_found = await repo.get_by_username("nonexistent")
        assert not_found is None
    
    async def test_get_user_by_email(self, async_session: AsyncSession):
        """测试根据邮箱获取用户"""
        repo = UserRepository(async_session)
        
        # 创建用户
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "hashed_password": get_password_hash("password"),
            "real_name": "测试用户", 
            "role": UserRole.STUDENT
        }
        created_user = await repo.create(user_data)
        
        # 查询用户
        found_user = await repo.get_by_email("test@example.com")
        assert found_user is not None
        assert found_user.id == created_user.id
        assert found_user.email == "test@example.com"
    
    async def test_authenticate_user(self, async_session: AsyncSession):
        """测试用户认证"""
        repo = UserRepository(async_session)
        
        # 创建用户
        password = "testpassword123"
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "hashed_password": get_password_hash(password),
            "real_name": "测试用户",
            "role": UserRole.STUDENT
        }
        await repo.create(user_data)
        
        # 正确认证
        auth_user = await repo.authenticate_user("testuser", password)
        assert auth_user is not None
        assert auth_user.username == "testuser"
        
        # 错误密码
        auth_fail = await repo.authenticate_user("testuser", "wrongpassword")
        assert auth_fail is None
        
        # 不存在的用户
        auth_fail2 = await repo.authenticate_user("nonexistent", password)
        assert auth_fail2 is None
    
    async def test_update_user(self, async_session: AsyncSession):
        """测试更新用户"""
        repo = UserRepository(async_session)
        
        # 创建用户
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "hashed_password": get_password_hash("password"),
            "real_name": "测试用户",
            "role": UserRole.STUDENT
        }
        user = await repo.create(user_data)
        
        # 更新用户
        update_data = {
            "real_name": "更新的用户",
            "phone": "13800138000"
        }
        updated_user = await repo.update(user.id, update_data)
        
        assert updated_user is not None
        assert updated_user.real_name == "更新的用户"
        assert updated_user.phone == "13800138000"
        assert updated_user.username == "testuser"  # 未更新的字段保持不变


class TestAuthAPI:
    """认证API测试"""
    
    def test_register_user(self, client: TestClient):
        """测试用户注册"""
        register_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123",
            "real_name": "新用户"
        }
        
        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert "id" in data
    
    def test_register_duplicate_username(self, client: TestClient, test_user):
        """测试重复用户名注册"""
        register_data = {
            "username": test_user.username,
            "email": "different@example.com",
            "password": "password123",
            "real_name": "重复用户"
        }
        
        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 400
        assert "用户名已存在" in response.json()["detail"]
    
    def test_register_duplicate_email(self, client: TestClient, test_user):
        """测试重复邮箱注册"""
        register_data = {
            "username": "differentuser",
            "email": test_user.email,
            "password": "password123",
            "real_name": "重复邮箱"
        }
        
        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 400
        assert "邮箱已存在" in response.json()["detail"]
    
    def test_login_success(self, client: TestClient, test_user, test_user_data):
        """测试登录成功"""
        login_data = {
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        }
        
        response = client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == test_user.username
    
    def test_login_wrong_password(self, client: TestClient, test_user_data):
        """测试登录密码错误"""
        login_data = {
            "username": test_user_data["username"],
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == 400
        assert "用户名或密码错误" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client: TestClient):
        """测试登录不存在的用户"""
        login_data = {
            "username": "nonexistent",
            "password": "password123"
        }
        
        response = client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == 400
        assert "用户名或密码错误" in response.json()["detail"]
    
    def test_get_current_user(self, client: TestClient, auth_headers):
        """测试获取当前用户信息"""
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
    
    def test_get_current_user_unauthorized(self, client: TestClient):
        """测试未授权获取用户信息"""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401
    
    def test_get_current_user_invalid_token(self, client: TestClient):
        """测试无效令牌获取用户信息"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/auth/me", headers=headers)
        assert response.status_code == 401
    
    def test_refresh_token(self, client: TestClient, auth_headers):
        """测试刷新令牌"""
        response = client.post("/api/v1/auth/refresh", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_change_password(self, client: TestClient, auth_headers):
        """测试修改密码"""
        change_data = {
            "current_password": "testpassword123",
            "new_password": "newpassword123"
        }
        
        response = client.post("/api/v1/auth/change-password", 
                              json=change_data, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["message"] == "密码修改成功"
    
    def test_change_password_wrong_current(self, client: TestClient, auth_headers):
        """测试修改密码当前密码错误"""
        change_data = {
            "current_password": "wrongpassword",
            "new_password": "newpassword123"
        }
        
        response = client.post("/api/v1/auth/change-password",
                              json=change_data, headers=auth_headers)
        assert response.status_code == 400
        assert "当前密码错误" in response.json()["detail"]


class TestUserValidation:
    """用户数据验证测试"""
    
    def test_register_invalid_email(self, client: TestClient):
        """测试注册无效邮箱"""
        register_data = {
            "username": "testuser",
            "email": "invalid-email",
            "password": "password123",
            "real_name": "测试用户"
        }
        
        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 422
    
    def test_register_weak_password(self, client: TestClient):
        """测试注册弱密码"""
        register_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "123",  # 太短
            "real_name": "测试用户"
        }
        
        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 422
    
    def test_register_empty_username(self, client: TestClient):
        """测试注册空用户名"""
        register_data = {
            "username": "",
            "email": "test@example.com", 
            "password": "password123",
            "real_name": "测试用户"
        }
        
        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 422