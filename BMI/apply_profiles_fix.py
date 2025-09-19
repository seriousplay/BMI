#!/usr/bin/env python3
"""
应用profiles表修复
Apply profiles table fixes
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
            print("✅ 管理员登录成功")
            return response.json()
        else:
            print(f"❌ 登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"💥 登录错误: {e}")
        return None

def test_profile_creation(auth_data):
    """测试创建profile记录"""
    print("\n🧪 测试profile记录创建...")
    
    user = auth_data.get('user', {})
    access_token = auth_data.get('access_token')
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    
    # 测试数据 - 管理员用户profile
    profile_data = {
        "id": user.get('id'),
        "email": user.get('email'),
        "username": user.get('user_metadata', {}).get('username', 'admin'),
        "role": user.get('user_metadata', {}).get('role', 'admin'),
        "permissions": user.get('user_metadata', {}).get('permissions', []),
        "status": "active",
        "full_name": user.get('user_metadata', {}).get('full_name', '系统管理员'),
        "first_name": user.get('user_metadata', {}).get('first_name', '系统'),
        "last_name": user.get('user_metadata', {}).get('last_name', '管理员'),
        "is_admin": user.get('user_metadata', {}).get('is_admin', True),
        "is_super_admin": user.get('user_metadata', {}).get('is_super_admin', False),
        "admin_level": "admin",
        "last_login_at": user.get('last_sign_in_at')
    }
    
    try:
        response = requests.post(
            f"{SUPABASE_URL}/rest/v1/profiles",
            headers=headers,
            json=profile_data
        )
        
        print(f"创建profile状态: {response.status_code}")
        if response.status_code in [200, 201]:
            created_profile = response.json()
            print("✅ Profile创建成功!")
            print(f"   用户ID: {created_profile[0].get('id') if created_profile else 'N/A'}")
            print(f"   邮箱: {created_profile[0].get('email') if created_profile else 'N/A'}")
            print(f"   角色: {created_profile[0].get('role') if created_profile else 'N/A'}")
            return True
        elif response.status_code == 409:
            print("ℹ️  Profile已存在")
            return True
        else:
            print(f"❌ 创建失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"💥 创建profile错误: {e}")
        return False

def create_other_user_profiles(admin_auth):
    """为其他已知用户创建profiles"""
    print("\n👥 为其他用户创建profiles...")
    
    # 其他已知用户
    other_users = [
        {
            "email": "teacher1@beiming.ai",
            "password": "teacher123",
            "expected_role": "teacher"
        },
        {
            "email": "student1@beiming.ai", 
            "password": "student123",
            "expected_role": "student"
        }
    ]
    
    admin_headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {admin_auth.get('access_token')}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    
    success_count = 0
    
    for user_info in other_users:
        print(f"\n处理用户: {user_info['email']}")
        
        # 尝试登录获取用户信息
        try:
            login_headers = {
                "apikey": SUPABASE_ANON_KEY,
                "Content-Type": "application/json"
            }
            
            login_response = requests.post(
                f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
                headers=login_headers,
                json={
                    "email": user_info["email"],
                    "password": user_info["password"]
                }
            )
            
            if login_response.status_code == 200:
                user_auth = login_response.json()
                user = user_auth.get('user', {})
                
                # 使用管理员权限创建profile
                profile_data = {
                    "id": user.get('id'),
                    "email": user.get('email'),
                    "username": user.get('email', '').split('@')[0],
                    "role": user_info['expected_role'],
                    "permissions": get_default_permissions(user_info['expected_role']),
                    "status": "active",
                    "full_name": f"{user_info['expected_role'].title()} User",
                    "first_name": user_info['expected_role'].title(),
                    "last_name": "User",
                    "is_admin": user_info['expected_role'] == 'admin',
                    "is_super_admin": False,
                    "admin_level": user_info['expected_role'] if user_info['expected_role'] == 'admin' else None,
                    "last_login_at": user.get('last_sign_in_at')
                }
                
                create_response = requests.post(
                    f"{SUPABASE_URL}/rest/v1/profiles",
                    headers=admin_headers,
                    json=profile_data
                )
                
                if create_response.status_code in [200, 201]:
                    print(f"✅ Profile创建成功: {user_info['email']}")
                    success_count += 1
                elif create_response.status_code == 409:
                    print(f"ℹ️  Profile已存在: {user_info['email']}")
                    success_count += 1
                else:
                    print(f"❌ Profile创建失败: {create_response.text}")
            else:
                print(f"❌ 用户登录失败: {login_response.text}")
                
        except Exception as e:
            print(f"💥 处理用户错误: {e}")
    
    return success_count

def get_default_permissions(role):
    """获取角色的默认权限"""
    permissions_map = {
        'admin': [
            'system_config', 'user_management', 'ai_config', 
            'prompt_management', 'service_monitoring', 'log_management',
            'content_management', 'security_management'
        ],
        'teacher': ['content_management', 'student_management'],
        'student': ['learning_access', 'homework_submission'],
        'parent': ['child_monitoring', 'progress_view']
    }
    return permissions_map.get(role, [])

def verify_profiles_table(auth_data):
    """验证profiles表状态"""
    print("\n📋 验证profiles表状态...")
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {auth_data.get('access_token')}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*",
            headers=headers
        )
        
        if response.status_code == 200:
            profiles = response.json()
            print(f"✅ Profiles表查询成功，找到 {len(profiles)} 条记录")
            
            for profile in profiles:
                print(f"   👤 {profile.get('username', 'N/A')} ({profile.get('email', 'N/A')}) - {profile.get('role', 'N/A')}")
            
            return len(profiles)
        else:
            print(f"❌ 查询失败: {response.text}")
            return 0
            
    except Exception as e:
        print(f"💥 验证错误: {e}")
        return 0

def main():
    print("🎯 应用profiles表修复")
    print("=" * 50)
    print("⚠️  注意: SQL脚本需要在Supabase Dashboard中手动执行")
    print("    文件位置: fix_profiles_table.sql")
    print("=" * 50)
    
    # 1. 登录管理员
    admin_auth = login_admin()
    if not admin_auth:
        print("❌ 无法继续，管理员登录失败")
        return
    
    # 2. 测试创建管理员profile
    admin_profile_ok = test_profile_creation(admin_auth)
    
    # 3. 为其他用户创建profiles
    other_profiles_count = 0
    if admin_profile_ok:
        other_profiles_count = create_other_user_profiles(admin_auth)
    
    # 4. 验证最终状态
    total_profiles = verify_profiles_table(admin_auth)
    
    # 5. 总结
    print(f"\n📊 修复结果总结:")
    print(f"   管理员Profile: {'✅ 成功' if admin_profile_ok else '❌ 失败'}")
    print(f"   其他用户Profiles: {other_profiles_count}/2 成功")
    print(f"   总Profile记录数: {total_profiles}")
    
    if total_profiles >= 2:
        print(f"\n🎉 修复成功！现在可以测试用户管理页面了")
        print(f"🌐 访问: http://localhost:5176/admin/user-management")
        print(f"🔑 管理员登录: admin@beiming.ai / admin123")
    else:
        print(f"\n⚠️  还需要进一步处理")
        print(f"💡 建议:")
        print(f"   1. 确保在Supabase Dashboard中执行了SQL脚本")
        print(f"   2. 检查RLS策略是否正确应用")
        print(f"   3. 验证用户权限设置")

if __name__ == "__main__":
    main()