"""
学生成长陪伴模型
Student Growth Companion Models

个性化学习成长陪伴系统的核心数据模型，支持：
- 学生每日学习目标跟踪
- 核心挑战识别与分析
- 学习效率成长陪伴与优化
- 个性化学习路径调整
"""

import enum
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, DateTime, Date, Time, Float, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class LearningGoalType(str, enum.Enum):
    """学习目标类型枚举"""
    KNOWLEDGE = "knowledge"         # 知识掌握
    SKILL = "skill"                # 技能提升
    COMPREHENSION = "comprehension"  # 理解深化
    APPLICATION = "application"      # 应用实践
    ANALYSIS = "analysis"           # 分析能力
    SYNTHESIS = "synthesis"         # 综合创新
    EVALUATION = "evaluation"       # 评估判断


class LearningGoalStatus(str, enum.Enum):
    """学习目标状态枚举"""
    NOT_STARTED = "not_started"     # 未开始
    IN_PROGRESS = "in_progress"     # 进行中
    COMPLETED = "completed"         # 已完成
    PARTIALLY_COMPLETED = "partially_completed"  # 部分完成
    NEED_REVIEW = "need_review"     # 需要复习
    MASTERED = "mastered"          # 已掌握


class ChallengeType(str, enum.Enum):
    """挑战类型枚举"""
    CONCEPTUAL = "conceptual"       # 概念理解
    PROCEDURAL = "procedural"       # 程序性知识
    METACOGNITIVE = "metacognitive" # 元认知
    MOTIVATIONAL = "motivational"   # 动机问题
    ATTENTION = "attention"         # 注意力
    MEMORY = "memory"              # 记忆相关
    TRANSFER = "transfer"          # 迁移应用
    EMOTIONAL = "emotional"        # 情感因素


class ChallengeLevel(str, enum.Enum):
    """挑战难度级别枚举"""
    LOW = "low"                    # 低
    MEDIUM = "medium"              # 中
    HIGH = "high"                  # 高
    CRITICAL = "critical"          # 关键


class LearningSession(BaseModel, AuditMixin):
    """学习会话模型 - 记录每次学习活动的详细信息"""
    __tablename__ = "learning_sessions"
    
    # 基本信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="学科"
    )
    
    topic = Column(
        String(200),
        nullable=False,
        comment="学习主题"
    )
    
    # 时间信息
    session_date = Column(
        Date,
        nullable=False,
        comment="学习日期"
    )
    
    start_time = Column(
        DateTime,
        nullable=False,
        comment="开始时间"
    )
    
    end_time = Column(
        DateTime,
        nullable=True,
        comment="结束时间"
    )
    
    duration_minutes = Column(
        Integer,
        nullable=True,
        comment="持续时长(分钟)"
    )
    
    # 学习内容
    learning_objectives = Column(
        JSONB,
        nullable=True,
        comment="学习目标列表"
    )
    
    content_covered = Column(
        JSONB,
        nullable=True,
        comment="学习内容覆盖"
    )
    
    activities_performed = Column(
        JSONB,
        nullable=True,
        comment="执行的学习活动"
    )
    
    # 学习效果
    comprehension_level = Column(
        Float,
        nullable=True,
        comment="理解程度(0-1)"
    )
    
    engagement_level = Column(
        Float,
        nullable=True,
        comment="参与度(0-1)"
    )
    
    difficulty_rating = Column(
        Float,
        nullable=True,
        comment="难度评价(0-1)"
    )
    
    # AI分析结果
    ai_analysis = Column(
        JSONB,
        nullable=True,
        comment="AI分析结果"
    )
    
    concept_mastery = Column(
        JSONB,
        nullable=True,
        comment="概念掌握度"
    )
    
    # 关联关系
    student = relationship("User", backref="learning_sessions")
    daily_goals = relationship("DailyLearningGoal", back_populates="session")
    challenges = relationship("LearningChallenge", back_populates="session")
    
    __table_args__ = (
        Index("idx_session_student", "student_id"),
        Index("idx_session_date", "session_date"),
        Index("idx_session_subject", "subject"),
        Index("idx_session_student_date", "student_id", "session_date"),
        {"comment": "学习会话表"}
    )


