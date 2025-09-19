#!/usr/bin/env python3
"""
创建测试用户档案 - 为现有管理员用户创建档案记录
Create Test User Profiles - Create profile records for existing admin users
"""

import requests
import json
from typing import Dict, Any

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

def login_admin():
    """登录管理员获取访问令牌"""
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
            return {
                'user_id': user.get('id'),
                'access_token': auth_data.get('access_token'),
                'user': user
            }
        else:
            print(f"❌ 登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 登录时发生错误: {e}")
        return None

def create_admin_profile(user_info):
    """为管理员创建档案记录"""
    if not user_info:
        print("⚠️  无有效用户信息，跳过档案创建")
        return False
        
    try:
        print("📝 创建管理员用户档案...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {user_info['access_token']}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }
        
        user = user_info['user']
        metadata = user.get('user_metadata', {})
        
        # 简化的档案数据 - 只使用确实存在的字段
        profile_data = {
            "id": user_info['user_id'],
            # 如果表只有基础字段，我们先尝试这些
        }
        
        # 先检查我们可以插入什么字段
        print("🔍 检查表结构...")
        test_response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*&limit=0",
            headers=headers
        )
        
        print(f"表结构检查状态: {test_response.status_code}")
        
        # 尝试创建档案
        response = requests.post(
            f"{SUPABASE_URL}/rest/v1/profiles",
            headers=headers,
            json=profile_data
        )
        
        print(f"档案创建状态: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code in [200, 201]:
            print("✅ 管理员档案创建成功")
            return True
        elif response.status_code == 409:
            print("ℹ️  档案已存在，尝试查询现有档案")
            return True
        else:
            print(f"⚠️  创建失败: {response.text}")
            # 尝试使用更基础的数据结构
            if "does not exist" in response.text:
                print("🔧 检测到字段不存在，尝试基础档案...")
                basic_profile = {"id": user_info['user_id']}
                basic_response = requests.post(
                    f"{SUPABASE_URL}/rest/v1/profiles",
                    headers=headers,
                    json=basic_profile
                )
                print(f"基础档案创建状态: {basic_response.status_code}")
                print(f"基础档案响应: {basic_response.text}")
                return basic_response.status_code in [200, 201, 409]
            return False
            
    except Exception as e:
        print(f"💥 创建档案时发生错误: {e}")
        return False

def check_profiles():
    """检查创建的档案"""
    try:
        print("\n📋 检查创建的档案...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*",
            headers=headers
        )
        
        if response.status_code == 200:
            profiles = response.json()
            print(f"✅ 找到 {len(profiles)} 个用户档案")
            for profile in profiles:
                print(f"   - 用户ID: {profile.get('id', 'N/A')}")
                print(f"     创建时间: {profile.get('created_at', 'N/A')}")
                print()
            return True
        else:
            print(f"❌ 检查档案失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"💥 检查档案时发生错误: {e}")
        return False

def main():
    """主函数"""
    print("🎯 北冥智学 - 创建测试用户档案")
    print("=" * 50)
    
    # 1. 管理员登录
    user_info = login_admin()
    
    # 2. 创建管理员档案
    if user_info:
        profile_created = create_admin_profile(user_info)
    else:
        profile_created = False
    
    # 3. 检查结果
    check_profiles()
    
    # 总结
    print("\n📊 执行结果:")
    print(f"   🔐 管理员登录: {'✅ 成功' if user_info else '❌ 失败'}")
    print(f"   📝 档案创建: {'✅ 成功' if profile_created else '❌ 失败'}")
    
    if user_info and profile_created:
        print("\n🎉 现在可以在前端看到真实用户数据了！")
        print("🌐 访问: http://localhost:5176/admin/user-management")
    else:
        print("\n⚠️  需要手动检查数据库设置")

if __name__ == "__main__":
    main()