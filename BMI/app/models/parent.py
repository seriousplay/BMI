"""
家长管理模型
Parent Management Models
"""

import enum
from typing import List, Optional
from datetime import datetime

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, DateTime, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class ParentRelationship(str, enum.Enum):
    """家长关系枚举"""
    FATHER = "father"           # 父亲
    MOTHER = "mother"           # 母亲
    GUARDIAN = "guardian"       # 监护人
    STEPFATHER = "stepfather"   # 继父
    STEPMOTHER = "stepmother"   # 继母
    GRANDFATHER = "grandfather" # 祖父/外祖父
    GRANDMOTHER = "grandmother" # 祖母/外祖母
    OTHER = "other"            # 其他


class CommunicationPreference(str, enum.Enum):
    """沟通偏好枚举"""
    EMAIL = "email"            # 邮件
    SMS = "sms"                # 短信
    PHONE = "phone"            # 电话
    APP_NOTIFICATION = "app"   # 应用通知
    WECHAT = "wechat"          # 微信
    ALL = "all"                # 全部


class ParentNotificationType(str, enum.Enum):
    """家长通知类型"""
    ACADEMIC_PROGRESS = "academic_progress"     # 学习进度
    ASSIGNMENT_SUBMISSION = "assignment"       # 作业提交
    GRADE_UPDATE = "grade_update"               # 成绩更新
    ATTENDANCE = "attendance"                   # 出勤情况
    BEHAVIOR = "behavior"                       # 行为表现
    SCHOOL_EVENT = "school_event"               # 学校活动
    PAYMENT_REMINDER = "payment"                # 缴费提醒
    SYSTEM_ANNOUNCEMENT = "announcement"        # 系统公告


class ParentProfile(BaseModel, AuditMixin):
    """家长档案模型"""
    __tablename__ = "parent_profiles"
    
    # 关联用户
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        comment="用户ID"
    )
    
    # 基本信息
    id_card_number = Column(
        String(20),
        nullable=True,
        comment="身份证号"
    )
    
    phone_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="手机号是否验证"
    )
    
    email_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="邮箱是否验证"
    )
    
    # 职业信息
    occupation = Column(
        String(100),
        nullable=True,
        comment="职业"
    )
    
    company = Column(
        String(200),
        nullable=True,
        comment="工作单位"
    )
    
    education_level = Column(
        String(50),
        nullable=True,
        comment="教育程度"
    )
    
    # 联系信息
    emergency_contact_name = Column(
        String(50),
        nullable=True,
        comment="紧急联系人姓名"
    )
    
    emergency_contact_phone = Column(
        String(20),
        nullable=True,
        comment="紧急联系人电话"
    )
    
    home_address = Column(
        Text,
        nullable=True,
        comment="家庭地址"
    )
    
    work_address = Column(
        Text,
        nullable=True,
        comment="工作地址"
    )
    
    # 沟通偏好
    preferred_communication = Column(
        ARRAY(Enum(CommunicationPreference)),
        nullable=True,
        comment="首选沟通方式"
    )
    
    available_times = Column(
        JSONB,
        nullable=True,
        comment="可联系时间段"
    )
    
    language_preference = Column(
        String(10),
        default="zh",
        nullable=False,
        comment="语言偏好"
    )
    
    # 家庭信息
    family_structure = Column(
        JSONB,
        nullable=True,
        comment="家庭结构信息"
    )
    
    siblings_info = Column(
        JSONB,
        nullable=True,
        comment="兄弟姐妹信息"
    )
    
    # 教育关注
    educational_goals = Column(
        Text,
        nullable=True,
        comment="教育目标"
    )
    
    parenting_style = Column(
        String(50),
        nullable=True,
        comment="教育方式"
    )
    
    concerns_and_expectations = Column(
        Text,
        nullable=True,
        comment="关注点和期望"
    )
    
    # 参与程度
    involvement_level = Column(
        Integer,
        default=3,
        nullable=False,
        comment="参与程度(1-5)"
    )
    
    volunteer_interests = Column(
        ARRAY(String),
        nullable=True,
        comment="志愿活动兴趣"
    )
    
    # 统计信息
    total_children = Column(
        Integer,
        default=0,
        nullable=False,
        comment="孩子总数"
    )
    
    active_children = Column(
        Integer,
        default=0,
        nullable=False,
        comment="在读孩子数"
    )
    
    last_login_at = Column(
        DateTime,
        nullable=True,
        comment="最后登录时间"
    )
    
    # 关联关系
    user = relationship("User", backref="parent_profile")
    children = relationship("ParentChild", back_populates="parent", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_parent_phone_verified", "phone_verified"),
        Index("idx_parent_involvement", "involvement_level"),
        {"comment": "家长档案表"}
    )


