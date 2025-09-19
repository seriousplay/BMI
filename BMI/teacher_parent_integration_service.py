"""
教师-家长集成服务
Teacher-Parent Integration Service

提供教师和家长之间的沟通桥梁，以及增强的教育分析功能
"""

from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, or_, desc, func, text
import json
from dataclasses import dataclass

from app.services.parent_service import ParentManagementService
from app.services.teacher_service import TeacherManagementService
from app.repositories.user_repository import UserRepository
from app.models.parent import (
    ParentProfile, ParentChild, ParentNotification, ParentTeacherCommunication,
    ParentEngagement, StudentProgressReport, ParentNotificationType
)
from app.models.teacher import (
    Class, Assignment, AssignmentSubmission, TeacherProfile
)
from app.models.user import User, UserRole


@dataclass
class StudentAnalytics:
    """学生分析数据"""
    student_id: UUID
    student_name: str
    current_grades: Dict[str, float]
    assignment_completion_rate: float
    attendance_rate: float
    participation_score: float
    improvement_areas: List[str]
    parent_engagement_level: int
    last_parent_contact: Optional[datetime]


@dataclass
class ClassAnalytics:
    """班级分析数据"""
    class_id: UUID
    class_name: str
    total_students: int
    average_grade: float
    assignment_completion_rate: float
    parent_engagement_rate: float
    at_risk_students: List[UUID]
    high_performers: List[UUID]


