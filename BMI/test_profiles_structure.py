#!/usr/bin/env python3
"""
测试profiles表结构
Test profiles table structure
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

def test_table_structure(auth_data):
    """测试表结构"""
    print("🔍 检查profiles表结构...")
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {auth_data.get('access_token')}",
        "Content-Type": "application/json"
    }
    
    # 尝试插入一个最小的测试记录来了解表结构
    user = auth_data.get('user', {})
    
    # 尝试不同的字段组合
    test_cases = [
        {
            "name": "只有id",
            "data": {"id": user.get('id')}
        },
        {
            "name": "id + user_id",
            "data": {"id": user.get('id'), "user_id": user.get('id')}
        },
        {
            "name": "完整数据",
            "data": {
                "id": user.get('id'),
                "email": user.get('email'),
                "username": "admin",
                "role": "admin",
                "status": "active",
                "full_name": "系统管理员",
                "first_name": "系统",
                "last_name": "管理员",
                "is_admin": True,
                "is_super_admin": False
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🧪 测试: {test_case['name']}")
        
        try:
            response = requests.post(
                f"{SUPABASE_URL}/rest/v1/profiles",
                headers=headers,
                json=test_case['data']
            )
            
            print(f"   状态: {response.status_code}")
            if response.status_code in [200, 201]:
                print(f"   ✅ 成功: {test_case['name']}")
                # 成功后删除测试记录
                delete_response = requests.delete(
                    f"{SUPABASE_URL}/rest/v1/profiles?id=eq.{user.get('id')}",
                    headers=headers
                )
                print(f"   🗑️  清理: {delete_response.status_code}")
                return test_case['data']
            elif response.status_code == 409:
                print(f"   ℹ️  记录已存在: {test_case['name']}")
                return test_case['data']
            else:
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                print(f"   ❌ 失败: {error_data}")
                
        except Exception as e:
            print(f"   💥 异常: {e}")
    
    return None

def check_existing_records(auth_data):
    """检查现有记录"""
    print("\n📋 检查现有记录...")
    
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
            records = response.json()
            print(f"✅ 找到 {len(records)} 条现有记录")
            
            for record in records:
                print(f"   📄 记录:")
                for key, value in record.items():
                    print(f"      {key}: {value}")
                print()
                
            return records
        else:
            print(f"❌ 查询失败: {response.text}")
            return []
            
    except Exception as e:
        print(f"💥 查询异常: {e}")
        return []

def main():
    print("🎯 测试profiles表结构")
    print("=" * 50)
    
    # 1. 登录管理员
    admin_auth = login_admin()
    if not admin_auth:
        print("❌ 无法登录")
        return
    
    print("✅ 管理员登录成功")
    
    # 2. 检查现有记录
    existing_records = check_existing_records(admin_auth)
    
    # 3. 测试表结构
    if len(existing_records) == 0:
        successful_format = test_table_structure(admin_auth)
        
        if successful_format:
            print(f"\n🎉 找到可用的数据格式!")
            print(f"📋 推荐格式: {json.dumps(successful_format, indent=2, ensure_ascii=False)}")
        else:
            print(f"\n⚠️  需要进一步调试表结构")
    else:
        print(f"\n✅ 表中已有数据，可以继续")

if __name__ == "__main__":
    main()