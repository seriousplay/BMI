"""
跨学科协作教学模型
Cross-Curricular Collaboration Models

支持毕业目标（Graduate Aims）的跨学科融合设计：
- 毕业目标管理与分解
- 跨学科项目设计
- 多教师协作管理
- 能力发展追踪
- 项目式学习(PBL)管理
"""

import enum
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import Column, String, Integer, Text, Boolean, Enum, ForeignKey, Index, DateTime, Date, Float, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship

from app.models.base import BaseModel, AuditMixin


class GraduateAimCategory(str, enum.Enum):
    """毕业目标类别枚举"""
    ACADEMIC_EXCELLENCE = "academic_excellence"       # 学术卓越
    CRITICAL_THINKING = "critical_thinking"           # 批判性思维
    CREATIVITY = "creativity"                         # 创新创造
    COMMUNICATION = "communication"                   # 沟通表达
    COLLABORATION = "collaboration"                   # 协作能力
    LEADERSHIP = "leadership"                         # 领导力
    GLOBAL_CITIZENSHIP = "global_citizenship"         # 全球公民意识
    EMOTIONAL_INTELLIGENCE = "emotional_intelligence" # 情商发展
    DIGITAL_LITERACY = "digital_literacy"             # 数字素养
    SUSTAINABILITY_AWARENESS = "sustainability_awareness" # 可持续发展意识
    CULTURAL_COMPETENCE = "cultural_competence"       # 文化素养
    ETHICAL_REASONING = "ethical_reasoning"           # 道德推理


class CompetencyLevel(str, enum.Enum):
    """能力水平枚举"""
    EMERGING = "emerging"        # 新兴
    DEVELOPING = "developing"    # 发展中
    PROFICIENT = "proficient"    # 熟练
    ADVANCED = "advanced"        # 高级
    EXPERT = "expert"           # 专家级


class ProjectStatus(str, enum.Enum):
    """项目状态枚举"""
    DRAFT = "draft"                    # 草稿
    PLANNING = "planning"              # 规划中
    IN_PROGRESS = "in_progress"        # 进行中
    REVIEW = "review"                  # 评审中
    COMPLETED = "completed"            # 已完成
    ARCHIVED = "archived"              # 已归档
    CANCELLED = "cancelled"            # 已取消


class CollaborationType(str, enum.Enum):
    """协作类型枚举"""
    CROSS_SUBJECT = "cross_subject"    # 跨学科
    TEAM_TEACHING = "team_teaching"    # 团队教学
    PROJECT_BASED = "project_based"    # 项目式
    INTERDISCIPLINARY = "interdisciplinary"  # 跨领域
    THEMATIC = "thematic"              # 主题式


class GraduateAim(BaseModel, AuditMixin):
    """毕业目标模型 - 学校层面的毕业标准"""
    __tablename__ = "graduate_aims"
    
    # 基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="目标标题"
    )
    
    description = Column(
        Text,
        nullable=False,
        comment="目标描述"
    )
    
    category = Column(
        Enum(GraduateAimCategory),
        nullable=False,
        comment="目标类别"
    )
    
    # 学校和年级信息
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        comment="学校ID"
    )
    
    grade_levels = Column(
        ARRAY(String),
        nullable=False,
        comment="适用年级列表"
    )
    
    # 目标详细信息
    learning_outcomes = Column(
        JSONB,
        nullable=False,
        comment="学习成果描述"
    )
    
    assessment_criteria = Column(
        JSONB,
        nullable=False,
        comment="评估标准"
    )
    
    competency_framework = Column(
        JSONB,
        nullable=True,
        comment="能力框架定义"
    )
    
    # 实施信息
    implementation_timeline = Column(
        JSONB,
        nullable=True,
        comment="实施时间线"
    )
    
    prerequisite_aims = Column(
        ARRAY(UUID),
        nullable=True,
        comment="前置目标ID列表"
    )
    
    # 状态与版本
    version = Column(
        String(20),
        default="1.0",
        nullable=False,
        comment="版本号"
    )
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="是否激活"
    )
    
    effective_date = Column(
        Date,
        nullable=True,
        comment="生效日期"
    )
    
    # 权重和优先级
    weight = Column(
        Float,
        default=1.0,
        nullable=False,
        comment="权重"
    )
    
    priority_level = Column(
        Integer,
        default=3,
        nullable=False,
        comment="优先级(1-5)"
    )
    
    # 关联关系
    subject_mappings = relationship("SubjectAimMapping", back_populates="graduate_aim", cascade="all, delete-orphan")
    projects = relationship("CrossCurricularProject", back_populates="graduate_aims")
    student_progress = relationship("StudentAimProgress", back_populates="graduate_aim", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_graduate_aim_school", "school_id"),
        Index("idx_graduate_aim_category", "category"),
        Index("idx_graduate_aim_active", "is_active"),
        {"comment": "毕业目标表"}
    )