class DailyLearningGoal(BaseModel, AuditMixin):
    """每日学习目标模型"""
    __tablename__ = "daily_learning_goals"
    
    # 关联信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("learning_sessions.id", ondelete="CASCADE"),
        nullable=True,
        comment="关联学习会话ID"
    )
    
    # 目标基本信息
    goal_date = Column(
        Date,
        nullable=False,
        comment="目标日期"
    )
    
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
        Enum(LearningGoalType),
        nullable=False,
        comment="目标类型"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="学科"
    )
    
    # 目标设置
    expected_duration_minutes = Column(
        Integer,
        nullable=True,
        comment="预期用时(分钟)"
    )
    
    actual_duration_minutes = Column(
        Integer,
        nullable=True,
        comment="实际用时(分钟)"
    )
    
    priority_level = Column(
        Integer,
        default=3,
        nullable=False,
        comment="优先级(1-5)"
    )
    
    # 目标状态
    status = Column(
        Enum(LearningGoalStatus),
        default=LearningGoalStatus.NOT_STARTED,
        nullable=False,
        comment="完成状态"
    )
    
    progress_percentage = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="完成进度百分比"
    )
    
    completion_time = Column(
        DateTime,
        nullable=True,
        comment="完成时间"
    )
    
    # 评估指标
    mastery_level = Column(
        Float,
        nullable=True,
        comment="掌握程度(0-1)"
    )
    
    efficiency_score = Column(
        Float,
        nullable=True,
        comment="学习效率得分(0-1)"
    )
    
    # 反馈信息
    self_assessment = Column(
        JSONB,
        nullable=True,
        comment="学生自评"
    )
    
    teacher_feedback = Column(
        Text,
        nullable=True,
        comment="教师反馈"
    )
    
    ai_recommendations = Column(
        JSONB,
        nullable=True,
        comment="AI推荐建议"
    )
    
    # 关联关系
    student = relationship("User", backref="daily_learning_goals")
    session = relationship("LearningSession", back_populates="daily_goals")
    
    __table_args__ = (
        Index("idx_goal_student", "student_id"),
        Index("idx_goal_date", "goal_date"),
        Index("idx_goal_status", "status"),
        Index("idx_goal_student_date", "student_id", "goal_date"),
        {"comment": "每日学习目标表"}
    )


class LearningChallenge(BaseModel, AuditMixin):
    """学习挑战模型 - 识别和跟踪学生面临的核心挑战"""
    __tablename__ = "learning_challenges"
    
    # 关联信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("learning_sessions.id", ondelete="CASCADE"),
        nullable=True,
        comment="关联学习会话ID"
    )
    
    # 挑战基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="挑战标题"
    )
    
    description = Column(
        Text,
        nullable=False,
        comment="挑战描述"
    )
    
    challenge_type = Column(
        Enum(ChallengeType),
        nullable=False,
        comment="挑战类型"
    )
    
    level = Column(
        Enum(ChallengeLevel),
        default=ChallengeLevel.MEDIUM,
        nullable=False,
        comment="挑战难度级别"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="相关学科"
    )
    
    topic = Column(
        String(200),
        nullable=True,
        comment="相关主题"
    )
    
    # 时间信息
    identified_date = Column(
        Date,
        nullable=False,
        comment="识别日期"
    )
    
    first_occurrence = Column(
        DateTime,
        nullable=True,
        comment="首次出现时间"
    )
    
    last_occurrence = Column(
        DateTime,
        nullable=True,
        comment="最近出现时间"
    )
    
    # 挑战分析
    root_cause_analysis = Column(
        JSONB,
        nullable=True,
        comment="根本原因分析"
    )
    
    impact_assessment = Column(
        JSONB,
        nullable=True,
        comment="影响评估"
    )
    
    patterns_identified = Column(
        JSONB,
        nullable=True,
        comment="识别的模式"
    )
    
    # 干预策略
    intervention_strategies = Column(
        JSONB,
        nullable=True,
        comment="干预策略"
    )
    
    recommended_resources = Column(
        JSONB,
        nullable=True,
        comment="推荐资源"
    )
    
    practice_suggestions = Column(
        JSONB,
        nullable=True,
        comment="练习建议"
    )
    
    # 进展跟踪
    is_resolved = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否已解决"
    )
    
    resolution_date = Column(
        Date,
        nullable=True,
        comment="解决日期"
    )
    
    improvement_trend = Column(
        JSONB,
        nullable=True,
        comment="改善趋势数据"
    )
    
    # 关联关系
    student = relationship("User", backref="learning_challenges")
    session = relationship("LearningSession", back_populates="challenges")
    
    __table_args__ = (
        Index("idx_challenge_student", "student_id"),
        Index("idx_challenge_type", "challenge_type"),
        Index("idx_challenge_level", "level"),
        Index("idx_challenge_resolved", "is_resolved"),
        Index("idx_challenge_student_date", "student_id", "identified_date"),
        {"comment": "学习挑战表"}
    )


