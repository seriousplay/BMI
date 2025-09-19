"""
跨学科协作教学服务
Cross-Curricular Collaboration Service

核心功能：
1. 毕业目标智能分解
2. 跨学科项目设计
3. 教师协作管理
4. 学生能力发展追踪
5. 项目效果评估
"""

import asyncio
import logging
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Any, Tuple, Set
from dataclasses import dataclass
import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, distinct
from sqlalchemy.orm import selectinload, joinedload

from app.models.cross_curricular import (
    GraduateAim, SubjectAimMapping, CrossCurricularProject,
    StudentProjectParticipation, StudentAimProgress, 
    TeacherCollaborationSession, CompetencyRubric,
    InterdisciplinaryConnection,
    GraduateAimCategory, CompetencyLevel, ProjectStatus, CollaborationType
)
from app.models.teacher import Class, TeacherProfile
from app.core.database import get_db
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


@dataclass
class AimDecompositionResult:
    """毕业目标分解结果"""
    graduate_aim_id: str
    subject_mappings: List[Dict[str, Any]]
    integration_opportunities: List[Dict[str, Any]]
    recommended_collaborations: List[Dict[str, Any]]
    timeline_suggestions: Dict[str, Any]
    resource_requirements: Dict[str, Any]


@dataclass
class ProjectDesignTemplate:
    """项目设计模板"""
    template_id: str
    title: str
    description: str
    collaboration_type: str
    subjects_involved: List[str]
    graduate_aims: List[str]
    project_phases: List[Dict[str, Any]]
    assessment_framework: Dict[str, Any]
    estimated_duration: int
    difficulty_level: int


@dataclass
class CollaborationRecommendation:
    """协作建议"""
    teachers: List[str]
    subjects: List[str]
    collaboration_type: str
    shared_concepts: List[str]
    potential_projects: List[str]
    synergy_score: float


