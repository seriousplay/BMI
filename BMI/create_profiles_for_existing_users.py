#!/usr/bin/env python3
"""
为现有用户创建profiles记录
Create profiles records for existing users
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

def create_profile_for_user(user_auth):
    """为用户创建profile记录"""
    try:
        user = user_auth.get('user', {})
        access_token = user_auth.get('access_token')
        
        print(f"📝 为用户 {user.get('email')} 创建profile...")
        
        # 基础的profile数据（只使用确实存在的字段）
        profile_data = {
            "id": user.get('id')
        }
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }
        
        response = requests.post(
            f"{SUPABASE_URL}/rest/v1/profiles",
            headers=headers,
            json=profile_data
        )
        
        print(f"Profile创建状态: {response.status_code}")
        if response.status_code in [200, 201]:
            print(f"✅ Profile创建成功: {user.get('email')}")
            return True
        elif response.status_code == 409:
            print(f"ℹ️  Profile已存在: {user.get('email')}")
            return True
        else:
            print(f"❌ Profile创建失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"💥 创建profile错误: {e}")
        return False

def main():
    print("🎯 为现有用户创建profiles记录")
    print("=" * 50)
    
    # 已知的用户账户
    known_users = [
        {"email": "admin@beiming.ai", "password": "admin123", "role": "admin"},
        {"email": "teacher1@beiming.ai", "password": "teacher123", "role": "teacher"},
        {"email": "student1@beiming.ai", "password": "student123", "role": "student"}
    ]
    
    success_count = 0
    
    for user_info in known_users:
        print(f"\n🔐 处理用户: {user_info['email']}")
        
        # 登录用户
        auth_data = login_user(user_info["email"], user_info["password"])
        
        if auth_data:
            # 创建profile
            if create_profile_for_user(auth_data):
                success_count += 1
    
    print(f"\n📊 处理结果:")
    print(f"   总用户数: {len(known_users)}")
    print(f"   成功处理: {success_count}")
    
    # 检查最终的profiles表
    if success_count > 0:
        print(f"\n🔍 检查最终的profiles表...")
        
        # 使用admin账户检查
        admin_auth = login_user("admin@beiming.ai", "admin123")
        if admin_auth:
            headers = {
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {admin_auth.get('access_token')}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(
                f"{SUPABASE_URL}/rest/v1/profiles?select=*",
                headers=headers
            )
            
            if response.status_code == 200:
                profiles = response.json()
                print(f"✅ Profiles表现在有 {len(profiles)} 条记录")
                for profile in profiles:
                    print(f"   - Profile ID: {profile.get('id')}")
            else:
                print(f"❌ 无法查询profiles表: {response.text}")
    
    if success_count >= 2:
        print(f"\n🎉 现在用户管理页面应该能显示多个用户了！")
        print(f"🌐 访问: http://localhost:5176/admin/user-management")
    else:
        print(f"\n⚠️  仍然只有一个用户可见，可能需要其他解决方案")

if __name__ == "__main__":
    main()