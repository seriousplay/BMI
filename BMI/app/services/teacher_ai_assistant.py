"""
教师AI助手服务
Teacher AI Assistant Service

提供多场景的智能教学支持：
1. 个性化教学建议
2. 学生学习困难诊断
3. 跨学科项目设计建议
4. 评估与反馈优化
5. 课堂管理策略
6. 专业发展指导
"""

import asyncio
import logging
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_

from app.models.student_growth_companion import (
    LearningSession, DailyLearningGoal, LearningChallenge,
    LearningEfficiencyMetrics, PersonalizedLearningPath
)
from app.models.cross_curricular import (
    GraduateAim, CrossCurricularProject, StudentAimProgress,
    TeacherCollaborationSession
)
from app.models.teacher import Class, Assignment, TeacherProfile
from app.services.learning_efficiency_analyzer import LearningEfficiencyAnalyzer
from app.services.cross_curricular_service import CrossCurricularService
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


class AssistantScenario(str, Enum):
    """AI助手应用场景"""
    LESSON_PLANNING = "lesson_planning"           # 课程规划
    STUDENT_DIAGNOSIS = "student_diagnosis"       # 学生诊断
    DIFFERENTIATION = "differentiation"           # 差异化教学
    ASSESSMENT_DESIGN = "assessment_design"       # 评估设计
    BEHAVIOR_MANAGEMENT = "behavior_management"   # 行为管理
    PARENT_COMMUNICATION = "parent_communication" # 家长沟通
    PROJECT_COLLABORATION = "project_collaboration" # 项目协作
    PROFESSIONAL_DEVELOPMENT = "professional_development" # 专业发展
    CURRICULUM_ALIGNMENT = "curriculum_alignment" # 课程对齐
    TECHNOLOGY_INTEGRATION = "technology_integration" # 技术整合


class PriorityLevel(str, Enum):
    """优先级别"""
    URGENT = "urgent"       # 紧急
    HIGH = "high"          # 高
    MEDIUM = "medium"      # 中
    LOW = "low"           # 低


@dataclass
class TeachingRecommendation:
    """教学建议"""
    scenario: str
    title: str
    description: str
    rationale: str
    implementation_steps: List[str]
    expected_outcomes: List[str]
    resources_needed: List[str]
    time_investment: str
    difficulty_level: int  # 1-5
    evidence_basis: List[str]
    success_indicators: List[str]
    potential_challenges: List[str]
    adaptation_suggestions: List[str]


@dataclass
class StudentDiagnosticReport:
    """学生诊断报告"""
    student_id: str
    student_name: str
    diagnostic_date: str
    overall_assessment: str
    learning_strengths: List[str]
    learning_challenges: List[str]
    recommended_interventions: List[Dict[str, Any]]
    progress_monitoring_plan: Dict[str, Any]
    support_strategies: List[Dict[str, Any]]
    parent_communication_points: List[str]
    follow_up_timeline: Dict[str, str]


@dataclass
class AIAssistantResponse:
    """AI助手响应"""
    scenario: str
    response_type: str
    content: Dict[str, Any]
    confidence_score: float
    recommendations: List[TeachingRecommendation]
    action_items: List[Dict[str, Any]]
    follow_up_suggestions: List[str]
    generated_at: str