class LearningEfficiencyMetrics(BaseModel, AuditMixin):
    """学习效率指标模型 - 跟踪学习时间与效果的关系"""
    __tablename__ = "learning_efficiency_metrics"
    
    # 关联信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 时间维度
    metric_date = Column(
        Date,
        nullable=False,
        comment="指标日期"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="学科"
    )
    
    # 学习时间指标
    total_study_time_minutes = Column(
        Integer,
        default=0,
        nullable=False,
        comment="总学习时间(分钟)"
    )
    
    focused_study_time_minutes = Column(
        Integer,
        default=0,
        nullable=False,
        comment="专注学习时间(分钟)"
    )
    
    break_time_minutes = Column(
        Integer,
        default=0,
        nullable=False,
        comment="休息时间(分钟)"
    )
    
    # 效率指标
    concepts_learned = Column(
        Integer,
        default=0,
        nullable=False,
        comment="学会的概念数"
    )
    
    problems_solved = Column(
        Integer,
        default=0,
        nullable=False,
        comment="解决的问题数"
    )
    
    accuracy_rate = Column(
        Float,
        nullable=True,
        comment="正确率"
    )
    
    # 综合效率指标
    learning_velocity = Column(
        Float,
        nullable=True,
        comment="学习速度(概念/小时)"
    )
    
    retention_rate = Column(
        Float,
        nullable=True,
        comment="知识保持率"
    )
    
    efficiency_score = Column(
        Float,
        nullable=True,
        comment="综合效率得分(0-1)"
    )
    
    # 对比基准
    peer_average_time = Column(
        Float,
        nullable=True,
        comment="同龄人平均用时"
    )
    
    time_efficiency_ratio = Column(
        Float,
        nullable=True,
        comment="时间效率比(相对同龄人)"
    )
    
    historical_improvement = Column(
        Float,
        nullable=True,
        comment="历史改进幅度"
    )
    
    # 详细分析
    efficiency_breakdown = Column(
        JSONB,
        nullable=True,
        comment="效率分解分析"
    )
    
    bottleneck_analysis = Column(
        JSONB,
        nullable=True,
        comment="瓶颈分析"
    )
    
    optimization_suggestions = Column(
        JSONB,
        nullable=True,
        comment="优化建议"
    )
    
    # 关联关系
    student = relationship("User", backref="efficiency_metrics")
    
    __table_args__ = (
        Index("idx_efficiency_student", "student_id"),
        Index("idx_efficiency_date", "metric_date"),
        Index("idx_efficiency_subject", "subject"),
        Index("idx_efficiency_student_date", "student_id", "metric_date"),
        {"comment": "学习效率指标表"}
    )


