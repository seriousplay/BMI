"""
北冥智学 - 管理员认证服务
Bei Ming Intelligence - Admin Authentication Service

提供管理员专用的认证和授权服务，集中管理系统配置权限
Port: 8013
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
import jwt
import bcrypt
import datetime
import json
import os
from pathlib import Path

app = FastAPI(
    title="北冥智学管理员认证服务",
    description="Admin Authentication Service for Bei Ming Intelligence",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5175", "http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# 安全配置
SECRET_KEY = "bmi-admin-secret-key-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8小时

security = HTTPBearer()

# 数据模型
class AdminLogin(BaseModel):
    username: str
    password: str

class AdminUser(BaseModel):
    id: int
    username: str
    email: str
    role: str
    permissions: List[str]
    created_at: str
    last_login: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: AdminUser

class PermissionUpdate(BaseModel):
    user_id: int
    permissions: List[str]

class SystemConfig(BaseModel):
    key: str
    value: str
    category: str
    description: str

# 管理员数据存储（生产环境应使用数据库）
ADMIN_USERS_FILE = Path("admin_users.json")
ADMIN_SESSIONS_FILE = Path("admin_sessions.json")

# 默认管理员用户
DEFAULT_ADMIN = {
    "id": 1,
    "username": "admin",
    "email": "admin@beiming.ai",
    "password_hash": bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
    "role": "super_admin",
    "permissions": [
        "system_config",
        "user_management", 
        "ai_config",
        "prompt_management",
        "service_monitoring",
        "log_management",
        "content_management",
        "security_management"
    ],
    "created_at": datetime.datetime.now().isoformat(),
    "last_login": None
}

def init_admin_data():
    """初始化管理员数据"""
    if not ADMIN_USERS_FILE.exists():
        with open(ADMIN_USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump([DEFAULT_ADMIN], f, ensure_ascii=False, indent=2)
    
    if not ADMIN_SESSIONS_FILE.exists():
        with open(ADMIN_SESSIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, ensure_ascii=False, indent=2)

def load_admin_users() -> List[Dict]:
    """加载管理员用户"""
    try:
        with open(ADMIN_USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        init_admin_data()
        return [DEFAULT_ADMIN]

def save_admin_users(users: List[Dict]):
    """保存管理员用户"""
    with open(ADMIN_USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def create_access_token(data: dict):
    """创建访问令牌"""
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """验证访问令牌"""
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证令牌",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return username
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )

def get_current_admin(username: str = Depends(verify_token)) -> AdminUser:
    """获取当前管理员用户"""
    users = load_admin_users()
    for user in users:
        if user["username"] == username:
            return AdminUser(
                id=user["id"],
                username=user["username"],
                email=user["email"],
                role=user["role"],
                permissions=user["permissions"],
                created_at=user["created_at"],
                last_login=user.get("last_login")
            )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="管理员用户不存在"
    )

# 权限检查装饰器
def require_permission(permission: str):
    """检查权限装饰器"""
    def permission_checker(current_admin: AdminUser = Depends(get_current_admin)):
        if permission not in current_admin.permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"需要 {permission} 权限"
            )
        return current_admin
    return permission_checker

# API端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "北冥智学管理员认证服务",
        "version": "1.0.0",
        "timestamp": datetime.datetime.now().isoformat()
    }

@app.post("/login", response_model=TokenResponse)
async def admin_login(login_data: AdminLogin):
    """管理员登录"""
    users = load_admin_users()
    
    # 查找用户
    user = None
    for u in users:
        if u["username"] == login_data.username:
            user = u
            break
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # 验证密码
    if not bcrypt.checkpw(login_data.password.encode('utf-8'), user["password_hash"].encode('utf-8')):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # 更新最后登录时间
    user["last_login"] = datetime.datetime.now().isoformat()
    save_admin_users(users)
    
    # 创建访问令牌
    access_token = create_access_token(
        data={"sub": user["username"], "permissions": user["permissions"]}
    )
    
    admin_user = AdminUser(
        id=user["id"],
        username=user["username"],
        email=user["email"],
        role=user["role"],
        permissions=user["permissions"],
        created_at=user["created_at"],
        last_login=user["last_login"]
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=admin_user
    )

@app.get("/profile", response_model=AdminUser)
async def get_admin_profile(current_admin: AdminUser = Depends(get_current_admin)):
    """获取管理员资料"""
    return current_admin

@app.get("/users", response_model=List[AdminUser])
async def list_admin_users(
    current_admin: AdminUser = Depends(require_permission("user_management"))
):
    """获取管理员用户列表"""
    users = load_admin_users()
    return [
        AdminUser(
            id=user["id"],
            username=user["username"],
            email=user["email"],
            role=user["role"],
            permissions=user["permissions"],
            created_at=user["created_at"],
            last_login=user.get("last_login")
        )
        for user in users
    ]

@app.post("/users/{user_id}/permissions")
async def update_user_permissions(
    user_id: int,
    permission_update: PermissionUpdate,
    current_admin: AdminUser = Depends(require_permission("user_management"))
):
    """更新用户权限"""
    users = load_admin_users()
    
    for user in users:
        if user["id"] == user_id:
            user["permissions"] = permission_update.permissions
            save_admin_users(users)
            return {"message": "权限更新成功"}
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="用户不存在"
    )

@app.get("/permissions")
async def list_available_permissions(
    current_admin: AdminUser = Depends(get_current_admin)
):
    """获取可用权限列表"""
    return {
        "permissions": [
            {
                "key": "system_config",
                "name": "系统配置",
                "description": "管理系统环境变量和基础配置"
            },
            {
                "key": "user_management", 
                "name": "用户管理",
                "description": "管理用户权限和角色"
            },
            {
                "key": "ai_config",
                "name": "AI配置",
                "description": "管理AI模型和API配置"
            },
            {
                "key": "prompt_management",
                "name": "Prompt管理", 
                "description": "管理AI提示词模板"
            },
            {
                "key": "service_monitoring",
                "name": "服务监控",
                "description": "监控系统服务状态"
            },
            {
                "key": "log_management",
                "name": "日志管理",
                "description": "查看和分析系统日志"
            },
            {
                "key": "content_management",
                "name": "内容管理",
                "description": "管理课程和教育内容"
            },
            {
                "key": "security_management",
                "name": "安全管理",
                "description": "管理安全策略和访问控制"
            }
        ]
    }

@app.get("/system/info")
async def get_system_info(
    current_admin: AdminUser = Depends(get_current_admin)
):
    """获取系统信息"""
    return {
        "system": "北冥智学管理系统",
        "version": "1.0.0",
        "python_version": "3.11+",
        "services": {
            "frontend": "http://localhost:5175",
            "admin_auth": "http://localhost:8013",
            "user_auth": "http://localhost:8003",
            "ai_proxy": "http://localhost:8002",
            "demo_server": "http://localhost:8001",
            "stt_service": "http://localhost:8011",
            "tts_service": "http://localhost:8012"
        },
        "timestamp": datetime.datetime.now().isoformat()
    }

# ==========================================
# 角色层级管理系统
# ==========================================

class RoleLevel:
    """角色层级枚举"""
    SUPER_ADMIN = 1
    SYSTEM_ADMIN = 2  
    CONTENT_ADMIN = 3
    TEACHER_ADMIN = 4

class Permissions:
    """权限常量定义"""
    # 基础权限
    BASIC_READ = "basic_read"
    PROFILE_READ = "profile_read"
    
    # 系统权限
    SYSTEM_CONFIG = "system_config"
    SERVICE_MONITORING = "service_monitoring"
    LOG_MANAGEMENT = "log_management"
    
    # 管理权限
    USER_MANAGEMENT = "user_management"
    SECURITY_MANAGEMENT = "security_management"
    
    # 内容权限
    CONTENT_MANAGEMENT = "content_management"
    AI_CONFIG = "ai_config"
    PROMPT_MANAGEMENT = "prompt_management"

# 角色层级定义 - 使用更结构化的配置
ROLE_HIERARCHY = {
    "super_admin": {
        "level": RoleLevel.SUPER_ADMIN,
        "name": "超级管理员",
        "inherits_from": [],
        "can_manage": ["system_admin", "content_admin", "teacher_admin"],
        "description": "拥有系统所有权限的最高级管理员"
    },
    "system_admin": {
        "level": RoleLevel.SYSTEM_ADMIN,
        "name": "系统管理员",
        "inherits_from": [],
        "can_manage": ["content_admin", "teacher_admin"],
        "description": "负责系统配置和技术运维的管理员"
    },
    "content_admin": {
        "level": RoleLevel.CONTENT_ADMIN,
        "name": "内容管理员", 
        "inherits_from": [],
        "can_manage": ["teacher_admin"],
        "description": "负责教育内容和AI配置的管理员"
    },
    "teacher_admin": {
        "level": RoleLevel.TEACHER_ADMIN,
        "name": "教师管理员",
        "inherits_from": [],
        "can_manage": [],
        "description": "负责教学内容管理的基础管理员"
    }
}

# 基础权限定义
BASE_PERMISSIONS = [Permissions.BASIC_READ, Permissions.PROFILE_READ]

def get_role_hierarchy() -> Dict:
    """获取角色层级定义
    
    Returns:
        Dict: 完整的角色层级配置
    """
    return ROLE_HIERARCHY

def get_effective_permissions(role: str) -> List[str]:
    """获取角色的有效权限（包含继承的权限）
    
    Args:
        role: 角色名称
        
    Returns:
        List[str]: 包含基础权限和角色权限的有效权限列表
        
    Raises:
        ValueError: 当角色不存在时
    """
    if role not in ROLE_HIERARCHY:
        raise ValueError(f"未知角色: {role}")
    
    # 先从角色默认权限获取
    role_permissions = get_default_permissions_for_role(role)
    
    # 添加基础权限
    effective_permissions = BASE_PERMISSIONS.copy()
    effective_permissions.extend(role_permissions)
    
    # 去重并排序，保证一致性
    return sorted(list(set(effective_permissions)))

def can_manage_role(current_role: str, target_role: str) -> bool:
    """检查当前角色是否能够管理目标角色
    
    Args:
        current_role: 当前用户的角色
        target_role: 要管理的目标角色
        
    Returns:
        bool: True表示有管理权限，False表示无权限
    """
    if current_role not in ROLE_HIERARCHY or target_role not in ROLE_HIERARCHY:
        return False
    
    return target_role in ROLE_HIERARCHY[current_role]["can_manage"]

def get_role_level(role: str) -> int:
    """获取角色层级
    
    Args:
        role: 角色名称
        
    Returns:
        int: 角色层级数字，数字越小权限越高
        
    Raises:
        ValueError: 当角色不存在时
    """
    if role not in ROLE_HIERARCHY:
        raise ValueError(f"未知角色: {role}")
    
    return ROLE_HIERARCHY[role]["level"]

def is_higher_role(role1: str, role2: str) -> bool:
    """比较两个角色的权限层级
    
    Args:
        role1: 第一个角色
        role2: 第二个角色
        
    Returns:
        bool: True表示role1权限高于role2
    """
    try:
        return get_role_level(role1) < get_role_level(role2)
    except ValueError:
        return False

def promote_user_role(current_admin_role: str, target_user_id: int, new_role: str) -> Dict[str, any]:
    """提升用户角色
    
    Args:
        current_admin_role: 当前管理员角色
        target_user_id: 目标用户ID
        new_role: 新角色
        
    Returns:
        Dict: 包含操作结果的字典
    """
    # 验证输入参数
    if not all([current_admin_role, target_user_id, new_role]):
        return {
            "success": False,
            "message": "参数不能为空"
        }
    
    # 检查角色是否存在
    if new_role not in ROLE_HIERARCHY:
        return {
            "success": False,
            "message": f"目标角色 {new_role} 不存在"
        }
    
    # 检查当前管理员是否有权限管理新角色
    if not can_manage_role(current_admin_role, new_role):
        return {
            "success": False,
            "message": "权限不足，无法提升到该角色"
        }
    
    # 模拟提升成功
    return {
        "success": True,
        "message": f"用户 {target_user_id} 已提升为 {ROLE_HIERARCHY[new_role]['name']}({new_role})",
        "new_role": new_role,
        "new_permissions": get_effective_permissions(new_role)
    }

class CreateUserRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str

@app.post("/users", status_code=201)
async def create_user(
    user_data: CreateUserRequest,
    current_admin: AdminUser = Depends(get_current_admin)
):
    """创建新的管理员用户"""
    # 检查当前管理员是否有权限创建该角色的用户
    if not can_manage_role(current_admin.role, user_data.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，无法创建该角色的用户"
        )
    
    # 检查用户名是否已存在
    users = load_admin_users()
    for user in users:
        if user["username"] == user_data.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
    
    # 创建新用户
    new_user = {
        "id": max([u["id"] for u in users]) + 1,
        "username": user_data.username,
        "email": user_data.email,
        "password_hash": bcrypt.hashpw(user_data.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
        "role": user_data.role,
        "permissions": get_default_permissions_for_role(user_data.role),
        "created_at": datetime.datetime.now().isoformat(),
        "last_login": None
    }
    
    users.append(new_user)
    save_admin_users(users)
    
    return {
        "message": "用户创建成功",
        "user": {
            "id": new_user["id"],
            "username": new_user["username"],
            "email": new_user["email"],
            "role": new_user["role"]
        }
    }

def get_default_permissions_for_role(role: str) -> List[str]:
    """获取角色的默认权限
    
    Args:
        role: 角色名称
        
    Returns:
        List[str]: 角色的默认权限列表
    """
    # 使用权限常量，确保一致性和类型安全
    role_permission_map = {
        "super_admin": [
            Permissions.SYSTEM_CONFIG,
            Permissions.USER_MANAGEMENT, 
            Permissions.AI_CONFIG,
            Permissions.PROMPT_MANAGEMENT,
            Permissions.SERVICE_MONITORING,
            Permissions.LOG_MANAGEMENT,
            Permissions.CONTENT_MANAGEMENT,
            Permissions.SECURITY_MANAGEMENT
        ],
        "system_admin": [
            Permissions.SYSTEM_CONFIG,
            Permissions.SERVICE_MONITORING,
            Permissions.LOG_MANAGEMENT
        ],
        "content_admin": [
            Permissions.CONTENT_MANAGEMENT,
            Permissions.AI_CONFIG,
            Permissions.PROMPT_MANAGEMENT
        ],
        "teacher_admin": [
            Permissions.CONTENT_MANAGEMENT
        ]
    }
    
    return role_permission_map.get(role, [])

# 初始化数据
init_admin_data()

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动北冥智学管理员认证服务")
    print("🌐 访问地址: http://localhost:8013")
    print("👤 默认管理员: admin / admin123")
    print("🔐 权限管理: 系统配置、用户管理、AI配置等")
    uvicorn.run(app, host="0.0.0.0", port=8013)