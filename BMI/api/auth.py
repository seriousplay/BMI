# 北冥智学 - 认证相关API路由

from typing import Dict, Any
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

# 模拟用户数据存储
demo_users = {}


@router.post("/register")
async def register_demo(user_data: Dict[str, str]):
    """用户注册演示接口"""
    
    required_fields = ["username", "email", "password", "real_name"]
    for field in required_fields:
        if field not in user_data:
            raise HTTPException(status_code=400, detail=f"缺少必需字段: {field}")
    
    # 检查用户名是否已存在
    if any(user.get("username") == user_data["username"] for user in demo_users.values()):
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 检查邮箱是否已存在
    if any(user.get("email") == user_data["email"] for user in demo_users.values()):
        raise HTTPException(status_code=400, detail="邮箱已存在")
    
    user_id = f"user_{len(demo_users) + 1}"
    demo_users[user_id] = {
        "id": user_id,
        "username": user_data["username"],
        "email": user_data["email"],
        "real_name": user_data["real_name"],
        "role": "student",
        "password_hash": f"hash_{user_data['password']}",  # 实际应用中应该使用真实的密码哈希
        "created_at": "2024-01-01T00:00:00",
        "last_login": None,
        "is_active": True
    }
    
    return {
        "message": "注册成功",
        "user": {
            "id": user_id,
            "username": user_data["username"],
            "email": user_data["email"],
            "real_name": user_data["real_name"],
            "role": "student"
        },
        "access_token": f"demo_token_{user_id}",
        "token_type": "bearer"
    }


@router.post("/login")
async def login_demo(credentials: Dict[str, str]):
    """用户登录演示接口"""
    
    username = credentials.get("username")
    password = credentials.get("password")
    
    if not username or not password:
        raise HTTPException(status_code=400, detail="用户名和密码不能为空")
    
    # 演示用户验证
    demo_accounts = {
        "demo_student": {"password": "123456", "role": "student", "name": "演示学生"},
        "demo_teacher": {"password": "teacher123", "role": "teacher", "name": "演示老师"},
        "demo_parent": {"password": "parent123", "role": "parent", "name": "演示家长"},
        "admin": {"password": "admin123", "role": "admin", "name": "系统管理员"}
    }
    
    if username in demo_accounts and demo_accounts[username]["password"] == password:
        account = demo_accounts[username]
        return {
            "access_token": f"demo_token_{username}",
            "token_type": "bearer",
            "expires_in": 3600,
            "user": {
                "id": username,
                "username": username,
                "email": f"{username}@beiming.ai",
                "real_name": account["name"],
                "role": account["role"]
            }
        }
    else:
        raise HTTPException(status_code=401, detail="用户名或密码错误")


@router.post("/logout")
async def logout_demo():
    """用户登出演示接口"""
    return {"message": "登出成功"}


@router.get("/me")
async def get_current_user_demo():
    """获取当前用户信息演示接口"""
    # 在实际应用中，这里应该从JWT token中解析用户信息
    return {
        "id": "demo_student",
        "username": "demo_student", 
        "email": "demo_student@beiming.ai",
        "real_name": "演示学生",
        "role": "student",
        "avatar": None,
        "preferences": {
            "language": "zh-CN",
            "theme": "light",
            "notifications": True
        },
        "subscription": {
            "plan": "basic",
            "expires_at": "2024-12-31T23:59:59"
        }
    }


@router.post("/refresh")
async def refresh_token_demo():
    """刷新访问令牌演示接口"""
    return {
        "access_token": "new_demo_token_12345",
        "token_type": "bearer",
        "expires_in": 3600
    }


@router.post("/change-password")
async def change_password_demo(password_data: Dict[str, str]):
    """修改密码演示接口"""
    return {"message": "密码修改成功"}


@router.post("/forgot-password") 
async def forgot_password_demo(email_data: Dict[str, str]):
    """忘记密码演示接口"""
    return {"message": "重置密码邮件已发送"}


@router.post("/reset-password")
async def reset_password_demo(reset_data: Dict[str, str]):
    """重置密码演示接口"""
    return {"message": "密码重置成功"}


@router.put("/profile")
async def update_profile_demo(profile_data: Dict[str, Any]):
    """更新用户资料演示接口"""
    return {
        "message": "资料更新成功",
        "user": {
            **profile_data,
            "id": "demo_student",
            "username": "demo_student"
        }
    }