class CrossCurricularService:
    """跨学科协作教学服务"""
    
    def __init__(self, db: AsyncSession, ai_service: AIService):
        self.db = db
        self.ai_service = ai_service
        
    async def decompose_graduate_aim(
        self, 
        graduate_aim_id: str,
        target_subjects: Optional[List[str]] = None,
        grade_level: Optional[str] = None
    ) -> AimDecompositionResult:
        """智能分解毕业目标到各学科"""
        logger.info(f"开始分解毕业目标: {graduate_aim_id}")
        
        # 获取毕业目标详细信息
        graduate_aim = await self._get_graduate_aim(graduate_aim_id)
        if not graduate_aim:
            raise ValueError(f"毕业目标不存在: {graduate_aim_id}")
        
        # 确定目标学科
        if not target_subjects:
            target_subjects = await self._get_default_subjects(grade_level)
        
        # AI辅助分解
        decomposition_prompt = self._build_decomposition_prompt(graduate_aim, target_subjects, grade_level)
        ai_analysis = await self.ai_service.analyze_graduate_aim_decomposition(decomposition_prompt)
        
        # 生成学科映射
        subject_mappings = await self._generate_subject_mappings(
            graduate_aim, target_subjects, ai_analysis
        )
        
        # 识别整合机会
        integration_opportunities = await self._identify_integration_opportunities(
            graduate_aim, subject_mappings
        )
        
        # 生成协作建议
        collaboration_recommendations = await self._generate_collaboration_recommendations(
            subject_mappings, integration_opportunities
        )
        
        # 制定时间线建议
        timeline_suggestions = await self._generate_timeline_suggestions(
            graduate_aim, subject_mappings, grade_level
        )
        
        # 评估资源需求
        resource_requirements = await self._assess_resource_requirements(
            subject_mappings, integration_opportunities
        )
        
        return AimDecompositionResult(
            graduate_aim_id=graduate_aim_id,
            subject_mappings=subject_mappings,
            integration_opportunities=integration_opportunities,
            recommended_collaborations=collaboration_recommendations,
            timeline_suggestions=timeline_suggestions,
            resource_requirements=resource_requirements
        )
    
    async def design_cross_curricular_project(
        self,
        graduate_aim_ids: List[str],
        participating_teachers: List[Dict[str, Any]],
        target_grade_levels: List[str],
        project_theme: Optional[str] = None,
        duration_weeks: Optional[int] = None
    ) -> Dict[str, Any]:
        """设计跨学科项目"""
        logger.info(f"开始设计跨学科项目，涉及目标: {graduate_aim_ids}")
        
        # 获取毕业目标信息
        graduate_aims = await self._get_graduate_aims(graduate_aim_ids)
        
        # 分析教师专长和学科覆盖
        teacher_analysis = await self._analyze_teacher_expertise(participating_teachers)
        
        # AI生成项目设计
        project_design_prompt = self._build_project_design_prompt(
            graduate_aims, teacher_analysis, target_grade_levels, 
            project_theme, duration_weeks
        )
        
        ai_design = await self.ai_service.generate_project_design(project_design_prompt)
        
        # 生成项目结构
        project_structure = await self._create_project_structure(
            ai_design, graduate_aims, participating_teachers, target_grade_levels
        )
        
        # 设计评估框架
        assessment_framework = await self._design_assessment_framework(
            graduate_aims, project_structure, target_grade_levels
        )
        
        # 生成协作计划
        collaboration_plan = await self._create_collaboration_plan(
            participating_teachers, project_structure
        )
        
        return {
            'project_design': project_structure,
            'assessment_framework': assessment_framework,
            'collaboration_plan': collaboration_plan,
            'implementation_timeline': await self._create_implementation_timeline(
                project_structure, duration_weeks
            ),
            'resource_plan': await self._create_resource_plan(project_structure)
        }
    
    async def create_project(self, project_data: Dict[str, Any]) -> str:
        """创建跨学科项目"""
        try:
            # 验证项目数据
            validated_data = await self._validate_project_data(project_data)
            
            # 创建项目记录
            project = CrossCurricularProject(
                title=validated_data['title'],
                description=validated_data['description'],
                project_type=validated_data['project_type'],
                graduate_aim_ids=validated_data['graduate_aim_ids'],
                lead_teacher_id=validated_data['lead_teacher_id'],
                participating_teachers=validated_data['participating_teachers'],
                target_grade_levels=validated_data['target_grade_levels'],
                subjects_involved=validated_data['subjects_involved'],
                central_question=validated_data.get('central_question'),
                project_phases=validated_data['project_phases'],
                learning_activities=validated_data['learning_activities'],
                assessment_plan=validated_data['assessment_plan'],
                planned_start_date=validated_data.get('planned_start_date'),
                planned_end_date=validated_data.get('planned_end_date'),
                required_resources=validated_data.get('required_resources'),
                status=ProjectStatus.DRAFT
            )
            
            self.db.add(project)
            await self.db.commit()
            await self.db.refresh(project)
            
            # 创建协作会议计划
            await self._schedule_collaboration_sessions(project.id, validated_data)
            
            # 通知相关教师
            await self._notify_participating_teachers(project)
            
            return str(project.id)
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"创建项目失败: {e}")
            raise
    
    async def get_collaboration_recommendations(
        self,
        teacher_id: str,
        grade_level: Optional[str] = None,
        subject_filter: Optional[List[str]] = None
    ) -> List[CollaborationRecommendation]:
        """获取协作建议"""
        # 获取教师信息
        teacher_profile = await self._get_teacher_profile(teacher_id)
        
        # 查找潜在协作伙伴
        potential_partners = await self._find_potential_collaboration_partners(
            teacher_id, grade_level, subject_filter
        )
        
        # 分析协作机会
        recommendations = []
        for partner_group in potential_partners:
            synergy_analysis = await self._analyze_collaboration_synergy(
                teacher_profile, partner_group
            )
            
            if synergy_analysis['synergy_score'] > 0.6:  # 只推荐高协同度的协作
                recommendations.append(CollaborationRecommendation(
                    teachers=[teacher_id] + [p['teacher_id'] for p in partner_group],
                    subjects=list(set([teacher_profile.get('subject')] + 
                                    [p.get('subject') for p in partner_group])),
                    collaboration_type=synergy_analysis['collaboration_type'],
                    shared_concepts=synergy_analysis['shared_concepts'],
                    potential_projects=synergy_analysis['potential_projects'],
                    synergy_score=synergy_analysis['synergy_score']
                ))
        
        # 按协同度排序
        recommendations.sort(key=lambda x: x.synergy_score, reverse=True)
        return recommendations[:10]  # 返回前10个建议
    
    async def track_student_aim_progress(
        self,
        student_id: str,
        graduate_aim_id: str,
        assessment_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """追踪学生毕业目标进度"""
        # 获取或创建进度记录
        progress_record = await self._get_or_create_aim_progress(student_id, graduate_aim_id)
        
        # 分析当前能力水平
        if assessment_data:
            current_level = await self._assess_competency_level(
                student_id, graduate_aim_id, assessment_data
            )
            progress_record.current_level = current_level
        
        # 计算进度百分比
        progress_percentage = await self._calculate_progress_percentage(progress_record)
        progress_record.progress_percentage = progress_percentage
        
        # 更新证据收集
        if assessment_data:
            await self._update_evidence_collection(progress_record, assessment_data)
        
        # 生成个性化学习路径
        learning_pathway = await self._generate_personalized_pathway(progress_record)
        progress_record.learning_pathway = learning_pathway
        
        # 识别支持需求
        support_needs = await self._identify_support_needs(progress_record)
        progress_record.support_needs = support_needs
        
        await self.db.commit()
        
        return {
            'current_level': progress_record.current_level.value,
            'progress_percentage': progress_percentage,
            'learning_pathway': learning_pathway,
            'support_needs': support_needs,
            'next_milestones': await self._get_next_milestones(progress_record)
        }
    
    async def generate_project_templates(
        self,
        collaboration_type: str,
        grade_levels: List[str],
        subjects: List[str],
        duration_range: Tuple[int, int] = (4, 12)
    ) -> List[ProjectDesignTemplate]:
        """生成项目设计模板"""
        # 分析学科连接
        subject_connections = await self._analyze_subject_connections(subjects)
        
        # 获取相关毕业目标
        relevant_aims = await self._get_relevant_graduate_aims(grade_levels, subjects)
        
        # AI生成模板
        template_prompt = self._build_template_generation_prompt(
            collaboration_type, grade_levels, subjects, subject_connections, 
            relevant_aims, duration_range
        )
        
        ai_templates = await self.ai_service.generate_project_templates(template_prompt)
        
        # 转换为标准格式
        templates = []
        for template_data in ai_templates:
            template = ProjectDesignTemplate(
                template_id=template_data['id'],
                title=template_data['title'],
                description=template_data['description'],
                collaboration_type=collaboration_type,
                subjects_involved=subjects,
                graduate_aims=template_data['graduate_aims'],
                project_phases=template_data['phases'],
                assessment_framework=template_data['assessment'],
                estimated_duration=template_data['duration_weeks'],
                difficulty_level=template_data['difficulty']
            )
            templates.append(template)
        
        return templates
    
    async def analyze_project_effectiveness(
        self,
        project_id: str,
        include_student_outcomes: bool = True
    ) -> Dict[str, Any]:
        """分析项目效果"""
        project = await self._get_project_with_details(project_id)
        if not project:
            raise ValueError(f"项目不存在: {project_id}")
        
        analysis_result = {
            'project_id': project_id,
            'completion_status': project.status.value,
            'participation_metrics': await self._analyze_participation_metrics(project),
            'collaboration_effectiveness': await self._analyze_collaboration_effectiveness(project),
            'graduate_aim_achievement': await self._analyze_aim_achievement(project)
        }
        
        if include_student_outcomes:
            analysis_result['student_outcomes'] = await self._analyze_student_outcomes(project)
            analysis_result['competency_development'] = await self._analyze_competency_development(project)
        
        # 生成改进建议
        analysis_result['improvement_recommendations'] = await self._generate_improvement_recommendations(
            project, analysis_result
        )
        
        return analysis_result
    
    # 私有辅助方法
    async def _get_graduate_aim(self, aim_id: str) -> Optional[GraduateAim]:
        """获取毕业目标"""
        query = select(GraduateAim).where(GraduateAim.id == aim_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def _get_graduate_aims(self, aim_ids: List[str]) -> List[GraduateAim]:
        """获取多个毕业目标"""
        query = select(GraduateAim).where(GraduateAim.id.in_(aim_ids))
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _get_default_subjects(self, grade_level: Optional[str]) -> List[str]:
        """获取默认学科列表"""
        # 根据年级返回标准学科
        default_subjects = {
            'elementary': ['数学', '语文', '英语', '科学', '社会', '艺术', '体育'],
            'middle': ['数学', '语文', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '艺术', '体育'],
            'high': ['数学', '语文', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '艺术', '体育', '信息技术']
        }
        
        if grade_level:
            if grade_level.lower() in ['1', '2', '3', '4', '5', '6']:
                return default_subjects['elementary']
            elif grade_level.lower() in ['7', '8', '9']:
                return default_subjects['middle']
            else:
                return default_subjects['high']
        
        return default_subjects['middle']  # 默认返回中学学科
    
    def _build_decomposition_prompt(
        self, 
        graduate_aim: GraduateAim, 
        target_subjects: List[str], 
        grade_level: Optional[str]
    ) -> str:
        """构建分解提示词"""
        return f"""
请分析以下毕业目标，并将其分解到各个学科中：

毕业目标：
标题：{graduate_aim.title}
描述：{graduate_aim.description}
类别：{graduate_aim.category.value}
学习成果：{json.dumps(graduate_aim.learning_outcomes, ensure_ascii=False)}
评估标准：{json.dumps(graduate_aim.assessment_criteria, ensure_ascii=False)}

目标学科：{', '.join(target_subjects)}
年级水平：{grade_level or '中学'}

请为每个学科提供：
1. 学科特定的学习成果
2. 具体的学习目标
3. 评估方法建议
4. 教学策略建议
5. 跨学科连接机会
6. 所需资源和时间分配

以JSON格式返回结果。
        """
    
    async def _generate_subject_mappings(
        self, 
        graduate_aim: GraduateAim, 
        target_subjects: List[str], 
        ai_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """生成学科映射"""
        mappings = []
        
        for subject in target_subjects:
            subject_data = ai_analysis.get('subjects', {}).get(subject, {})
            
            mapping = {
                'subject': subject,
                'subject_specific_outcomes': subject_data.get('learning_outcomes', []),
                'learning_objectives': subject_data.get('objectives', []),
                'assessment_methods': subject_data.get('assessment_methods', []),
                'teaching_strategies': subject_data.get('teaching_strategies', []),
                'estimated_hours': subject_data.get('estimated_hours', 10),
                'contribution_weight': subject_data.get('contribution_weight', 1.0),
                'difficulty_level': subject_data.get('difficulty_level', 3),
                'requires_collaboration': len(subject_data.get('collaboration_opportunities', [])) > 0,
                'collaboration_subjects': subject_data.get('collaboration_subjects', [])
            }
            
            mappings.append(mapping)
        
        return mappings
    
    async def _identify_integration_opportunities(
        self, 
        graduate_aim: GraduateAim, 
        subject_mappings: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """识别整合机会"""
        opportunities = []
        
        # 找出需要协作的学科组合
        collaborative_subjects = []
        for mapping in subject_mappings:
            if mapping['requires_collaboration']:
                collaborative_subjects.extend(mapping['collaboration_subjects'])
        
        # 分析学科间的概念连接
        for i, mapping1 in enumerate(subject_mappings):
            for mapping2 in subject_mappings[i+1:]:
                shared_concepts = await self._find_shared_concepts(
                    mapping1, mapping2
                )
                
                if shared_concepts:
                    opportunity = {
                        'subjects': [mapping1['subject'], mapping2['subject']],
                        'shared_concepts': shared_concepts,
                        'integration_type': 'concept_connection',
                        'potential_activities': await self._suggest_integration_activities(
                            mapping1, mapping2, shared_concepts
                        )
                    }
                    opportunities.append(opportunity)
        
        return opportunities
    
    async def _find_shared_concepts(
        self, 
        mapping1: Dict[str, Any], 
        mapping2: Dict[str, Any]
    ) -> List[str]:
        """查找共享概念"""
        # 从学习目标中提取关键概念
        concepts1 = set()
        concepts2 = set()
        
        # 简化实现：基于关键词匹配
        keywords1 = self._extract_keywords(mapping1['learning_objectives'])
        keywords2 = self._extract_keywords(mapping2['learning_objectives'])
        
        shared_keywords = keywords1.intersection(keywords2)
        return list(shared_keywords)
    
    def _extract_keywords(self, objectives: List[str]) -> Set[str]:
        """提取关键词"""
        keywords = set()
        # 这里应该使用更sophisticated的NLP技术
        # 简化实现
        for obj in objectives:
            words = obj.lower().split()
            # 过滤常见词汇，保留关键概念词
            filtered_words = [w for w in words if len(w) > 3 and w not in ['能够', '理解', '掌握', '学会']]
            keywords.update(filtered_words)
        
        return keywords
    
    async def _suggest_integration_activities(
        self, 
        mapping1: Dict[str, Any], 
        mapping2: Dict[str, Any], 
        shared_concepts: List[str]
    ) -> List[str]:
        """建议整合活动"""
        activities = []
        
        # 基于共享概念生成活动建议
        for concept in shared_concepts:
            activities.extend([
                f"基于'{concept}'概念的跨学科项目研究",
                f"从{mapping1['subject']}和{mapping2['subject']}角度分析'{concept}'",
                f"创建展示'{concept}'跨学科应用的作品集"
            ])
        
        return activities[:5]  # 返回前5个建议
    
    async def _generate_collaboration_recommendations(
        self, 
        subject_mappings: List[Dict[str, Any]], 
        integration_opportunities: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """生成协作建议"""
        recommendations = []
        
        # 基于整合机会生成协作建议
        for opportunity in integration_opportunities:
            recommendation = {
                'subjects': opportunity['subjects'],
                'collaboration_type': 'team_teaching',
                'shared_concepts': opportunity['shared_concepts'],
                'suggested_duration': '4-6周',
                'collaboration_activities': opportunity['potential_activities'],
                'expected_benefits': [
                    '加深学生对概念的跨学科理解',
                    '提高学习迁移能力',
                    '增强批判性思维'
                ]
            }
            recommendations.append(recommendation)
        
        return recommendations
    
    async def _generate_timeline_suggestions(
        self, 
        graduate_aim: GraduateAim, 
        subject_mappings: List[Dict[str, Any]], 
        grade_level: Optional[str]
    ) -> Dict[str, Any]:
        """生成时间线建议"""
        total_hours = sum(mapping.get('estimated_hours', 10) for mapping in subject_mappings)
        
        # 根据年级调整时间线
        if grade_level and grade_level.lower() in ['1', '2', '3', '4', '5', '6']:
            weeks_per_semester = 18
        else:
            weeks_per_semester = 20
        
        return {
            'total_estimated_hours': total_hours,
            'suggested_duration': f"{total_hours // 4}-{total_hours // 2}周",
            'semester_distribution': {
                'fall_semester': '60%',
                'spring_semester': '40%'
            },
            'milestone_schedule': [
                {'week': 2, 'milestone': '完成概念导入'},
                {'week': 6, 'milestone': '完成基础技能培养'},
                {'week': 12, 'milestone': '完成应用实践'},
                {'week': 16, 'milestone': '完成综合评估'}
            ]
        }
    
    async def _assess_resource_requirements(
        self, 
        subject_mappings: List[Dict[str, Any]], 
        integration_opportunities: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """评估资源需求"""
        return {
            'human_resources': {
                'teachers_needed': len(subject_mappings),
                'collaboration_time': f"{len(integration_opportunities) * 2}小时/周",
                'professional_development': '跨学科教学培训'
            },
            'material_resources': {
                'technology_tools': ['协作平台', '数字白板', '项目管理工具'],
                'learning_materials': ['跨学科教材', '项目式学习资源'],
                'assessment_tools': ['多维度评估量表', '作品集管理系统']
            },
            'time_resources': {
                'planning_time': '每周2-3小时教师协作时间',
                'implementation_time': f"{sum(m.get('estimated_hours', 10) for m in subject_mappings)}教学小时",
                'assessment_time': '每月1-2小时综合评估'
            }
        }
    
    async def _analyze_teacher_expertise(
        self, 
        participating_teachers: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """分析教师专长"""
        expertise_analysis = {
            'subjects_covered': [],
            'specializations': [],
            'collaboration_experience': [],
            'teaching_years': []
        }
        
        for teacher_data in participating_teachers:
            teacher_id = teacher_data.get('teacher_id')
            if teacher_id:
                profile = await self._get_teacher_profile(teacher_id)
                if profile:
                    expertise_analysis['subjects_covered'].append(profile.get('subject'))
                    expertise_analysis['specializations'].extend(profile.get('specializations', []))
                    expertise_analysis['teaching_years'].append(profile.get('years_of_experience', 0))
        
        return expertise_analysis
    
    async def _get_teacher_profile(self, teacher_id: str) -> Optional[Dict[str, Any]]:
        """获取教师档案"""
        query = select(TeacherProfile).where(TeacherProfile.user_id == teacher_id)
        result = await self.db.execute(query)
        profile = result.scalar_one_or_none()
        
        if profile:
            return {
                'teacher_id': teacher_id,
                'subject': 'Mathematics',  # 临时硬编码，实际应从数据库获取
                'specializations': profile.specializations or [],
                'years_of_experience': profile.years_of_experience,
                'teaching_style': profile.teaching_style
            }
        
        return None
    
    def _build_project_design_prompt(
        self, 
        graduate_aims: List[GraduateAim], 
        teacher_analysis: Dict[str, Any], 
        target_grade_levels: List[str], 
        project_theme: Optional[str], 
        duration_weeks: Optional[int]
    ) -> str:
        """构建项目设计提示词"""
        aims_summary = '\n'.join([f"- {aim.title}: {aim.description}" for aim in graduate_aims])
        subjects = ', '.join(teacher_analysis.get('subjects_covered', []))
        
        return f"""
设计一个跨学科项目，满足以下要求：

毕业目标：
{aims_summary}

涉及学科：{subjects}
目标年级：{', '.join(target_grade_levels)}
项目主题：{project_theme or '开放主题'}
建议时长：{duration_weeks or '8-12'}周

请提供：
1. 项目标题和描述
2. 中心驱动问题
3. 项目阶段划分
4. 每个阶段的学习活动
5. 跨学科整合点
6. 评估方式
7. 成果展示形式

以JSON格式返回项目设计。
        """
    
    async def _create_project_structure(
        self, 
        ai_design: Dict[str, Any], 
        graduate_aims: List[GraduateAim], 
        participating_teachers: List[Dict[str, Any]], 
        target_grade_levels: List[str]
    ) -> Dict[str, Any]:
        """创建项目结构"""
        return {
            'title': ai_design.get('title', '跨学科探究项目'),
            'description': ai_design.get('description', ''),
            'central_question': ai_design.get('central_question', ''),
            'project_phases': ai_design.get('phases', []),
            'learning_activities': ai_design.get('activities', []),
            'integration_points': ai_design.get('integration_points', []),
            'assessment_methods': ai_design.get('assessment', []),
            'deliverables': ai_design.get('deliverables', []),
            'graduate_aims_alignment': [aim.id for aim in graduate_aims],
            'participating_teachers': participating_teachers,
            'target_grade_levels': target_grade_levels
        }
    
    async def _design_assessment_framework(
        self, 
        graduate_aims: List[GraduateAim], 
        project_structure: Dict[str, Any], 
        target_grade_levels: List[str]
    ) -> Dict[str, Any]:
        """设计评估框架"""
        return {
            'assessment_types': [
                'formative_assessment',  # 形成性评估
                'summative_assessment',  # 总结性评估
                'peer_assessment',       # 同伴评估
                'self_assessment'        # 自我评估
            ],
            'competency_rubrics': await self._create_competency_rubrics(graduate_aims),
            'milestone_assessments': await self._create_milestone_assessments(project_structure),
            'portfolio_requirements': {
                'individual_artifacts': ['学习日志', '反思报告', '技能展示'],
                'collaborative_artifacts': ['小组项目', '同伴评价', '协作记录'],
                'cross_curricular_artifacts': ['跨学科分析', '整合报告', '创新方案']
            },
            'grading_weights': {
                'process': 40,      # 过程评价
                'product': 35,      # 成果评价
                'collaboration': 15, # 协作评价
                'reflection': 10     # 反思评价
            }
        }
    
    async def _create_competency_rubrics(self, graduate_aims: List[GraduateAim]) -> List[Dict[str, Any]]:
        """创建能力评估标准"""
        rubrics = []
        
        for aim in graduate_aims:
            rubric = {
                'graduate_aim_id': str(aim.id),
                'competency_name': aim.title,
                'levels': {
                    'emerging': {
                        'description': '初步展现相关能力',
                        'indicators': ['基本理解概念', '需要指导完成任务'],
                        'score_range': '1-2'
                    },
                    'developing': {
                        'description': '能力发展中',
                        'indicators': ['较好理解概念', '能独立完成简单任务'],
                        'score_range': '3-4'
                    },
                    'proficient': {
                        'description': '熟练掌握能力',
                        'indicators': ['深入理解概念', '能独立完成复杂任务'],
                        'score_range': '5-6'
                    },
                    'advanced': {
                        'description': '高水平运用能力',
                        'indicators': ['创新运用概念', '能指导他人学习'],
                        'score_range': '7-8'
                    }
                }
            }
            rubrics.append(rubric)
        
        return rubrics
    
    async def _create_milestone_assessments(self, project_structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """创建里程碑评估"""
        assessments = []
        
        phases = project_structure.get('project_phases', [])
        for i, phase in enumerate(phases):
            assessment = {
                'phase': i + 1,
                'phase_name': phase.get('name', f'阶段{i+1}'),
                'assessment_focus': phase.get('learning_objectives', []),
                'assessment_methods': [
                    '观察记录',
                    '作品评价',
                    '小组讨论',
                    '自我反思'
                ],
                'success_criteria': phase.get('success_criteria', []),
                'feedback_timing': f'第{(i+1)*2}周'
            }
            assessments.append(assessment)
        
        return assessments
    
    async def _create_collaboration_plan(
        self, 
        participating_teachers: List[Dict[str, Any]], 
        project_structure: Dict[str, Any]
    ) -> Dict[str, Any]:
        """创建协作计划"""
        return {
            'collaboration_model': 'team_teaching',
            'teacher_roles': await self._assign_teacher_roles(participating_teachers, project_structure),
            'meeting_schedule': {
                'planning_meetings': '每周一次，每次1小时',
                'reflection_meetings': '每两周一次，每次1.5小时',
                'assessment_meetings': '每月一次，每次2小时'
            },
            'communication_tools': ['钉钉群组', '共享文档', '项目管理系统'],
            'resource_sharing': {
                'materials': '共享教学资源库',
                'assessment': '统一评估工具',
                'student_work': '作品集共享平台'
            },
            'professional_development': {
                'training_topics': ['跨学科教学法', '项目式学习', '协作评估'],
                'training_schedule': '项目开始前2周完成',
                'ongoing_support': '教学专家每月指导一次'
            }
        }
    
    async def _assign_teacher_roles(
        self, 
        participating_teachers: List[Dict[str, Any]], 
        project_structure: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """分配教师角色"""
        roles = []
        
        for teacher in participating_teachers:
            role = {
                'teacher_id': teacher.get('teacher_id'),
                'subject': teacher.get('subject'),
                'primary_responsibilities': [
                    f"{teacher.get('subject')}学科内容指导",
                    f"相关评估设计和实施"
                ],
                'collaborative_responsibilities': [
                    '跨学科活动设计',
                    '学生协作指导',
                    '整合性评估参与'
                ],
                'time_commitment': '每周6-8小时',
                'leadership_areas': await self._identify_leadership_areas(teacher, project_structure)
            }
            roles.append(role)
        
        return roles
    
    async def _identify_leadership_areas(
        self, 
        teacher: Dict[str, Any], 
        project_structure: Dict[str, Any]
    ) -> List[str]:
        """识别教师领导领域"""
        # 基于教师专长和项目需求匹配领导领域
        # 这里简化实现
        subject = teacher.get('subject', '')
        
        leadership_map = {
            'Mathematics': ['数据分析', '逻辑思维训练'],
            'Science': ['实验设计', '科学方法指导'],
            'Language Arts': ['表达沟通', '批判性阅读'],
            'Social Studies': ['背景研究', '社会影响分析'],
            'Arts': ['创意表达', '美学评价']
        }
        
        return leadership_map.get(subject, ['协作促进'])
    
    async def _create_implementation_timeline(
        self, 
        project_structure: Dict[str, Any], 
        duration_weeks: Optional[int]
    ) -> Dict[str, Any]:
        """创建实施时间线"""
        weeks = duration_weeks or 10
        phases = project_structure.get('project_phases', [])
        
        timeline = {
            'total_duration': f"{weeks}周",
            'phase_distribution': [],
            'key_milestones': [],
            'assessment_schedule': []
        }
        
        # 分配阶段时间
        if phases:
            weeks_per_phase = weeks // len(phases)
            current_week = 0
            
            for i, phase in enumerate(phases):
                phase_weeks = weeks_per_phase
                if i == len(phases) - 1:  # 最后一个阶段包含剩余时间
                    phase_weeks = weeks - current_week
                
                timeline['phase_distribution'].append({
                    'phase': i + 1,
                    'name': phase.get('name', f'阶段{i+1}'),
                    'start_week': current_week + 1,
                    'end_week': current_week + phase_weeks,
                    'duration': f"{phase_weeks}周"
                })
                
                # 添加里程碑
                timeline['key_milestones'].append({
                    'week': current_week + phase_weeks,
                    'milestone': f"{phase.get('name', f'阶段{i+1}')}完成"
                })
                
                current_week += phase_weeks
        
        # 添加评估时间点
        for week in range(2, weeks + 1, 3):  # 每3周一次评估
            timeline['assessment_schedule'].append({
                'week': week,
                'type': 'formative_assessment',
                'focus': '阶段性进展检查'
            })
        
        timeline['assessment_schedule'].append({
            'week': weeks,
            'type': 'summative_assessment',
            'focus': '项目总结评估'
        })
        
        return timeline
    
    async def _create_resource_plan(self, project_structure: Dict[str, Any]) -> Dict[str, Any]:
        """创建资源计划"""
        return {
            'human_resources': {
                'teacher_time': '每位教师每周6-8小时',
                'coordinator_time': '每周2-3小时项目协调',
                'support_staff': '技术支持和资源管理'
            },
            'technology_resources': {
                'required_tools': [
                    '协作平台（如Google Workspace或Microsoft 365）',
                    '项目管理工具（如Trello或Asana）',
                    '数字作品集系统',
                    '视频会议工具'
                ],
                'optional_tools': [
                    '数据分析软件',
                    '创作工具软件',
                    '虚拟实验室'
                ]
            },
            'physical_resources': {
                'classroom_setup': '灵活座位安排，支持小组协作',
                'materials': '项目所需的实体材料和工具',
                'display_space': '学生作品展示区域'
            },
            'budget_estimate': {
                'technology': '¥5,000-10,000',
                'materials': '¥2,000-5,000',
                'professional_development': '¥3,000-8,000',
                'total': '¥10,000-23,000'
            }
        }
    
    async def _validate_project_data(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """验证项目数据"""
        required_fields = [
            'title', 'description', 'project_type', 'graduate_aim_ids',
            'lead_teacher_id', 'participating_teachers', 'target_grade_levels',
            'subjects_involved', 'project_phases', 'learning_activities', 'assessment_plan'
        ]
        
        for field in required_fields:
            if field not in project_data:
                raise ValueError(f"缺少必需字段: {field}")
        
        # 验证教师ID存在性
        teacher_ids = [project_data['lead_teacher_id']]
        teacher_ids.extend([t.get('teacher_id') for t in project_data['participating_teachers']])
        
        # 这里应该验证教师ID在数据库中存在
        # 简化实现，假设都存在
        
        return project_data
    
    async def _schedule_collaboration_sessions(
        self, 
        project_id: str, 
        project_data: Dict[str, Any]
    ):
        """安排协作会议"""
        # 创建初始规划会议
        planning_session = TeacherCollaborationSession(
            project_id=project_id,
            session_title="项目启动规划会议",
            session_type="planning",
            description="讨论项目实施细节和协作安排",
            facilitator_id=project_data['lead_teacher_id'],
            participants={'teachers': project_data['participating_teachers']},
            scheduled_date=datetime.now() + timedelta(days=3),  # 3天后
            agenda={
                'items': [
                    '项目目标确认',
                    '角色分工讨论',
                    '时间安排协调',
                    '资源需求评估',
                    '评估方式商定'
                ]
            }
        )
        
        self.db.add(planning_session)
        await self.db.commit()
    
    async def _notify_participating_teachers(self, project: CrossCurricularProject):
        """通知参与教师"""
        # 这里应该实现通知逻辑
        # 可以通过邮件、系统消息等方式通知
        logger.info(f"已通知教师参与项目: {project.title}")
    
    async def _find_potential_collaboration_partners(
        self, 
        teacher_id: str, 
        grade_level: Optional[str], 
        subject_filter: Optional[List[str]]
    ) -> List[List[Dict[str, Any]]]:
        """查找潜在协作伙伴"""
        # 简化实现：返回模拟数据
        partners = [
            [
                {'teacher_id': 'teacher_2', 'subject': 'Science', 'grade_level': 'middle'},
                {'teacher_id': 'teacher_3', 'subject': 'English', 'grade_level': 'middle'}
            ],
            [
                {'teacher_id': 'teacher_4', 'subject': 'History', 'grade_level': 'middle'},
                {'teacher_id': 'teacher_5', 'subject': 'Art', 'grade_level': 'middle'}
            ]
        ]
        
        return partners
    
    async def _analyze_collaboration_synergy(
        self, 
        teacher_profile: Dict[str, Any], 
        partner_group: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """分析协作协同度"""
        # 简化实现：基于学科互补性计算协同度
        subjects = [teacher_profile.get('subject')] + [p.get('subject') for p in partner_group]
        
        # 计算学科多样性得分
        diversity_score = len(set(subjects)) / len(subjects) if subjects else 0
        
        # 模拟协同度分析
        synergy_score = min(diversity_score + 0.3, 1.0)  # 基础分 + 多样性加分
        
        return {
            'synergy_score': synergy_score,
            'collaboration_type': 'interdisciplinary',
            'shared_concepts': ['批判性思维', '问题解决', '沟通表达'],
            'potential_projects': [
                '环境保护跨学科研究',
                '文化遗产探索项目',
                '科技创新设计挑战'
            ]
        }
    
    async def _get_or_create_aim_progress(
        self, 
        student_id: str, 
        graduate_aim_id: str
    ) -> StudentAimProgress:
        """获取或创建目标进度记录"""
        query = select(StudentAimProgress).where(
            and_(
                StudentAimProgress.student_id == student_id,
                StudentAimProgress.graduate_aim_id == graduate_aim_id
            )
        )
        
        result = await self.db.execute(query)
        progress = result.scalar_one_or_none()
        
        if not progress:
            progress = StudentAimProgress(
                student_id=student_id,
                graduate_aim_id=graduate_aim_id,
                current_level=CompetencyLevel.EMERGING,
                target_level=CompetencyLevel.PROFICIENT,
                progress_percentage=0.0
            )
            self.db.add(progress)
            await self.db.commit()
            await self.db.refresh(progress)
        
        return progress
    
    async def _assess_competency_level(
        self, 
        student_id: str, 
        graduate_aim_id: str, 
        assessment_data: Dict[str, Any]
    ) -> CompetencyLevel:
        """评估能力水平"""
        # 基于评估数据确定能力水平
        # 简化实现
        score = assessment_data.get('overall_score', 0)
        
        if score >= 80:
            return CompetencyLevel.ADVANCED
        elif score >= 70:
            return CompetencyLevel.PROFICIENT
        elif score >= 60:
            return CompetencyLevel.DEVELOPING
        else:
            return CompetencyLevel.EMERGING
    
    async def _calculate_progress_percentage(self, progress_record: StudentAimProgress) -> float:
        """计算进度百分比"""
        level_map = {
            CompetencyLevel.EMERGING: 0.25,
            CompetencyLevel.DEVELOPING: 0.5,
            CompetencyLevel.PROFICIENT: 0.75,
            CompetencyLevel.ADVANCED: 1.0,
            CompetencyLevel.EXPERT: 1.0
        }
        
        return level_map.get(progress_record.current_level, 0.0) * 100
    
    async def _update_evidence_collection(
        self, 
        progress_record: StudentAimProgress, 
        assessment_data: Dict[str, Any]
    ):
        """更新证据收集"""
        if not progress_record.evidence_collected:
            progress_record.evidence_collected = {'items': []}
        
        evidence_item = {
            'date': datetime.now().isoformat(),
            'type': assessment_data.get('assessment_type', 'general'),
            'score': assessment_data.get('overall_score'),
            'details': assessment_data.get('details', {}),
            'artifacts': assessment_data.get('artifacts', [])
        }
        
        progress_record.evidence_collected['items'].append(evidence_item)
    
    async def _generate_personalized_pathway(
        self, 
        progress_record: StudentAimProgress
    ) -> Dict[str, Any]:
        """生成个性化学习路径"""
        return {
            'next_steps': [
                f"继续加强{progress_record.current_level.value}水平的技能",
                "参与更多实践活动",
                "寻求同伴协作机会"
            ],
            'recommended_activities': [
                "参与跨学科项目",
                "完成反思性写作",
                "进行同伴教学"
            ],
            'target_timeline': "8-12周达到下一水平",
            'support_resources': [
                "在线学习资源",
                "导师指导",
                "学习小组"
            ]
        }
    
    async def _identify_support_needs(self, progress_record: StudentAimProgress) -> Dict[str, Any]:
        """识别支持需求"""
        needs = []
        
        if progress_record.current_level == CompetencyLevel.EMERGING:
            needs.extend(['基础概念强化', '更多练习机会', '一对一指导'])
        
        return {
            'academic_support': needs,
            'social_emotional_support': ['自信心建设', '学习动机提升'],
            'resource_support': ['学习材料', '技术工具'],
            'priority_level': 'medium'
        }
    
    async def _get_next_milestones(self, progress_record: StudentAimProgress) -> List[Dict[str, Any]]:
        """获取下个里程碑"""
        current_level = progress_record.current_level
        
        milestones = [
            {
                'level': 'developing',
                'description': '展示基本理解并能完成指导下的任务',
                'timeline': '4-6周',
                'is_current_target': current_level == CompetencyLevel.EMERGING
            },
            {
                'level': 'proficient',
                'description': '独立完成复杂任务并展示深入理解',
                'timeline': '8-12周',
                'is_current_target': current_level == CompetencyLevel.DEVELOPING
            },
            {
                'level': 'advanced',
                'description': '创新应用知识并能指导他人',
                'timeline': '12-16周',
                'is_current_target': current_level == CompetencyLevel.PROFICIENT
            }
        ]
        
        return milestones


# 工厂函数
async def create_cross_curricular_service(db: AsyncSession) -> CrossCurricularService:
    """创建跨学科协作服务实例"""
    ai_service = AIService()  # 假设已经配置好的AI服务
    return CrossCurricularService(db, ai_service)