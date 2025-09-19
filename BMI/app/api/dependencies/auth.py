"""
认证和授权依赖
Authentication and Authorization Dependencies
"""

from typing import Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.security import verify_password
from app.models import User, UserRole, UserStatus
from app.api.dependencies.database import get_db_session

# HTTP Bearer Token 安全模式
security = HTTPBearer()


class AuthenticationError(HTTPException):
    """认证错误异常"""
    def __init__(self, detail: str = "认证失败"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )


class AuthorizationError(HTTPException):
    """授权错误异常"""
    def __init__(self, detail: str = "权限不足"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """创建刷新令牌"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def verify_token(token: str) -> dict:
    """验证JWT令牌"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        token_type: str = payload.get("type")
        
        if user_id is None:
            raise AuthenticationError("令牌无效")
        
        return {"user_id": user_id, "type": token_type}
    except JWTError:
        raise AuthenticationError("令牌无效")


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """获取当前用户ID"""
    token_data = await verify_token(credentials.credentials)
    
    if token_data["type"] != "access":
        raise AuthenticationError("令牌类型无效")
    
    return token_data["user_id"]


async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session)
) -> User:
    """获取当前用户"""
    stmt = select(User).where(
        User.id == user_id,
        User.is_deleted == False
    )
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user is None:
        raise AuthenticationError("用户不存在")
    
    if user.status == UserStatus.BANNED:
        raise AuthenticationError("用户已被封禁")
    
    if user.status == UserStatus.SUSPENDED:
        raise AuthenticationError("用户已被暂停")
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前活跃用户"""
    if current_user.status != UserStatus.ACTIVE:
        raise AuthenticationError("用户状态异常")
    
    return current_user


# 角色权限检查装饰器工厂
def require_roles(*allowed_roles: UserRole):
    """要求特定角色的依赖"""
    async def role_checker(
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if current_user.role not in allowed_roles:
            raise AuthorizationError(f"需要以下角色之一: {', '.join(allowed_roles)}")
        return current_user
    
    return role_checker


# 常用角色权限依赖
async def require_student(
    current_user: User = Depends(require_roles(UserRole.STUDENT))
) -> User:
    """要求学生角色"""
    return current_user


async def require_teacher(
    current_user: User = Depends(require_roles(UserRole.TEACHER))
) -> User:
    """要求教师角色"""
    return current_user


async def require_admin(
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN))
) -> User:
    """要求管理员角色"""
    return current_user


async def require_teacher_or_admin(
    current_user: User = Depends(require_roles(UserRole.TEACHER, UserRole.ADMIN, UserRole.SUPER_ADMIN))
) -> User:
    """要求教师或管理员角色"""
    return current_user


# 可选认证依赖（用于可选登录的接口）
async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    session: AsyncSession = Depends(get_db_session)
) -> Optional[User]:
    """获取当前用户（可选）"""
    if credentials is None:
        return None
    
    try:
        user_id = await get_current_user_id(credentials)
        return await get_current_user(user_id, session)
    except HTTPException:
        return None


# 用户所有权检查
async def check_user_ownership(
    resource_user_id: str,
    current_user: User = Depends(get_current_active_user)
) -> bool:
    """检查用户是否拥有资源"""
    # 管理员可以访问所有资源
    if current_user.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        return True
    
    # 用户只能访问自己的资源
    return str(current_user.id) == resource_user_id


class UserOwnershipChecker:
    """用户所有权检查器"""
    
    def __init__(self, resource_user_id: str):
        self.resource_user_id = resource_user_id
    
    async def __call__(
        self,
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if not await check_user_ownership(self.resource_user_id, current_user):
            raise AuthorizationError("无权访问此资源")
        return current_user


# 速率限制检查（简单实现）
class RateLimiter:
    """简单的内存速率限制器"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = {}  # {user_id: [timestamp, ...]}
    
    async def __call__(
        self,
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        now = datetime.utcnow()
        user_id = str(current_user.id)
        
        # 清理过期请求记录
        if user_id in self.requests:
            self.requests[user_id] = [
                timestamp for timestamp in self.requests[user_id]
                if (now - timestamp).total_seconds() < self.window_seconds
            ]
        else:
            self.requests[user_id] = []
        
        # 检查请求数量
        if len(self.requests[user_id]) >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="请求过于频繁，请稍后再试"
            )
        
        # 记录当前请求
        self.requests[user_id].append(now)
        return current_user


# 预定义的速率限制器
api_rate_limiter = RateLimiter(max_requests=100, window_seconds=60)
ai_rate_limiter = RateLimiter(max_requests=20, window_seconds=60)