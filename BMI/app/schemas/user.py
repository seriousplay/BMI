"""
用户相关Schema
User Related Schemas
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, field_validator, model_validator

from app.models import UserRole, UserStatus, GradeLevel
from app.schemas.base import BaseResponseSchema, BaseSchema


# === 用户基础Schema ===

class UserBase(BaseSchema):
    """用户基础Schema"""
    username: str = Field(min_length=3, max_length=50, description="用户名")
    email: str = Field(description="邮箱地址")
    full_name: str = Field(min_length=1, max_length=100, description="真实姓名")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    phone: Optional[str] = Field(None, max_length=20, description="手机号码")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    birth_date: Optional[str] = Field(None, max_length=10, description="出生日期")
    role: UserRole = Field(UserRole.STUDENT, description="用户角色")
    grade_level: Optional[GradeLevel] = Field(None, description="年级水平")
    school_name: Optional[str] = Field(None, max_length=200, description="学校名称")


class UserCreate(UserBase):
    """用户创建Schema"""
    password: str = Field(min_length=8, max_length=128, description="密码")
    
    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v):
        """验证密码强度"""
        from app.core.security import PasswordValidator
        
        result = PasswordValidator.validate_password_strength(v)
        if not result["is_valid"]:
            raise ValueError(f"密码不符合要求: {', '.join(result['errors'])}")
        
        return v
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        """验证用户名格式"""
        import re
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError("用户名只能包含字母、数字和下划线")
        return v
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        """验证手机号格式"""
        if v is None:
            return v
        
        import re
        if not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError("手机号格式不正确")
        return v


class UserUpdate(BaseSchema):
    """用户更新Schema"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=100, description="真实姓名")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    phone: Optional[str] = Field(None, max_length=20, description="手机号码")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    birth_date: Optional[str] = Field(None, max_length=10, description="出生日期")
    grade_level: Optional[GradeLevel] = Field(None, description="年级水平")
    school_name: Optional[str] = Field(None, max_length=200, description="学校名称")
    avatar_url: Optional[str] = Field(None, max_length=500, description="头像URL")


class UserResponse(BaseResponseSchema):
    """用户响应Schema"""
    username: str = Field(description="用户名")
    email: str = Field(description="邮箱地址")
    full_name: str = Field(description="真实姓名")
    nickname: Optional[str] = Field(description="昵称")
    phone: Optional[str] = Field(description="手机号码")
    gender: Optional[str] = Field(description="性别")
    birth_date: Optional[str] = Field(description="出生日期")
    role: UserRole = Field(description="用户角色")
    status: UserStatus = Field(description="用户状态")
    grade_level: Optional[GradeLevel] = Field(description="年级水平")
    school_name: Optional[str] = Field(description="学校名称")
    avatar_url: Optional[str] = Field(description="头像URL")
    is_email_verified: bool = Field(description="邮箱验证状态")
    is_phone_verified: bool = Field(description="手机验证状态")
    last_login_at: Optional[str] = Field(description="最后登录时间")
    login_count: int = Field(description="登录次数")


class UserSummary(BaseSchema):
    """用户摘要Schema（用于列表显示）"""
    id: UUID = Field(description="用户ID")
    username: str = Field(description="用户名")
    full_name: str = Field(description="真实姓名")
    email: str = Field(description="邮箱地址")
    role: UserRole = Field(description="用户角色")
    status: UserStatus = Field(description="用户状态")
    avatar_url: Optional[str] = Field(description="头像URL")
    created_at: datetime = Field(description="创建时间")


# === 用户档案Schema ===

class UserProfileBase(BaseSchema):
    """用户档案基础Schema"""
    bio: Optional[str] = Field(None, max_length=1000, description="个人简介")
    interests: Optional[List[str]] = Field(None, description="兴趣爱好")
    learning_goals: Optional[List[str]] = Field(None, description="学习目标")
    address: Optional[str] = Field(None, max_length=500, description="详细地址")


class UserProfileCreate(UserProfileBase):
    """用户档案创建Schema"""
    pass


class UserProfileUpdate(UserProfileBase):
    """用户档案更新Schema"""
    notification_settings: Optional[Dict[str, Any]] = Field(None, description="通知设置")
    privacy_settings: Optional[Dict[str, Any]] = Field(None, description="隐私设置")


class UserProfileResponse(BaseResponseSchema):
    """用户档案响应Schema"""
    user_id: UUID = Field(description="用户ID")
    bio: Optional[str] = Field(description="个人简介")
    interests: Optional[List[str]] = Field(description="兴趣爱好")
    learning_goals: Optional[List[str]] = Field(description="学习目标")
    address: Optional[str] = Field(description="详细地址")
    notification_settings: Optional[Dict[str, Any]] = Field(description="通知设置")
    privacy_settings: Optional[Dict[str, Any]] = Field(description="隐私设置")


# === 认证相关Schema ===