class TeacherAIAssistant:
    """教师AI助手"""
    
    def __init__(
        self, 
        db: AsyncSession, 
        ai_service: AIService,
        efficiency_analyzer: Optional[LearningEfficiencyAnalyzer] = None,
        cross_curricular_service: Optional[CrossCurricularService] = None
    ):
        self.db = db
        self.ai_service = ai_service
        self.efficiency_analyzer = efficiency_analyzer
        self.cross_curricular_service = cross_curricular_service
        
    async def get_teaching_recommendations(
        self,
        teacher_id: str,
        scenario: AssistantScenario,
        context_data: Dict[str, Any],
        priority_filter: Optional[PriorityLevel] = None
    ) -> AIAssistantResponse:
        """获取教学建议"""
        logger.info(f"教师 {teacher_id} 请求 {scenario.value} 场景的AI建议")
        
        # 获取教师上下文信息
        teacher_context = await self._get_teacher_context(teacher_id)
        
        # 根据场景路由到具体处理方法
        handler_map = {
            AssistantScenario.LESSON_PLANNING: self._handle_lesson_planning,
            AssistantScenario.STUDENT_DIAGNOSIS: self._handle_student_diagnosis,
            AssistantScenario.DIFFERENTIATION: self._handle_differentiation,
            AssistantScenario.ASSESSMENT_DESIGN: self._handle_assessment_design,
            AssistantScenario.BEHAVIOR_MANAGEMENT: self._handle_behavior_management,
            AssistantScenario.PARENT_COMMUNICATION: self._handle_parent_communication,
            AssistantScenario.PROJECT_COLLABORATION: self._handle_project_collaboration,
            AssistantScenario.PROFESSIONAL_DEVELOPMENT: self._handle_professional_development,
            AssistantScenario.CURRICULUM_ALIGNMENT: self._handle_curriculum_alignment,
            AssistantScenario.TECHNOLOGY_INTEGRATION: self._handle_technology_integration
        }
        
        handler = handler_map.get(scenario)
        if not handler:
            raise ValueError(f"不支持的场景: {scenario.value}")
        
        # 处理请求
        response = await handler(teacher_id, teacher_context, context_data)
        
        # 应用优先级过滤
        if priority_filter:
            response = self._filter_by_priority(response, priority_filter)
        
        return response
    
    async def diagnose_student_challenges(
        self,
        teacher_id: str,
        student_id: str,
        include_recommendations: bool = True
    ) -> StudentDiagnosticReport:
        """诊断学生学习挑战"""
        logger.info(f"为学生 {student_id} 生成诊断报告")
        
        # 收集学生学习数据
        student_data = await self._collect_student_learning_data(student_id)
        
        # AI诊断分析
        diagnostic_prompt = self._build_diagnostic_prompt(student_data)
        ai_diagnosis = await self.ai_service.diagnose_learning_challenges(diagnostic_prompt)
        
        # 生成干预建议
        interventions = []
        if include_recommendations:
            interventions = await self._generate_intervention_recommendations(
                student_id, ai_diagnosis
            )
        
        # 创建诊断报告
        report = StudentDiagnosticReport(
            student_id=student_id,
            student_name=student_data.get('name', 'Unknown'),
            diagnostic_date=datetime.now().isoformat(),
            overall_assessment=ai_diagnosis.get('overall_assessment', ''),
            learning_strengths=ai_diagnosis.get('strengths', []),
            learning_challenges=ai_diagnosis.get('challenges', []),
            recommended_interventions=interventions,
            progress_monitoring_plan=await self._create_monitoring_plan(student_id, ai_diagnosis),
            support_strategies=await self._generate_support_strategies(student_id, ai_diagnosis),
            parent_communication_points=await self._generate_parent_communication_points(ai_diagnosis),
            follow_up_timeline=await self._create_follow_up_timeline(ai_diagnosis)
        )
        
        return report
    
    async def suggest_differentiation_strategies(
        self,
        teacher_id: str,
        class_id: str,
        learning_objectives: List[str],
        student_profiles: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """建议差异化教学策略"""
        
        # 获取班级学生数据
        if not student_profiles:
            student_profiles = await self._get_class_student_profiles(class_id)
        
        # 分析学生多样性
        diversity_analysis = await self._analyze_student_diversity(student_profiles)
        
        # 生成差异化策略
        strategies = await self._generate_differentiation_strategies(
            learning_objectives, diversity_analysis
        )
        
        return {
            'diversity_analysis': diversity_analysis,
            'differentiation_strategies': strategies,
            'implementation_guide': await self._create_differentiation_implementation_guide(strategies),
            'assessment_adaptations': await self._suggest_assessment_adaptations(strategies),
            'resource_recommendations': await self._recommend_differentiation_resources(strategies)
        }
    
    async def design_assessment_with_ai(
        self,
        teacher_id: str,
        learning_objectives: List[str],
        assessment_type: str,
        grade_level: str,
        subject: str,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """AI辅助设计评估"""
        
        # 构建评估设计提示
        design_prompt = self._build_assessment_design_prompt(
            learning_objectives, assessment_type, grade_level, subject, constraints
        )
        
        # AI生成评估设计
        ai_assessment = await self.ai_service.design_assessment(design_prompt)
        
        # 创建评估标准
        rubrics = await self._create_assessment_rubrics(learning_objectives, ai_assessment)
        
        # 生成评估指导
        guidance = await self._create_assessment_guidance(ai_assessment)
        
        return {
            'assessment_design': ai_assessment,
            'rubrics': rubrics,
            'administration_guidance': guidance,
            'scoring_guidelines': await self._create_scoring_guidelines(ai_assessment),
            'accommodation_suggestions': await self._suggest_accommodations(ai_assessment),
            'follow_up_recommendations': await self._suggest_follow_up_actions(ai_assessment)
        }
    
    async def get_behavior_management_strategies(
        self,
        teacher_id: str,
        behavior_description: str,
        student_context: Dict[str, Any],
        classroom_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """获取行为管理策略"""
        
        # 分析行为模式
        behavior_analysis = await self._analyze_behavior_pattern(
            behavior_description, student_context, classroom_context
        )
        
        # 生成管理策略
        strategies = await self._generate_behavior_strategies(behavior_analysis)
        
        # 创建实施计划
        implementation_plan = await self._create_behavior_implementation_plan(strategies)
        
        return {
            'behavior_analysis': behavior_analysis,
            'recommended_strategies': strategies,
            'implementation_plan': implementation_plan,
            'monitoring_framework': await self._create_behavior_monitoring_framework(strategies),
            'parent_collaboration': await self._suggest_parent_collaboration_strategies(behavior_analysis),
            'escalation_procedures': await self._define_escalation_procedures(behavior_analysis)
        }
    
    async def generate_parent_communication(
        self,
        teacher_id: str,
        student_id: str,
        communication_purpose: str,
        key_points: List[str],
        communication_style: str = "professional_friendly"
    ) -> Dict[str, Any]:
        """生成家长沟通内容"""
        
        # 获取学生表现数据
        student_performance = await self._get_student_performance_summary(student_id)
        
        # 构建沟通内容提示
        communication_prompt = self._build_communication_prompt(
            communication_purpose, key_points, student_performance, communication_style
        )
        
        # AI生成沟通内容
        ai_communication = await self.ai_service.generate_parent_communication(communication_prompt)
        
        return {
            'email_template': ai_communication.get('email', ''),
            'phone_talking_points': ai_communication.get('talking_points', []),
            'meeting_agenda': ai_communication.get('meeting_agenda', {}),
            'follow_up_suggestions': ai_communication.get('follow_up', []),
            'documentation_notes': ai_communication.get('documentation', ''),
            'cultural_considerations': ai_communication.get('cultural_notes', [])
        }
    
    async def optimize_project_collaboration(
        self,
        teacher_id: str,
        project_id: str,
        collaboration_challenges: List[str]
    ) -> Dict[str, Any]:
        """优化项目协作"""
        
        # 获取项目详情
        project_data = await self._get_project_collaboration_data(project_id)
        
        # 分析协作挑战
        challenge_analysis = await self._analyze_collaboration_challenges(
            collaboration_challenges, project_data
        )
        
        # 生成优化建议
        optimization_strategies = await self._generate_collaboration_optimization_strategies(
            challenge_analysis, project_data
        )
        
        return {
            'challenge_analysis': challenge_analysis,
            'optimization_strategies': optimization_strategies,
            'communication_improvements': await self._suggest_communication_improvements(project_data),
            'role_clarifications': await self._suggest_role_clarifications(project_data),
            'timeline_adjustments': await self._suggest_timeline_adjustments(project_data),
            'resource_reallocation': await self._suggest_resource_reallocation(project_data)
        }
    
    # 场景处理方法
    async def _handle_lesson_planning(
        self,
        teacher_id: str,
        teacher_context: Dict[str, Any],
        context_data: Dict[str, Any]
    ) -> AIAssistantResponse:
        """处理课程规划场景"""
        
        learning_objectives = context_data.get('learning_objectives', [])
        subject = context_data.get('subject', '')
        grade_level = context_data.get('grade_level', '')
        duration_minutes = context_data.get('duration_minutes', 45)
        student_needs = context_data.get('student_needs', [])
        
        # 构建课程规划提示
        planning_prompt = f"""
为以下条件设计一节课：

学习目标：{', '.join(learning_objectives)}
学科：{subject}
年级：{grade_level}
时长：{duration_minutes}分钟
学生特殊需求：{', '.join(student_needs)}

教师背景：
- 教学经验：{teacher_context.get('years_of_experience', 0)}年
- 教学风格：{teacher_context.get('teaching_style', {})}
- 专长领域：{', '.join(teacher_context.get('specializations', []))}

请提供：
1. 详细的课程结构和时间分配
2. 多样化的教学活动
3. 差异化教学策略
4. 评估方法
5. 所需资源和材料
6. 可能的挑战及应对策略
        """
        
        ai_response = await self.ai_service.generate_lesson_plan(planning_prompt)
        
        # 转换为标准响应格式
        recommendations = []
        
        if 'activities' in ai_response:
            for activity in ai_response['activities']:
                recommendation = TeachingRecommendation(
                    scenario="lesson_planning",
                    title=activity.get('name', ''),
                    description=activity.get('description', ''),
                    rationale=activity.get('rationale', ''),
                    implementation_steps=activity.get('steps', []),
                    expected_outcomes=activity.get('outcomes', []),
                    resources_needed=activity.get('resources', []),
                    time_investment=activity.get('duration', ''),
                    difficulty_level=activity.get('difficulty', 3),
                    evidence_basis=['教学最佳实践', '学生学习理论'],
                    success_indicators=activity.get('success_indicators', []),
                    potential_challenges=activity.get('challenges', []),
                    adaptation_suggestions=activity.get('adaptations', [])
                )
                recommendations.append(recommendation)
        
        return AIAssistantResponse(
            scenario="lesson_planning",
            response_type="lesson_plan",
            content=ai_response,
            confidence_score=0.85,
            recommendations=recommendations,
            action_items=[
                {'action': '准备所需材料', 'timeline': '课前1天', 'priority': 'high'},
                {'action': '检查技术设备', 'timeline': '课前30分钟', 'priority': 'medium'}
            ],
            follow_up_suggestions=[
                '课后收集学生反馈',
                '根据学生表现调整下节课计划',
                '记录有效的教学策略'
            ],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_student_diagnosis(
        self,
        teacher_id: str,
        teacher_context: Dict[str, Any],
        context_data: Dict[str, Any]
    ) -> AIAssistantResponse:
        """处理学生诊断场景"""
        
        student_id = context_data.get('student_id')
        specific_concerns = context_data.get('concerns', [])
        
        if not student_id:
            raise ValueError("学生诊断需要提供student_id")
        
        # 生成诊断报告
        diagnostic_report = await self.diagnose_student_challenges(
            teacher_id, student_id, include_recommendations=True
        )
        
        # 转换为建议格式
        recommendations = []
        for intervention in diagnostic_report.recommended_interventions:
            recommendation = TeachingRecommendation(
                scenario="student_diagnosis",
                title=intervention.get('title', ''),
                description=intervention.get('description', ''),
                rationale=intervention.get('rationale', ''),
                implementation_steps=intervention.get('steps', []),
                expected_outcomes=intervention.get('outcomes', []),
                resources_needed=intervention.get('resources', []),
                time_investment=intervention.get('time_investment', ''),
                difficulty_level=intervention.get('difficulty', 3),
                evidence_basis=intervention.get('evidence', []),
                success_indicators=intervention.get('success_indicators', []),
                potential_challenges=intervention.get('challenges', []),
                adaptation_suggestions=intervention.get('adaptations', [])
            )
            recommendations.append(recommendation)
        
        return AIAssistantResponse(
            scenario="student_diagnosis",
            response_type="diagnostic_report",
            content=diagnostic_report.__dict__,
            confidence_score=0.88,
            recommendations=recommendations,
            action_items=[
                {'action': '实施首要干预策略', 'timeline': '本周内', 'priority': 'high'},
                {'action': '联系家长讨论', 'timeline': '3天内', 'priority': 'medium'},
                {'action': '安排进度监控', 'timeline': '下周开始', 'priority': 'medium'}
            ],
            follow_up_suggestions=[
                '每周评估干预效果',
                '调整策略based on progress',
                '记录学生反应和进展'
            ],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_differentiation(
        self,
        teacher_id: str,
        teacher_context: Dict[str, Any],
        context_data: Dict[str, Any]
    ) -> AIAssistantResponse:
        """处理差异化教学场景"""
        
        class_id = context_data.get('class_id')
        learning_objectives = context_data.get('learning_objectives', [])
        
        if not class_id:
            raise ValueError("差异化教学需要提供class_id")
        
        # 生成差异化策略
        differentiation_plan = await self.suggest_differentiation_strategies(
            teacher_id, class_id, learning_objectives
        )
        
        # 转换为建议格式
        recommendations = []
        for strategy in differentiation_plan['differentiation_strategies']:
            recommendation = TeachingRecommendation(
                scenario="differentiation",
                title=strategy.get('name', ''),
                description=strategy.get('description', ''),
                rationale=strategy.get('rationale', ''),
                implementation_steps=strategy.get('implementation_steps', []),
                expected_outcomes=strategy.get('expected_outcomes', []),
                resources_needed=strategy.get('resources_needed', []),
                time_investment=strategy.get('time_investment', ''),
                difficulty_level=strategy.get('difficulty_level', 3),
                evidence_basis=['差异化教学研究', 'UDL原则'],
                success_indicators=strategy.get('success_indicators', []),
                potential_challenges=strategy.get('challenges', []),
                adaptation_suggestions=strategy.get('adaptations', [])
            )
            recommendations.append(recommendation)
        
        return AIAssistantResponse(
            scenario="differentiation",
            response_type="differentiation_plan",
            content=differentiation_plan,
            confidence_score=0.82,
            recommendations=recommendations,
            action_items=[
                {'action': '选择重点差异化策略', 'timeline': '本周内', 'priority': 'high'},
                {'action': '准备多层次材料', 'timeline': '下周前', 'priority': 'medium'},
                {'action': '培训学生自主学习', 'timeline': '持续进行', 'priority': 'low'}
            ],
            follow_up_suggestions=[
                '观察学生对不同策略的反应',
                '收集学生反馈调整方法',
                '与同事分享成功经验'
            ],
            generated_at=datetime.now().isoformat()
        )
    
    # 其他场景处理方法(简化实现)
    async def _handle_assessment_design(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理评估设计场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="assessment_design",
            response_type="assessment_plan",
            content={"message": "评估设计功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_behavior_management(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理行为管理场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="behavior_management",
            response_type="behavior_plan",
            content={"message": "行为管理功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_parent_communication(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理家长沟通场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="parent_communication",
            response_type="communication_plan",
            content={"message": "家长沟通功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_project_collaboration(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理项目协作场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="project_collaboration",
            response_type="collaboration_plan",
            content={"message": "项目协作功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_professional_development(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理专业发展场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="professional_development",
            response_type="development_plan",
            content={"message": "专业发展功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_curriculum_alignment(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理课程对齐场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="curriculum_alignment",
            response_type="alignment_plan",
            content={"message": "课程对齐功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    async def _handle_technology_integration(self, teacher_id: str, teacher_context: Dict[str, Any], context_data: Dict[str, Any]) -> AIAssistantResponse:
        """处理技术整合场景"""
        # 简化实现
        return AIAssistantResponse(
            scenario="technology_integration",
            response_type="technology_plan",
            content={"message": "技术整合功能开发中"},
            confidence_score=0.0,
            recommendations=[],
            action_items=[],
            follow_up_suggestions=[],
            generated_at=datetime.now().isoformat()
        )
    
    # 辅助方法
    async def _get_teacher_context(self, teacher_id: str) -> Dict[str, Any]:
        """获取教师上下文信息"""
        query = select(TeacherProfile).where(TeacherProfile.user_id == teacher_id)
        result = await self.db.execute(query)
        profile = result.scalar_one_or_none()
        
        if profile:
            return {
                'teacher_id': teacher_id,
                'years_of_experience': profile.years_of_experience,
                'specializations': profile.specializations or [],
                'teaching_style': profile.teaching_style or {},
                'total_classes': profile.total_classes,
                'total_students': profile.total_students
            }
        
        return {
            'teacher_id': teacher_id,
            'years_of_experience': 0,
            'specializations': [],
            'teaching_style': {},
            'total_classes': 0,
            'total_students': 0
        }
    
    async def _collect_student_learning_data(self, student_id: str) -> Dict[str, Any]:
        """收集学生学习数据"""
        # 获取学习会话数据
        sessions_query = select(LearningSession).where(
            and_(
                LearningSession.student_id == student_id,
                LearningSession.session_date >= date.today() - timedelta(days=30)
            )
        ).order_by(LearningSession.session_date.desc())
        
        sessions_result = await self.db.execute(sessions_query)
        sessions = sessions_result.scalars().all()
        
        # 获取学习目标数据
        goals_query = select(DailyLearningGoal).where(
            and_(
                DailyLearningGoal.student_id == student_id,
                DailyLearningGoal.goal_date >= date.today() - timedelta(days=30)
            )
        ).order_by(DailyLearningGoal.goal_date.desc())
        
        goals_result = await self.db.execute(goals_query)
        goals = goals_result.scalars().all()
        
        # 获取学习挑战数据
        challenges_query = select(LearningChallenge).where(
            LearningChallenge.student_id == student_id
        ).order_by(LearningChallenge.identified_date.desc())
        
        challenges_result = await self.db.execute(challenges_query)
        challenges = challenges_result.scalars().all()
        
        return {
            'student_id': student_id,
            'name': 'Student Name',  # 应该从User表获取
            'learning_sessions': len(sessions),
            'avg_session_duration': sum(s.duration_minutes or 0 for s in sessions) / len(sessions) if sessions else 0,
            'goals_completed': len([g for g in goals if g.status == 'completed']),
            'goals_total': len(goals),
            'unresolved_challenges': len([c for c in challenges if not c.is_resolved]),
            'challenge_types': list(set(c.challenge_type.value for c in challenges)),
            'recent_subjects': list(set(s.subject for s in sessions if s.subject)),
            'avg_comprehension': sum(s.comprehension_level or 0 for s in sessions if s.comprehension_level) / len(sessions) if sessions else 0
        }
    
    def _build_diagnostic_prompt(self, student_data: Dict[str, Any]) -> str:
        """构建诊断提示词"""
        return f"""
请分析以下学生学习数据，提供诊断报告：

学生ID: {student_data.get('student_id')}
学习会话数: {student_data.get('learning_sessions')}
平均学习时长: {student_data.get('avg_session_duration')}分钟
目标完成率: {student_data.get('goals_completed')}/{student_data.get('goals_total')}
未解决挑战数: {student_data.get('unresolved_challenges')}
挑战类型: {', '.join(student_data.get('challenge_types', []))}
涉及学科: {', '.join(student_data.get('recent_subjects', []))}
平均理解程度: {student_data.get('avg_comprehension', 0):.2f}

请提供：
1. 整体评估
2. 学习优势
3. 学习挑战
4. 根本原因分析
5. 干预建议
6. 监控计划

以JSON格式返回分析结果。
        """
    
    async def _generate_intervention_recommendations(
        self, 
        student_id: str, 
        ai_diagnosis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """生成干预建议"""
        interventions = []
        
        challenges = ai_diagnosis.get('challenges', [])
        for challenge in challenges:
            intervention = {
                'title': f'解决{challenge}问题的干预策略',
                'description': f'针对学生在{challenge}方面的困难设计的干预方案',
                'rationale': f'基于学生数据分析，{challenge}是主要学习障碍',
                'steps': [
                    '评估具体困难点',
                    '设计针对性练习',
                    '实施分步指导',
                    '监控进展情况'
                ],
                'outcomes': ['提升相关技能', '增强学习自信'],
                'resources': ['个性化练习材料', '辅助学习工具'],
                'time_investment': '每天15-20分钟',
                'difficulty': 3,
                'evidence': ['学习困难研究', '个别化教学实践'],
                'success_indicators': ['完成率提升20%', '自信心增强'],
                'challenges': ['需要持续动机', '可能初期阻力'],
                'adaptations': ['根据进展调整难度', '增加激励机制']
            }
            interventions.append(intervention)
        
        return interventions
    
    async def _create_monitoring_plan(
        self, 
        student_id: str, 
        ai_diagnosis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """创建监控计划"""
        return {
            'monitoring_frequency': '每周一次',
            'key_indicators': [
                '学习目标完成率',
                '理解程度评分',
                '学习时间效率',
                '挑战解决进展'
            ],
            'data_collection_methods': [
                '学习会话记录',
                '自我评估',
                '教师观察',
                '作品分析'
            ],
            'review_schedule': {
                '每周': '进展检查',
                '每月': '策略调整',
                '每学期': '综合评估'
            }
        }
    
    async def _generate_support_strategies(
        self, 
        student_id: str, 
        ai_diagnosis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """生成支持策略"""
        strategies = [
            {
                'type': '学习支持',
                'description': '提供个性化学习资源和工具',
                'implementation': '根据学习风格调整教学方法',
                'timeline': '持续实施'
            },
            {
                'type': '情感支持',
                'description': '建立积极的学习环境和师生关系',
                'implementation': '定期鼓励和积极反馈',
                'timeline': '日常互动'
            },
            {
                'type': '同伴支持',
                'description': '促进同学间的互助学习',
                'implementation': '组织学习小组和合作项目',
                'timeline': '每周安排'
            }
        ]
        
        return strategies
    
    async def _generate_parent_communication_points(self, ai_diagnosis: Dict[str, Any]) -> List[str]:
        """生成家长沟通要点"""
        return [
            f"学生在{ai_diagnosis.get('strengths', ['多个领域'])[0] if ai_diagnosis.get('strengths') else '学习'}方面表现优秀",
            f"需要在{ai_diagnosis.get('challenges', ['某些领域'])[0] if ai_diagnosis.get('challenges') else '特定技能'}方面给予更多支持",
            "建议家庭配合实施的具体策略",
            "建立家校协作的沟通机制"
        ]
    
    async def _create_follow_up_timeline(self, ai_diagnosis: Dict[str, Any]) -> Dict[str, str]:
        """创建跟进时间线"""
        return {
            '1周后': '检查初步干预效果',
            '2周后': '评估策略适用性',
            '1月后': '综合进展评估',
            '学期末': '整体成果回顾'
        }
    
    def _filter_by_priority(self, response: AIAssistantResponse, priority_filter: PriorityLevel) -> AIAssistantResponse:
        """按优先级过滤响应"""
        # 简化实现：返回原响应
        return response
    
    # 其他辅助方法的简化实现
    async def _get_class_student_profiles(self, class_id: str) -> List[Dict[str, Any]]:
        """获取班级学生档案"""
        return []  # 简化实现
    
    async def _analyze_student_diversity(self, student_profiles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析学生多样性"""
        return {'diversity_score': 0.7, 'key_differences': []}  # 简化实现
    
    async def _generate_differentiation_strategies(self, learning_objectives: List[str], diversity_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成差异化策略"""
        return []  # 简化实现
    
    # 其他方法的简化实现...
    async def _create_differentiation_implementation_guide(self, strategies: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {}
    
    async def _suggest_assessment_adaptations(self, strategies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return []
    
    async def _recommend_differentiation_resources(self, strategies: List[Dict[str, Any]]) -> List[str]:
        return []
    
    def _build_assessment_design_prompt(self, objectives: List[str], assessment_type: str, grade_level: str, subject: str, constraints: Optional[Dict[str, Any]]) -> str:
        return ""
    
    async def _create_assessment_rubrics(self, objectives: List[str], ai_assessment: Dict[str, Any]) -> List[Dict[str, Any]]:
        return []
    
    async def _create_assessment_guidance(self, ai_assessment: Dict[str, Any]) -> Dict[str, Any]:
        return {}
    
    async def _create_scoring_guidelines(self, ai_assessment: Dict[str, Any]) -> Dict[str, Any]:
        return {}
    
    async def _suggest_accommodations(self, ai_assessment: Dict[str, Any]) -> List[str]:
        return []
    
    async def _suggest_follow_up_actions(self, ai_assessment: Dict[str, Any]) -> List[str]:
        return []
    
    # ... 其他方法的简化实现


# 工厂函数
async def create_teacher_ai_assistant(
    db: AsyncSession,
    efficiency_analyzer: Optional[LearningEfficiencyAnalyzer] = None,
    cross_curricular_service: Optional[CrossCurricularService] = None
) -> TeacherAIAssistant:
    """创建教师AI助手实例"""
    ai_service = AIService()
    return TeacherAIAssistant(db, ai_service, efficiency_analyzer, cross_curricular_service)