"""
北冥智学学习记录模型
Learning Record Models for Bei Ming Intelligence
"""

import enum
from typing import List, Optional

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class SessionStatus(str, enum.Enum):
    """学习会话状态枚举"""
    STARTED = "started"         # 已开始
    IN_PROGRESS = "in_progress" # 进行中
    PAUSED = "paused"           # 暂停
    COMPLETED = "completed"     # 已完成
    ABANDONED = "abandoned"     # 已放弃


class PerformanceLevel(str, enum.Enum):
    """表现水平枚举"""
    EXCELLENT = "excellent"     # 优秀
    GOOD = "good"               # 良好
    AVERAGE = "average"         # 一般
    BELOW_AVERAGE = "below_average" # 低于平均
    POOR = "poor"               # 较差


class LearningSession(BaseModel, AuditMixin):
    """学习会话模型"""
    
    __tablename__ = "learning_sessions"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    course_id = Column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        comment="课程ID"
    )
    
    lesson_id = Column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=True,
        comment="课时ID"
    )
    
    # 会话基本信息
    session_name = Column(
        String(200),
        nullable=True,
        comment="会话名称"
    )
    
    status = Column(
        Enum(SessionStatus),
        default=SessionStatus.STARTED,
        nullable=False,
        comment="会话状态"
    )
    
    # 时间记录
    start_time = Column(
        String(30),
        nullable=False,
        comment="开始时间"
    )
    
    end_time = Column(
        String(30),
        nullable=True,
        comment="结束时间"
    )
    
    duration_seconds = Column(
        Integer,
        default=0,
        nullable=False,
        comment="学习时长(秒)"
    )
    
    pause_duration_seconds = Column(
        Integer,
        default=0,
        nullable=False,
        comment="暂停时长(秒)"
    )
    
    # 学习进度
    progress_percentage = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="进度百分比"
    )
    
    completed_items = Column(
        JSONB,
        nullable=True,
        comment="已完成项目"
    )
    
    current_position = Column(
        JSONB,
        nullable=True,
        comment="当前位置"
    )
    
    # 学习表现
    performance_score = Column(
        Float,
        nullable=True,
        comment="表现分数"
    )
    
    performance_level = Column(
        Enum(PerformanceLevel),
        nullable=True,
        comment="表现水平"
    )
    
    # 学习数据
    interaction_data = Column(
        JSONB,
        nullable=True,
        comment="交互数据"
    )
    
    learning_analytics = Column(
        JSONB,
        nullable=True,
        comment="学习分析数据"
    )
    
    # 笔记和反馈
    notes = Column(
        Text,
        nullable=True,
        comment="学习笔记"
    )
    
    feedback = Column(
        JSONB,
        nullable=True,
        comment="反馈信息"
    )
    
    # 关联关系
    user = relationship("User", back_populates="learning_sessions")
    course = relationship("Course", back_populates="learning_sessions")
    lesson = relationship("Lesson", backref="learning_sessions")
    
    progress_records = relationship(
        "ProgressRecord",
        back_populates="learning_session",
        cascade="all, delete-orphan"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_session_user_course', 'user_id', 'course_id'),
        Index('idx_session_status_start', 'status', 'start_time'),
        Index('idx_session_progress', 'progress_percentage'),
    )


class ProgressRecord(BaseModel):
    """进度记录模型"""
    
    __tablename__ = "progress_records"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    learning_session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("learning_sessions.id", ondelete="CASCADE"),
        nullable=True,
        comment="学习会话ID"
    )
    
    content_item_id = Column(
        UUID(as_uuid=True),
        ForeignKey("content_items.id", ondelete="CASCADE"),
        nullable=True,
        comment="内容项ID"
    )
    
    knowledge_point_id = Column(
        UUID(as_uuid=True),
        ForeignKey("knowledge_points.id", ondelete="CASCADE"),
        nullable=True,
        comment="知识点ID"
    )
    
    # 进度信息
    action_type = Column(
        String(50),
        nullable=False,
        comment="行为类型"
    )
    
    progress_value = Column(
        Float,
        nullable=False,
        comment="进度值"
    )
    
    completion_status = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否完成"
    )
    
    # 表现数据
    score = Column(
        Float,
        nullable=True,
        comment="得分"
    )
    
    accuracy_rate = Column(
        Float,
        nullable=True,
        comment="正确率"
    )
    
    time_spent_seconds = Column(
        Integer,
        nullable=True,
        comment="花费时间(秒)"
    )
    
    # 上下文数据
    context_data = Column(
        JSONB,
        nullable=True,
        comment="上下文数据"
    )
    
    # 关联关系
    user = relationship("User", back_populates="progress_records")
    learning_session = relationship("LearningSession", back_populates="progress_records")
    content_item = relationship("ContentItem", backref="progress_records")
    knowledge_point = relationship("KnowledgePoint", backref="progress_records")
    
    # 索引
    __table_args__ = (
        Index('idx_progress_user_session', 'user_id', 'learning_session_id'),
        Index('idx_progress_content', 'content_item_id'),
        Index('idx_progress_knowledge', 'knowledge_point_id'),
        Index('idx_progress_action_type', 'action_type'),
    )