class LoginRequest(BaseSchema):
    """登录请求Schema"""
    username: str = Field(description="用户名或邮箱")
    password: str = Field(description="密码")
    remember_me: bool = Field(False, description="记住我")


class LoginResponse(BaseSchema):
    """登录响应Schema"""
    access_token: str = Field(description="访问令牌")
    refresh_token: str = Field(description="刷新令牌")
    token_type: str = Field("bearer", description="令牌类型")
    expires_in: int = Field(description="过期时间(秒)")
    user: UserResponse = Field(description="用户信息")


class RefreshTokenRequest(BaseSchema):
    """刷新令牌请求Schema"""
    refresh_token: str = Field(description="刷新令牌")


class RefreshTokenResponse(BaseSchema):
    """刷新令牌响应Schema"""
    access_token: str = Field(description="新的访问令牌")
    token_type: str = Field("bearer", description="令牌类型")
    expires_in: int = Field(description="过期时间(秒)")


class ChangePasswordRequest(BaseSchema):
    """修改密码请求Schema"""
    current_password: str = Field(description="当前密码")
    new_password: str = Field(min_length=8, max_length=128, description="新密码")
    confirm_password: str = Field(description="确认新密码")
    
    @model_validator(mode='after')
    def passwords_match(self):
        if self.new_password != self.confirm_password:
            raise ValueError('确认密码与新密码不匹配')
        return self


class ResetPasswordRequest(BaseSchema):
    """重置密码请求Schema"""
    email: str = Field(description="邮箱地址")


class ResetPasswordConfirm(BaseSchema):
    """重置密码确认Schema"""
    token: str = Field(description="重置令牌")
    new_password: str = Field(min_length=8, max_length=128, description="新密码")


class EmailVerificationRequest(BaseSchema):
    """邮箱验证请求Schema"""
    email: str = Field(description="邮箱地址")


class EmailVerificationConfirm(BaseSchema):
    """邮箱验证确认Schema"""
    token: str = Field(description="验证令牌")


# === 用户查询Schema ===

class UserSearchParams(BaseSchema):
    """用户搜索参数Schema"""
    q: Optional[str] = Field(None, max_length=100, description="搜索关键词")
    role: Optional[UserRole] = Field(None, description="用户角色过滤")
    status: Optional[UserStatus] = Field(None, description="用户状态过滤")
    grade_level: Optional[GradeLevel] = Field(None, description="年级过滤")
    school_name: Optional[str] = Field(None, max_length=200, description="学校过滤")
    page: int = Field(1, ge=1, description="页码")
    size: int = Field(20, ge=1, le=100, description="每页大小")
    sort_by: Optional[str] = Field("created_at", description="排序字段")
    sort_order: str = Field("desc", pattern="^(asc|desc)$", description="排序方向")


class UserStatsResponse(BaseSchema):
    """用户统计响应Schema"""
    total_users: int = Field(description="总用户数")
    active_users: int = Field(description="活跃用户数")
    role_distribution: Dict[str, int] = Field(description="角色分布")
    status_distribution: Dict[str, int] = Field(description="状态分布")
    growth_stats: Optional[Dict[str, Any]] = Field(None, description="增长统计")


# === 用户会话Schema ===

class UserSessionResponse(BaseResponseSchema):
    """用户会话响应Schema"""
    user_id: UUID = Field(description="用户ID")
    session_token: str = Field(description="会话令牌")
    expires_at: str = Field(description="过期时间")
    device_info: Optional[Dict[str, Any]] = Field(description="设备信息")
    ip_address: Optional[str] = Field(description="IP地址")
    is_active: bool = Field(description="是否活跃")


class UserSessionSummary(BaseSchema):
    """用户会话摘要Schema"""
    id: UUID = Field(description="会话ID")
    device_info: Optional[Dict[str, Any]] = Field(description="设备信息")
    ip_address: Optional[str] = Field(description="IP地址")
    created_at: datetime = Field(description="创建时间")
    is_active: bool = Field(description="是否活跃")


# === 批量操作Schema ===

class BulkUserUpdate(BaseSchema):
    """批量用户更新Schema"""
    user_ids: List[UUID] = Field(description="用户ID列表")
    updates: Dict[str, Any] = Field(description="更新数据")


class BulkUserDelete(BaseSchema):
    """批量用户删除Schema"""
    user_ids: List[UUID] = Field(description="用户ID列表")
    soft_delete: bool = Field(True, description="是否软删除")


class UserImport(BaseSchema):
    """用户导入Schema"""
    users: List[UserCreate] = Field(description="用户列表")
    skip_duplicates: bool = Field(True, description="是否跳过重复用户")


class UserExportParams(BaseSchema):
    """用户导出参数Schema"""
    format: str = Field("csv", pattern="^(csv|xlsx|json)$", description="导出格式")
    fields: Optional[List[str]] = Field(None, description="导出字段")
    filters: Optional[UserSearchParams] = Field(None, description="过滤条件")