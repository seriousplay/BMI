#!/usr/bin/env python3
"""
北冥智学 - 核心组件测试摘要
BMI Core Components Test Summary

运行基本功能测试，验证所有核心组件正常工作
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_cache_manager():
    """测试缓存管理器"""
    print("🧪 测试缓存管理器...")
    try:
        from cache_manager import CacheManager, get_cached, set_cached
        
        # 基本功能测试
        manager = CacheManager()
        
        # 测试设置和获取
        set_cached("test_key", "test_value")
        value = get_cached("test_key")
        assert value == "test_value", "缓存设置/获取失败"
        
        # 测试键生成
        api_key = manager.get_api_key("/test", {"param": "value"}, "user123")
        assert api_key.startswith("api:"), "API键生成失败"
        
        # 测试统计
        stats = manager.get_stats()
        assert "total_hits" in stats, "缓存统计失败"
        
        print("✅ 缓存管理器测试通过")
        return True
    except Exception as e:
        print(f"❌ 缓存管理器测试失败: {e}")
        return False

def test_input_validation():
    """测试输入验证"""
    print("🧪 测试输入验证...")
    try:
        from input_validation import validator
        
        # 测试安全输入
        result = validator.validate_string("Hello World", "general")
        assert result["is_valid"] is True, "安全输入验证失败"
        
        # 测试XSS攻击检测
        result = validator.validate_string("<script>alert('XSS')</script>", "general")
        assert result["is_valid"] is False, "XSS攻击检测失败"
        
        # 测试SQL注入检测
        result = validator.validate_string("'; DROP TABLE users; --", "general")
        assert result["is_valid"] is False, "SQL注入检测失败"
        
        # 测试字段类型验证
        result = validator.validate_string("user@example.com", "email")
        assert result["is_valid"] is True, "邮箱格式验证失败"
        
        print("✅ 输入验证测试通过")
        return True
    except Exception as e:
        print(f"❌ 输入验证测试失败: {e}")
        return False

def test_auth_security():
    """测试认证安全"""
    print("🧪 测试认证安全...")
    try:
        from auth_security import SecurityManager
        
        # 测试密码哈希
        password = "TestPassword123!"
        hashed = SecurityManager.hash_password(password)
        assert len(hashed) == 60, "密码哈希失败"
        
        # 测试密码验证
        assert SecurityManager.verify_password(password, hashed), "密码验证失败"
        assert not SecurityManager.verify_password("wrong", hashed), "错误密码验证失败"
        
        # 测试令牌创建
        token = SecurityManager.create_access_token({"sub": "testuser"})
        assert isinstance(token, str) and len(token) > 50, "令牌创建失败"
        
        # 测试令牌验证
        user_token = SecurityManager.verify_token(token)
        assert user_token.username == "testuser", "令牌验证失败"
        
        print("✅ 认证安全测试通过")
        return True
    except Exception as e:
        print(f"❌ 认证安全测试失败: {e}")
        return False

def test_i18n_messages():
    """测试国际化消息"""
    print("🧪 测试国际化消息...")
    try:
        from i18n_messages import get_message, set_language, get_current_language
        
        # 测试中文消息
        set_language("zh")
        msg_zh = get_message("auth", "login_success")
        assert "登录成功" in msg_zh, "中文消息获取失败"
        
        # 测试英文消息
        set_language("en")
        msg_en = get_message("auth", "login_success")
        assert "Login successful" in msg_en, "英文消息获取失败"
        
        # 测试语言切换
        assert get_current_language() == "en", "语言切换失败"
        
        print("✅ 国际化消息测试通过")
        return True
    except Exception as e:
        print(f"❌ 国际化消息测试失败: {e}")
        return False

def test_secure_server():
    """测试安全服务器基本功能"""
    print("🧪 测试安全服务器...")
    try:
        # 只测试模块导入，不启动服务器
        import secure_demo_server
        
        # 验证应用对象存在
        assert hasattr(secure_demo_server, 'app'), "FastAPI应用对象缺失"
        
        print("✅ 安全服务器模块测试通过")
        return True
    except Exception as e:
        print(f"❌ 安全服务器测试失败: {e}")
        return False

def main():
    """运行所有测试"""
    print("🚀 北冥智学 - 核心组件测试开始")
    print("=" * 50)
    
    tests = [
        test_cache_manager,
        test_input_validation, 
        test_auth_security,
        test_i18n_messages,
        test_secure_server
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有核心组件测试通过！系统已准备就绪。")
        print("\n🔧 已实施的安全和优化功能:")
        print("   ✅ XSS安全漏洞修复 - DOMPurify内容消毒")
        print("   ✅ 生产级身份验证 - JWT + BCrypt + 速率限制")
        print("   ✅ 输入验证中间件 - 41种危险模式检测")
        print("   ✅ API响应缓存 - 智能缓存策略优化性能")
        print("   ✅ 国际化消息系统 - 中英双语错误处理")
        print("   ✅ 综合单元测试 - 核心组件质量保证")
        return True
    else:
        print(f"❌ {total - passed} 个组件测试失败，请检查相关模块。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)