class PersonalizedLearningPath(BaseModel, AuditMixin):
    """个性化学习路径模型"""
    __tablename__ = "personalized_learning_paths"
    
    # 关联信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 路径基本信息
    path_name = Column(
        String(200),
        nullable=False,
        comment="路径名称"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="学科"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="路径描述"
    )
    
    # 路径配置
    difficulty_level = Column(
        Float,
        nullable=False,
        comment="难度级别(0-1)"
    )
    
    estimated_duration_days = Column(
        Integer,
        nullable=True,
        comment="预计完成天数"
    )
    
    learning_style_preferences = Column(
        JSONB,
        nullable=True,
        comment="学习风格偏好"
    )
    
    # 路径内容
    milestones = Column(
        JSONB,
        nullable=False,
        comment="学习里程碑"
    )
    
    learning_sequence = Column(
        JSONB,
        nullable=False,
        comment="学习序列"
    )
    
    adaptive_rules = Column(
        JSONB,
        nullable=True,
        comment="自适应规则"
    )
    
    # 进度跟踪
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否激活"
    )
    
    start_date = Column(
        Date,
        nullable=True,
        comment="开始日期"
    )
    
    completion_date = Column(
        Date,
        nullable=True,
        comment="完成日期"
    )
    
    progress_percentage = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="完成进度"
    )
    
    current_milestone = Column(
        String(200),
        nullable=True,
        comment="当前里程碑"
    )
    
    # AI调整记录
    adaptation_history = Column(
        JSONB,
        nullable=True,
        comment="适应性调整历史"
    )
    
    performance_analysis = Column(
        JSONB,
        nullable=True,
        comment="绩效分析"
    )
    
    # 关联关系
    student = relationship("User", backref="learning_paths")
    
    __table_args__ = (
        Index("idx_path_student", "student_id"),
        Index("idx_path_subject", "subject"),
        Index("idx_path_active", "is_active"),
        {"comment": "个性化学习路径表"}
    )


class StudentGrowthSummary(BaseModel, AuditMixin):
    """学生成长总结模型 - 周期性成长报告"""
    __tablename__ = "student_growth_summaries"
    
    # 关联信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 时间范围
    period_type = Column(
        String(20),
        nullable=False,
        comment="周期类型(daily/weekly/monthly)"
    )
    
    start_date = Column(
        Date,
        nullable=False,
        comment="开始日期"
    )
    
    end_date = Column(
        Date,
        nullable=False,
        comment="结束日期"
    )
    
    # 学习统计
    total_study_hours = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="总学习小时数"
    )
    
    goals_completed = Column(
        Integer,
        default=0,
        nullable=False,
        comment="完成目标数"
    )
    
    goals_attempted = Column(
        Integer,
        default=0,
        nullable=False,
        comment="尝试目标数"
    )
    
    challenges_resolved = Column(
        Integer,
        default=0,
        nullable=False,
        comment="解决挑战数"
    )
    
    # 效率指标
    average_efficiency_score = Column(
        Float,
        nullable=True,
        comment="平均效率得分"
    )
    
    time_optimization_achieved = Column(
        Float,
        nullable=True,
        comment="实现的时间优化(小时)"
    )
    
    learning_acceleration_rate = Column(
        Float,
        nullable=True,
        comment="学习加速率"
    )
    
    # 成长分析
    strengths_identified = Column(
        JSONB,
        nullable=True,
        comment="识别的优势"
    )
    
    areas_for_improvement = Column(
        JSONB,
        nullable=True,
        comment="待改进领域"
    )
    
    breakthrough_moments = Column(
        JSONB,
        nullable=True,
        comment="突破时刻"
    )
    
    # 预测与建议
    growth_trajectory = Column(
        JSONB,
        nullable=True,
        comment="成长轨迹预测"
    )
    
    next_period_recommendations = Column(
        JSONB,
        nullable=True,
        comment="下期建议"
    )
    
    life_skills_development = Column(
        JSONB,
        nullable=True,
        comment="生活技能发展"
    )
    
    # 关联关系
    student = relationship("User", backref="growth_summaries")
    
    __table_args__ = (
        Index("idx_summary_student", "student_id"),
        Index("idx_summary_period", "period_type"),
        Index("idx_summary_date_range", "start_date", "end_date"),
        {"comment": "学生成长总结表"}
    )