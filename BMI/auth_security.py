"""
北冥智学 - 生产级安全认证模块
Production-grade Security Authentication Module for Bei Ming Intelligence
"""

import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import hashlib
import time
from dataclasses import dataclass

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT配置
SECRET_KEY = os.getenv("JWT_SECRET_KEY", secrets.token_urlsafe(32))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# 安全配置
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = 15  # 分钟
RATE_LIMIT_WINDOW = 60  # 秒
MAX_REQUESTS_PER_WINDOW = 100

# 内存存储（生产环境应使用Redis）
login_attempts = {}
rate_limit_cache = {}
token_blacklist = set()

security = HTTPBearer()

@dataclass
class UserToken:
    """用户令牌数据结构"""
    user_id: str
    username: str
    role: str
    exp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "username": self.username,
            "role": self.role,
            "exp": self.exp.timestamp()
        }

class SecurityManager:
    """安全管理器"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """哈希密码"""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """创建访问令牌"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod 
    def create_refresh_token(data: Dict[str, Any]) -> str:
        """创建刷新令牌"""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> Optional[UserToken]:
        """验证令牌"""
        try:
            # 检查黑名单
            if token in token_blacklist:
                return None
                
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            
            # 验证令牌类型
            if payload.get("type") != token_type:
                return None
            
            # 验证过期时间
            exp = payload.get("exp")
            if not exp or datetime.fromtimestamp(exp, timezone.utc) < datetime.now(timezone.utc):
                return None
            
            return UserToken(
                user_id=payload.get("sub"),
                username=payload.get("username"),
                role=payload.get("role"),
                exp=datetime.fromtimestamp(exp, timezone.utc)
            )
        except JWTError:
            return None
    
    @staticmethod
    def blacklist_token(token: str):
        """将令牌加入黑名单"""
        token_blacklist.add(token)
    
    @staticmethod
    def check_login_attempts(username: str) -> bool:
        """检查登录尝试次数"""
        current_time = datetime.now()
        
        if username in login_attempts:
            attempts_info = login_attempts[username]
            
            # 如果锁定期已过，重置计数
            if current_time > attempts_info["lockout_until"]:
                del login_attempts[username]
                return True
            
            # 如果还在锁定期内
            if attempts_info["count"] >= MAX_LOGIN_ATTEMPTS:
                return False
        
        return True
    
    @staticmethod
    def record_login_attempt(username: str, success: bool):
        """记录登录尝试"""
        current_time = datetime.now()
        
        if username not in login_attempts:
            login_attempts[username] = {"count": 0, "lockout_until": current_time}
        
        if success:
            # 登录成功，清除记录
            del login_attempts[username]
        else:
            # 登录失败，增加计数
            login_attempts[username]["count"] += 1
            if login_attempts[username]["count"] >= MAX_LOGIN_ATTEMPTS:
                login_attempts[username]["lockout_until"] = current_time + timedelta(minutes=LOCKOUT_DURATION)
    
    @staticmethod 
    def check_rate_limit(client_ip: str) -> bool:
        """检查速率限制"""
        current_time = time.time()
        window_start = current_time - RATE_LIMIT_WINDOW
        
        if client_ip not in rate_limit_cache:
            rate_limit_cache[client_ip] = []
        
        # 清除超出时间窗口的请求记录
        rate_limit_cache[client_ip] = [
            req_time for req_time in rate_limit_cache[client_ip] 
            if req_time > window_start
        ]
        
        # 检查是否超过限制
        if len(rate_limit_cache[client_ip]) >= MAX_REQUESTS_PER_WINDOW:
            return False
        
        # 记录这次请求
        rate_limit_cache[client_ip].append(current_time)
        return True

