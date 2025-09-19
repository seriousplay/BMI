"""
个性化推荐模型
Personalized Recommendation Models
"""

import enum
from typing import Dict, Any
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey, Index, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin
from app.models.user import GradeLevel
from app.models.course import Subject, DifficultyLevel


class RecommendationType(str, enum.Enum):
    """推荐类型枚举"""
    COURSE = "course"           # 课程推荐
    CONTENT = "content"         # 内容推荐
    EXERCISE = "exercise"       # 练习推荐
    KNOWLEDGE = "knowledge"     # 知识点推荐
    LEARNING_PATH = "learning_path"  # 学习路径推荐
    STUDY_METHOD = "study_method"    # 学习方法推荐


class RecommendationReason(str, enum.Enum):
    """推荐原因枚举"""
    SIMILAR_USERS = "similar_users"         # 相似用户喜欢
    LEARNING_PATTERN = "learning_pattern"   # 学习模式匹配
    DIFFICULTY_MATCH = "difficulty_match"   # 难度匹配
    KNOWLEDGE_GAP = "knowledge_gap"         # 知识缺陷
    INTEREST_BASED = "interest_based"       # 兴趣相关
    PERFORMANCE_BOOST = "performance_boost" # 提升薄弱项
    CURRICULUM_NEXT = "curriculum_next"     # 课程体系下一步
    AI_GENERATED = "ai_generated"           # AI智能生成


class UserPreference(BaseModel, AuditMixin):
    """用户偏好模型"""
    __tablename__ = "user_preferences"
    
    # 关联用户
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    # 学科偏好
    preferred_subjects = Column(
        ARRAY(String),
        nullable=True,
        comment="偏好学科列表"
    )
    
    # 难度偏好
    preferred_difficulty = Column(
        String(20),
        nullable=True,
        comment="偏好难度"
    )
    
    # 学习时间偏好
    preferred_study_time = Column(
        JSONB,
        nullable=True,
        comment="偏好学习时间段"
    )
    
    # 学习方式偏好
    learning_style_weights = Column(
        JSONB,
        nullable=True,
        comment="学习方式权重"
    )
    
    # 内容类型偏好
    content_type_preferences = Column(
        JSONB,
        nullable=True,
        comment="内容类型偏好"
    )
    
    # 目标设置
    learning_goals = Column(
        JSONB,
        nullable=True,
        comment="学习目标"
    )
    
    # 关联关系
    user = relationship("User", back_populates="preferences")
    
    __table_args__ = (
        Index("idx_user_preferences_user_id", "user_id"),
        {"comment": "用户偏好表"}
    )


class UserLearningProfile(BaseModel, AuditMixin):
    """用户学习画像模型"""
    __tablename__ = "user_learning_profiles"
    
    # 关联用户
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        comment="用户ID"
    )
    
    # 学习能力评估
    ability_scores = Column(
        JSONB,
        nullable=True,
        comment="各学科能力评分"
    )
    
    # 学习行为特征
    behavior_patterns = Column(
        JSONB,
        nullable=True,
        comment="学习行为模式"
    )
    
    # 学习进度统计
    progress_statistics = Column(
        JSONB,
        nullable=True,
        comment="学习进度统计"
    )
    
    # 知识掌握图谱
    knowledge_mastery_map = Column(
        JSONB,
        nullable=True,
        comment="知识点掌握情况"
    )
    
    # 学习效果分析
    learning_effectiveness = Column(
        JSONB,
        nullable=True,
        comment="学习效果分析"
    )
    
    # 薄弱点分析
    weak_areas = Column(
        JSONB,
        nullable=True,
        comment="薄弱知识点"
    )
    
    # 强项分析
    strong_areas = Column(
        JSONB,
        nullable=True,
        comment="优势知识点"
    )
    
    # 学习风格分析
    learning_style_analysis = Column(
        JSONB,
        nullable=True,
        comment="学习风格分析结果"
    )
    
    # 最后更新时间
    last_analyzed_at = Column(
        DateTime,
        nullable=True,
        comment="最后分析时间"
    )
    
    # 关联关系
    user = relationship("User", back_populates="learning_profile")
    
    __table_args__ = (
        Index("idx_user_learning_profiles_user_id", "user_id"),
        {"comment": "用户学习画像表"}
    )


