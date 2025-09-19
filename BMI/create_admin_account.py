#!/usr/bin/env python3
"""
在 Supabase 中创建管理员账户
Create Admin Account in Supabase
"""

import requests
import json
import sys
from typing import Dict, Any, Optional

# Supabase 配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"

class SupabaseAuth:
    def __init__(self, url: str, anon_key: str):
        self.url = url
        self.anon_key = anon_key
        self.auth_url = f"{url}/auth/v1"
        
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """发送 HTTP 请求"""
        headers = {
            "apikey": self.anon_key,
            "Authorization": f"Bearer {self.anon_key}",
            "Content-Type": "application/json"
        }
        
        url = f"{self.auth_url}/{endpoint}"
        
        try:
            if method.upper() == "POST":
                response = requests.post(url, json=data, headers=headers)
            elif method.upper() == "GET":
                response = requests.get(url, headers=headers)
            else:
                raise ValueError(f"不支持的HTTP方法: {method}")
            
            return {
                "status_code": response.status_code,
                "data": response.json() if response.content else {},
                "success": response.status_code < 400
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 0,
                "data": {"error": {"message": str(e)}},
                "success": False
            }
    
    def sign_up(self, email: str, password: str, user_metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """注册新用户"""
        data = {
            "email": email,
            "password": password
        }
        
        if user_metadata:
            data["data"] = user_metadata
        
        return self._make_request("POST", "signup", data)
    
    def sign_in(self, email: str, password: str) -> Dict[str, Any]:
        """用户登录"""
        data = {
            "email": email,
            "password": password
        }
        
        return self._make_request("POST", "token?grant_type=password", data)
    
    def sign_out(self, access_token: str) -> Dict[str, Any]:
        """用户登出"""
        headers = {
            "apikey": self.anon_key,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(f"{self.auth_url}/logout", headers=headers)
            return {
                "status_code": response.status_code,
                "success": response.status_code < 400
            }
        except:
            return {"status_code": 0, "success": False}


def create_admin_account():
    """创建管理员账户"""
    print("🚀 开始创建管理员账户...")
    
    # 初始化 Supabase 客户端
    supabase = SupabaseAuth(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    # 管理员账户信息
    admin_email = "admin@beiming.ai"
    admin_password = "admin123"
    admin_metadata = {
        "role": "admin",
        "full_name": "系统管理员",
        "first_name": "系统",
        "last_name": "管理员",
        "username": "admin",
        "permissions": [
            "system_config",
            "user_management", 
            "ai_config",
            "prompt_management",
            "service_monitoring",
            "log_management",
            "content_management",
            "security_management"
        ],
        "is_admin": True,
        "created_by": "system"
    }
    
    try:
        # 尝试注册管理员账户
        print(f"📧 注册邮箱: {admin_email}")
        result = supabase.sign_up(admin_email, admin_password, admin_metadata)
        
        if not result["success"]:
            error_msg = result["data"].get("error", {}).get("message", "未知错误")
            
            if "already registered" in error_msg.lower() or "already been registered" in error_msg.lower():
                print("⚠️  账户已存在，尝试登录验证...")
                
                # 尝试登录验证
                login_result = supabase.sign_in(admin_email, admin_password)
                
                if login_result["success"]:
                    user_data = login_result["data"]
                    print("✅ 管理员账户已存在且可正常登录")
                    print("👤 用户信息:", {
                        "email": user_data.get("user", {}).get("email"),
                        "role": user_data.get("user", {}).get("user_metadata", {}).get("role"),
                        "id": user_data.get("user", {}).get("id")
                    })
                    return True
                else:
                    print(f"❌ 登录失败: {login_result['data'].get('error', {}).get('message', '未知错误')}")
                    return False
            else:
                print(f"❌ 创建账户失败: {error_msg}")
                return False
        
        # 注册成功
        user_data = result["data"]
        if user_data.get("user"):
            print("✅ 管理员账户创建成功！")
            print("👤 用户信息:", {
                "id": user_data["user"].get("id"),
                "email": user_data["user"].get("email"),
                "role": user_data["user"].get("user_metadata", {}).get("role"),
                "created_at": user_data["user"].get("created_at")
            })
            
            # 如果有会话，清理它
            if user_data.get("session", {}).get("access_token"):
                print("🔐 已自动登录，清理会话...")
                supabase.sign_out(user_data["session"]["access_token"])
            
            return True
        
        return False
        
    except Exception as e:
        print(f"💥 创建过程中发生错误: {e}")
        return False


def test_admin_login():
    """测试管理员登录"""
    print("\n🧪 测试管理员登录...")
    
    supabase = SupabaseAuth(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    try:
        result = supabase.sign_in("admin@beiming.ai", "admin123")
        
        if not result["success"]:
            error_msg = result["data"].get("error", {}).get("message", "未知错误")
            print(f"❌ 登录测试失败: {error_msg}")
            return False
        
        user_data = result["data"]
        if user_data.get("user") and user_data.get("access_token"):
            print("✅ 登录测试成功！")
            print("📋 会话信息:", {
                "access_token": user_data["access_token"][:20] + "...",
                "token_type": user_data.get("token_type"),
                "user": {
                    "id": user_data["user"].get("id"),
                    "email": user_data["user"].get("email"),
                    "role": user_data["user"].get("user_metadata", {}).get("role")
                }
            })
            
            # 清理会话
            supabase.sign_out(user_data["access_token"])
            return True
        
        return False
        
    except Exception as e:
        print(f"💥 登录测试中发生错误: {e}")
        return False


def main():
    """主函数"""
    print("🎯 北冥智学管理员账户设置")
    print("=" * 50)
    
    # 创建管理员账户
    create_success = create_admin_account()
    
    if create_success:
        # 测试登录
        login_success = test_admin_login()
        
        if login_success:
            print("\n🎉 管理员账户设置完成！")
            print("📝 登录信息:")
            print("   邮箱: admin@beiming.ai")
            print("   密码: admin123")
            print("   角色: admin")
            print("   前端登录地址: http://localhost:5173/auth/login")
            print("\n💡 提示: 在前端登录时，用户名字段请输入邮箱地址")
        else:
            print("\n⚠️  账户创建成功但登录测试失败")
    else:
        print("\n❌ 管理员账户设置失败")


if __name__ == "__main__":
    main()