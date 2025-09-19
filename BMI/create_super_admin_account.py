#!/usr/bin/env python3
"""
在 Supabase 中创建超级管理员账户
Create Super Admin Account in Supabase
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


def create_admin_accounts():
    """创建多个管理员账户"""
    print("🚀 开始创建管理员账户...")
    
    # 初始化 Supabase 客户端
    supabase = SupabaseAuth(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    # 定义要创建的管理员账户
    admin_accounts = [
        {
            "email": "admin@beiming.ai",
            "password": "admin123",
            "metadata": {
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
                "admin_level": "admin",
                "created_by": "system"
            }
        },
        {
            "email": "superadmin@beiming.ai",
            "password": "superadmin123",
            "metadata": {
                "role": "super_admin",
                "full_name": "超级管理员",
                "first_name": "超级",
                "last_name": "管理员",
                "username": "superadmin",
                "permissions": ["*"],  # 所有权限
                "is_admin": True,
                "is_super_admin": True,
                "admin_level": "super_admin",
                "created_by": "system",
                "can_create_admins": True,
                "can_delete_users": True,
                "can_modify_permissions": True
            }
        }
    ]
    
    created_accounts = []
    
    for account in admin_accounts:
        email = account["email"]
        password = account["password"]
        metadata = account["metadata"]
        role = metadata["role"]
        
        try:
            print(f"\n📧 创建 {role} 账户: {email}")
            result = supabase.sign_up(email, password, metadata)
            
            if not result["success"]:
                error_msg = result["data"].get("error", {}).get("message", "未知错误")
                
                if "already registered" in error_msg.lower() or "already been registered" in error_msg.lower():
                    print(f"⚠️  {role} 账户已存在，尝试登录验证...")
                    
                    # 尝试登录验证
                    login_result = supabase.sign_in(email, password)
                    
                    if login_result["success"]:
                        user_data = login_result["data"]
                        print(f"✅ {role} 账户已存在且可正常登录")
                        print("👤 用户信息:", {
                            "email": user_data.get("user", {}).get("email"),
                            "role": user_data.get("user", {}).get("user_metadata", {}).get("role"),
                            "id": user_data.get("user", {}).get("id"),
                            "is_super_admin": user_data.get("user", {}).get("user_metadata", {}).get("is_super_admin", False)
                        })
                        created_accounts.append({
                            "email": email,
                            "role": role,
                            "status": "existing",
                            "user_id": user_data.get("user", {}).get("id")
                        })
                    else:
                        print(f"❌ {role} 登录失败: {login_result['data'].get('error', {}).get('message', '未知错误')}")
                        continue
                else:
                    print(f"❌ 创建 {role} 账户失败: {error_msg}")
                    continue
            else:
                # 注册成功
                user_data = result["data"]
                if user_data.get("user"):
                    print(f"✅ {role} 账户创建成功！")
                    print("👤 用户信息:", {
                        "id": user_data["user"].get("id"),
                        "email": user_data["user"].get("email"),
                        "role": user_data["user"].get("user_metadata", {}).get("role"),
                        "is_super_admin": user_data["user"].get("user_metadata", {}).get("is_super_admin", False),
                        "created_at": user_data["user"].get("created_at")
                    })
                    
                    created_accounts.append({
                        "email": email,
                        "role": role,
                        "status": "created",
                        "user_id": user_data["user"].get("id")
                    })
                    
                    # 如果有会话，清理它
                    if user_data.get("session", {}).get("access_token"):
                        supabase.sign_out(user_data["session"]["access_token"])
                else:
                    print(f"❌ {role} 账户创建失败：没有返回用户数据")
                    continue
                    
        except Exception as e:
            print(f"💥 创建 {role} 账户时发生错误: {e}")
            continue
    
    return created_accounts


def test_admin_logins(accounts):
    """测试所有管理员账户登录"""
    print("\n🧪 测试管理员账户登录...")
    
    supabase = SupabaseAuth(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    test_credentials = [
        ("admin@beiming.ai", "admin123", "普通管理员"),
        ("superadmin@beiming.ai", "superadmin123", "超级管理员")
    ]
    
    login_results = []
    
    for email, password, title in test_credentials:
        print(f"\n🔐 测试 {title} ({email}) 登录...")
        
        try:
            result = supabase.sign_in(email, password)
            
            if not result["success"]:
                error_msg = result["data"].get("error", {}).get("message", "未知错误")
                print(f"❌ {title} 登录测试失败: {error_msg}")
                login_results.append({"email": email, "success": False, "title": title})
                continue
            
            user_data = result["data"]
            if user_data.get("user") and user_data.get("access_token"):
                print(f"✅ {title} 登录测试成功！")
                print("📋 会话信息:", {
                    "access_token": user_data["access_token"][:20] + "...",
                    "token_type": user_data.get("token_type"),
                    "user": {
                        "id": user_data["user"].get("id"),
                        "email": user_data["user"].get("email"),
                        "role": user_data["user"].get("user_metadata", {}).get("role"),
                        "is_super_admin": user_data["user"].get("user_metadata", {}).get("is_super_admin", False),
                        "permissions": user_data["user"].get("user_metadata", {}).get("permissions", [])
                    }
                })
                
                login_results.append({"email": email, "success": True, "title": title})
                
                # 清理会话
                supabase.sign_out(user_data["access_token"])
            else:
                print(f"❌ {title} 登录测试失败：没有返回完整会话数据")
                login_results.append({"email": email, "success": False, "title": title})
                
        except Exception as e:
            print(f"💥 {title} 登录测试中发生错误: {e}")
            login_results.append({"email": email, "success": False, "title": title})
    
    return login_results


def main():
    """主函数"""
    print("🎯 北冥智学管理员账户批量设置")
    print("=" * 60)
    
    # 创建管理员账户
    created_accounts = create_admin_accounts()
    
    if created_accounts:
        print(f"\n📊 账户创建汇总: 成功处理 {len(created_accounts)} 个账户")
        for account in created_accounts:
            status_icon = "🆕" if account["status"] == "created" else "✅"
            status_text = "新创建" if account["status"] == "created" else "已存在"
            print(f"   {status_icon} {account['email']} ({account['role']}) - {status_text}")
        
        # 测试登录
        login_results = test_admin_logins(created_accounts)
        
        successful_logins = [r for r in login_results if r["success"]]
        if successful_logins:
            print("\n🎉 管理员账户设置完成！")
            print("📝 可用的登录信息:")
            print("   🔗 前端登录地址: http://localhost:5173/auth/login")
            print()
            print("   👤 普通管理员:")
            print("      邮箱: admin@beiming.ai")
            print("      密码: admin123")
            print("      角色: admin")
            print()
            print("   👑 超级管理员:")
            print("      邮箱: superadmin@beiming.ai")
            print("      密码: superadmin123")
            print("      角色: super_admin")
            print("      权限: 所有权限 (*)")
            print()
            print("💡 提示: 在前端登录时，用户名字段请输入完整邮箱地址")
        else:
            print("\n⚠️  账户创建成功但登录测试全部失败")
    else:
        print("\n❌ 所有管理员账户设置失败")


if __name__ == "__main__":
    main()