class ProductionAuth:
    """生产级认证类"""
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
        """认证用户（生产环境版本）"""
        # 检查登录尝试次数
        if not SecurityManager.check_login_attempts(username):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"账户已被锁定{LOCKOUT_DURATION}分钟，请稍后再试"
            )
        
        # 生产环境中这里应该查询实际数据库
        # 目前使用演示数据进行验证
        demo_users = {
            "student@bmi.demo": {
                "id": "demo-student-123",
                "username": "student@bmi.demo", 
                "password_hash": SecurityManager.hash_password("demo123"),
                "real_name": "演示学生",
                "role": "student"
            },
            "teacher@bmi.demo": {
                "id": "demo-teacher-456",
                "username": "teacher@bmi.demo",
                "password_hash": SecurityManager.hash_password("demo123"), 
                "real_name": "演示教师",
                "role": "teacher"
            },
            "parent@bmi.demo": {
                "id": "demo-parent-789",
                "username": "parent@bmi.demo",
                "password_hash": SecurityManager.hash_password("demo123"),
                "real_name": "演示家长", 
                "role": "parent"
            }
        }
        
        user = demo_users.get(username)
        if not user:
            SecurityManager.record_login_attempt(username, False)
            return None
        
        # 验证密码
        if not SecurityManager.verify_password(password, user["password_hash"]):
            SecurityManager.record_login_attempt(username, False)
            return None
        
        # 登录成功
        SecurityManager.record_login_attempt(username, True)
        
        return {
            "id": user["id"],
            "username": user["username"],
            "real_name": user["real_name"],
            "role": user["role"]
        }
    
    @staticmethod
    def create_tokens(user: Dict[str, Any]) -> Dict[str, str]:
        """创建访问令牌和刷新令牌"""
        token_data = {
            "sub": user["id"],
            "username": user["username"], 
            "role": user["role"]
        }
        
        access_token = SecurityManager.create_access_token(token_data)
        refresh_token = SecurityManager.create_refresh_token(token_data)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

# 依赖注入函数
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserToken:
    """获取当前用户（依赖注入）"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        user_token = SecurityManager.verify_token(token)
        
        if user_token is None:
            raise credentials_exception
            
        return user_token
    except Exception:
        raise credentials_exception

async def get_current_active_user(current_user: UserToken = Depends(get_current_user)) -> UserToken:
    """获取当前活跃用户"""
    # 这里可以添加更多的用户状态检查
    return current_user

def require_role(required_role: str):
    """角色权限装饰器"""
    def role_checker(current_user: UserToken = Depends(get_current_user)) -> UserToken:
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
        return current_user
    return role_checker

# 速率限制中间件
async def rate_limit_middleware(client_ip: str = Header(None, alias="x-forwarded-for")):
    """速率限制中间件"""
    if client_ip is None:
        client_ip = "unknown"
    
    if not SecurityManager.check_rate_limit(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )

# 工具函数
def generate_secure_token() -> str:
    """生成安全令牌"""
    return secrets.token_urlsafe(32)

def hash_sensitive_data(data: str) -> str:
    """哈希敏感数据"""
    return hashlib.sha256(data.encode()).hexdigest()

# 配置验证
def validate_security_config():
    """验证安全配置"""
    if len(SECRET_KEY) < 32:
        raise ValueError("JWT密钥长度不足，至少需要32字符")
    
    if ACCESS_TOKEN_EXPIRE_MINUTES > 60:
        print("警告：访问令牌过期时间过长，建议不超过60分钟")
    
    if not os.getenv("JWT_SECRET_KEY"):
        print("警告：使用默认JWT密钥，生产环境请设置环境变量JWT_SECRET_KEY")

# 初始化时验证配置
validate_security_config()

print(f"🔐 生产级安全认证模块已加载")
print(f"   - JWT算法: {ALGORITHM}")
print(f"   - 访问令牌有效期: {ACCESS_TOKEN_EXPIRE_MINUTES}分钟")
print(f"   - 刷新令牌有效期: {REFRESH_TOKEN_EXPIRE_DAYS}天")
print(f"   - 登录失败锁定: {MAX_LOGIN_ATTEMPTS}次/{LOCKOUT_DURATION}分钟")
print(f"   - API限流: {MAX_REQUESTS_PER_WINDOW}次/{RATE_LIMIT_WINDOW}秒")