class ParentChild(BaseModel):
    """家长-孩子关联模型"""
    __tablename__ = "parent_children"
    
    # 关联信息
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("parent_profiles.id", ondelete="CASCADE"),
        nullable=False,
        comment="家长ID"
    )
    
    child_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="孩子ID"
    )
    
    # 关系信息
    relationship = Column(
        Enum(ParentRelationship),
        nullable=False,
        comment="关系类型"
    )
    
    is_primary_contact = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否为主要联系人"
    )
    
    has_pickup_permission = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否有接送权限"
    )
    
    has_academic_access = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否可查看学习信息"
    )
    
    # 备注信息
    notes = Column(
        Text,
        nullable=True,
        comment="备注"
    )
    
    verified_at = Column(
        DateTime,
        nullable=True,
        comment="关系验证时间"
    )
    
    # 关联关系
    parent = relationship("ParentProfile", back_populates="children")
    child = relationship("User", backref="parent_relationships")
    
    __table_args__ = (
        Index("idx_parent_child", "parent_id", "child_id"),
        Index("idx_child_primary_contact", "child_id", "is_primary_contact"),
        {"comment": "家长孩子关联表"}
    )


class ParentNotification(BaseModel):
    """家长通知模型"""
    __tablename__ = "parent_notifications"
    
    # 接收者
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("parent_profiles.id", ondelete="CASCADE"),
        nullable=False,
        comment="家长ID"
    )
    
    child_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="相关孩子ID"
    )
    
    # 通知内容
    title = Column(
        String(200),
        nullable=False,
        comment="通知标题"
    )
    
    message = Column(
        Text,
        nullable=False,
        comment="通知内容"
    )
    
    notification_type = Column(
        Enum(ParentNotificationType),
        nullable=False,
        comment="通知类型"
    )
    
    # 关联信息
    related_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="相关对象ID"
    )
    
    related_type = Column(
        String(50),
        nullable=True,
        comment="相关对象类型"
    )
    
    # 状态
    is_read = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否已读"
    )
    
    read_at = Column(
        DateTime,
        nullable=True,
        comment="阅读时间"
    )
    
    # 发送方式
    sent_via_email = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否通过邮件发送"
    )
    
    sent_via_sms = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否通过短信发送"
    )
    
    sent_via_app = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否通过应用通知"
    )
    
    # 优先级
    priority = Column(
        String(10),
        default="normal",
        nullable=False,
        comment="优先级"
    )
    
    # 关联关系
    parent = relationship("ParentProfile", backref="notifications")
    child = relationship("User", backref="parent_notifications")
    
    __table_args__ = (
        Index("idx_parent_notification", "parent_id"),
        Index("idx_notification_read", "is_read"),
        Index("idx_notification_type", "notification_type"),
        Index("idx_notification_child", "child_id"),
        {"comment": "家长通知表"}
    )


class ParentTeacherCommunication(BaseModel, AuditMixin):
    """家长-教师沟通记录模型"""
    __tablename__ = "parent_teacher_communications"
    
    # 参与者
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("parent_profiles.id", ondelete="CASCADE"),
        nullable=False,
        comment="家长ID"
    )
    
    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="教师ID"
    )
    
    child_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 沟通信息
    subject = Column(
        String(200),
        nullable=False,
        comment="主题"
    )
    
    content = Column(
        Text,
        nullable=False,
        comment="沟通内容"
    )
    
    communication_type = Column(
        String(50),
        nullable=False,
        comment="沟通类型"
    )
    
    # 发起者
    initiated_by = Column(
        String(20),
        nullable=False,
        comment="发起者(parent/teacher)"
    )
    
    # 状态
    status = Column(
        String(20),
        default="open",
        nullable=False,
        comment="状态"
    )
    
    is_urgent = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否紧急"
    )
    
    # 回复信息
    requires_response = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否需要回复"
    )
    
    response_deadline = Column(
        DateTime,
        nullable=True,
        comment="回复截止时间"
    )
    
    # 附件
    attachments = Column(
        JSONB,
        nullable=True,
        comment="附件信息"
    )
    
    # 关联关系
    parent = relationship("ParentProfile", backref="teacher_communications")
    teacher = relationship("User", foreign_keys=[teacher_id], backref="parent_communications")
    child = relationship("User", foreign_keys=[child_id], backref="communication_records")
    
    __table_args__ = (
        Index("idx_communication_parent", "parent_id"),
        Index("idx_communication_teacher", "teacher_id"),
        Index("idx_communication_child", "child_id"),
        Index("idx_communication_status", "status"),
        {"comment": "家长教师沟通记录表"}
    )


