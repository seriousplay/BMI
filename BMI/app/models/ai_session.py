"""
北冥智学AI会话模型
AI Session Models for Bei Ming Intelligence
"""

import enum
from typing import List, Optional

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class AIProvider(str, enum.Enum):
    """AI提供商枚举"""
    QWEN = "qwen"                   # 通义千问 (阿里云)
    DEEPSEEK = "deepseek"           # DeepSeek
    OPENAI = "openai"               # OpenAI GPT
    ANTHROPIC = "anthropic"         # Anthropic Claude
    BAIDU = "baidu"                 # 百度文心一言
    ZHIPU = "zhipu"                 # 智谱AI
    MOONSHOT = "moonshot"           # 月之暗面


class SessionType(str, enum.Enum):
    """会话类型枚举"""
    TUTORING = "tutoring"           # 学科辅导
    HOMEWORK_HELP = "homework_help" # 作业帮助
    QUESTION_ANSWER = "qa"          # 问答
    LEARNING_COMPANION = "companion" # 学习伙伴
    ASSESSMENT = "assessment"       # 评估测试
    CREATIVE_WRITING = "creative"   # 创意写作
    PROBLEM_SOLVING = "problem_solving" # 问题解决


class MessageRole(str, enum.Enum):
    """消息角色枚举"""
    USER = "user"                   # 用户
    ASSISTANT = "assistant"         # AI助手
    SYSTEM = "system"               # 系统
    TOOL = "tool"                   # 工具


class AISession(BaseModel, AuditMixin):
    """AI会话模型"""
    
    __tablename__ = "ai_sessions"
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID"
    )
    
    # 会话基本信息
    title = Column(
        String(200),
        nullable=True,
        comment="会话标题"
    )
    
    session_type = Column(
        Enum(SessionType),
        default=SessionType.TUTORING,
        nullable=False,
        comment="会话类型"
    )
    
    # AI配置
    ai_provider = Column(
        Enum(AIProvider),
        default=AIProvider.QWEN,
        nullable=False,
        comment="AI提供商"
    )
    
    model_name = Column(
        String(100),
        nullable=False,
        comment="模型名称"
    )
    
    model_version = Column(
        String(50),
        nullable=True,
        comment="模型版本"
    )
    
    # 会话配置
    system_prompt = Column(
        Text,
        nullable=True,
        comment="系统提示词"
    )
    
    temperature = Column(
        Float,
        default=0.1,
        nullable=False,
        comment="温度参数"
    )
    
    max_tokens = Column(
        Integer,
        default=2000,
        nullable=False,
        comment="最大token数"
    )
    
    # 会话上下文
    context_data = Column(
        JSONB,
        nullable=True,
        comment="上下文数据"
    )
    
    conversation_history = Column(
        JSONB,
        nullable=False,
        default=list,
        comment="对话历史"
    )
    
    # 会话状态
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否活跃"
    )
    
    last_activity_at = Column(
        String(30),
        nullable=True,
        comment="最后活动时间"
    )
    
    # 会话统计
    message_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="消息数量"
    )
    
    total_tokens_used = Column(
        Integer,
        default=0,
        nullable=False,
        comment="总消耗token数"
    )
    
    # 学习相关
    subject = Column(
        String(50),
        nullable=True,
        comment="学科"
    )
    
    grade_level = Column(
        String(20),
        nullable=True,
        comment="年级"
    )
    
    learning_objectives = Column(
        JSONB,
        nullable=True,
        comment="学习目标"
    )
    
    # 质量评估
    user_satisfaction = Column(
        Float,
        nullable=True,
        comment="用户满意度"
    )
    
    effectiveness_score = Column(
        Float,
        nullable=True,
        comment="有效性评分"
    )
    
    # 关联关系
    user = relationship("User", back_populates="ai_sessions")
    
    messages = relationship(
        "AIMessage",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="AIMessage.created_at"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_ai_session_user_type', 'user_id', 'session_type'),
        Index('idx_ai_session_provider_model', 'ai_provider', 'model_name'),
        Index('idx_ai_session_active', 'is_active', 'last_activity_at'),
        Index('idx_ai_session_subject_grade', 'subject', 'grade_level'),
    )


