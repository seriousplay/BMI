"""
北冥智学 - 重构后的管理员角色层级测试
Bei Ming Intelligence - Refactored Admin Role Hierarchy Tests

测试重构后的角色层级功能，包括新增的辅助函数
"""

import pytest
from admin_auth_service import (
    get_role_level, 
    is_higher_role, 
    Permissions,
    RoleLevel,
    get_effective_permissions,
    promote_user_role
)


class TestRefactoredRoleHierarchy:
    """重构后的角色层级测试"""
    
    def test_role_level_function(self):
        """测试获取角色层级功能"""
        assert get_role_level("super_admin") == RoleLevel.SUPER_ADMIN
        assert get_role_level("system_admin") == RoleLevel.SYSTEM_ADMIN
        assert get_role_level("content_admin") == RoleLevel.CONTENT_ADMIN
        assert get_role_level("teacher_admin") == RoleLevel.TEACHER_ADMIN
        
        # 测试无效角色
        with pytest.raises(ValueError, match="未知角色"):
            get_role_level("invalid_role")
    
    def test_role_comparison(self):
        """测试角色权限比较"""
        assert is_higher_role("super_admin", "system_admin") == True
        assert is_higher_role("super_admin", "content_admin") == True
        assert is_higher_role("super_admin", "teacher_admin") == True
        
        assert is_higher_role("system_admin", "content_admin") == True
        assert is_higher_role("system_admin", "teacher_admin") == True
        assert is_higher_role("system_admin", "super_admin") == False
        
        assert is_higher_role("content_admin", "teacher_admin") == True
        assert is_higher_role("content_admin", "system_admin") == False
        
        assert is_higher_role("teacher_admin", "content_admin") == False
        
        # 测试无效角色
        assert is_higher_role("invalid_role", "teacher_admin") == False
        assert is_higher_role("super_admin", "invalid_role") == False
    
    def test_permissions_constants(self):
        """测试权限常量定义"""
        # 验证基础权限
        assert hasattr(Permissions, 'BASIC_READ')
        assert hasattr(Permissions, 'PROFILE_READ')
        
        # 验证系统权限
        assert hasattr(Permissions, 'SYSTEM_CONFIG')
        assert hasattr(Permissions, 'SERVICE_MONITORING')
        assert hasattr(Permissions, 'LOG_MANAGEMENT')
        
        # 验证管理权限
        assert hasattr(Permissions, 'USER_MANAGEMENT')
        assert hasattr(Permissions, 'SECURITY_MANAGEMENT')
        
        # 验证内容权限
        assert hasattr(Permissions, 'CONTENT_MANAGEMENT')
        assert hasattr(Permissions, 'AI_CONFIG')
        assert hasattr(Permissions, 'PROMPT_MANAGEMENT')
    
    def test_effective_permissions_include_constants(self):
        """测试有效权限包含常量权限"""
        system_admin_perms = get_effective_permissions("system_admin")
        
        # 应该包含基础权限
        assert Permissions.BASIC_READ in system_admin_perms
        assert Permissions.PROFILE_READ in system_admin_perms
        
        # 应该包含角色特定权限
        assert Permissions.SYSTEM_CONFIG in system_admin_perms
        assert Permissions.SERVICE_MONITORING in system_admin_perms
        assert Permissions.LOG_MANAGEMENT in system_admin_perms
        
        # 权限应该排序
        assert system_admin_perms == sorted(system_admin_perms)
    
    def test_enhanced_promote_user_role(self):
        """测试增强的用户角色提升功能"""
        # 测试成功提升
        result = promote_user_role("super_admin", 123, "system_admin")
        assert result["success"] == True
        assert "system_admin" in result["message"]
        assert result["new_role"] == "system_admin"
        assert "new_permissions" in result
        assert isinstance(result["new_permissions"], list)
        
        # 测试权限不足
        result = promote_user_role("content_admin", 123, "super_admin")
        assert result["success"] == False
        assert "权限不足" in result["message"]
        
        # 测试无效角色
        result = promote_user_role("super_admin", 123, "invalid_role")
        assert result["success"] == False
        assert "不存在" in result["message"]
        
        # 测试空参数
        result = promote_user_role("", 123, "system_admin")
        assert result["success"] == False
        assert "参数不能为空" in result["message"]
        
        result = promote_user_role("super_admin", None, "system_admin")
        assert result["success"] == False
        assert "参数不能为空" in result["message"]
    
    def test_role_level_constants(self):
        """测试角色层级常量"""
        assert RoleLevel.SUPER_ADMIN == 1
        assert RoleLevel.SYSTEM_ADMIN == 2
        assert RoleLevel.CONTENT_ADMIN == 3
        assert RoleLevel.TEACHER_ADMIN == 4
        
        # 验证层级顺序正确
        assert RoleLevel.SUPER_ADMIN < RoleLevel.SYSTEM_ADMIN
        assert RoleLevel.SYSTEM_ADMIN < RoleLevel.CONTENT_ADMIN
        assert RoleLevel.CONTENT_ADMIN < RoleLevel.TEACHER_ADMIN
    
    def test_invalid_role_error_handling(self):
        """测试无效角色的错误处理"""
        with pytest.raises(ValueError, match="未知角色"):
            get_effective_permissions("nonexistent_role")
        
        with pytest.raises(ValueError, match="未知角色"):
            get_role_level("another_invalid_role")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])