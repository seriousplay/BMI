#!/usr/bin/env python3
"""
测试已创建的数据库表
Test Created Database Tables
"""

import os
import asyncio
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def test_database_tables():
    """测试数据库表是否成功创建"""
    try:
        from supabase_config import get_supabase_client
        
        # 获取Supabase客户端
        supabase = get_supabase_client()
        
        print("🚀 北冥智学 数据库表测试")
        print("=" * 50)
        
        # 测试核心表
        tables_to_test = [
            'users', 'profiles', 'schools', 'classes', 
            'courses', 'assignments', 'submissions', 
            'learning_progress', 'analytics'
        ]
        
        success_count = 0
        
        for table in tables_to_test:
            try:
                # 尝试查询每个表
                response = supabase.table(table).select('*').limit(1).execute()
                print(f"✅ {table} 表已成功创建")
                success_count += 1
            except Exception as e:
                print(f"❌ {table} 表测试失败: {e}")
        
        print("\n" + "=" * 50)
        print(f"📊 测试结果: {success_count}/{len(tables_to_test)} 个表创建成功")
        
        if success_count == len(tables_to_test):
            print("🎉 所有数据库表都已成功创建！")
            
            # 测试示例数据
            try:
                schools = supabase.table('schools').select('*').execute()
                if schools.data:
                    print(f"🏫 发现 {len(schools.data)} 个示例学校:")
                    for school in schools.data:
                        print(f"   - {school.get('name', 'Unknown')}")
                else:
                    print("📝 暂无学校数据")
            except Exception as e:
                print(f"⚠️ 查询学校数据时出错: {e}")
            
            return True
        else:
            print("⚠️ 部分表创建失败，请检查SQL执行情况")
            return False
            
    except ImportError as e:
        print(f"❌ 导入Supabase模块失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    test_database_tables()