class AIMessage(BaseModel):
    """AI消息模型"""
    
    __tablename__ = "ai_messages"
    
    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_sessions.id", ondelete="CASCADE"),
        nullable=False,
        comment="会话ID"
    )
    
    # 消息内容
    role = Column(
        Enum(MessageRole),
        nullable=False,
        comment="消息角色"
    )
    
    content = Column(
        Text,
        nullable=False,
        comment="消息内容"
    )
    
    # 消息元数据
    sequence_number = Column(
        Integer,
        nullable=False,
        comment="序号"
    )
    
    parent_message_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_messages.id"),
        nullable=True,
        comment="父消息ID"
    )
    
    # AI处理信息
    model_used = Column(
        String(100),
        nullable=True,
        comment="使用的模型"
    )
    
    tokens_used = Column(
        Integer,
        nullable=True,
        comment="消耗的token数"
    )
    
    response_time_ms = Column(
        Integer,
        nullable=True,
        comment="响应时间(毫秒)"
    )
    
    # 处理状态
    is_processed = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否已处理"
    )
    
    error_message = Column(
        Text,
        nullable=True,
        comment="错误信息"
    )
    
    # 内容分析
    content_analysis = Column(
        JSONB,
        nullable=True,
        comment="内容分析"
    )
    
    sentiment_score = Column(
        Float,
        nullable=True,
        comment="情感分数"
    )
    
    # 教学价值
    educational_value = Column(
        Float,
        nullable=True,
        comment="教学价值评分"
    )
    
    knowledge_points = Column(
        ARRAY(String),
        nullable=True,
        comment="涉及知识点"
    )
    
    # 关联关系
    session = relationship("AISession", back_populates="messages")
    
    # 自引用关系 (用于消息树结构)
    children = relationship(
        "AIMessage",
        backref="parent",
        remote_side="AIMessage.id"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_message_session_sequence', 'session_id', 'sequence_number'),
        Index('idx_message_role_processed', 'role', 'is_processed'),
        Index('idx_message_parent', 'parent_message_id'),
    )


class AIPersonality(BaseModel, AuditMixin):
    """AI人格模型"""
    
    __tablename__ = "ai_personalities"
    
    # 基本信息
    name = Column(
        String(100),
        nullable=False,
        unique=True,
        comment="人格名称"
    )
    
    display_name = Column(
        String(100),
        nullable=False,
        comment="显示名称"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="人格描述"
    )
    
    avatar_url = Column(
        String(500),
        nullable=True,
        comment="头像URL"
    )
    
    # 人格特征
    personality_traits = Column(
        JSONB,
        nullable=True,
        comment="人格特征"
    )
    
    teaching_style = Column(
        String(50),
        nullable=True,
        comment="教学风格"
    )
    
    communication_style = Column(
        String(50),
        nullable=True,
        comment="沟通风格"
    )
    
    # 适用范围
    target_age_groups = Column(
        ARRAY(String),
        nullable=True,
        comment="适用年龄组"
    )
    
    subjects = Column(
        ARRAY(String),
        nullable=True,
        comment="适用学科"
    )
    
    # 系统配置
    base_prompt = Column(
        Text,
        nullable=False,
        comment="基础提示词"
    )
    
    response_templates = Column(
        JSONB,
        nullable=True,
        comment="响应模板"
    )
    
    behavioral_rules = Column(
        JSONB,
        nullable=True,
        comment="行为规则"
    )
    
    # 状态
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否激活"
    )
    
    usage_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="使用次数"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_personality_active', 'is_active'),
        Index('idx_personality_usage', 'usage_count'),
    )


class AIModelConfig(BaseModel, AuditMixin):
    """AI模型配置"""
    
    __tablename__ = "ai_model_configs"
    
    # 模型信息
    provider = Column(
        Enum(AIProvider),
        nullable=False,
        comment="AI提供商"
    )
    
    model_name = Column(
        String(100),
        nullable=False,
        comment="模型名称"
    )
    
    model_version = Column(
        String(50),
        nullable=True,
        comment="模型版本"
    )
    
    # 配置参数
    api_endpoint = Column(
        String(500),
        nullable=False,
        comment="API端点"
    )
    
    api_key_name = Column(
        String(100),
        nullable=False,
        comment="API密钥名称"
    )
    
    default_temperature = Column(
        Float,
        default=0.1,
        nullable=False,
        comment="默认温度参数"
    )
    
    default_max_tokens = Column(
        Integer,
        default=2000,
        nullable=False,
        comment="默认最大token数"
    )
    
    # 模型能力
    capabilities = Column(
        JSONB,
        nullable=True,
        comment="模型能力"
    )
    
    supported_languages = Column(
        ARRAY(String),
        nullable=True,
        comment="支持语言"
    )
    
    # 使用配置
    is_enabled = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否启用"
    )
    
    priority = Column(
        Integer,
        default=100,
        nullable=False,
        comment="优先级 (数字越小优先级越高)"
    )
    
    cost_per_1k_tokens = Column(
        Float,
        nullable=True,
        comment="每1K token成本"
    )
    
    # 限制配置
    rate_limit_rpm = Column(
        Integer,
        nullable=True,
        comment="每分钟请求限制"
    )
    
    rate_limit_tpm = Column(
        Integer,
        nullable=True,
        comment="每分钟token限制"
    )
    
    # 统计信息
    usage_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="使用次数"
    )
    
    total_tokens_consumed = Column(
        Integer,
        default=0,
        nullable=False,
        comment="总消耗token数"
    )
    
    success_rate = Column(
        Float,
        default=1.0,
        nullable=False,
        comment="成功率"
    )
    
    average_response_time = Column(
        Float,
        nullable=True,
        comment="平均响应时间(秒)"
    )
    
    # 索引
    __table_args__ = (
        Index('idx_model_provider_name', 'provider', 'model_name'),
        Index('idx_model_enabled_priority', 'is_enabled', 'priority'),
        Index('idx_model_usage', 'usage_count'),
    )