class SubjectAimMapping(BaseModel, AuditMixin):
    """学科目标映射模型 - 将毕业目标分解到各学科"""
    __tablename__ = "subject_aim_mappings"
    
    # 关联信息
    graduate_aim_id = Column(
        UUID(as_uuid=True),
        ForeignKey("graduate_aims.id", ondelete="CASCADE"),
        nullable=False,
        comment="毕业目标ID"
    )
    
    subject = Column(
        String(50),
        nullable=False,
        comment="学科名称"
    )
    
    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="负责教师ID"
    )
    
    # 分解内容
    subject_specific_outcomes = Column(
        JSONB,
        nullable=False,
        comment="学科特定成果"
    )
    
    learning_objectives = Column(
        JSONB,
        nullable=False,
        comment="学习目标列表"
    )
    
    assessment_methods = Column(
        JSONB,
        nullable=True,
        comment="评估方法"
    )
    
    # 实施计划
    curriculum_integration = Column(
        JSONB,
        nullable=True,
        comment="课程整合方案"
    )
    
    teaching_strategies = Column(
        JSONB,
        nullable=True,
        comment="教学策略"
    )
    
    resources_needed = Column(
        JSONB,
        nullable=True,
        comment="所需资源"
    )
    
    # 时间分配
    estimated_hours = Column(
        Integer,
        nullable=True,
        comment="预计教学时长"
    )
    
    semester_distribution = Column(
        JSONB,
        nullable=True,
        comment="学期分布"
    )
    
    # 权重和贡献度
    contribution_weight = Column(
        Float,
        default=1.0,
        nullable=False,
        comment="对毕业目标的贡献权重"
    )
    
    difficulty_level = Column(
        Integer,
        default=3,
        nullable=False,
        comment="难度级别(1-5)"
    )
    
    # 协作要求
    requires_collaboration = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否需要跨学科协作"
    )
    
    collaboration_subjects = Column(
        ARRAY(String),
        nullable=True,
        comment="协作学科列表"
    )
    
    # 关联关系
    graduate_aim = relationship("GraduateAim", back_populates="subject_mappings")
    teacher = relationship("User", backref="subject_aim_mappings")
    
    __table_args__ = (
        Index("idx_subject_mapping_aim", "graduate_aim_id"),
        Index("idx_subject_mapping_subject", "subject"),
        Index("idx_subject_mapping_teacher", "teacher_id"),
        {"comment": "学科目标映射表"}
    )


