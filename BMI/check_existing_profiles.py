#!/usr/bin/env python3
"""
检查现有的profiles表结构
Check existing profiles table structure
"""

import requests
import json

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

def check_profiles_table():
    """检查profiles表"""
    try:
        print("🔍 检查 profiles 表...")
        
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
            "Content-Type": "application/json"
        }
        
        # 尝试查询profiles表
        response = requests.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*&limit=5",
            headers=headers
        )
        
        print(f"Response status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ profiles 表存在，包含 {len(data)} 条记录")
            
            if data:
                print("📋 表结构示例:")
                for key in data[0].keys():
                    print(f"   - {key}")
                    
                print("\n📄 现有数据:")
                for profile in data:
                    print(f"   - ID: {profile.get('id', 'N/A')}")
                    for key, value in profile.items():
                        if key != 'id':
                            print(f"     {key}: {value}")
                    print()
            else:
                print("📝 表存在但暂无数据")
            return True
        else:
            print(f"❌ 无法访问 profiles 表: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"💥 检查 profiles 表时发生错误: {e}")
        return False

def main():
    print("🎯 检查现有Supabase表结构")
    print("=" * 40)
    
    profiles_exists = check_profiles_table()
    
    if profiles_exists:
        print("\n💡 发现现有的 profiles 表")
        print("🔄 建议: 可以扩展现有表或使用现有表结构")
    else:
        print("\n📝 需要创建新的用户档案表")

if __name__ == "__main__":
    main()