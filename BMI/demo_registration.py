#!/usr/bin/env python3
"""
北冥智学用户注册演示
BMI User Registration Demo
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
import uuid
from datetime import datetime
import json

# 创建FastAPI应用
app = FastAPI(
    title="北冥智学注册演示",
    description="BMI User Registration Demo",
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

# Pydantic模型
class UserProfile(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str = None
    grade_level: int = None
    school_id: str = None
    language_preference: str = "zh"

class UserRegistration(BaseModel):
    username: str = Field(..., description="用户名/邮箱")
    password: str = Field(..., min_length=6, description="用户密码")
    role: str = Field("student", description="用户角色")
    profile: UserProfile = Field(..., description="用户档案")

class LoginRequest(BaseModel):
    username: str
    password: str

# 模拟用户数据存储 (实际应用中会使用Supabase)
users_db = {}

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "北冥智学用户注册演示服务",
        "description": "BMI User Registration Demo",
        "endpoints": {
            "register": "/register",
            "login": "/login", 
            "users": "/users",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "BMI Registration Demo",
        "timestamp": datetime.now().isoformat(),
        "registered_users": len(users_db)
    }

@app.post("/register")
@app.post("/auth/register")
async def register_user(user: UserRegistration):
    """用户注册"""
    try:
        # 检查用户名是否已存在
        if user.username in users_db:
            raise HTTPException(status_code=400, detail="用户名已被注册")
        
        # 创建用户记录
        user_id = str(uuid.uuid4())
        full_name = f"{user.profile.first_name} {user.profile.last_name}"
        user_record = {
            "id": user_id,
            "username": user.username,
            "email": user.username,  # 假设username就是email
            "full_name": full_name,
            "role": user.role,
            "profile": user.profile.model_dump(),
            "created_at": datetime.now().isoformat(),
            "status": "active"
        }
        
        # 保存到模拟数据库
        users_db[user.username] = user_record
        
        return {
            "access_token": "demo-jwt-token-" + user_id[:8],
            "token_type": "bearer",
            "user": {
                "id": user_id,
                "username": user.username,
                "email": user.username,
                "role": user.role,
                "profile": user.profile.model_dump(),
                "created_at": user_record["created_at"],
                "updated_at": user_record["created_at"]
            }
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
        # 检查用户是否存在
        if login.username not in users_db:
            raise HTTPException(status_code=401, detail="用户不存在")
        
        user = users_db[login.username]
        
        # 简化验证 (实际应用中需要密码哈希验证)
        return {
            "success": True,
            "message": "登录成功",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "full_name": user["full_name"],
                "role": user["role"]
            },
            "token": "demo-jwt-token-" + user["id"][:8]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"登录失败: {str(e)}")

@app.get("/users")
async def get_users():
    """获取用户列表 (演示用)"""
    return {
        "total": len(users_db),
        "users": [
            {
                "email": user["email"],
                "full_name": user["full_name"],
                "role": user["role"],
                "created_at": user["created_at"]
            }
            for user in users_db.values()
        ]
    }

@app.get("/users/{user_id}")
async def get_user_profile(user_id: str):
    """获取用户档案"""
    for user in users_db.values():
        if user["id"] == user_id:
            return {
                "success": True,
                "user": user
            }
    
    raise HTTPException(status_code=404, detail="用户未找到")

if __name__ == "__main__":
    print("🚀 启动北冥智学用户注册演示服务")
    print("📋 功能演示:")
    print("   ✅ 用户注册 (POST /register)")
    print("   ✅ 用户登录 (POST /login)")  
    print("   ✅ 用户列表 (GET /users)")
    print("   ✅ 健康检查 (GET /health)")
    print("\n🌐 访问地址:")
    print("   - API文档: http://localhost:8002/docs")
    print("   - 服务根路径: http://localhost:8002")
    print("\n💡 注册示例:")
    print("   curl -X POST http://localhost:8002/register \\")
    print("   -H 'Content-Type: application/json' \\")
    print("   -d '{\"email\":\"teacher@bmi.com\",\"password\":\"123456\",\"full_name\":\"张老师\",\"role\":\"teacher\"}'")
    
    uvicorn.run(app, host="0.0.0.0", port=8003)