class CrossCurricularProject(BaseModel, AuditMixin):
    """跨学科项目模型"""
    __tablename__ = "cross_curricular_projects"
    
    # 项目基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="项目标题"
    )
    
    description = Column(
        Text,
        nullable=False,
        comment="项目描述"
    )
    
    project_type = Column(
        Enum(CollaborationType),
        nullable=False,
        comment="协作类型"
    )
    
    # 目标关联
    graduate_aim_ids = Column(
        ARRAY(UUID),
        nullable=False,
        comment="关联的毕业目标ID列表"
    )
    
    # 参与信息
    lead_teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="项目负责教师ID"
    )
    
    participating_teachers = Column(
        JSONB,
        nullable=False,
        comment="参与教师信息列表"
    )
    
    target_grade_levels = Column(
        ARRAY(String),
        nullable=False,
        comment="目标年级"
    )
    
    subjects_involved = Column(
        ARRAY(String),
        nullable=False,
        comment="涉及学科"
    )
    
    # 项目设计
    central_question = Column(
        Text,
        nullable=True,
        comment="中心问题"
    )
    
    project_phases = Column(
        JSONB,
        nullable=False,
        comment="项目阶段设计"
    )
    
    learning_activities = Column(
        JSONB,
        nullable=False,
        comment="学习活动设计"
    )
    
    # 评估设计
    assessment_plan = Column(
        JSONB,
        nullable=False,
        comment="评估计划"
    )
    
    rubrics = Column(
        JSONB,
        nullable=True,
        comment="评分标准"
    )
    
    student_reflection_prompts = Column(
        JSONB,
        nullable=True,
        comment="学生反思提示"
    )
    
    # 时间安排
    planned_start_date = Column(
        Date,
        nullable=True,
        comment="计划开始日期"
    )
    
    planned_end_date = Column(
        Date,
        nullable=True,
        comment="计划结束日期"
    )
    
    actual_start_date = Column(
        Date,
        nullable=True,
        comment="实际开始日期"
    )
    
    actual_end_date = Column(
        Date,
        nullable=True,
        comment="实际结束日期"
    )
    
    # 资源和工具
    required_resources = Column(
        JSONB,
        nullable=True,
        comment="所需资源"
    )
    
    digital_tools = Column(
        JSONB,
        nullable=True,
        comment="数字化工具"
    )
    
    budget_estimate = Column(
        Numeric(10, 2),
        nullable=True,
        comment="预算估计"
    )
    
    # 项目状态
    status = Column(
        Enum(ProjectStatus),
        default=ProjectStatus.DRAFT,
        nullable=False,
        comment="项目状态"
    )
    
    completion_percentage = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="完成百分比"
    )
    
    # 反馈和改进
    teacher_feedback = Column(
        JSONB,
        nullable=True,
        comment="教师反馈"
    )
    
    student_feedback_summary = Column(
        JSONB,
        nullable=True,
        comment="学生反馈摘要"
    )
    
    lessons_learned = Column(
        JSONB,
        nullable=True,
        comment="经验教训"
    )
    
    improvements_suggested = Column(
        JSONB,
        nullable=True,
        comment="改进建议"
    )
    
    # 关联关系
    graduate_aims = relationship("GraduateAim", back_populates="projects")
    lead_teacher = relationship("User", foreign_keys=[lead_teacher_id], backref="led_projects")
    student_projects = relationship("StudentProjectParticipation", back_populates="project", cascade="all, delete-orphan")
    collaboration_sessions = relationship("TeacherCollaborationSession", back_populates="project", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_project_lead_teacher", "lead_teacher_id"),
        Index("idx_project_status", "status"),
        Index("idx_project_dates", "planned_start_date", "planned_end_date"),
        {"comment": "跨学科项目表"}
    )


class StudentProjectParticipation(BaseModel):
    """学生项目参与模型"""
    __tablename__ = "student_project_participation"
    
    # 关联信息
    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("cross_curricular_projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="项目ID"
    )
    
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    # 参与信息
    joined_date = Column(
        Date,
        default=date.today,
        nullable=False,
        comment="加入日期"
    )
    
    role_in_project = Column(
        String(100),
        nullable=True,
        comment="项目中的角色"
    )
    
    team_assignment = Column(
        String(100),
        nullable=True,
        comment="团队分配"
    )
    
    # 进展跟踪
    individual_goals = Column(
        JSONB,
        nullable=True,
        comment="个人目标"
    )
    
    progress_milestones = Column(
        JSONB,
        nullable=True,
        comment="进度里程碑"
    )
    
    artifacts_created = Column(
        JSONB,
        nullable=True,
        comment="创建的作品"
    )
    
    # 评估结果
    self_assessment = Column(
        JSONB,
        nullable=True,
        comment="自我评估"
    )
    
    peer_assessment = Column(
        JSONB,
        nullable=True,
        comment="同伴评估"
    )
    
    teacher_assessment = Column(
        JSONB,
        nullable=True,
        comment="教师评估"
    )
    
    # 能力发展
    competencies_demonstrated = Column(
        JSONB,
        nullable=True,
        comment="展示的能力"
    )
    
    growth_areas = Column(
        JSONB,
        nullable=True,
        comment="成长领域"
    )
    
    # 反思记录
    learning_reflections = Column(
        JSONB,
        nullable=True,
        comment="学习反思"
    )
    
    challenges_faced = Column(
        JSONB,
        nullable=True,
        comment="面临的挑战"
    )
    
    solutions_developed = Column(
        JSONB,
        nullable=True,
        comment="开发的解决方案"
    )
    
    # 关联关系
    project = relationship("CrossCurricularProject", back_populates="student_projects")
    student = relationship("User", backref="project_participations")
    
    __table_args__ = (
        Index("idx_participation_project", "project_id"),
        Index("idx_participation_student", "student_id"),
        {"comment": "学生项目参与表"}
    )