class TeacherParentIntegrationService:
    """教师-家长集成服务"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.parent_service = ParentManagementService(session)
        self.teacher_service = TeacherManagementService(session)
        self.user_repo = UserRepository(session)
    
    # 增强的学生分析功能
    async def analyze_student_performance(
        self,
        teacher_id: UUID,
        student_id: UUID,
        class_id: Optional[UUID] = None,
        analysis_period_days: int = 30
    ) -> StudentAnalytics:
        """深度分析学生表现"""
        
        # 验证教师权限
        if class_id:
            class_obj = await self.session.get(Class, class_id)
            if not class_obj or class_obj.teacher_id != teacher_id:
                raise ValueError("无权限访问该班级")
        
        # 获取学生信息
        student = await self.user_repo.get_by_id(student_id)
        if not student or student.role != UserRole.STUDENT:
            raise ValueError("学生不存在")
        
        cutoff_date = datetime.utcnow() - timedelta(days=analysis_period_days)
        
        # 获取成绩数据
        grades_query = text("""
            SELECT 
                a.subject,
                AVG(s.grade_percentage) as avg_grade,
                COUNT(s.id) as submission_count,
                COUNT(CASE WHEN s.is_late THEN 1 END) as late_submissions
            FROM assignment_submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE s.student_id = :student_id 
            AND s.submitted_at >= :cutoff_date
            AND s.status = 'graded'
            GROUP BY a.subject
        """)
        
        grades_result = await self.session.execute(
            grades_query, 
            {"student_id": str(student_id), "cutoff_date": cutoff_date}
        )
        
        current_grades = {}
        total_submissions = 0
        late_submissions = 0
        
        for row in grades_result:
            current_grades[row.subject] = row.avg_grade
            total_submissions += row.submission_count
            late_submissions += row.late_submissions
        
        # 计算作业完成率
        total_assignments_query = text("""
            SELECT COUNT(*) as total_count
            FROM assignments a
            JOIN classes c ON a.class_id = c.id
            JOIN class_students cs ON c.id = cs.class_id
            WHERE cs.student_id = :student_id
            AND a.published_at >= :cutoff_date
            AND a.status = 'published'
        """)
        
        total_assignments_result = await self.session.execute(
            total_assignments_query,
            {"student_id": str(student_id), "cutoff_date": cutoff_date}
        )
        total_assignments = total_assignments_result.scalar() or 0
        
        completion_rate = (total_submissions / total_assignments * 100) if total_assignments > 0 else 0
        
        # 获取出勤率（简化计算）
        attendance_rate = 95.0  # 模拟数据，实际应该从出勤记录计算
        
        # 获取课堂参与度评分（从最近的进度报告）
        latest_report = await self.session.execute(
            self.session.query(StudentProgressReport)
            .filter(StudentProgressReport.student_id == student_id)
            .order_by(desc(StudentProgressReport.created_at))
            .limit(1)
        )
        
        participation_score = 0
        improvement_areas = []
        
        report = latest_report.first()
        if report:
            participation_score = report.participation_score or 0
            improvement_areas = report.areas_for_improvement or []
        
        # 获取家长参与度信息
        parent_info = await self._get_student_parent_info(student_id)
        
        return StudentAnalytics(
            student_id=student_id,
            student_name=student.real_name or student.username,
            current_grades=current_grades,
            assignment_completion_rate=completion_rate,
            attendance_rate=attendance_rate,
            participation_score=participation_score,
            improvement_areas=improvement_areas,
            parent_engagement_level=parent_info.get('engagement_level', 0),
            last_parent_contact=parent_info.get('last_contact')
        )
    
    async def _get_student_parent_info(self, student_id: UUID) -> Dict[str, Any]:
        """获取学生的家长参与信息"""
        
        # 获取学生的家长信息
        parent_relationships = await self.session.execute(
            self.session.query(ParentChild, ParentProfile)
            .join(ParentProfile, ParentChild.parent_id == ParentProfile.id)
            .filter(ParentChild.child_id == student_id)
        )
        
        max_engagement = 0
        latest_contact = None
        
        for rel, profile in parent_relationships:
            if profile.involvement_level > max_engagement:
                max_engagement = profile.involvement_level
            
            # 获取最近的家长-教师沟通记录
            recent_communication = await self.session.execute(
                self.session.query(ParentTeacherCommunication)
                .filter(
                    and_(
                        ParentTeacherCommunication.parent_id == profile.id,
                        ParentTeacherCommunication.child_id == student_id
                    )
                )
                .order_by(desc(ParentTeacherCommunication.created_at))
                .limit(1)
            )
            
            comm = recent_communication.first()
            if comm and (not latest_contact or comm.created_at > latest_contact):
                latest_contact = comm.created_at
        
        return {
            'engagement_level': max_engagement,
            'last_contact': latest_contact
        }
    
    # 班级整体分析
    async def analyze_class_performance(
        self,
        teacher_id: UUID,
        class_id: UUID,
        analysis_period_days: int = 30
    ) -> ClassAnalytics:
        """分析整个班级的表现"""
        
        # 验证教师权限
        class_obj = await self.session.get(Class, class_id)
        if not class_obj or class_obj.teacher_id != teacher_id:
            raise ValueError("无权限访问该班级")
        
        cutoff_date = datetime.utcnow() - timedelta(days=analysis_period_days)
        
        # 获取班级学生列表
        students_query = await self.session.execute(
            self.session.query(User)
            .join(ClassStudent, User.id == ClassStudent.student_id)
            .filter(
                and_(
                    ClassStudent.class_id == class_id,
                    ClassStudent.is_active == True
                )
            )
        )
        students = students_query.all()
        total_students = len(students)
        
        # 计算班级平均成绩
        class_grades_query = text("""
            SELECT AVG(s.grade_percentage) as avg_grade
            FROM assignment_submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE a.class_id = :class_id
            AND s.submitted_at >= :cutoff_date
            AND s.status = 'graded'
        """)
        
        class_grades_result = await self.session.execute(
            class_grades_query,
            {"class_id": str(class_id), "cutoff_date": cutoff_date}
        )
        average_grade = class_grades_result.scalar() or 0
        
        # 计算作业完成率
        completion_query = text("""
            SELECT 
                COUNT(DISTINCT s.student_id) as students_with_submissions,
                COUNT(DISTINCT a.id) * :total_students as total_expected_submissions,
                COUNT(s.id) as actual_submissions
            FROM assignments a
            LEFT JOIN assignment_submissions s ON a.id = s.assignment_id
            WHERE a.class_id = :class_id
            AND a.published_at >= :cutoff_date
            AND a.status = 'published'
        """)
        
        completion_result = await self.session.execute(
            completion_query,
            {"class_id": str(class_id), "cutoff_date": cutoff_date, "total_students": total_students}
        )
        
        completion_data = completion_result.first()
        assignment_completion_rate = 0
        if completion_data.total_expected_submissions > 0:
            assignment_completion_rate = (completion_data.actual_submissions / completion_data.total_expected_submissions) * 100
        
        # 计算家长参与率
        parent_engagement_query = text("""
            SELECT 
                COUNT(DISTINCT pc.parent_id) as engaged_parents,
                COUNT(DISTINCT pc.child_id) as students_with_parents
            FROM parent_children pc
            JOIN parent_profiles pp ON pc.parent_id = pp.id
            JOIN class_students cs ON pc.child_id = cs.student_id
            WHERE cs.class_id = :class_id
            AND pp.involvement_level >= 3
        """)
        
        engagement_result = await self.session.execute(
            parent_engagement_query,
            {"class_id": str(class_id)}
        )
        
        engagement_data = engagement_result.first()
        parent_engagement_rate = 0
        if engagement_data.students_with_parents > 0:
            parent_engagement_rate = (engagement_data.engaged_parents / engagement_data.students_with_parents) * 100
        
        # 识别需要关注的学生和表现优秀的学生
        at_risk_students = []
        high_performers = []
        
        for student in students:
            student_analysis = await self.analyze_student_performance(
                teacher_id, student.id, class_id, analysis_period_days
            )
            
            avg_grade = sum(student_analysis.current_grades.values()) / len(student_analysis.current_grades) if student_analysis.current_grades else 0
            
            # 风险学生：成绩低于60%或完成率低于70%或家长参与度低
            if (avg_grade < 60 or 
                student_analysis.assignment_completion_rate < 70 or 
                student_analysis.parent_engagement_level < 2):
                at_risk_students.append(student.id)
            
            # 优秀学生：成绩高于85%且完成率高于90%
            elif avg_grade > 85 and student_analysis.assignment_completion_rate > 90:
                high_performers.append(student.id)
        
        return ClassAnalytics(
            class_id=class_id,
            class_name=class_obj.name,
            total_students=total_students,
            average_grade=average_grade,
            assignment_completion_rate=assignment_completion_rate,
            parent_engagement_rate=parent_engagement_rate,
            at_risk_students=at_risk_students,
            high_performers=high_performers
        )
    
    # 智能推荐系统
    async def generate_teaching_recommendations(
        self,
        teacher_id: UUID,
        class_id: UUID
    ) -> Dict[str, Any]:
        """为教师生成教学建议"""
        
        class_analytics = await self.analyze_class_performance(teacher_id, class_id)
        
        recommendations = {
            "overall_health": "good",  # good, concerning, critical
            "priority_actions": [],
            "teaching_strategies": [],
            "parent_communication_suggestions": [],
            "individual_student_focus": []
        }
        
        # 基于班级表现生成建议
        if class_analytics.average_grade < 70:
            recommendations["overall_health"] = "concerning" if class_analytics.average_grade > 60 else "critical"
            recommendations["priority_actions"].append("重点关注基础知识掌握情况")
            recommendations["teaching_strategies"].append("考虑调整教学进度，增加复习时间")
        
        if class_analytics.assignment_completion_rate < 80:
            recommendations["priority_actions"].append("提高作业完成率")
            recommendations["teaching_strategies"].append("简化作业要求，增加趣味性")
        
        if class_analytics.parent_engagement_rate < 60:
            recommendations["priority_actions"].append("加强家校沟通")
            recommendations["parent_communication_suggestions"].extend([
                "定期发送学习进度报告",
                "邀请家长参与课堂活动",
                "提供家庭教育指导"
            ])
        
        # 针对风险学生的建议
        if len(class_analytics.at_risk_students) > 0:
            recommendations["individual_student_focus"].append({
                "type": "at_risk",
                "student_count": len(class_analytics.at_risk_students),
                "suggested_actions": [
                    "一对一辅导",
                    "联系家长制定帮扶计划",
                    "调整学习目标和方法"
                ]
            })
        
        # 针对优秀学生的建议
        if len(class_analytics.high_performers) > 0:
            recommendations["individual_student_focus"].append({
                "type": "high_performer",
                "student_count": len(class_analytics.high_performers),
                "suggested_actions": [
                    "提供进阶学习资源",
                    "安排同伴辅导角色",
                    "鼓励参与竞赛活动"
                ]
            })
        
        return recommendations
    
    # 自动化家长通知
    async def send_automated_parent_notifications(
        self,
        teacher_id: UUID,
        trigger_type: str,  # 'grade_drop', 'assignment_missing', 'behavior_concern'
        student_ids: Optional[List[UUID]] = None,
        custom_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """自动向家长发送通知"""
        
        notifications_sent = []
        
        # 根据触发类型生成不同的通知模板
        templates = {
            "grade_drop": {
                "title": "学习成绩变化提醒",
                "message": "您好，{student_name}的{subject}成绩有所下降，建议关注并提供适当帮助。",
                "type": ParentNotificationType.ACADEMIC_PROGRESS,
                "priority": "high"
            },
            "assignment_missing": {
                "title": "作业提交提醒",
                "message": "您好，{student_name}有作业未及时提交，请督促完成。",
                "type": ParentNotificationType.ASSIGNMENT_SUBMISSION,
                "priority": "normal"
            },
            "behavior_concern": {
                "title": "行为表现关注",
                "message": "您好，关于{student_name}的课堂表现，希望与您沟通。",
                "type": ParentNotificationType.BEHAVIOR,
                "priority": "high"
            }
        }
        
        template = templates.get(trigger_type)
        if not template:
            raise ValueError("无效的通知触发类型")
        
        # 如果未指定学生，根据触发类型自动筛选
        if not student_ids:
            student_ids = await self._get_students_by_trigger_type(teacher_id, trigger_type)
        
        for student_id in student_ids:
            # 获取学生信息
            student = await self.user_repo.get_by_id(student_id)
            if not student:
                continue
            
            # 获取该学生的家长
            parent_relationships = await self.session.execute(
                self.session.query(ParentChild, ParentProfile)
                .join(ParentProfile, ParentChild.parent_id == ParentProfile.id)
                .filter(ParentChild.child_id == student_id)
                .filter(ParentChild.is_primary_contact == True)
            )
            
            for rel, parent_profile in parent_relationships:
                # 个性化消息
                message = custom_message or template["message"]
                personalized_message = message.format(
                    student_name=student.real_name or student.username,
                    subject="数学"  # 这里应该从上下文获取具体学科
                )
                
                # 发送通知
                notification_result = await self.parent_service.create_parent_notification(
                    parent_id=parent_profile.id,
                    title=template["title"],
                    message=personalized_message,
                    notification_type=template["type"],
                    child_id=student_id,
                    priority=template["priority"]
                )
                
                notifications_sent.append({
                    "parent_id": str(parent_profile.id),
                    "student_id": str(student_id),
                    "notification_id": notification_result["id"]
                })
        
        return {
            "trigger_type": trigger_type,
            "notifications_sent": len(notifications_sent),
            "details": notifications_sent
        }
    
    async def _get_students_by_trigger_type(
        self, 
        teacher_id: UUID, 
        trigger_type: str
    ) -> List[UUID]:
        """根据触发类型获取相关学生ID列表"""
        
        # 获取教师的所有班级
        classes = await self.session.execute(
            self.session.query(Class).filter(Class.teacher_id == teacher_id)
        )
        
        student_ids = []
        
        for class_obj in classes:
            if trigger_type == "grade_drop":
                # 查找成绩下降的学生
                grade_drop_query = text("""
                    SELECT DISTINCT s.student_id
                    FROM assignment_submissions s
                    JOIN assignments a ON s.assignment_id = a.id
                    WHERE a.class_id = :class_id
                    AND s.grade_percentage < 70
                    AND s.submitted_at >= :recent_date
                """)
                
                result = await self.session.execute(
                    grade_drop_query,
                    {
                        "class_id": str(class_obj.id),
                        "recent_date": datetime.utcnow() - timedelta(days=7)
                    }
                )
                
                student_ids.extend([UUID(row.student_id) for row in result])
            
            elif trigger_type == "assignment_missing":
                # 查找有未提交作业的学生
                missing_query = text("""
                    SELECT DISTINCT cs.student_id
                    FROM class_students cs
                    JOIN assignments a ON cs.class_id = a.class_id
                    LEFT JOIN assignment_submissions s ON (a.id = s.assignment_id AND cs.student_id = s.student_id)
                    WHERE cs.class_id = :class_id
                    AND a.due_date < :now
                    AND s.id IS NULL
                    AND a.status = 'published'
                """)
                
                result = await self.session.execute(
                    missing_query,
                    {
                        "class_id": str(class_obj.id),
                        "now": datetime.utcnow()
                    }
                )
                
                student_ids.extend([UUID(row.student_id) for row in result])
        
        return list(set(student_ids))  # 去重
    
    # 家长满意度调查
    async def create_parent_satisfaction_survey(
        self,
        teacher_id: UUID,
        class_id: UUID,
        survey_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """创建家长满意度调查"""
        
        # 验证权限
        class_obj = await self.session.get(Class, class_id)
        if not class_obj or class_obj.teacher_id != teacher_id:
            raise ValueError("无权限访问该班级")
        
        # 获取班级所有学生的家长
        parents_query = text("""
            SELECT DISTINCT pp.id as parent_id, u.real_name as parent_name
            FROM parent_profiles pp
            JOIN parent_children pc ON pp.id = pc.parent_id
            JOIN class_students cs ON pc.child_id = cs.student_id
            JOIN users u ON pp.user_id = u.id
            WHERE cs.class_id = :class_id
            AND cs.is_active = true
        """)
        
        parents_result = await self.session.execute(
            parents_query,
            {"class_id": str(class_id)}
        )
        
        # 向每位家长发送调查通知
        survey_notifications = []
        for parent in parents_result:
            notification = await self.parent_service.create_parent_notification(
                parent_id=UUID(parent.parent_id),
                title=f"教学满意度调查 - {class_obj.name}",
                message=f"亲爱的家长，请您花费几分钟时间参与我们的教学满意度调查，您的反馈对我们很重要。调查链接：{survey_data.get('survey_url', '#')}",
                notification_type=ParentNotificationType.SCHOOL_EVENT,
                priority="normal"
            )
            
            survey_notifications.append({
                "parent_id": parent.parent_id,
                "parent_name": parent.parent_name,
                "notification_id": notification["id"]
            })
        
        return {
            "survey_id": survey_data.get("survey_id"),
            "class_id": str(class_id),
            "total_parents_notified": len(survey_notifications),
            "notifications": survey_notifications,
            "created_at": datetime.utcnow().isoformat()
        }