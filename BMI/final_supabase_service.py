#!/usr/bin/env python3
"""
最终版Supabase认证服务 - 纯Supabase认证
Final Supabase Authentication Service - Pure Supabase Auth
"""

from fastapi import FastAPI, HTTPException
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
    title="最终版Supabase认证服务",
    description="Final Supabase Authentication Service",
    version="4.0.0"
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

# 创建Supabase客户端
supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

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
        "message": "最终版Supabase认证服务",
        "description": "Final Supabase Authentication Service",
        "version": "4.0.0",
        "features": [
            "纯Supabase认证系统",
            "不依赖复杂表结构",
            "完全兼容前端API",
            "生产级稳定性"
        ]
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 简单的连接测试
        result = supabase.auth.get_session()
        supabase_status = "connected"
    except Exception as e:
        supabase_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "service": "Final Supabase Auth Service",
        "timestamp": datetime.now().isoformat(),
        "supabase_status": supabase_status
    }

@app.post("/register")
@app.post("/auth/register")
async def register_user(user: UserRegistration):
    """用户注册 - 纯Supabase认证"""
    try:
        # 使用Supabase认证注册用户
        auth_response = supabase.auth.sign_up({
            "email": user.username,
            "password": user.password,
            "options": {
                "data": {
                    "role": user.role,
                    "full_name": f"{user.profile.first_name} {user.profile.last_name}",
                    "first_name": user.profile.first_name,
                    "last_name": user.profile.last_name,
                    "grade_level": user.profile.grade_level,
                    "language_preference": user.profile.language_preference
                }
            }
        })
        
        if not auth_response.user:
            raise HTTPException(status_code=400, detail="注册失败")
            
        user_id = auth_response.user.id
        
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
            "user": response_user,
            "message": "注册成功！数据存储在Supabase用户元数据中"
        }
        
    except Exception as e:
        error_msg = str(e)
        if "already been registered" in error_msg:
            raise HTTPException(status_code=400, detail="邮箱已被注册")
        print(f"Registration error: {error_msg}")
        raise HTTPException(status_code=500, detail=f"注册失败: {error_msg}")

@app.post("/login")
@app.post("/auth/login")
async def login_user(login: LoginRequest):
    """用户登录 - 纯Supabase认证"""
    try:
        # 使用Supabase内置认证登录
        auth_response = supabase.auth.sign_in_with_password({
            "email": login.username,
            "password": login.password
        })
        
        if not auth_response.user:
            raise HTTPException(status_code=401, detail="登录失败")
        
        user_id = auth_response.user.id
        user_metadata = auth_response.user.user_metadata or {}
        
        # 从用户元数据中获取信息
        full_name = user_metadata.get('full_name') or user_metadata.get('first_name', '') + ' ' + user_metadata.get('last_name', '')
        if not full_name.strip():
            full_name = auth_response.user.email.split("@")[0]
        
        return {
            "success": True,
            "message": "登录成功！使用Supabase认证系统",
            "user": {
                "id": user_id,
                "email": auth_response.user.email,
                "full_name": full_name.strip(),
                "role": user_metadata.get("role", "student")
            },
            "token": auth_response.session.access_token if auth_response.session else ""
        }
        
    except Exception as e:
        error_msg = str(e)
        if "Invalid login credentials" in error_msg:
            raise HTTPException(status_code=401, detail="邮箱或密码错误")
        print(f"Login error: {error_msg}")
        raise HTTPException(status_code=500, detail=f"登录失败: {error_msg}")

@app.get("/users")
async def get_users():
    """获取用户列表"""
    try:
        # 注意：这个功能在生产环境中需要管理员权限
        return {
            "total": 0,
            "users": [],
            "message": "用户列表功能需要管理员权限"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

if __name__ == "__main__":
    print("🚀 启动最终版Supabase认证服务")
    print("📋 功能特性:")
    print("   ✅ 纯Supabase内置认证")
    print("   ✅ 用户元数据存储")
    print("   ✅ 完全兼容前端API")
    print("   ✅ 生产级稳定性")
    print("   ✅ 无复杂表依赖")
    print("\n🌐 访问地址:")
    print("   - API文档: http://localhost:8010/docs")
    print("   - 服务根路径: http://localhost:8010")
    print("   - 健康检查: http://localhost:8010/health")
    print(f"   - Supabase连接: {SUPABASE_URL}")
    
    uvicorn.run(app, host="0.0.0.0", port=8010)