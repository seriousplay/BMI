#!/usr/bin/env python3
"""
北冥智学Supabase认证服务 - 适配版
BMI Supabase Authentication Service - Adapted Version
使用Supabase内置认证系统
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
import uuid
from datetime import datetime
import os
from typing import Optional
from supabase import create_client, Client

# 创建FastAPI应用
app = FastAPI(
    title="北冥智学Supabase认证服务",
    description="BMI Supabase Authentication Service - Adapted",
    version="2.0.0"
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

# 创建Supabase客户端 (使用anon key用于认证)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
# 创建服务客户端 (用于admin操作)
supabase_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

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
        "message": "北冥智学Supabase认证服务 - 适配版",
        "description": "BMI Supabase Authentication Service - Adapted",
        "version": "2.0.0",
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
        result = supabase.table("profiles").select("count").execute()
        supabase_status = "connected"
    except Exception as e:
        supabase_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "service": "BMI Supabase Auth Service - Adapted",
        "timestamp": datetime.now().isoformat(),
        "supabase_status": supabase_status
    }

@app.post("/register")
@app.post("/auth/register")
async def register_user(user: UserRegistration):
    """用户注册 - 使用Supabase内置认证"""
    try:
        # 使用Supabase内置认证注册用户
        auth_response = supabase.auth.sign_up({
            "email": user.username,
            "password": user.password
        })
        
        if not auth_response.user:
            raise HTTPException(status_code=400, detail="注册失败")
        
        user_id = auth_response.user.id
        
        # 创建用户档案记录
        full_name = f"{user.profile.first_name} {user.profile.last_name}"
        profile_data = {
            "id": user_id,
            "first_name": user.profile.first_name,
            "last_name": user.profile.last_name,
            "full_name": full_name,
            "date_of_birth": user.profile.date_of_birth,
            "grade_level": user.profile.grade_level,
            "school_id": user.profile.school_id or "550e8400-e29b-41d4-a716-446655440000",  # 默认学校
            "role": user.role,
            "language_preference": user.profile.language_preference,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # 使用admin客户端插入档案数据
        profile_result = supabase_admin.table("profiles").insert(profile_data).execute()
        if not profile_result.data:
            # 如果档案创建失败，尝试删除已创建的用户
            try:
                supabase_admin.auth.admin.delete_user(user_id)
            except:
                pass
            raise HTTPException(status_code=500, detail="用户档案创建失败")
        
        # 构建响应数据
        response_user = {
            "id": user_id,
            "username": user.username,
            "email": user.username,
            "role": user.role,
            "profile": user.profile.dict(),
            "created_at": auth_response.user.created_at
        }
        
        return {
            "access_token": auth_response.session.access_token if auth_response.session else "",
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
    """用户登录 - 使用Supabase内置认证"""
    try:
        # 使用Supabase内置认证登录
        auth_response = supabase.auth.sign_in_with_password({
            "email": login.username,
            "password": login.password
        })
        
        if not auth_response.user:
            raise HTTPException(status_code=401, detail="登录失败")
        
        user_id = auth_response.user.id
        
        # 获取用户档案
        profile_result = supabase.table("profiles").select("*").eq("id", user_id).execute()
        profile = profile_result.data[0] if profile_result.data else {}
        
        # 构建响应数据
        full_name = profile.get('full_name') or profile.get('first_name', '') + ' ' + profile.get('last_name', '')
        if not full_name.strip():
            full_name = auth_response.user.email.split("@")[0]  # 使用邮箱前缀作为fallback
        
        return {
            "success": True,
            "message": "登录成功",
            "user": {
                "id": user_id,
                "email": auth_response.user.email,
                "full_name": full_name.strip(),
                "role": profile.get("role", "student")
            },
            "token": auth_response.session.access_token if auth_response.session else ""
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"登录失败: {str(e)}")

@app.get("/auth/profile/{user_id}")
async def get_user_profile(user_id: str):
    """获取用户档案"""
    try:
        # 获取用户档案
        profile_result = supabase.table("profiles").select("*").eq("id", user_id).execute()
        if not profile_result.data:
            raise HTTPException(status_code=404, detail="用户未找到")
        
        profile = profile_result.data[0]
        
        return {
            "success": True,
            "user": profile
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取档案失败: {str(e)}")

@app.get("/users")
async def get_users():
    """获取用户列表 (演示用)"""
    try:
        # 获取所有档案
        profiles_result = supabase.table("profiles").select("*").execute()
        
        # 构建用户列表
        users_list = []
        for profile in profiles_result.data:
            full_name = profile.get('full_name') or f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
            users_list.append({
                "id": profile.get("id"),
                "email": f"user-{profile.get('id', 'unknown')}@example.com",  # 模拟邮箱
                "full_name": full_name,
                "role": profile.get("role", "student"),
                "created_at": profile.get("created_at")
            })
        
        return {
            "total": len(users_list),
            "users": users_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

if __name__ == "__main__":
    print("🚀 启动北冥智学Supabase认证服务 - 适配版")
    print("📋 功能特性:")
    print("   ✅ Supabase内置认证系统")
    print("   ✅ 自动密码哈希加密")
    print("   ✅ JWT token认证")
    print("   ✅ 用户注册 (POST /auth/register)")
    print("   ✅ 用户登录 (POST /auth/login)")  
    print("   ✅ 用户档案 (GET /auth/profile)")
    print("   ✅ 健康检查 (GET /health)")
    print("\n🌐 访问地址:")
    print("   - API文档: http://localhost:8005/docs")
    print("   - 服务根路径: http://localhost:8005")
    print(f"   - Supabase连接: {SUPABASE_URL}")
    
    uvicorn.run(app, host="0.0.0.0", port=8005)