class ParentEngagement(BaseModel):
    """家长参与度记录模型"""
    __tablename__ = "parent_engagements"
    
    # 关联信息
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("parent_profiles.id", ondelete="CASCADE"),
        nullable=False,
        comment="家长ID"
    )
    
    child_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="孩子ID"
    )
    
    # 参与活动
    activity_type = Column(
        String(50),
        nullable=False,
        comment="活动类型"
    )
    
    activity_name = Column(
        String(200),
        nullable=False,
        comment="活动名称"
    )
    
    activity_date = Column(
        DateTime,
        nullable=False,
        comment="活动日期"
    )
    
    # 参与度评估
    attendance_status = Column(
        String(20),
        nullable=False,
        comment="出席状态"
    )
    
    participation_level = Column(
        Integer,
        nullable=True,
        comment="参与程度(1-5)"
    )
    
    feedback = Column(
        Text,
        nullable=True,
        comment="反馈意见"
    )
    
    # 统计信息
    duration_minutes = Column(
        Integer,
        nullable=True,
        comment="参与时长(分钟)"
    )
    
    satisfaction_rating = Column(
        Integer,
        nullable=True,
        comment="满意度评分(1-5)"
    )
    
    # 关联关系
    parent = relationship("ParentProfile", backref="engagement_records")
    child = relationship("User", backref="parent_engagement_records")
    
    __table_args__ = (
        Index("idx_engagement_parent", "parent_id"),
        Index("idx_engagement_child", "child_id"),
        Index("idx_engagement_date", "activity_date"),
        Index("idx_engagement_type", "activity_type"),
        {"comment": "家长参与度记录表"}
    )


class StudentProgressReport(BaseModel, AuditMixin):
    """学生进度报告模型"""
    __tablename__ = "student_progress_reports"
    
    # 学生信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 报告信息
    report_period = Column(
        String(50),
        nullable=False,
        comment="报告周期"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="学科"
    )
    
    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="任课教师ID"
    )
    
    # 成绩信息
    current_grade = Column(
        Float,
        nullable=True,
        comment="当前成绩"
    )
    
    grade_trend = Column(
        String(20),
        nullable=True,
        comment="成绩趋势"
    )
    
    class_ranking = Column(
        Integer,
        nullable=True,
        comment="班级排名"
    )
    
    grade_ranking = Column(
        Integer,
        nullable=True,
        comment="年级排名"
    )
    
    # 学习表现
    attendance_rate = Column(
        Float,
        nullable=True,
        comment="出勤率"
    )
    
    homework_completion_rate = Column(
        Float,
        nullable=True,
        comment="作业完成率"
    )
    
    participation_score = Column(
        Integer,
        nullable=True,
        comment="课堂参与度"
    )
    
    # 能力评估
    strengths = Column(
        ARRAY(String),
        nullable=True,
        comment="优势领域"
    )
    
    areas_for_improvement = Column(
        ARRAY(String),
        nullable=True,
        comment="待改进领域"
    )
    
    # 教师评语
    teacher_comments = Column(
        Text,
        nullable=True,
        comment="教师评语"
    )
    
    recommendations = Column(
        JSONB,
        nullable=True,
        comment="改进建议"
    )
    
    # 发送状态
    sent_to_parents = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否已发送给家长"
    )
    
    sent_at = Column(
        DateTime,
        nullable=True,
        comment="发送时间"
    )
    
    # 关联关系
    student = relationship("User", foreign_keys=[student_id], backref="progress_reports")
    teacher = relationship("User", foreign_keys=[teacher_id], backref="created_progress_reports")
    
    __table_args__ = (
        Index("idx_progress_student", "student_id"),
        Index("idx_progress_period", "report_period"),
        Index("idx_progress_subject", "subject"),
        Index("idx_progress_sent", "sent_to_parents"),
        {"comment": "学生进度报告表"}
    )