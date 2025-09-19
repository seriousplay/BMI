#!/usr/bin/env python3
"""
测试Supabase连接
Test Supabase Connection
"""

import os
import asyncio
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def test_supabase_connection():
    """测试Supabase连接"""
    try:
        from supabase_config import get_supabase_client
        
        # 获取Supabase客户端
        supabase = get_supabase_client()
        
        print("🔌 正在测试Supabase连接...")
        print(f"📡 Supabase URL: {os.getenv('SUPABASE_URL')}")
        
        # 测试连接 - 尝试查询一个系统表
        try:
            # 使用Supabase自带的系统表进行连接测试
            response = supabase.rpc('version').execute()
            print("✅ Supabase连接成功！")
            print(f"📊 数据库版本信息: {response}")
            return True
        except Exception as e:
            print(f"❌ Supabase连接失败: {e}")
            
            # 如果RPC调用失败，尝试简单的表查询
            try:
                # 尝试查询不存在的表，这会返回错误但表明连接正常
                supabase.table('test_connection').select('*').limit(1).execute()
                print("✅ Supabase基础连接正常")
                return True
            except Exception as inner_e:
                if "does not exist" in str(inner_e) or "relation" in str(inner_e):
                    print("✅ Supabase连接正常 (预期的表不存在错误)")
                    return True
                else:
                    print(f"❌ Supabase连接确实失败: {inner_e}")
                    return False
            
    except ImportError as e:
        print(f"❌ 导入Supabase模块失败: {e}")
        print("💡 请确保已安装supabase依赖: pip install supabase")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

def test_environment_variables():
    """测试环境变量配置"""
    print("🔧 检查环境变量配置...")
    
    required_vars = ['SUPABASE_URL', 'SUPABASE_ANON_KEY']
    missing_vars = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        else:
            # 只显示前20个字符用于验证
            masked_value = value[:20] + "..." if len(value) > 20 else value
            print(f"✅ {var}: {masked_value}")
    
    if missing_vars:
        print(f"❌ 缺少环境变量: {', '.join(missing_vars)}")
        return False
    else:
        print("✅ 所有必需的环境变量都已配置")
        return True

if __name__ == "__main__":
    print("🚀 北冥智学 Supabase 连接测试")
    print("=" * 50)
    
    # 测试环境变量
    env_ok = test_environment_variables()
    print()
    
    if env_ok:
        # 测试连接
        connection_ok = test_supabase_connection()
        print()
        
        if connection_ok:
            print("🎉 Supabase集成准备就绪！")
            print("📋 下一步:")
            print("   1. 在Supabase Dashboard中执行数据库schema")
            print("   2. 配置认证设置")
            print("   3. 开始数据迁移")
        else:
            print("❌ Supabase连接失败，请检查配置")
    else:
        print("❌ 环境变量配置不完整，请检查.env文件")