class StudentAimProgress(BaseModel, AuditMixin):
    """学生毕业目标进度跟踪模型"""
    __tablename__ = "student_aim_progress"
    
    # 关联信息
    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="学生ID"
    )
    
    graduate_aim_id = Column(
        UUID(as_uuid=True),
        ForeignKey("graduate_aims.id", ondelete="CASCADE"),
        nullable=False,
        comment="毕业目标ID"
    )
    
    # 进度信息
    current_level = Column(
        Enum(CompetencyLevel),
        default=CompetencyLevel.EMERGING,
        nullable=False,
        comment="当前水平"
    )
    
    target_level = Column(
        Enum(CompetencyLevel),
        default=CompetencyLevel.PROFICIENT,
        nullable=False,
        comment="目标水平"
    )
    
    progress_percentage = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="完成百分比"
    )
    
    # 时间跟踪
    last_assessment_date = Column(
        Date,
        nullable=True,
        comment="最近评估日期"
    )
    
    projected_completion_date = Column(
        Date,
        nullable=True,
        comment="预计完成日期"
    )
    
    # 详细进展
    competency_breakdown = Column(
        JSONB,
        nullable=True,
        comment="能力分项进展"
    )
    
    evidence_collected = Column(
        JSONB,
        nullable=True,
        comment="收集的证据"
    )
    
    assessment_results = Column(
        JSONB,
        nullable=True,
        comment="评估结果"
    )
    
    # 支持信息
    learning_pathway = Column(
        JSONB,
        nullable=True,
        comment="个性化学习路径"
    )
    
    interventions_provided = Column(
        JSONB,
        nullable=True,
        comment="提供的干预措施"
    )
    
    support_needs = Column(
        JSONB,
        nullable=True,
        comment="支持需求"
    )
    
    # 跨学科贡献
    subject_contributions = Column(
        JSONB,
        nullable=True,
        comment="各学科贡献度"
    )
    
    project_contributions = Column(
        JSONB,
        nullable=True,
        comment="项目贡献度"
    )
    
    # 关联关系
    student = relationship("User", backref="aim_progress")
    graduate_aim = relationship("GraduateAim", back_populates="student_progress")
    
    __table_args__ = (
        Index("idx_aim_progress_student", "student_id"),
        Index("idx_aim_progress_aim", "graduate_aim_id"),
        Index("idx_aim_progress_level", "current_level"),
        {"comment": "学生毕业目标进度表"}
    )


class TeacherCollaborationSession(BaseModel, AuditMixin):
    """教师协作会议模型"""
    __tablename__ = "teacher_collaboration_sessions"
    
    # 关联信息
    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("cross_curricular_projects.id", ondelete="CASCADE"),
        nullable=True,
        comment="关联项目ID"
    )
    
    # 会议基本信息
    session_title = Column(
        String(200),
        nullable=False,
        comment="会议标题"
    )
    
    session_type = Column(
        String(50),
        nullable=False,
        comment="会议类型"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="会议描述"
    )
    
    # 参与者
    facilitator_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="主持人ID"
    )
    
    participants = Column(
        JSONB,
        nullable=False,
        comment="参与者信息"
    )
    
    # 时间安排
    scheduled_date = Column(
        DateTime,
        nullable=False,
        comment="计划时间"
    )
    
    actual_start_time = Column(
        DateTime,
        nullable=True,
        comment="实际开始时间"
    )
    
    actual_end_time = Column(
        DateTime,
        nullable=True,
        comment="实际结束时间"
    )
    
    duration_minutes = Column(
        Integer,
        nullable=True,
        comment="持续时间(分钟)"
    )
    
    # 会议内容
    agenda = Column(
        JSONB,
        nullable=True,
        comment="议程"
    )
    
    discussion_points = Column(
        JSONB,
        nullable=True,
        comment="讨论要点"
    )
    
    decisions_made = Column(
        JSONB,
        nullable=True,
        comment="做出的决定"
    )
    
    action_items = Column(
        JSONB,
        nullable=True,
        comment="行动项"
    )
    
    # 协作成果
    shared_resources = Column(
        JSONB,
        nullable=True,
        comment="共享资源"
    )
    
    collaborative_plans = Column(
        JSONB,
        nullable=True,
        comment="协作计划"
    )
    
    integration_strategies = Column(
        JSONB,
        nullable=True,
        comment="整合策略"
    )
    
    # 跟进信息
    next_steps = Column(
        JSONB,
        nullable=True,
        comment="后续步骤"
    )
    
    follow_up_date = Column(
        Date,
        nullable=True,
        comment="跟进日期"
    )
    
    # 会议记录
    meeting_notes = Column(
        Text,
        nullable=True,
        comment="会议记录"
    )
    
    attachments = Column(
        JSONB,
        nullable=True,
        comment="附件信息"
    )
    
    # 评价反馈
    session_effectiveness = Column(
        Integer,
        nullable=True,
        comment="会议有效性评分(1-5)"
    )
    
    participant_feedback = Column(
        JSONB,
        nullable=True,
        comment="参与者反馈"
    )
    
    # 关联关系
    project = relationship("CrossCurricularProject", back_populates="collaboration_sessions")
    facilitator = relationship("User", backref="facilitated_sessions")
    
    __table_args__ = (
        Index("idx_collaboration_project", "project_id"),
        Index("idx_collaboration_date", "scheduled_date"),
        Index("idx_collaboration_facilitator", "facilitator_id"),
        {"comment": "教师协作会议表"}
    )