class Assessment(BaseModel, AuditMixin):
    """评估模型"""
    
    __tablename__ = "assessments"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    course_id = Column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=True,
        comment="课程ID"
    )
    
    lesson_id = Column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=True,
        comment="课时ID"
    )
    
    # 评估基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="评估标题"
    )
    
    assessment_type = Column(
        String(50),
        nullable=False,
        comment="评估类型"
    )
    
    # 评估配置
    total_questions = Column(
        Integer,
        nullable=False,
        comment="总题数"
    )
    
    time_limit_seconds = Column(
        Integer,
        nullable=True,
        comment="时间限制(秒)"
    )
    
    passing_score = Column(
        Float,
        nullable=True,
        comment="及格分数"
    )
    
    # 评估结果
    start_time = Column(
        String(30),
        nullable=True,
        comment="开始时间"
    )
    
    end_time = Column(
        String(30),
        nullable=True,
        comment="结束时间"
    )
    
    score = Column(
        Float,
        nullable=True,
        comment="得分"
    )
    
    percentage_score = Column(
        Float,
        nullable=True,
        comment="百分比得分"
    )
    
    is_passed = Column(
        Boolean,
        nullable=True,
        comment="是否通过"
    )
    
    # 评估数据
    questions_data = Column(
        JSONB,
        nullable=True,
        comment="题目数据"
    )
    
    answers_data = Column(
        JSONB,
        nullable=True,
        comment="答案数据"
    )
    
    analysis_data = Column(
        JSONB,
        nullable=True,
        comment="分析数据"
    )
    
    # 关联关系
    user = relationship("User", backref="assessments")
    course = relationship("Course", backref="assessments")
    lesson = relationship("Lesson", backref="assessments")
    
    # 索引
    __table_args__ = (
        Index('idx_assessment_user_course', 'user_id', 'course_id'),
        Index('idx_assessment_type_score', 'assessment_type', 'score'),
    )


class LearningGoal(BaseModel, AuditMixin):
    """学习目标模型"""
    
    __tablename__ = "learning_goals"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    # 目标信息
    title = Column(
        String(200),
        nullable=False,
        comment="目标标题"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="目标描述"
    )
    
    goal_type = Column(
        String(50),
        nullable=False,
        comment="目标类型"
    )
    
    # 目标设置
    target_value = Column(
        Float,
        nullable=False,
        comment="目标值"
    )
    
    current_value = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="当前值"
    )
    
    unit = Column(
        String(20),
        nullable=True,
        comment="单位"
    )
    
    # 时间设置
    start_date = Column(
        String(10),
        nullable=False,
        comment="开始日期"
    )
    
    target_date = Column(
        String(10),
        nullable=False,
        comment="目标日期"
    )
    
    # 目标状态
    is_achieved = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否已达成"
    )
    
    achieved_date = Column(
        String(10),
        nullable=True,
        comment="达成日期"
    )
    
    # 目标配置
    configuration = Column(
        JSONB,
        nullable=True,
        comment="目标配置"
    )
    
    # 关联关系
    user = relationship("User", backref="learning_goals")
    
    # 索引
    __table_args__ = (
        Index('idx_goal_user_type', 'user_id', 'goal_type'),
        Index('idx_goal_dates', 'start_date', 'target_date'),
        Index('idx_goal_achieved', 'is_achieved'),
    )