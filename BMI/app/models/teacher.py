"""
教师管理模型
Teacher Management Models
"""

import enum
from typing import List, Optional
from datetime import datetime

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class ClassStatus(str, enum.Enum):
    """班级状态枚举"""
    ACTIVE = "active"           # 活跃
    ARCHIVED = "archived"       # 已归档
    SUSPENDED = "suspended"     # 暂停


class AssignmentType(str, enum.Enum):
    """作业类型枚举"""
    HOMEWORK = "homework"       # 作业
    QUIZ = "quiz"              # 小测验
    PROJECT = "project"        # 项目
    READING = "reading"        # 阅读任务
    PRACTICE = "practice"      # 练习


class AssignmentStatus(str, enum.Enum):
    """作业状态枚举"""
    DRAFT = "draft"            # 草稿
    PUBLISHED = "published"    # 已发布
    CLOSED = "closed"          # 已关闭
    GRADED = "graded"          # 已评分


class SubmissionStatus(str, enum.Enum):
    """提交状态枚举"""
    NOT_SUBMITTED = "not_submitted"  # 未提交
    SUBMITTED = "submitted"          # 已提交
    LATE = "late"                   # 逾期提交
    GRADED = "graded"               # 已评分
    RETURNED = "returned"           # 已返回


class Class(BaseModel, AuditMixin):
    """班级模型"""
    __tablename__ = "classes"
    
    # 班级基本信息
    name = Column(
        String(100),
        nullable=False,
        comment="班级名称"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="班级描述"
    )
    
    class_code = Column(
        String(20),
        unique=True,
        nullable=False,
        comment="班级代码"
    )
    
    # 教师信息
    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="主教师ID"
    )
    
    assistant_teacher_ids = Column(
        ARRAY(UUID),
        nullable=True,
        comment="助教ID列表"
    )
    
    # 课程关联
    subject = Column(
        String(50),
        nullable=False,
        comment="学科"
    )
    
    grade_level = Column(
        String(20),
        nullable=False,
        comment="年级"
    )
    
    # 班级设置
    max_students = Column(
        Integer,
        default=50,
        nullable=False,
        comment="最大学生数"
    )
    
    status = Column(
        Enum(ClassStatus),
        default=ClassStatus.ACTIVE,
        nullable=False,
        comment="班级状态"
    )
    
    # 学期信息
    semester = Column(
        String(20),
        nullable=True,
        comment="学期"
    )
    
    academic_year = Column(
        String(10),
        nullable=True,
        comment="学年"
    )
    
    # 班级配置
    settings = Column(
        JSONB,
        nullable=True,
        comment="班级配置"
    )
    
    # 关联关系
    teacher = relationship("User", foreign_keys=[teacher_id], backref="teaching_classes")
    students = relationship("ClassStudent", back_populates="class_obj", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="class_obj", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_class_teacher", "teacher_id"),
        Index("idx_class_code", "class_code"),
        Index("idx_class_subject_grade", "subject", "grade_level"),
        {"comment": "班级表"}
    )


class ClassStudent(BaseModel):
    """班级学生关联模型"""
    __tablename__ = "class_students"
    
    class_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=False,
        comment="班级ID"
    )
    
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 加入信息
    joined_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="加入时间"
    )
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否活跃"
    )
    
    # 学生在班级中的角色
    role = Column(
        String(20),
        default="student",
        nullable=False,
        comment="角色"
    )
    
    # 备注
    notes = Column(
        Text,
        nullable=True,
        comment="备注"
    )
    
    # 关联关系
    class_obj = relationship("Class", back_populates="students")
    student = relationship("User", backref="class_memberships")
    
    __table_args__ = (
        Index("idx_class_student", "class_id", "student_id"),
        Index("idx_student_classes", "student_id"),
        {"comment": "班级学生关联表"}
    )


class Assignment(BaseModel, AuditMixin):
    """作业模型"""
    __tablename__ = "assignments"
    
    # 作业基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="作业标题"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="作业描述"
    )
    
    assignment_type = Column(
        Enum(AssignmentType),
        default=AssignmentType.HOMEWORK,
        nullable=False,
        comment="作业类型"
    )
    
    # 关联信息
    class_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=False,
        comment="班级ID"
    )
    
    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="教师ID"
    )
    
    course_id = Column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="SET NULL"),
        nullable=True,
        comment="关联课程ID"
    )
    
    lesson_id = Column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="SET NULL"),
        nullable=True,
        comment="关联课时ID"
    )
    
    # 时间设置
    published_at = Column(
        DateTime,
        nullable=True,
        comment="发布时间"
    )
    
    due_date = Column(
        DateTime,
        nullable=True,
        comment="截止时间"
    )
    
    # 评分设置
    total_points = Column(
        Integer,
        default=100,
        nullable=False,
        comment="总分"
    )
    
    allow_late_submission = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否允许逾期提交"
    )
    
    late_penalty_percent = Column(
        Integer,
        default=10,
        nullable=False,
        comment="逾期扣分比例"
    )
    
    # 作业内容
    content = Column(
        JSONB,
        nullable=True,
        comment="作业内容"
    )
    
    attachments = Column(
        JSONB,
        nullable=True,
        comment="附件信息"
    )
    
    # 作业设置
    instructions = Column(
        Text,
        nullable=True,
        comment="作业说明"
    )
    
    grading_rubric = Column(
        JSONB,
        nullable=True,
        comment="评分标准"
    )
    
    # 状态
    status = Column(
        Enum(AssignmentStatus),
        default=AssignmentStatus.DRAFT,
        nullable=False,
        comment="作业状态"
    )
    
    # 统计信息
    submission_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="提交数量"
    )
    
    graded_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="已评分数量"
    )
    
    # 关联关系
    class_obj = relationship("Class", back_populates="assignments")
    teacher = relationship("User", backref="created_assignments")
    course = relationship("Course", backref="assignments")
    lesson = relationship("Lesson", backref="assignments")
    submissions = relationship("AssignmentSubmission", back_populates="assignment", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_assignment_class", "class_id"),
        Index("idx_assignment_teacher", "teacher_id"),
        Index("idx_assignment_due_date", "due_date"),
        Index("idx_assignment_status", "status"),
        {"comment": "作业表"}
    )