class CompetencyRubric(BaseModel, AuditMixin):
    """能力评估标准模型"""
    __tablename__ = "competency_rubrics"
    
    # 基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="标准标题"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="标准描述"
    )
    
    # 关联信息
    graduate_aim_id = Column(
        UUID(as_uuid=True),
        ForeignKey("graduate_aims.id", ondelete="CASCADE"),
        nullable=False,
        comment="毕业目标ID"
    )
    
    subject = Column(
        String(50),
        nullable=True,
        comment="特定学科(可选)"
    )
    
    # 标准定义
    competency_levels = Column(
        JSONB,
        nullable=False,
        comment="能力级别定义"
    )
    
    assessment_criteria = Column(
        JSONB,
        nullable=False,
        comment="评估标准"
    )
    
    performance_indicators = Column(
        JSONB,
        nullable=False,
        comment="表现指标"
    )
    
    # 评分系统
    scoring_method = Column(
        String(50),
        default="holistic",
        nullable=False,
        comment="评分方法"
    )
    
    point_scale = Column(
        JSONB,
        nullable=True,
        comment="分值量表"
    )
    
    # 使用信息
    applicable_grade_levels = Column(
        ARRAY(String),
        nullable=False,
        comment="适用年级"
    )
    
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="创建者ID"
    )
    
    is_validated = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否已验证"
    )
    
    validation_feedback = Column(
        JSONB,
        nullable=True,
        comment="验证反馈"
    )
    
    # 关联关系
    graduate_aim = relationship("GraduateAim", backref="competency_rubrics")
    creator = relationship("User", backref="created_rubrics")
    
    __table_args__ = (
        Index("idx_rubric_aim", "graduate_aim_id"),
        Index("idx_rubric_subject", "subject"),
        Index("idx_rubric_validated", "is_validated"),
        {"comment": "能力评估标准表"}
    )


class InterdisciplinaryConnection(BaseModel, AuditMixin):
    """跨学科连接模型 - 记录学科间的概念连接"""
    __tablename__ = "interdisciplinary_connections"
    
    # 连接基本信息
    title = Column(
        String(200),
        nullable=False,
        comment="连接标题"
    )
    
    description = Column(
        Text,
        nullable=False,
        comment="连接描述"
    )
    
    # 学科信息
    primary_subject = Column(
        String(50),
        nullable=False,
        comment="主要学科"
    )
    
    secondary_subjects = Column(
        ARRAY(String),
        nullable=False,
        comment="次要学科列表"
    )
    
    # 概念连接
    shared_concepts = Column(
        JSONB,
        nullable=False,
        comment="共享概念"
    )
    
    transferable_skills = Column(
        JSONB,
        nullable=True,
        comment="可迁移技能"
    )
    
    common_methodologies = Column(
        JSONB,
        nullable=True,
        comment="共同方法论"
    )
    
    # 实施建议
    integration_opportunities = Column(
        JSONB,
        nullable=True,
        comment="整合机会"
    )
    
    suggested_activities = Column(
        JSONB,
        nullable=True,
        comment="建议活动"
    )
    
    resource_requirements = Column(
        JSONB,
        nullable=True,
        comment="资源需求"
    )
    
    # 适用范围
    grade_levels = Column(
        ARRAY(String),
        nullable=False,
        comment="适用年级"
    )
    
    difficulty_level = Column(
        Integer,
        default=3,
        nullable=False,
        comment="难度级别(1-5)"
    )
    
    # 使用统计
    usage_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="使用次数"
    )
    
    effectiveness_rating = Column(
        Float,
        nullable=True,
        comment="有效性评分"
    )
    
    teacher_feedback = Column(
        JSONB,
        nullable=True,
        comment="教师反馈"
    )
    
    # 关联关系
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="创建者ID"
    )
    
    creator = relationship("User", backref="created_connections")
    
    __table_args__ = (
        Index("idx_connection_primary_subject", "primary_subject"),
        Index("idx_connection_grade", "grade_levels"),
        Index("idx_connection_creator", "created_by"),
        {"comment": "跨学科连接表"}
    )