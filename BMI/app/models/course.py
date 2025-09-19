"""
北冥智学课程模型
Course Models for Bei Ming Intelligence
"""

import enum
from typing import List, Optional

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin
from app.models.user import GradeLevel


class Subject(str, enum.Enum):
    """学科枚举"""
    CHINESE = "chinese"          # 语文
    MATH = "math"               # 数学
    ENGLISH = "english"         # 英语
    PHYSICS = "physics"         # 物理
    CHEMISTRY = "chemistry"     # 化学
    BIOLOGY = "biology"         # 生物
    HISTORY = "history"         # 历史
    GEOGRAPHY = "geography"     # 地理
    POLITICS = "politics"       # 政治
    SCIENCE = "science"         # 科学
    IT = "information_technology" # 信息技术
    ART = "art"                 # 美术
    MUSIC = "music"             # 音乐
    PE = "physical_education"   # 体育


class DifficultyLevel(str, enum.Enum):
    """难度等级枚举"""
    BEGINNER = "beginner"       # 初级
    ELEMENTARY = "elementary"   # 基础
    INTERMEDIATE = "intermediate" # 中级
    ADVANCED = "advanced"       # 高级
    EXPERT = "expert"           # 专家级


class CourseStatus(str, enum.Enum):
    """课程状态枚举"""
    DRAFT = "draft"             # 草稿
    PUBLISHED = "published"     # 已发布
    ARCHIVED = "archived"       # 已归档
    SUSPENDED = "suspended"     # 暂停


class ContentType(str, enum.Enum):
    """内容类型枚举"""
    TEXT = "text"               # 文本
    VIDEO = "video"             # 视频
    AUDIO = "audio"             # 音频
    IMAGE = "image"             # 图片
    INTERACTIVE = "interactive" # 互动内容
    QUIZ = "quiz"               # 测验
    EXERCISE = "exercise"       # 练习


class Course(BaseModel, AuditMixin):
    """课程模型"""
    
    __tablename__ = "courses"
    
    # 基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="课程标题"
    )
    
    subtitle = Column(
        String(500),
        nullable=True,
        comment="课程副标题"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="课程描述"
    )
    
    cover_image_url = Column(
        String(500),
        nullable=True,
        comment="封面图片URL"
    )
    
    # 课程分类
    subject = Column(
        Enum(Subject),
        nullable=False,
        comment="学科"
    )
    
    grade_level = Column(
        Enum(GradeLevel),
        nullable=False,
        comment="适用年级"
    )
    
    difficulty_level = Column(
        Enum(DifficultyLevel),
        default=DifficultyLevel.ELEMENTARY,
        nullable=False,
        comment="难度等级"
    )
    
    # 课程状态
    status = Column(
        Enum(CourseStatus),
        default=CourseStatus.DRAFT,
        nullable=False,
        comment="课程状态"
    )
    
    # 课程属性
    duration_minutes = Column(
        Integer,
        nullable=True,
        comment="预计学习时长(分钟)"
    )
    
    lesson_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="课时数量"
    )
    
    # 标签和关键词
    tags = Column(
        ARRAY(String),
        nullable=True,
        comment="标签"
    )
    
    keywords = Column(
        ARRAY(String),
        nullable=True,
        comment="关键词"
    )
    
    # 学习目标和要求
    learning_objectives = Column(
        JSONB,
        nullable=True,
        comment="学习目标"
    )
    
    prerequisites = Column(
        JSONB,
        nullable=True,
        comment="前置要求"
    )
    
    # 课程内容结构
    content_structure = Column(
        JSONB,
        nullable=True,
        comment="内容结构"
    )
    
    # 评估和统计
    average_rating = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="平均评分"
    )
    
    rating_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="评分数量"
    )
    
    enrollment_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="注册学习人数"
    )
    
    completion_rate = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="完成率"
    )
    
    # 创建者信息
    creator_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        comment="创建者ID"
    )
    
    # 关联关系
    creator = relationship("User", backref="created_courses")
    lessons = relationship(
        "Lesson",
        back_populates="course",
        cascade="all, delete-orphan",
        order_by="Lesson.sequence_number"
    )
    
    learning_sessions = relationship(
        "LearningSession",
        back_populates="course"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_course_subject_grade', 'subject', 'grade_level'),
        Index('idx_course_status_difficulty', 'status', 'difficulty_level'),
        Index('idx_course_creator', 'creator_id'),
        Index('idx_course_rating', 'average_rating'),
    )