class AssignmentSubmission(BaseModel, AuditMixin):
    """作业提交模型"""
    __tablename__ = "assignment_submissions"
    
    # 关联信息
    assignment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("assignments.id", ondelete="CASCADE"),
        nullable=False,
        comment="作业ID"
    )
    
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 提交信息
    submitted_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="提交时间"
    )
    
    is_late = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否逾期"
    )
    
    # 提交内容
    content = Column(
        JSONB,
        nullable=True,
        comment="提交内容"
    )
    
    attachments = Column(
        JSONB,
        nullable=True,
        comment="附件信息"
    )
    
    submission_text = Column(
        Text,
        nullable=True,
        comment="提交文本"
    )
    
    # 评分信息
    status = Column(
        Enum(SubmissionStatus),
        default=SubmissionStatus.SUBMITTED,
        nullable=False,
        comment="提交状态"
    )
    
    score = Column(
        Integer,
        nullable=True,
        comment="得分"
    )
    
    grade_percentage = Column(
        Integer,
        nullable=True,
        comment="成绩百分比"
    )
    
    # 教师反馈
    feedback = Column(
        Text,
        nullable=True,
        comment="教师反馈"
    )
    
    graded_at = Column(
        DateTime,
        nullable=True,
        comment="评分时间"
    )
    
    graded_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="评分教师ID"
    )
    
    # 评分详情
    grading_details = Column(
        JSONB,
        nullable=True,
        comment="评分详情"
    )
    
    # 重提交信息
    attempt_number = Column(
        Integer,
        default=1,
        nullable=False,
        comment="尝试次数"
    )
    
    parent_submission_id = Column(
        UUID(as_uuid=True),
        ForeignKey("assignment_submissions.id", ondelete="SET NULL"),
        nullable=True,
        comment="父提交ID"
    )
    
    # 关联关系
    assignment = relationship("Assignment", back_populates="submissions")
    student = relationship("User", foreign_keys=[student_id], backref="assignment_submissions")
    grader = relationship("User", foreign_keys=[graded_by], backref="graded_submissions")
    parent_submission = relationship("AssignmentSubmission", remote_side="AssignmentSubmission.id", backref="resubmissions")
    
    __table_args__ = (
        Index("idx_submission_assignment", "assignment_id"),
        Index("idx_submission_student", "student_id"),
        Index("idx_submission_status", "status"),
        Index("idx_submission_graded", "graded_at"),
        {"comment": "作业提交表"}
    )


class TeacherProfile(BaseModel, AuditMixin):
    """教师档案模型"""
    __tablename__ = "teacher_profiles"
    
    # 关联用户
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        comment="用户ID"
    )
    
    # 教师信息
    employee_id = Column(
        String(50),
        unique=True,
        nullable=True,
        comment="工号"
    )
    
    department = Column(
        String(100),
        nullable=True,
        comment="部门"
    )
    
    title = Column(
        String(50),
        nullable=True,
        comment="职称"
    )
    
    specializations = Column(
        ARRAY(String),
        nullable=True,
        comment="专业领域"
    )
    
    # 教学经验
    years_of_experience = Column(
        Integer,
        nullable=True,
        comment="教学年限"
    )
    
    education_background = Column(
        JSONB,
        nullable=True,
        comment="教育背景"
    )
    
    certifications = Column(
        JSONB,
        nullable=True,
        comment="资格证书"
    )
    
    # 联系信息
    office_location = Column(
        String(100),
        nullable=True,
        comment="办公室位置"
    )
    
    office_hours = Column(
        JSONB,
        nullable=True,
        comment="办公时间"
    )
    
    # 教学偏好
    teaching_style = Column(
        JSONB,
        nullable=True,
        comment="教学风格"
    )
    
    preferred_class_size = Column(
        Integer,
        nullable=True,
        comment="偏好班级大小"
    )
    
    # 简介
    bio = Column(
        Text,
        nullable=True,
        comment="个人简介"
    )
    
    research_interests = Column(
        Text,
        nullable=True,
        comment="研究兴趣"
    )
    
    # 统计信息
    total_classes = Column(
        Integer,
        default=0,
        nullable=False,
        comment="总班级数"
    )
    
    total_students = Column(
        Integer,
        default=0,
        nullable=False,
        comment="总学生数"
    )
    
    average_rating = Column(
        Integer,
        nullable=True,
        comment="平均评分"
    )
    
    # 关联关系
    user = relationship("User", backref="teacher_profile")
    
    __table_args__ = (
        Index("idx_teacher_employee", "employee_id"),
        Index("idx_teacher_department", "department"),
        {"comment": "教师档案表"}
    )


class TeacherNotification(BaseModel):
    """教师通知模型"""
    __tablename__ = "teacher_notifications"
    
    # 接收者
    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="教师ID"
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
        String(50),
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
    
    # 优先级
    priority = Column(
        String(10),
        default="normal",
        nullable=False,
        comment="优先级"
    )
    
    # 关联关系
    teacher = relationship("User", backref="teacher_notifications")
    
    __table_args__ = (
        Index("idx_notification_teacher", "teacher_id"),
        Index("idx_notification_read", "is_read"),
        Index("idx_notification_type", "notification_type"),
        {"comment": "教师通知表"}
    )