"""
北冥智学用户模型
User Models for Bei Ming Intelligence
"""

import enum
from typing import List, Optional

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class UserRole(str, enum.Enum):
    """用户角色枚举"""
    STUDENT = "student"          # 学生
    TEACHER = "teacher"          # 教师
    PARENT = "parent"            # 家长
    ADMIN = "admin"              # 管理员
    SUPER_ADMIN = "super_admin"  # 超级管理员


class UserStatus(str, enum.Enum):
    """用户状态枚举"""
    ACTIVE = "active"        # 活跃
    INACTIVE = "inactive"    # 非活跃
    SUSPENDED = "suspended"  # 暂停
    BANNED = "banned"        # 封禁


class GradeLevel(str, enum.Enum):
    """年级枚举"""
    GRADE_1 = "grade_1"      # 小学一年级
    GRADE_2 = "grade_2"      # 小学二年级
    GRADE_3 = "grade_3"      # 小学三年级
    GRADE_4 = "grade_4"      # 小学四年级
    GRADE_5 = "grade_5"      # 小学五年级
    GRADE_6 = "grade_6"      # 小学六年级
    GRADE_7 = "grade_7"      # 初中一年级
    GRADE_8 = "grade_8"      # 初中二年级
    GRADE_9 = "grade_9"      # 初中三年级
    GRADE_10 = "grade_10"    # 高中一年级
    GRADE_11 = "grade_11"    # 高中二年级
    GRADE_12 = "grade_12"    # 高中三年级


class User(BaseModel, AuditMixin):
    """用户模型"""
    
    __tablename__ = "users"
    
    # 基本信息
    username = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="用户名"
    )
    
    email = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
        comment="邮箱地址"
    )
    
    phone = Column(
        String(20),
        unique=True,
        nullable=True,
        index=True,
        comment="手机号码"
    )
    
    hashed_password = Column(
        String(255),
        nullable=False,
        comment="加密密码"
    )
    
    # 个人信息
    full_name = Column(
        String(100),
        nullable=False,
        comment="真实姓名"
    )
    
    nickname = Column(
        String(50),
        nullable=True,
        comment="昵称"
    )
    
    avatar_url = Column(
        String(500),
        nullable=True,
        comment="头像URL"
    )
    
    gender = Column(
        String(10),
        nullable=True,
        comment="性别"
    )
    
    birth_date = Column(
        String(10),
        nullable=True,
        comment="出生日期"
    )
    
    # 角色和权限
    role = Column(
        Enum(UserRole),
        default=UserRole.STUDENT,
        nullable=False,
        comment="用户角色"
    )
    
    status = Column(
        Enum(UserStatus),
        default=UserStatus.ACTIVE,
        nullable=False,
        comment="用户状态"
    )
    
    # 教育信息
    grade_level = Column(
        Enum(GradeLevel),
        nullable=True,
        comment="年级水平"
    )
    
    school_name = Column(
        String(200),
        nullable=True,
        comment="学校名称"
    )
    
    # 扩展信息
    preferences = Column(
        JSONB,
        nullable=True,
        comment="用户偏好设置"
    )
    
    learning_profile = Column(
        JSONB,
        nullable=True,
        comment="学习档案"
    )
    
    # 系统字段
    is_email_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="邮箱是否已验证"
    )
    
    is_phone_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="手机号是否已验证"
    )
    
    last_login_at = Column(
        String(30),
        nullable=True,
        comment="最后登录时间"
    )
    
    login_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="登录次数"
    )
    
    # 关联关系
    learning_sessions = relationship(
        "LearningSession",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    ai_sessions = relationship(
        "AISession",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    progress_records = relationship(
        "ProgressRecord",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    # 推荐系统关联
    preferences = relationship(
        "UserPreference",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    learning_profile_rel = relationship(
        "UserLearningProfile",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    recommendations = relationship(
        "RecommendationItem",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    # 分析数据关联
    behavior_events = relationship(
        "UserBehaviorEvent",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    sessions = relationship(
        "UserSession",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    learning_progress = relationship(
        "LearningProgress",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    performance_metrics = relationship(
        "UserPerformanceMetrics",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_user_role_status', 'role', 'status'),
        Index('idx_user_grade_school', 'grade_level', 'school_name'),
        Index('idx_user_created_at', 'created_at'),
    )


class UserProfile(BaseModel):
    """用户详细档案"""
    
    __tablename__ = "user_profiles"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        comment="用户ID"
    )
    
    # 详细个人信息
    bio = Column(
        Text,
        nullable=True,
        comment="个人简介"
    )
    
    interests = Column(
        JSONB,
        nullable=True,
        comment="兴趣爱好"
    )
    
    learning_goals = Column(
        JSONB,
        nullable=True,
        comment="学习目标"
    )
    
    learning_style = Column(
        JSONB,
        nullable=True,
        comment="学习风格"
    )
    
    # 联系信息
    address = Column(
        Text,
        nullable=True,
        comment="详细地址"
    )
    
    emergency_contact = Column(
        JSONB,
        nullable=True,
        comment="紧急联系人"
    )
    
    # 教育背景
    education_history = Column(
        JSONB,
        nullable=True,
        comment="教育经历"
    )
    
    # 系统设置
    notification_settings = Column(
        JSONB,
        nullable=True,
        comment="通知设置"
    )
    
    privacy_settings = Column(
        JSONB,
        nullable=True,
        comment="隐私设置"
    )
    
    # 关联关系
    user = relationship("User", backref="profile")


class UserSession(BaseModel):
    """用户会话"""
    
    __tablename__ = "user_sessions"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    session_token = Column(
        String(255),
        unique=True,
        nullable=False,
        comment="会话令牌"
    )
    
    refresh_token = Column(
        String(255),
        unique=True,
        nullable=True,
        comment="刷新令牌"
    )
    
    expires_at = Column(
        String(30),
        nullable=False,
        comment="过期时间"
    )
    
    device_info = Column(
        JSONB,
        nullable=True,
        comment="设备信息"
    )
    
    ip_address = Column(
        String(45),
        nullable=True,
        comment="IP地址"
    )
    
    user_agent = Column(
        Text,
        nullable=True,
        comment="用户代理"
    )
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否活跃"
    )
    
    # 关联关系
    user = relationship("User", backref="sessions")
    
    # 索引
    __table_args__ = (
        Index('idx_session_user_active', 'user_id', 'is_active'),
        Index('idx_session_token', 'session_token'),
        Index('idx_session_expires', 'expires_at'),
    )