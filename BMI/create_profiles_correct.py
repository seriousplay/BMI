#!/usr/bin/env python3
"""
正确创建profiles记录
Create profiles records correctly
"""

import requests
import json

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

def login_user(email, password):
    """登录用户"""
    try:
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Content-Type": "application/json"
        }
        
        login_data = {
            "email": email,
            "password": password
        }
        
        response = requests.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            headers=headers,
            json=login_data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ 登录失败 {email}: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 登录错误 {email}: {e}")
        return None

def create_profile_correct(user_auth, user_info):
    """使用正确格式创建profile"""
    user = user_auth.get('user', {})
    access_token = user_auth.get('access_token')
    
    print(f"📝 为用户 {user.get('email')} 创建profile...")
    
    # 使用正确的字段组合
    profile_data = {
        "id": user.get('id'),
        "user_id": user.get('id'),  # 添加必需的user_id字段
        "email": user.get('email'),
        "username": user_info.get('username', user.get('email', '').split('@')[0]),
        "role": user_info.get('role', 'user'),
        "permissions": user_info.get('permissions', []),
        "status": "active",
        "full_name": user_info.get('full_name', ''),  # 必需字段
        "first_name": user_info.get('first_name', ''),
        "last_name": user_info.get('last_name', ''),
        "is_admin": user_info.get('is_admin', False),
        "is_super_admin": user_info.get('is_super_admin', False),
        "admin_level": user_info.get('admin_level'),
        "last_login_at": user.get('last_sign_in_at')
    }
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    
    try:
        response = requests.post(
            f"{SUPABASE_URL}/rest/v1/profiles",
            headers=headers,
            json=profile_data
        )
        
        print(f"Profile创建状态: {response.status_code}")
        if response.status_code in [200, 201]:
            created_data = response.json()
            print(f"✅ Profile创建成功: {user.get('email')}")
            if created_data:
                print(f"   创建的记录: {created_data[0].get('username')} ({created_data[0].get('role')})")
            return True
        elif response.status_code == 409:
            print(f"ℹ️  Profile已存在: {user.get('email')}")
            return True
        else:
            error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            print(f"❌ 创建失败: {error_data}")
            return False
            
    except Exception as e:
        print(f"💥 创建profile错误: {e}")
        return False

def verify_profiles(admin_auth):
    """验证创建的profiles"""
    print("\n📊 验证创建的profiles...")
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {admin_auth.get('access_token')}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*",
            headers=headers
        )
        
        if response.status_code == 200:
            profiles = response.json()
            print(f"✅ 验证成功，profiles表现在有 {len(profiles)} 条记录")
            
            for profile in profiles:
                print(f"   👤 {profile.get('username', 'N/A')} ({profile.get('email', 'N/A')}) - {profile.get('role', 'N/A')}")
                if profile.get('is_admin'):
                    print(f"      🔑 管理员权限")
                
            return len(profiles)
        else:
            print(f"❌ 验证失败: {response.text}")
            return 0
            
    except Exception as e:
        print(f"💥 验证错误: {e}")
        return 0

def main():
    print("🎯 正确创建用户profiles")
    print("=" * 50)
    
    # 用户信息
    users_info = [
        {
            "email": "admin@beiming.ai",
            "password": "admin123",
            "username": "admin",
            "role": "admin",
            "full_name": "系统管理员",
            "first_name": "系统",
            "last_name": "管理员",
            "is_admin": True,
            "is_super_admin": False,
            "admin_level": "admin",
            "permissions": [
                "system_config", "user_management", "ai_config",
                "prompt_management", "service_monitoring", "log_management",
                "content_management", "security_management"
            ]
        },
        {
            "email": "teacher1@beiming.ai",
            "password": "teacher123",
            "username": "teacher1",
            "role": "teacher",
            "full_name": "教师用户",
            "first_name": "教师",
            "last_name": "用户",
            "is_admin": False,
            "is_super_admin": False,
            "admin_level": None,
            "permissions": ["content_management", "student_management"]
        },
        {
            "email": "student1@beiming.ai",
            "password": "student123",
            "username": "student1",
            "role": "student",
            "full_name": "学生用户",
            "first_name": "学生",
            "last_name": "用户",
            "is_admin": False,
            "is_super_admin": False,
            "admin_level": None,
            "permissions": ["learning_access", "homework_submission"]
        }
    ]
    
    success_count = 0
    admin_auth = None
    
    for user_info in users_info:
        print(f"\n🔐 处理用户: {user_info['email']}")
        
        # 登录用户
        user_auth = login_user(user_info["email"], user_info["password"])
        
        if user_auth:
            # 保存admin认证信息用于后续验证
            if user_info['role'] == 'admin':
                admin_auth = user_auth
            
            # 创建profile
            if create_profile_correct(user_auth, user_info):
                success_count += 1
    
    # 验证结果
    if admin_auth:
        total_profiles = verify_profiles(admin_auth)
    else:
        total_profiles = 0
    
    # 总结
    print(f"\n🎯 创建结果总结:")
    print(f"   处理用户数: {len(users_info)}")
    print(f"   成功创建: {success_count}")
    print(f"   总profiles: {total_profiles}")
    
    if total_profiles >= 2:
        print(f"\n🎉 成功！现在可以测试用户管理页面了")
        print(f"🌐 前端访问: http://localhost:5176/admin/user-management")
        print(f"🔑 管理员登录: admin@beiming.ai / admin123")
        print(f"🧪 应该能看到 {total_profiles} 个用户")
    else:
        print(f"\n⚠️  创建成功的用户数不足")
        print(f"💡 需要检查RLS策略或表结构")

if __name__ == "__main__":
    main()