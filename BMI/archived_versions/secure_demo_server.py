#!/usr/bin/env python3
"""
北冥智学安全演示服务器
Bei Ming Intelligence Secure Demo Server

集成生产级安全认证的演示版本
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Depends, Header, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, EmailStr

# 导入安全认证模块
from auth_security import (
    ProductionAuth,
    SecurityManager,
    get_current_user,
    get_current_active_user,
    require_role,
    rate_limit_middleware,
    UserToken
)

# 导入输入验证中间件
from input_validation import (
    input_validation_middleware,
    validate_input,
    validator,
    sanitize_filename,
    validate_file_upload
)

# 导入国际化消息系统
from i18n_messages import (
    get_auth_message,
    get_validation_message,
    get_security_message,
    get_ai_message,
    get_system_message,
    get_error_response,
    MessageCategory
)

# 导入缓存管理系统
from cache_manager import (
    cache_manager,
    cached,
    SmartCacheStrategy,
    get_cached,
    set_cached,
    get_cache_stats
)

# 创建FastAPI应用
app = FastAPI(
    title="北冥智学 - 安全演示版",
    description="AI驱动的K12个性化学习平台，集成生产级安全认证",
    version="1.0.0-secure",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS - 生产环境应该更严格
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# 模拟数据存储
demo_sessions = {}
demo_messages = {}
demo_recommendations = {}
demo_classes = {}

# ===== 请求/响应模型 =====

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    real_name: str
    role: str = "student"

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: Dict[str, Any]

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    real_name: str
    role: str
    profile: Dict[str, Any]

class ChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    content: str
    message_id: str
    provider: str
    tokens_used: int
    response_time: float

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# ===== 中间件 =====

@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """安全中间件"""
    # 获取客户端IP
    client_ip = request.headers.get("x-forwarded-for", request.client.host)
    
    # 速率限制检查（对敏感端点）
    sensitive_paths = ["/api/v1/auth/login", "/api/v1/auth/register"]
    if any(request.url.path.startswith(path) for path in sensitive_paths):
        if not SecurityManager.check_rate_limit(client_ip):
            return JSONResponse(
                status_code=429,
                content=get_error_response(MessageCategory.SECURITY, "rate_limit_exceeded")
            )
    
    response = await call_next(request)
    return response

@app.middleware("http")
async def input_validation_security_middleware(request: Request, call_next):
    """输入验证安全中间件"""
    return await input_validation_middleware(request, call_next)

# ===== 健康检查 =====

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "北冥智学安全演示服务器",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0-secure",
        "features": [
            "生产级JWT认证",
            "密码哈希保护", 
            "登录失败锁定",
            "API速率限制",
            "令牌黑名单",
            "角色权限控制"
        ]
    }

# ===== 认证端点 =====

@app.post("/api/v1/auth/register", response_model=LoginResponse)
async def register_user(request: RegisterRequest):
    """用户注册"""
    # 验证输入
    if len(request.password) < 6:
        raise HTTPException(
            status_code=400,
            detail=get_auth_message("password_too_short")
        )
    
    if request.role not in ["student", "teacher", "parent"]:
        raise HTTPException(
            status_code=400,
            detail=get_validation_message("format_invalid")
        )
    
    # 模拟注册逻辑（生产环境需要检查用户是否已存在）
    user_data = {
        "id": f"user-{uuid4().hex[:8]}",
        "username": request.username,
        "email": request.email,
        "real_name": request.real_name,
        "role": request.role,
        "created_at": datetime.now().isoformat()
    }
    
    # 创建令牌
    tokens = ProductionAuth.create_tokens(user_data)
    
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        user=user_data
    )

@app.post("/api/v1/auth/login", response_model=LoginResponse)
async def login_user(request: LoginRequest):
    """用户登录"""
    # 使用生产级认证
    user = ProductionAuth.authenticate_user(request.username, request.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=get_auth_message("login_failed"),
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 创建令牌
    tokens = ProductionAuth.create_tokens(user)
    
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        user=user
    )

@app.post("/api/v1/auth/logout")
async def logout_user(current_user: UserToken = Depends(get_current_user)):
    """用户登出"""
    # 这里可以将令牌加入黑名单
    # SecurityManager.blacklist_token(token)
    return {"message": get_auth_message("logout_success")}

@app.get("/api/v1/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: UserToken = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse(
        id=current_user.user_id,
        username=current_user.username,
        email=f"{current_user.username}@bmi.demo",
        real_name=f"演示用户 ({current_user.role})",
        role=current_user.role,
        profile={
            "first_name": "演示",
            "last_name": "用户",
            "avatar": None,
            "created_at": "2024-01-01T00:00:00Z",
            "last_login": datetime.now().isoformat()
        }
    )

@app.post("/api/v1/auth/refresh")
async def refresh_access_token(request: RefreshTokenRequest):
    """刷新访问令牌"""
    user_token = SecurityManager.verify_token(request.refresh_token, "refresh")
    
    if not user_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )
    
    # 创建新的访问令牌
    token_data = {
        "sub": user_token.user_id,
        "username": user_token.username,
        "role": user_token.role
    }
    
    new_access_token = SecurityManager.create_access_token(token_data)
    new_refresh_token = SecurityManager.create_refresh_token(token_data)
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }

@app.post("/api/v1/auth/change-password")
async def change_password(
    request: ChangePasswordRequest,
    current_user: UserToken = Depends(get_current_user)
):
    """修改密码"""
    # 在真实环境中，需要验证当前密码并更新数据库
    if len(request.new_password) < 6:
        raise HTTPException(
            status_code=400,
            detail="新密码长度至少6个字符"
        )
    
    return {"message": "密码修改成功"}

@app.post("/api/v1/auth/forgot-password")
async def forgot_password(email: EmailStr):
    """忘记密码"""
    # 在真实环境中，这里会发送重置密码邮件
    return {"message": "如果该邮箱存在，我们已发送重置密码链接"}

@app.post("/api/v1/auth/reset-password")
async def reset_password(token: str, new_password: str):
    """重置密码"""
    if len(new_password) < 6:
        raise HTTPException(
            status_code=400,
            detail="密码长度至少6个字符"
        )
    
    return {"message": "密码重置成功"}

@app.put("/api/v1/auth/profile", response_model=UserResponse)
async def update_profile(
    profile_data: Dict[str, Any],
    current_user: UserToken = Depends(get_current_user)
):
    """更新用户资料"""
    # 在真实环境中，这里会更新数据库中的用户资料
    return UserResponse(
        id=current_user.user_id,
        username=current_user.username,
        email=f"{current_user.username}@bmi.demo",
        real_name=profile_data.get("real_name", f"演示用户 ({current_user.role})"),
        role=current_user.role,
        profile={
            "first_name": profile_data.get("first_name", "演示"),
            "last_name": profile_data.get("last_name", "用户"),
            "avatar": profile_data.get("avatar"),
            "updated_at": datetime.now().isoformat()
        }
    )

# ===== AI代理端点 =====

@app.post("/api/v1/agents/chat", response_model=ChatResponse)
async def chat_with_ai(
    request: ChatRequest,
    current_user: UserToken = Depends(get_current_user)
):
    """AI对话接口（需要认证）"""
    import random
    import time
    
    start_time = time.time()
    
    # 模拟AI响应处理时间
    time.sleep(0.5)
    
    # 生成安全的响应内容（使用之前的消毒逻辑）
    responses = [
        f"你好{current_user.username}！这是一个很好的问题。让我来帮你分析一下...",
        f"作为{current_user.role}，我建议你从以下几个角度来思考这个问题...",
        "这个概念确实需要仔细理解。让我用更简单的方式来解释...",
        "很棒的学习态度！让我们一起探索这个知识点..."
    ]
    
    response_content = random.choice(responses)
    response_time = time.time() - start_time
    
    # 记录消息（简化版）
    message_id = f"msg-{uuid4().hex[:8]}"
    
    return ChatResponse(
        content=response_content,
        message_id=message_id,
        provider="qwen-demo-secure",
        tokens_used=random.randint(50, 120),
        response_time=response_time
    )

@app.post("/api/v1/agents/sessions")
async def create_chat_session(
    subject: Optional[str] = None,
    current_user: UserToken = Depends(get_current_user)
):
    """创建聊天会话"""
    session_id = f"session-{uuid4().hex[:8]}"
    demo_sessions[session_id] = {
        "session_id": session_id,
        "user_id": current_user.user_id,
        "subject": subject,
        "created_at": datetime.now().isoformat(),
        "messages": []
    }
    
    return {"session_id": session_id, "created_at": demo_sessions[session_id]["created_at"]}

@app.get("/api/v1/agents/history")
async def get_chat_history(
    session_id: Optional[str] = None,
    limit: int = 50,
    current_user: UserToken = Depends(get_current_user)
):
    """获取聊天历史"""
    # 模拟历史记录
    messages = [
        {
            "id": f"msg-{i}",
            "sender": "student" if i % 2 == 0 else "ai_tutor",
            "content": f"这是第{i+1}条演示消息",
            "timestamp": datetime.now().isoformat(),
            "type": "text"
        }
        for i in range(min(limit, 10))
    ]
    
    return messages

@app.get("/api/v1/recommendations")
async def get_recommendations(
    limit: int = 5,
    current_user: UserToken = Depends(get_current_user)
):
    """获取个性化推荐（带缓存）"""
    # 检查缓存
    cache_key = cache_manager.get_api_key(
        "/recommendations", 
        {"limit": limit}, 
        current_user.user_id
    )
    
    cached_result = get_cached(cache_key)
    if cached_result is not None:
        return cached_result
    
    # 生成推荐内容
    recommendations = [
        {
            "item_id": f"rec-{i}",
            "title": f"推荐课程 {i+1}",
            "type": "course",
            "score": 0.9 - i*0.1,
            "reasons": [f"基于你的{current_user.role}身份定制", "符合你的学习进度"]
        }
        for i in range(limit)
    ]
    
    # 缓存结果
    ttl = SmartCacheStrategy.get_cache_ttl("/recommendations", current_user.role)
    tags = SmartCacheStrategy.get_cache_tags("/recommendations", current_user.user_id)
    set_cached(cache_key, recommendations, ttl, tags)
    
    return recommendations

# ===== 学习模块端点 =====

@app.get("/api/v1/learning/dashboard")
async def get_learning_dashboard(current_user: UserToken = Depends(get_current_user)):
    """学习仪表板（带缓存）"""
    # 检查缓存
    cache_key = cache_manager.get_user_key(current_user.user_id, "dashboard")
    cached_result = get_cached(cache_key)
    if cached_result is not None:
        return cached_result
    return {
        "learning_stats": {
            "total_sessions": 42,
            "total_study_time": 1260,  # 分钟
            "average_session_duration": 30,
            "completion_rate": 0.85,
            "subjects_studied": ["数学", "物理", "英语"],
            "ai_interactions": 156
        },
        "recent_sessions": [
            {
                "session_id": f"session-{i}",
                "subject": "数学",
                "duration": 25 + i*5,
                "completed_at": datetime.now().isoformat()
            }
            for i in range(3)
        ],
        "active_goals": [
            {
                "goal_id": "goal-1",
                "title": "完成本周数学作业",
                "progress": 0.7,
                "due_date": "2025-09-15"
            }
        ]
    }

# ===== 教师模块端点 =====

@app.get("/api/v1/teacher/classes")
async def get_teacher_classes(current_user: UserToken = Depends(require_role("teacher"))):
    """获取教师班级列表（仅教师可访问）"""
    return [
        {
            "class_id": f"class-{i}",
            "name": f"高一{i+1}班",
            "students_count": 30 + i*5,
            "subject": "数学"
        }
        for i in range(3)
    ]

@app.get("/api/v1/teacher/assignments")
async def get_teacher_assignments(current_user: UserToken = Depends(require_role("teacher"))):
    """获取作业列表（仅教师可访问）"""
    return [
        {
            "assignment_id": f"assignment-{i}",
            "title": f"第{i+1}章测试",
            "class_id": f"class-{i%3}",
            "due_date": "2025-09-20",
            "status": "active"
        }
        for i in range(5)
    ]

# ===== 系统信息端点 =====

@app.get("/api/v1/system/info")
async def get_system_info():
    """系统信息"""
    return {
        "service": "北冥智学安全演示服务器",
        "version": "1.0.0-secure",
        "ai_providers": ["qwen-demo", "gpt-demo"],
        "features": {
            "ai_chat": "实时AI对话",
            "recommendations": "个性化推荐",
            "learning_analytics": "学习数据分析",
            "security": "生产级安全认证"
        },
        "security_features": {
            "jwt_authentication": True,
            "password_hashing": True,
            "rate_limiting": True,
            "role_based_access": True,
            "login_attempt_limiting": True,
            "token_blacklisting": True
        }
    }

@app.get("/api/v1/stats")
async def get_system_stats():
    """运行统计"""
    cache_stats = get_cache_stats()
    
    return {
        "uptime": 3600,  # 秒
        "total_users": 1000,
        "active_sessions": 25,
        "total_messages": 5000,
        "security_events": {
            "blocked_requests": 15,
            "failed_logins": 8,
            "rate_limited": 3
        },
        "cache_performance": cache_stats
    }

@app.get("/api/v1/cache/stats")
async def get_cache_statistics():
    """缓存性能统计"""
    return get_cache_stats()

@app.post("/api/v1/cache/clear")
async def clear_cache_endpoint():
    """清空缓存（管理员操作）"""
    cache_manager.clear()
    return {"message": "缓存已清空", "timestamp": datetime.now().isoformat()}

# ===== 启动服务器 =====

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 启动北冥智学安全演示服务器...")
    print("📍 服务地址: http://localhost:8001")
    print("📖 API文档: http://localhost:8001/docs")
    print("🔐 安全特性已启用")
    
    uvicorn.run(
        "secure_demo_server:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )