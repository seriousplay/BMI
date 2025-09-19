"""
北冥智学 - 管理员角色层级测试
Bei Ming Intelligence - Admin Role Hierarchy Tests

测试管理员角色层级和权限继承功能
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import json
from admin_auth_service import app, AdminUser, load_admin_users, save_admin_users


class TestAdminRoleHierarchy:
    """管理员角色层级测试类"""
    
    def setup_method(self):
        """测试前设置"""
        self.client = TestClient(app)
        
        # 测试用户数据
        self.test_users = [
            {
                "id": 1,
                "username": "super_admin",
                "email": "super@beiming.ai", 
                "password_hash": "$2b$12$test_hash",
                "role": "super_admin",
                "permissions": ["*"],  # 所有权限
                "created_at": "2024-01-01T00:00:00",
                "last_login": None
            },
            {
                "id": 2,
                "username": "system_admin", 
                "email": "system@beiming.ai",
                "password_hash": "$2b$12$test_hash",
                "role": "system_admin",
                "permissions": ["system_config", "service_monitoring", "log_management"],
                "created_at": "2024-01-01T00:00:00",
                "last_login": None
            },
            {
                "id": 3,
                "username": "content_admin",
                "email": "content@beiming.ai", 
                "password_hash": "$2b$12$test_hash",
                "role": "content_admin", 
                "permissions": ["content_management", "ai_config"],
                "created_at": "2024-01-01T00:00:00",
                "last_login": None
            }
        ]
    
    def test_role_hierarchy_definition_should_exist(self):
        """测试角色层级定义应该存在"""
        from admin_auth_service import get_role_hierarchy
        
        hierarchy = get_role_hierarchy()
        
        # 验证所有必要的角色都存在
        required_roles = ["super_admin", "system_admin", "content_admin", "teacher_admin"]
        for role in required_roles:
            assert role in hierarchy, f"角色 {role} 应该存在"
        
        # 验证每个角色都有必要的字段
        for role_name, role_config in hierarchy.items():
            assert "level" in role_config, f"角色 {role_name} 应该有 level 字段"
            assert "can_manage" in role_config, f"角色 {role_name} 应该有 can_manage 字段"
            assert "inherits_from" in role_config, f"角色 {role_name} 应该有 inherits_from 字段"
            assert isinstance(role_config["level"], int), f"角色 {role_name} 的 level 应该是整数"
            assert isinstance(role_config["can_manage"], list), f"角色 {role_name} 的 can_manage 应该是列表"
        
        # 验证层级关系
        assert hierarchy["super_admin"]["level"] == 1
        assert hierarchy["system_admin"]["level"] == 2
        assert hierarchy["content_admin"]["level"] == 3
        assert hierarchy["teacher_admin"]["level"] == 4
        
        # 验证管理关系
        assert "system_admin" in hierarchy["super_admin"]["can_manage"]
        assert "content_admin" in hierarchy["super_admin"]["can_manage"]
        assert "teacher_admin" in hierarchy["super_admin"]["can_manage"]
        assert "content_admin" in hierarchy["system_admin"]["can_manage"]
        assert "teacher_admin" in hierarchy["system_admin"]["can_manage"]
        assert "teacher_admin" in hierarchy["content_admin"]["can_manage"]
        assert len(hierarchy["teacher_admin"]["can_manage"]) == 0
    
    def test_permission_inheritance_should_work(self):
        """测试权限继承应该工作"""
        # 这个测试应该失败，因为我们还没有实现权限继承
        from admin_auth_service import get_effective_permissions
        
        # 系统管理员应该继承基础权限
        system_admin_permissions = get_effective_permissions("system_admin")
        
        expected_permissions = [
            "system_config",
            "service_monitoring", 
            "log_management",
            "basic_read",  # 应该继承的基础权限
            "profile_read"  # 应该继承的基础权限
        ]
        
        for permission in expected_permissions:
            assert permission in system_admin_permissions
    
    def test_role_can_manage_other_roles(self):
        """测试角色应该能够管理下级角色"""
        # 这个测试应该失败，因为我们还没有实现角色管理功能
        from admin_auth_service import can_manage_role
        
        # super_admin应该能够管理所有角色
        assert can_manage_role("super_admin", "system_admin") == True
        assert can_manage_role("super_admin", "content_admin") == True
        assert can_manage_role("super_admin", "teacher_admin") == True
        
        # system_admin应该能够管理部分角色
        assert can_manage_role("system_admin", "content_admin") == True
        assert can_manage_role("system_admin", "teacher_admin") == True
        assert can_manage_role("system_admin", "super_admin") == False
        
        # content_admin只能管理teacher_admin
        assert can_manage_role("content_admin", "teacher_admin") == True
        assert can_manage_role("content_admin", "system_admin") == False
        assert can_manage_role("content_admin", "super_admin") == False
        
        # teacher_admin不能管理任何角色
        assert can_manage_role("teacher_admin", "content_admin") == False
    
    def test_create_user_should_respect_role_hierarchy(self):
        """测试创建用户应该遵循角色层级"""
        from admin_auth_service import can_manage_role
        
        # system_admin尝试管理super_admin - 应该失败
        assert can_manage_role("system_admin", "super_admin") == False
        
        # system_admin管理content_admin - 应该成功
        assert can_manage_role("system_admin", "content_admin") == True
        
        # super_admin管理所有角色 - 应该成功
        assert can_manage_role("super_admin", "system_admin") == True
        assert can_manage_role("super_admin", "content_admin") == True
        assert can_manage_role("super_admin", "teacher_admin") == True
    
    def test_role_promotion_should_require_higher_level_admin(self):
        """测试角色提升应该需要更高级别的管理员"""
        # 这个测试应该失败，因为我们还没有实现角色变更功能
        from admin_auth_service import promote_user_role
        
        # content_admin尝试将teacher_admin提升为system_admin - 应该失败
        result = promote_user_role(
            current_admin_role="content_admin",
            target_user_id=4,
            new_role="system_admin"
        )
        
        assert result["success"] == False
        assert "权限不足" in result["message"]
        
        # super_admin提升teacher_admin为system_admin - 应该成功
        result = promote_user_role(
            current_admin_role="super_admin", 
            target_user_id=4,
            new_role="system_admin"
        )
        
        assert result["success"] == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])