class RecommendationItem(BaseModel, AuditMixin):
    """推荐项目模型"""
    __tablename__ = "recommendation_items"
    
    # 关联用户
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    # 推荐类型
    recommendation_type = Column(
        String(50),
        nullable=False,
        comment="推荐类型"
    )
    
    # 推荐对象ID（可以是课程、内容、练习等）
    item_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        comment="推荐项目ID"
    )
    
    # 推荐对象类型
    item_type = Column(
        String(50),
        nullable=False,
        comment="推荐项目类型"
    )
    
    # 推荐标题
    title = Column(
        String(200),
        nullable=False,
        comment="推荐标题"
    )
    
    # 推荐描述
    description = Column(
        Text,
        nullable=True,
        comment="推荐描述"
    )
    
    # 推荐分数
    score = Column(
        Float,
        nullable=False,
        default=0.0,
        comment="推荐分数"
    )
    
    # 推荐原因
    reason = Column(
        String(50),
        nullable=False,
        comment="推荐原因"
    )
    
    # 详细原因说明
    reason_detail = Column(
        Text,
        nullable=True,
        comment="推荐原因详细说明"
    )
    
    # 推荐算法
    algorithm = Column(
        String(50),
        nullable=False,
        comment="使用的推荐算法"
    )
    
    # 推荐元数据
    recommendation_metadata = Column(
        JSONB,
        nullable=True,
        comment="推荐相关元数据"
    )
    
    # 是否已查看
    is_viewed = Column(
        Boolean,
        default=False,
        comment="是否已查看"
    )
    
    # 是否已采纳
    is_accepted = Column(
        Boolean,
        default=False,
        comment="是否已采纳"
    )
    
    # 查看时间
    viewed_at = Column(
        DateTime,
        nullable=True,
        comment="查看时间"
    )
    
    # 采纳时间
    accepted_at = Column(
        DateTime,
        nullable=True,
        comment="采纳时间"
    )
    
    # 用户反馈评分
    user_rating = Column(
        Integer,
        nullable=True,
        comment="用户评分(1-5)"
    )
    
    # 用户反馈
    user_feedback = Column(
        Text,
        nullable=True,
        comment="用户反馈"
    )
    
    # 过期时间
    expires_at = Column(
        DateTime,
        nullable=True,
        comment="推荐过期时间"
    )
    
    # 关联关系
    user = relationship("User", back_populates="recommendations")
    
    __table_args__ = (
        Index("idx_recommendation_items_user_id", "user_id"),
        Index("idx_recommendation_items_type", "recommendation_type"),
        Index("idx_recommendation_items_score", "score"),
        Index("idx_recommendation_items_created_at", "created_at"),
        Index("idx_recommendation_items_expires_at", "expires_at"),
        {"comment": "推荐项目表"}
    )


class RecommendationModel(BaseModel, AuditMixin):
    """推荐模型配置"""
    __tablename__ = "recommendation_models"
    
    # 模型名称
    name = Column(
        String(100),
        nullable=False,
        unique=True,
        comment="模型名称"
    )
    
    # 模型类型
    model_type = Column(
        String(50),
        nullable=False,
        comment="模型类型"
    )
    
    # 模型版本
    version = Column(
        String(20),
        nullable=False,
        comment="模型版本"
    )
    
    # 模型描述
    description = Column(
        Text,
        nullable=True,
        comment="模型描述"
    )
    
    # 模型参数
    parameters = Column(
        JSONB,
        nullable=True,
        comment="模型参数配置"
    )
    
    # 适用场景
    applicable_scenarios = Column(
        ARRAY(String),
        nullable=True,
        comment="适用场景列表"
    )
    
    # 性能指标
    performance_metrics = Column(
        JSONB,
        nullable=True,
        comment="模型性能指标"
    )
    
    # 是否启用
    is_active = Column(
        Boolean,
        default=True,
        comment="是否启用"
    )
    
    # 权重
    weight = Column(
        Float,
        default=1.0,
        comment="模型权重"
    )
    
    # 最后训练时间
    last_trained_at = Column(
        DateTime,
        nullable=True,
        comment="最后训练时间"
    )
    
    __table_args__ = (
        Index("idx_recommendation_models_type", "model_type"),
        Index("idx_recommendation_models_active", "is_active"),
        {"comment": "推荐模型配置表"}
    )


class UserSimilarity(BaseModel):
    """用户相似度模型"""
    __tablename__ = "user_similarities"
    
    # 用户A
    user_a_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户A ID"
    )
    
    # 用户B
    user_b_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户B ID"
    )
    
    # 相似度分数
    similarity_score = Column(
        Float,
        nullable=False,
        comment="相似度分数"
    )
    
    # 相似度计算方法
    calculation_method = Column(
        String(50),
        nullable=False,
        comment="计算方法"
    )
    
    # 相似度维度
    similarity_dimensions = Column(
        JSONB,
        nullable=True,
        comment="各维度相似度详情"
    )
    
    # 计算时间
    calculated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="计算时间"
    )
    
    # 关联关系
    user_a = relationship("User", foreign_keys=[user_a_id])
    user_b = relationship("User", foreign_keys=[user_b_id])
    
    __table_args__ = (
        Index("idx_user_similarities_user_a", "user_a_id"),
        Index("idx_user_similarities_user_b", "user_b_id"),
        Index("idx_user_similarities_score", "similarity_score"),
        Index("idx_user_similarities_method", "calculation_method"),
        {"comment": "用户相似度表"}
    )


class ItemSimilarity(BaseModel):
    """项目相似度模型"""
    __tablename__ = "item_similarities"
    
    # 项目A ID
    item_a_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        comment="项目A ID"
    )
    
    # 项目A类型
    item_a_type = Column(
        String(50),
        nullable=False,
        comment="项目A类型"
    )
    
    # 项目B ID
    item_b_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        comment="项目B ID"
    )
    
    # 项目B类型
    item_b_type = Column(
        String(50),
        nullable=False,
        comment="项目B类型"
    )
    
    # 相似度分数
    similarity_score = Column(
        Float,
        nullable=False,
        comment="相似度分数"
    )
    
    # 相似度计算方法
    calculation_method = Column(
        String(50),
        nullable=False,
        comment="计算方法"
    )
    
    # 相似度详情
    similarity_details = Column(
        JSONB,
        nullable=True,
        comment="相似度计算详情"
    )
    
    # 计算时间
    calculated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="计算时间"
    )
    
    __table_args__ = (
        Index("idx_item_similarities_item_a", "item_a_id", "item_a_type"),
        Index("idx_item_similarities_item_b", "item_b_id", "item_b_type"),
        Index("idx_item_similarities_score", "similarity_score"),
        {"comment": "项目相似度表"}
    )