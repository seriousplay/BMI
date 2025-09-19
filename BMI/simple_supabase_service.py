#!/usr/bin/env python3
"""
简化的Supabase认证服务
Simplified Supabase Authentication Service
暂时使用内存存储，逐步迁移到Supabase
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
import uuid
from datetime import datetime
from typing import Optional, Dict

# 创建FastAPI应用
app = FastAPI(
    title="简化Supabase认证服务",
    description="Simplified Supabase Authentication Service",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 内存存储（后续将迁移到Supabase）
users_db: Dict[str, dict] = {}
profiles_db: Dict[str, dict] = {}

# Pydantic模型
class UserProfile(BaseModel):
    first_name: str = Field(..., description="名字")
    last_name: str = Field(..., description="姓氏")
    date_of_birth: Optional[str] = Field(None, description="出生日期")
    grade_level: Optional[int] = Field(None, description="年级")
    school_id: Optional[str] = Field(None, description="学校ID")
    language_preference: str = Field("zh", description="语言偏好")

class UserRegistration(BaseModel):
    username: str = Field(..., description="用户名/邮箱")
    password: str = Field(..., min_length=6, description="用户密码")
    role: str = Field("student", description="用户角色")
    profile: UserProfile = Field(..., description="用户档案")

class LoginRequest(BaseModel):
    username: str = Field(..., description="用户名/邮箱")
    password: str = Field(..., description="用户密码")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "简化Supabase认证服务",
        "description": "Simplified Supabase Authentication Service",
        "version": "1.0.0",
        "storage": "memory (准备迁移到Supabase)",
        "endpoints": {
            "register": "/auth/register",
            "login": "/auth/login", 
            "profile": "/auth/profile",
            "health": "/health",
            "users": "/users"
        }
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "简化Supabase认证服务",
        "timestamp": datetime.now().isoformat(),
        "storage": "memory",
        "users_count": len(users_db),
        "supabase_status": "待集成"
    }

@app.post("/register")
@app.post("/auth/register")
async def register_user(user: UserRegistration):
    """用户注册"""
    try:
        # 检查用户名是否已存在
        if user.username in users_db:
            raise HTTPException(status_code=400, detail="用户名已被注册")
        
        # 生成用户ID
        user_id = str(uuid.uuid4())
        
        # 创建用户记录
        user_data = {
            "id": user_id,
            "username": user.username,
            "email": user.username,
            "password": user.password,  # 实际应用中应该哈希
            "role": user.role,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # 存储用户
        users_db[user.username] = user_data
        
        # 创建用户档案记录
        profile_data = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "first_name": user.profile.first_name,
            "last_name": user.profile.last_name,
            "date_of_birth": user.profile.date_of_birth,
            "grade_level": user.profile.grade_level,
            "school_id": user.profile.school_id,
            "language_preference": user.profile.language_preference,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # 存储档案
        profiles_db[user_id] = profile_data
        
        # 构建响应数据
        response_user = {
            "id": user_id,
            "username": user.username,
            "email": user.username,
            "role": user.role,
            "profile": user.profile.dict(),
            "created_at": user_data["created_at"],
            "updated_at": user_data["updated_at"]
        }
        
        return {
            "access_token": f"mock_token_{user_id}",
            "token_type": "bearer",
            "user": response_user,
            "message": "注册成功 (内存存储，将迁移到Supabase)"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"注册失败: {str(e)}")

@app.post("/login")
@app.post("/auth/login")
async def login_user(login: LoginRequest):
    """用户登录"""
    try:
        # 查找用户
        if login.username not in users_db:
            raise HTTPException(status_code=401, detail="用户不存在")
        
        user = users_db[login.username]
        
        # 验证密码（实际应用中应该验证哈希）
        if login.password != user["password"]:
            raise HTTPException(status_code=401, detail="密码错误")
        
        # 获取用户档案
        profile = profiles_db.get(user["id"], {})
        
        # 构建响应数据
        full_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
        if not full_name:
            full_name = user["email"].split("@")[0]
        
        return {
            "success": True,
            "message": "登录成功 (内存存储)",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "full_name": full_name,
                "role": user["role"]
            },
            "token": f"mock_token_{user['id']}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"登录失败: {str(e)}")

@app.get("/auth/profile/{user_id}")
async def get_user_profile(user_id: str):
    """获取用户档案"""
    try:
        # 查找用户
        user = None
        for u in users_db.values():
            if u["id"] == user_id:
                user = u
                break
        
        if not user:
            raise HTTPException(status_code=404, detail="用户未找到")
        
        # 获取用户档案
        profile = profiles_db.get(user_id, {})
        
        # 合并数据
        user_profile = {
            **user,
            "profile": profile
        }
        
        # 移除敏感信息
        user_profile.pop("password", None)
        
        return {
            "success": True,
            "user": user_profile
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取档案失败: {str(e)}")

@app.get("/users")
async def get_users():
    """获取用户列表"""
    try:
        users_list = []
        for user in users_db.values():
            profile = profiles_db.get(user["id"], {})
            full_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
            if not full_name:
                full_name = user["email"].split("@")[0]
            
            users_list.append({
                "id": user["id"],
                "email": user["email"],
                "full_name": full_name,
                "role": user["role"],
                "created_at": user["created_at"]
            })
        
        return {
            "total": len(users_list),
            "users": users_list,
            "storage": "memory",
            "note": "数据将迁移到Supabase数据库"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

# 数据迁移端点（用于后续Supabase集成）
@app.post("/migrate-to-supabase")
async def migrate_to_supabase():
    """迁移数据到Supabase（后续实现）"""
    return {
        "message": "数据迁移功能将在Supabase集成完成后实现",
        "users_count": len(users_db),
        "profiles_count": len(profiles_db),
        "status": "准备中"
    }

if __name__ == "__main__":
    print("🚀 启动简化Supabase认证服务")
    print("📋 功能特性:")
    print("   ✅ 用户注册和登录")
    print("   ✅ 用户档案管理")
    print("   ✅ 内存存储（临时）")
    print("   🔄 准备迁移到Supabase")
    print("   ✅ 健康检查")
    print("\n🌐 访问地址:")
    print("   - API文档: http://localhost:8007/docs")
    print("   - 服务根路径: http://localhost:8007")
    print("   - 健康检查: http://localhost:8007/health")
    
    uvicorn.run(app, host="0.0.0.0", port=8007)