class Lesson(BaseModel, AuditMixin):
    """课时模型"""
    
    __tablename__ = "lessons"
    
    course_id = Column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        comment="课程ID"
    )
    
    # 基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="课时标题"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="课时描述"
    )
    
    # 课时结构
    sequence_number = Column(
        Integer,
        nullable=False,
        comment="序号"
    )
    
    duration_minutes = Column(
        Integer,
        nullable=True,
        comment="预计时长(分钟)"
    )
    
    # 学习目标
    learning_objectives = Column(
        JSONB,
        nullable=True,
        comment="学习目标"
    )
    
    # 课时内容
    content = Column(
        JSONB,
        nullable=True,
        comment="课时内容"
    )
    
    # 资源和材料
    resources = Column(
        JSONB,
        nullable=True,
        comment="学习资源"
    )
    
    # 评估和练习
    exercises = Column(
        JSONB,
        nullable=True,
        comment="练习题"
    )
    
    assessment_criteria = Column(
        JSONB,
        nullable=True,
        comment="评估标准"
    )
    
    # 关联关系
    course = relationship("Course", back_populates="lessons")
    
    content_items = relationship(
        "ContentItem",
        back_populates="lesson",
        cascade="all, delete-orphan",
        order_by="ContentItem.sequence_number"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_lesson_course_sequence', 'course_id', 'sequence_number'),
    )


class ContentItem(BaseModel, AuditMixin):
    """内容项模型"""
    
    __tablename__ = "content_items"
    
    lesson_id = Column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        comment="课时ID"
    )
    
    # 内容信息
    title = Column(
        String(200),
        nullable=False,
        comment="内容标题"
    )
    
    content_type = Column(
        Enum(ContentType),
        nullable=False,
        comment="内容类型"
    )
    
    sequence_number = Column(
        Integer,
        nullable=False,
        comment="序号"
    )
    
    # 内容数据
    content_data = Column(
        JSONB,
        nullable=True,
        comment="内容数据"
    )
    
    content_url = Column(
        String(500),
        nullable=True,
        comment="内容URL"
    )
    
    # 元数据
    content_metadata = Column(
        JSONB,
        nullable=True,
        comment="内容元数据"
    )
    
    duration_seconds = Column(
        Integer,
        nullable=True,
        comment="内容时长(秒)"
    )
    
    # 关联关系
    lesson = relationship("Lesson", back_populates="content_items")
    
    # 索引
    __table_args__ = (
        Index('idx_content_lesson_sequence', 'lesson_id', 'sequence_number'),
        Index('idx_content_type', 'content_type'),
    )


class KnowledgePoint(BaseModel):
    """知识点模型"""
    
    __tablename__ = "knowledge_points"
    
    # 基本信息
    name = Column(
        String(200),
        nullable=False,
        comment="知识点名称"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="知识点描述"
    )
    
    subject = Column(
        Enum(Subject),
        nullable=False,
        comment="所属学科"
    )
    
    grade_level = Column(
        Enum(GradeLevel),
        nullable=False,
        comment="适用年级"
    )
    
    # 知识点层次
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("knowledge_points.id"),
        nullable=True,
        comment="父知识点ID"
    )
    
    level = Column(
        Integer,
        default=1,
        nullable=False,
        comment="知识点层级"
    )
    
    # 知识点属性
    difficulty_score = Column(
        Float,
        default=1.0,
        nullable=False,
        comment="难度分数"
    )
    
    importance_score = Column(
        Float,
        default=1.0,
        nullable=False,
        comment="重要性分数"
    )
    
    # 关联数据
    prerequisites = Column(
        ARRAY(UUID),
        nullable=True,
        comment="前置知识点"
    )
    
    related_points = Column(
        ARRAY(UUID),
        nullable=True,
        comment="相关知识点"
    )
    
    # 教学资源
    resources = Column(
        JSONB,
        nullable=True,
        comment="教学资源"
    )
    
    # 自引用关系
    children = relationship(
        "KnowledgePoint",
        backref="parent",
        remote_side="KnowledgePoint.id"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_knowledge_subject_grade', 'subject', 'grade_level'),
        Index('idx_knowledge_parent', 'parent_id'),
        Index('idx_knowledge_difficulty', 'difficulty_score'),
    )