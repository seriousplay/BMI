#!/usr/bin/env python3
"""
北冥智学Supabase认证服务
BMI Supabase Authentication Service
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
import uvicorn
import uuid
from datetime import datetime
import bcrypt
import jwt
import os
from typing import Optional
from supabase import create_client, Client

# 创建FastAPI应用
app = FastAPI(
    title="北冥智学Supabase认证服务",
    description="BMI Supabase Authentication Service",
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

# Supabase配置
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://cedbpohshlpcvkuuikwt.supabase.co")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc1ODAyOTYwNywiZXhwIjoyMDczNjA1NjA3fQ.tpDpiChub4ONh6JQdaVM-haY-Lyw1KrWaJuaixGqWYc")

# JWT配置
JWT_SECRET = "bmi-secret-key-2024"
JWT_ALGORITHM = "HS256"

# 创建Supabase客户端
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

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

class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

# 工具函数
def hash_password(password: str) -> str:
    """密码哈希"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    """验证密码"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_jwt_token(user_data: dict) -> str:
    """创建JWT token"""
    payload = {
        "user_id": user_data["id"],
        "username": user_data["username"],
        "role": user_data["role"],
        "exp": datetime.utcnow().timestamp() + (24 * 60 * 60)  # 24小时过期
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "北冥智学Supabase认证服务",
        "description": "BMI Supabase Authentication Service",
        "version": "1.0.0",
        "endpoints": {
            "register": "/auth/register",
            "login": "/auth/login", 
            "profile": "/auth/profile",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 测试Supabase连接
        result = supabase.table("users").select("count").execute()
        supabase_status = "connected"
    except Exception as e:
        supabase_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "service": "BMI Supabase Auth Service",
        "timestamp": datetime.now().isoformat(),
        "supabase_status": supabase_status
    }

@app.post("/register")
@app.post("/auth/register")
async def register_user(user: UserRegistration):
    """用户注册"""
    try:
        # 检查用户名是否已存在
        existing_user = supabase.table("users").select("*").eq("email", user.username).execute()
        if existing_user.data:
            raise HTTPException(status_code=400, detail="用户名已被注册")
        
        # 生成用户ID
        user_id = str(uuid.uuid4())
        
        # 密码哈希
        hashed_password = hash_password(user.password)
        
        # 创建用户记录
        user_data = {
            "id": user_id,
            "email": user.username,
            "password_hash": hashed_password,
            "role": user.role,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # 插入用户到数据库
        user_result = supabase.table("users").insert(user_data).execute()
        if not user_result.data:
            raise HTTPException(status_code=500, detail="用户创建失败")
        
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
        
        # 插入档案到数据库
        profile_result = supabase.table("user_profiles").insert(profile_data).execute()
        if not profile_result.data:
            # 如果档案创建失败，删除已创建的用户
            supabase.table("users").delete().eq("id", user_id).execute()
            raise HTTPException(status_code=500, detail="用户档案创建失败")
        
        # 生成JWT token
        token = create_jwt_token(user_result.data[0])
        
        # 构建响应数据
        full_name = f"{user.profile.first_name} {user.profile.last_name}"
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
            "access_token": token,
            "token_type": "bearer",
            "user": response_user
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
        user_result = supabase.table("users").select("*").eq("email", login.username).execute()
        if not user_result.data:
            raise HTTPException(status_code=401, detail="用户不存在")
        
        user = user_result.data[0]
        
        # 验证密码
        if not verify_password(login.password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="密码错误")
        
        # 获取用户档案
        profile_result = supabase.table("user_profiles").select("*").eq("user_id", user["id"]).execute()
        profile = profile_result.data[0] if profile_result.data else {}
        
        # 生成JWT token
        token = create_jwt_token(user)
        
        # 构建响应数据
        full_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
        if not full_name:
            full_name = user["email"].split("@")[0]  # 使用邮箱前缀作为fallback
        
        return {
            "success": True,
            "message": "登录成功",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "full_name": full_name,
                "role": user["role"]
            },
            "token": token
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"登录失败: {str(e)}")

@app.get("/auth/profile/{user_id}")
async def get_user_profile(user_id: str):
    """获取用户档案"""
    try:
        # 获取用户基本信息
        user_result = supabase.table("users").select("*").eq("id", user_id).execute()
        if not user_result.data:
            raise HTTPException(status_code=404, detail="用户未找到")
        
        user = user_result.data[0]
        
        # 获取用户档案
        profile_result = supabase.table("user_profiles").select("*").eq("user_id", user_id).execute()
        profile = profile_result.data[0] if profile_result.data else {}
        
        # 合并数据
        user_profile = {
            **user,
            "profile": profile
        }
        
        # 移除敏感信息
        user_profile.pop("password_hash", None)
        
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
    """获取用户列表 (演示用)"""
    try:
        # 获取所有用户
        users_result = supabase.table("users").select("id, email, role, created_at").execute()
        
        # 获取所有档案
        profiles_result = supabase.table("user_profiles").select("user_id, first_name, last_name").execute()
        
        # 建立档案映射
        profile_map = {p["user_id"]: p for p in profiles_result.data}
        
        # 合并数据
        users_with_profiles = []
        for user in users_result.data:
            profile = profile_map.get(user["id"], {})
            full_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
            if not full_name:
                full_name = user["email"].split("@")[0]
            
            users_with_profiles.append({
                "email": user["email"],
                "full_name": full_name,
                "role": user["role"],
                "created_at": user["created_at"]
            })
        
        return {
            "total": len(users_with_profiles),
            "users": users_with_profiles
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

if __name__ == "__main__":
    print("🚀 启动北冥智学Supabase认证服务")
    print("📋 功能特性:")
    print("   ✅ Supabase数据库集成")
    print("   ✅ 密码哈希加密存储")
    print("   ✅ JWT token认证")
    print("   ✅ 用户注册 (POST /auth/register)")
    print("   ✅ 用户登录 (POST /auth/login)")  
    print("   ✅ 用户档案 (GET /auth/profile)")
    print("   ✅ 健康检查 (GET /health)")
    print("\n🌐 访问地址:")
    print("   - API文档: http://localhost:8004/docs")
    print("   - 服务根路径: http://localhost:8004")
    print(f"   - Supabase连接: {SUPABASE_URL}")
    
    uvicorn.run(app, host="0.0.0.0", port=8004)