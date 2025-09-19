#!/usr/bin/env python3
"""
使用现有表结构创建基础profiles记录
Create basic profiles using existing table structure
"""

import requests
import json

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

def check_table_structure():
    """检查当前表结构"""
    print("🔍 检查profiles表结构...")
    
    try:
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Content-Type": "application/json"
        }
        
        # 尝试查询表，看看有哪些字段
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*&limit=0",
            headers=headers
        )
        
        print(f"表结构查询状态: {response.status_code}")
        if response.status_code == 200:
            print("✅ 可以访问profiles表")
            return True
        else:
            print(f"❌ 无法访问: {response.text}")
            return False
            
    except Exception as e:
        print(f"💥 检查错误: {e}")
        return False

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

def create_basic_profile(user_auth, role_info):
    """创建基础profile记录（只使用现有字段）"""
    user = user_auth.get('user', {})
    access_token = user_auth.get('access_token')
    
    print(f"📝 为用户 {user.get('email')} 创建基础profile...")
    
    # 只使用确实存在的字段
    profile_data = {
        "id": user.get('id')
        # 暂时只插入ID，其他字段可能不存在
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
            print(f"✅ 基础Profile创建成功: {user.get('email')}")
            return True
        elif response.status_code == 409:
            print(f"ℹ️  Profile已存在: {user.get('email')}")
            return True
        else:
            error_text = response.text
            print(f"❌ 创建失败: {error_text}")
            
            # 分析错误，看看是否是RLS策略问题
            if "row-level security policy" in error_text:
                print("   🔒 这是RLS策略限制，我们需要管理员权限")
                return False
            elif "does not exist" in error_text:
                print("   📋 字段不存在，需要扩展表结构")
                return False
            else:
                return False
            
    except Exception as e:
        print(f"💥 创建profile错误: {e}")
        return False

def create_profiles_with_admin(admin_auth):
    """使用管理员权限为所有用户创建profiles"""
    print("\n👑 使用管理员权限创建profiles...")
    
    # 所有已知用户
    users = [
        {"email": "admin@beiming.ai", "password": "admin123", "role": "admin"},
        {"email": "teacher1@beiming.ai", "password": "teacher123", "role": "teacher"},
        {"email": "student1@beiming.ai", "password": "student123", "role": "student"}
    ]
    
    admin_headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {admin_auth.get('access_token')}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    
    success_count = 0
    
    for user_info in users:
        print(f"\n处理用户: {user_info['email']}")
        
        # 先登录获取用户ID
        user_auth = login_user(user_info["email"], user_info["password"])
        if user_auth:
            user = user_auth.get('user', {})
            
            # 使用管理员权限创建基础profile
            basic_profile = {
                "id": user.get('id')
            }
            
            try:
                response = requests.post(
                    f"{SUPABASE_URL}/rest/v1/profiles",
                    headers=admin_headers,
                    json=basic_profile
                )
                
                if response.status_code in [200, 201]:
                    print(f"✅ 管理员创建Profile成功: {user_info['email']}")
                    success_count += 1
                elif response.status_code == 409:
                    print(f"ℹ️  Profile已存在: {user_info['email']}")
                    success_count += 1
                else:
                    print(f"❌ 管理员创建失败: {response.text}")
                    
            except Exception as e:
                print(f"💥 管理员创建错误: {e}")
    
    return success_count

def verify_final_state(admin_auth):
    """验证最终状态"""
    print("\n📊 验证最终状态...")
    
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
            print(f"✅ 最终profiles表有 {len(profiles)} 条记录")
            
            if profiles:
                print("📋 当前profiles:")
                for profile in profiles:
                    print(f"   - ID: {profile.get('id')}")
                    # 显示所有可用字段
                    for key, value in profile.items():
                        if key != 'id':
                            print(f"     {key}: {value}")
                    print()
            
            return len(profiles)
        else:
            print(f"❌ 验证失败: {response.text}")
            return 0
            
    except Exception as e:
        print(f"💥 验证错误: {e}")
        return 0

def main():
    print("🎯 创建基础profiles记录")
    print("=" * 50)
    
    # 1. 检查表结构
    if not check_table_structure():
        print("❌ 无法访问profiles表，退出")
        return
    
    # 2. 登录管理员
    print("\n🔐 登录管理员...")
    admin_auth = login_user("admin@beiming.ai", "admin123")
    if not admin_auth:
        print("❌ 管理员登录失败，退出")
        return
    
    print("✅ 管理员登录成功")
    
    # 3. 尝试为管理员自己创建profile
    print("\n🧪 测试管理员自己创建profile...")
    admin_self_ok = create_basic_profile(admin_auth, {"role": "admin"})
    
    # 4. 如果失败，尝试使用管理员权限为所有用户创建
    if not admin_self_ok:
        profiles_count = create_profiles_with_admin(admin_auth)
    else:
        print("\n👥 管理员可以创建profile，为其他用户创建...")
        # 为其他用户创建profiles
        other_users = [
            {"email": "teacher1@beiming.ai", "password": "teacher123", "role": "teacher"},
            {"email": "student1@beiming.ai", "password": "student123", "role": "student"}
        ]
        
        profiles_count = 1  # 管理员已创建
        for user_info in other_users:
            user_auth = login_user(user_info["email"], user_info["password"])
            if user_auth and create_basic_profile(user_auth, user_info):
                profiles_count += 1
    
    # 5. 验证最终状态
    final_count = verify_final_state(admin_auth)
    
    # 6. 总结
    print("\n🎯 创建结果:")
    print(f"   成功创建: {final_count} 个profiles")
    
    if final_count >= 2:
        print(f"\n🎉 成功！现在可以测试用户管理了")
        print(f"🌐 前端: http://localhost:5176/admin/user-management")
        print(f"🔑 登录: admin@beiming.ai / admin123")
    else:
        print(f"\n⚠️  仍需要修复RLS策略")
        print(f"💡 下一步:")
        print(f"   1. 在Supabase Dashboard执行SQL脚本: fix_profiles_table.sql")
        print(f"   2. 重新运行此脚本")

if __name__ == "__main__":
    main()