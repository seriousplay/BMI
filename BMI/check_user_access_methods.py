#!/usr/bin/env python3
"""
检查获取所有用户的不同方法
Check different methods to get all users
"""

import requests
import json

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

def login_admin():
    """登录管理员"""
    try:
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
            return response.json()
        else:
            print(f"❌ 登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 登录错误: {e}")
        return None

def test_admin_users_api(auth_data):
    """测试管理员用户API"""
    print("\n1️⃣ 测试 Admin Users API...")
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {auth_data.get('access_token')}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(
        f"{SUPABASE_URL}/auth/v1/admin/users",
        headers=headers
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        users = response.json()
        print(f"✅ 找到 {len(users.get('users', []))} 个用户")
        return users.get('users', [])
    else:
        print(f"❌ 失败: {response.text}")
        return None

def test_profiles_rls(auth_data):
    """测试profiles表的RLS策略"""
    print("\n2️⃣ 测试 Profiles 表 RLS 策略...")
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {auth_data.get('access_token')}",
        "Content-Type": "application/json"
    }
    
    # 尝试查询所有profiles
    response = requests.get(
        f"{SUPABASE_URL}/rest/v1/profiles?select=*",
        headers=headers
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        profiles = response.json()
        print(f"✅ 找到 {len(profiles)} 个档案")
        return profiles
    else:
        print(f"❌ 失败: {response.text}")
        return None

def test_custom_function(auth_data):
    """测试自定义函数（如果存在）"""
    print("\n3️⃣ 测试自定义函数...")
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {auth_data.get('access_token')}",
        "Content-Type": "application/json"
    }
    
    # 尝试调用可能存在的自定义函数
    functions_to_try = [
        "get_all_users",
        "list_users", 
        "admin_get_users"
    ]
    
    for func_name in functions_to_try:
        try:
            response = requests.post(
                f"{SUPABASE_URL}/rest/v1/rpc/{func_name}",
                headers=headers,
                json={}
            )
            
            print(f"函数 {func_name}: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 函数 {func_name} 返回数据: {data}")
                return data
            elif response.status_code != 404:
                print(f"⚠️  函数 {func_name} 错误: {response.text}")
        except Exception as e:
            print(f"❌ 函数 {func_name} 异常: {e}")
    
    return None

def create_test_users(auth_data):
    """创建一些测试用户来演示"""
    print("\n4️⃣ 尝试创建测试用户...")
    
    test_users = [
        {
            "email": "teacher1@beiming.ai",
            "password": "teacher123",
            "role": "teacher"
        },
        {
            "email": "student1@beiming.ai", 
            "password": "student123",
            "role": "student"
        }
    ]
    
    for user_data in test_users:
        try:
            headers = {
                "apikey": SUPABASE_ANON_KEY,
                "Content-Type": "application/json"
            }
            
            signup_data = {
                "email": user_data["email"],
                "password": user_data["password"],
                "data": {
                    "role": user_data["role"],
                    "username": user_data["email"].split("@")[0]
                }
            }
            
            response = requests.post(
                f"{SUPABASE_URL}/auth/v1/signup",
                headers=headers,
                json=signup_data
            )
            
            print(f"创建用户 {user_data['email']}: {response.status_code}")
            if response.status_code == 200:
                print(f"✅ 用户 {user_data['email']} 创建成功")
            else:
                print(f"⚠️  用户 {user_data['email']} 创建失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 创建用户异常: {e}")

def main():
    print("🎯 检查获取所有用户的方法")
    print("=" * 50)
    
    # 登录管理员
    auth_data = login_admin()
    if not auth_data:
        print("❌ 无法登录，退出测试")
        return
    
    print(f"✅ 管理员登录成功")
    
    # 测试不同的获取用户方法
    admin_users = test_admin_users_api(auth_data)
    profiles = test_profiles_rls(auth_data)
    custom_func = test_custom_function(auth_data)
    
    # 如果没有足够的用户，创建一些测试用户
    if not admin_users and len(profiles or []) < 2:
        create_test_users(auth_data)
        print("\n🔄 重新测试获取用户...")
        admin_users = test_admin_users_api(auth_data)
        profiles = test_profiles_rls(auth_data)
    
    # 总结
    print("\n📊 测试结果总结:")
    print(f"   Admin API: {'✅ 可用' if admin_users else '❌ 不可用'}")
    print(f"   Profiles表: {'✅ 可用' if profiles else '❌ 不可用'}")
    print(f"   自定义函数: {'✅ 可用' if custom_func else '❌ 不可用'}")
    
    if admin_users:
        print(f"\n🎉 建议使用 Admin API，找到 {len(admin_users)} 个用户")
    elif profiles:
        print(f"\n🎉 建议使用 Profiles表，找到 {len(profiles)} 个档案")
    elif custom_func:
        print(f"\n🎉 建议使用自定义函数")
    else:
        print("\n💡 建议:")
        print("   1. 获取Service Role Key以访问Admin API")
        print("   2. 配置RLS策略允许管理员查看所有profiles")
        print("   3. 创建自定义PostgreSQL函数")
        print("   4. 手动创建更多测试用户")

if __name__ == "__main__":
    main()