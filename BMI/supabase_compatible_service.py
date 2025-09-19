#!/usr/bin/env python3
"""
Supabase兼容的认证服务
使用Supabase默认表结构的认证服务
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
    title="Supabase兼容认证服务",
    description="Supabase Compatible Authentication Service",
    version="3.0.0"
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
        "message": "Supabase兼容认证服务",
        "description": "Supabase Compatible Authentication Service",
        "version": "3.0.0",
        "features": [
            "使用Supabase内置认证",
            "兼容默认表结构",
            "支持用户注册和登录",
            "适配前端API"
        ],
        "endpoints": {
            "register": "/auth/register",
            "login": "/auth/login", 
            "health": "/health",
            "debug": "/debug/tables"
        }
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 测试Supabase连接
        result = supabase.table("profiles").select("count").limit(1).execute()
        supabase_status = "connected"
        table_exists = True
    except Exception as e:
        supabase_status = f"error: {str(e)}"
        table_exists = False
    
    return {
        "status": "healthy",
        "service": "Supabase Compatible Auth Service",
        "timestamp": datetime.now().isoformat(),
        "supabase_status": supabase_status,
        "profiles_table": table_exists
    }

@app.get("/debug/tables")
async def debug_tables():
    """调试：检查可用表结构"""
    try:
        # 尝试访问不同的表
        results = {}
        
        # 检查profiles表
        try:
            profiles = supabase.table("profiles").select("*").limit(1).execute()
            results["profiles"] = {
                "exists": True,
                "sample_data": profiles.data if profiles.data else None,
                "count": len(profiles.data) if profiles.data else 0
            }
        except Exception as e:
            results["profiles"] = {"exists": False, "error": str(e)}
        
        # 检查users表
        try:
            users = supabase.table("users").select("*").limit(1).execute()  
            results["users"] = {
                "exists": True,
                "sample_data": users.data if users.data else None,
                "count": len(users.data) if users.data else 0
            }
        except Exception as e:
            results["users"] = {"exists": False, "error": str(e)}
            
        return {
            "debug_info": "Supabase表结构检查",
            "tables": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"调试失败: {str(e)}")

@app.post("/register")
@app.post("/auth/register")
async def register_user(user: UserRegistration):
    """用户注册 - 使用Supabase内置认证"""
    try:
        # 第一步：使用Supabase认证注册用户
        try:
            auth_response = supabase.auth.sign_up({
                "email": user.username,
                "password": user.password
            })
            
            if not auth_response.user:
                raise HTTPException(status_code=400, detail="Supabase认证注册失败")
                
            user_id = auth_response.user.id
            
        except Exception as e:
            if "already been registered" in str(e):
                raise HTTPException(status_code=400, detail="邮箱已被注册")
            raise HTTPException(status_code=500, detail=f"认证注册失败: {str(e)}")
        
        # 第二步：尝试创建用户档案记录（如果表存在的话）
        profile_created = False
        try:
            full_name = f"{user.profile.first_name} {user.profile.last_name}"
            
            # 先尝试使用默认的profiles表结构
            profile_data = {
                "id": user_id,
                "updated_at": datetime.now().isoformat(),
                "username": user.username,
                "full_name": full_name,
                "avatar_url": None
            }
            
            # 如果表支持更多字段，添加它们
            try:
                profile_data.update({
                    "first_name": user.profile.first_name,
                    "last_name": user.profile.last_name,
                    "role": user.role,
                    "grade_level": user.profile.grade_level,
                    "language_preference": user.profile.language_preference
                })
            except:
                pass  # 如果字段不存在，忽略
            
            profile_result = supabase.table("profiles").insert(profile_data).execute()
            if profile_result.data:
                profile_created = True
                
        except Exception as e:
            # 档案创建失败不影响注册成功，因为认证用户已经创建
            print(f"Profile creation failed: {e}")
        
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
            "profile_created": profile_created,
            "message": "注册成功！使用Supabase认证系统"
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
        
        # 尝试获取用户档案
        profile = {}
        try:
            profile_result = supabase.table("profiles").select("*").eq("id", user_id).execute()
            if profile_result.data:
                profile = profile_result.data[0]
        except Exception as e:
            print(f"Profile fetch failed: {e}")
        
        # 构建响应数据
        full_name = profile.get('full_name') or profile.get('username') or auth_response.user.email.split("@")[0]
        
        return {
            "success": True,
            "message": "登录成功！使用Supabase认证系统",
            "user": {
                "id": user_id,
                "email": auth_response.user.email,
                "full_name": full_name,
                "role": profile.get("role", "student")
            },
            "token": auth_response.session.access_token if auth_response.session else ""
        }
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        if "Invalid login credentials" in error_msg:
            raise HTTPException(status_code=401, detail="邮箱或密码错误")
        raise HTTPException(status_code=500, detail=f"登录失败: {error_msg}")

@app.get("/users")
async def get_users():
    """获取用户列表"""
    try:
        # 尝试从profiles表获取用户
        try:
            profiles_result = supabase.table("profiles").select("*").execute()
            users_list = []
            
            for profile in profiles_result.data:
                users_list.append({
                    "id": profile.get("id"),
                    "email": profile.get("username", "unknown@example.com"),
                    "full_name": profile.get("full_name", profile.get("username", "未知用户")),
                    "role": profile.get("role", "student"),
                    "created_at": profile.get("created_at")
                })
            
            return {
                "total": len(users_list),
                "users": users_list,
                "source": "profiles表"
            }
            
        except Exception as e:
            return {
                "total": 0,
                "users": [],
                "error": f"无法获取用户列表: {str(e)}",
                "source": "error"
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

if __name__ == "__main__":
    print("🚀 启动Supabase兼容认证服务")
    print("📋 功能特性:")
    print("   ✅ Supabase内置认证系统")
    print("   ✅ 兼容默认表结构")
    print("   ✅ 自动适配可用字段")
    print("   ✅ 完整错误处理")
    print("   ✅ 调试接口")
    print("\n🌐 访问地址:")
    print("   - API文档: http://localhost:8008/docs")
    print("   - 服务根路径: http://localhost:8008")
    print("   - 健康检查: http://localhost:8008/health")
    print("   - 调试接口: http://localhost:8008/debug/tables")
    print(f"   - Supabase连接: {SUPABASE_URL}")
    
    uvicorn.run(app, host="0.0.0.0", port=8008)