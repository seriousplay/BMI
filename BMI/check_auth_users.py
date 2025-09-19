#!/usr/bin/env python3
"""
检查auth.users表中的用户数据
Check user data in auth.users table
"""

import requests
import json

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

def login_admin():
    """登录管理员获取用户信息"""
    try:
        print("🔐 管理员登录...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Content-Type": "application/json"
        }
        
        login_data = {
            "email": "admin@beiming.ai",
            "password": "admin123"
        }
        
        response = requests.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            headers=headers,
            json=login_data
        )
        
        if response.status_code == 200:
            auth_data = response.json()
            user = auth_data.get('user', {})
            print(f"✅ 登录成功: {user.get('email')}")
            print(f"📋 用户详细信息:")
            print(f"   ID: {user.get('id')}")
            print(f"   Email: {user.get('email')}")
            print(f"   Created: {user.get('created_at')}")
            print(f"   Last Sign In: {user.get('last_sign_in_at')}")
            print(f"   User Metadata: {user.get('user_metadata', {})}")
            print(f"   App Metadata: {user.get('app_metadata', {})}")
            return auth_data
        else:
            print(f"❌ 登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 登录时发生错误: {e}")
        return None

def check_user_with_token(auth_data):
    """使用访问令牌检查用户信息"""
    try:
        print("\n🔍 使用访问令牌获取用户信息...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {auth_data.get('access_token')}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{SUPABASE_URL}/auth/v1/user",
            headers=headers
        )
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ 获取用户信息成功:")
            print(f"   ID: {user_data.get('id')}")
            print(f"   Email: {user_data.get('email')}")
            print(f"   Role: {user_data.get('role', 'No role')}")
            print(f"   User Metadata: {json.dumps(user_data.get('user_metadata', {}), indent=2, ensure_ascii=False)}")
            return user_data
        else:
            print(f"❌ 获取用户信息失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 获取用户信息时发生错误: {e}")
        return None

def list_all_users_admin(auth_data):
    """尝试获取所有用户（需要管理员权限）"""
    try:
        print("\n👥 尝试获取所有用户...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {auth_data.get('access_token')}",
            "Content-Type": "application/json"
        }
        
        # 尝试访问admin API (通常需要服务角色密钥)
        response = requests.get(
            f"{SUPABASE_URL}/auth/v1/admin/users",
            headers=headers
        )
        
        print(f"Admin Users API Status: {response.status_code}")
        if response.status_code == 200:
            users = response.json()
            print(f"✅ 找到 {len(users.get('users', []))} 个用户:")
            for user in users.get('users', []):
                print(f"   - {user.get('email')} ({user.get('id')})")
            return users
        else:
            print(f"⚠️  无法访问管理员API: {response.text}")
            print("   这是正常的，因为我们使用的是匿名密钥，不是服务角色密钥")
            return None
            
    except Exception as e:
        print(f"💥 获取所有用户时发生错误: {e}")
        return None

def check_profiles_table(auth_data):
    """检查profiles表"""
    try:
        print("\n📋 检查profiles表...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {auth_data.get('access_token')}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*",
            headers=headers
        )
        
        print(f"Profiles Table Status: {response.status_code}")
        if response.status_code == 200:
            profiles = response.json()
            print(f"✅ profiles表中有 {len(profiles)} 条记录")
            for profile in profiles:
                print(f"   - Profile ID: {profile.get('id')}")
                print(f"     Data: {profile}")
            return profiles
        else:
            print(f"❌ 无法访问profiles表: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 检查profiles表时发生错误: {e}")
        return None

def main():
    """主函数"""
    print("🎯 检查Supabase用户数据")
    print("=" * 50)
    
    # 1. 管理员登录
    auth_data = login_admin()
    
    if auth_data:
        # 2. 使用令牌获取用户信息
        user_data = check_user_with_token(auth_data)
        
        # 3. 尝试获取所有用户
        all_users = list_all_users_admin(auth_data)
        
        # 4. 检查profiles表
        profiles = check_profiles_table(auth_data)
        
        # 总结
        print("\n📊 数据总结:")
        print(f"   🔐 当前用户: {'✅ 已认证' if user_data else '❌ 未认证'}")
        print(f"   👥 所有用户: {'✅ 可访问' if all_users else '❌ 权限不足'}")
        print(f"   📋 Profiles表: {'✅ 有数据' if profiles else '❌ 无数据'}")
        
        if user_data and not profiles:
            print("\n💡 建议:")
            print("   - 用户在auth.users中存在，但profiles表为空")
            print("   - 需要创建profiles表记录或修改前端逻辑直接从auth获取用户")
            print("   - 当前的userManagementService已经有fallback机制")
    else:
        print("\n⚠️  无法获取用户数据")

if __name__ == "__main__":
    main()