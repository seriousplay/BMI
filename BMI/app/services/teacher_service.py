"""
教师管理服务
Teacher Management Service
"""

from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.teacher_repository import (
    ClassRepository, AssignmentRepository, AssignmentSubmissionRepository,
    TeacherProfileRepository, TeacherNotificationRepository
)
from app.repositories.user_repository import UserRepository
from app.models.teacher import (
    ClassStatus, AssignmentType, AssignmentStatus, SubmissionStatus
)
from app.models.user import User, UserRole


class TeacherManagementService:
    """教师管理服务"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.class_repo = ClassRepository(session)
        self.assignment_repo = AssignmentRepository(session)
        self.submission_repo = AssignmentSubmissionRepository(session)
        self.teacher_profile_repo = TeacherProfileRepository(session)
        self.notification_repo = TeacherNotificationRepository(session)
        self.user_repo = UserRepository(session)
    
    # 班级管理
    async def create_class(
        self,
        teacher_id: UUID,
        name: str,
        subject: str,
        grade_level: str,
        description: Optional[str] = None,
        max_students: int = 50,
        class_code: Optional[str] = None,
        settings: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """创建班级"""
        
        # 验证教师权限
        teacher = await self.user_repo.get_by_id(teacher_id)
        if not teacher or teacher.role != UserRole.TEACHER:
            raise ValueError("只有教师可以创建班级")
        
        class_obj = await self.class_repo.create_class(
            teacher_id=teacher_id,
            name=name,
            subject=subject,
            grade_level=grade_level,
            description=description,
            max_students=max_students,
            class_code=class_code,
            settings=settings
        )
        
        # 更新教师统计
        await self._update_teacher_stats(teacher_id)
        
        # 发送通知
        await self.notification_repo.create_notification(
            teacher_id=teacher_id,
            title="班级创建成功",
            message=f"您的班级 '{name}' 已创建成功，班级代码：{class_obj.class_code}",
            notification_type="class_created",
            related_id=class_obj.id,
            related_type="class"
        )
        
        return {
            "id": class_obj.id,
            "name": class_obj.name,
            "class_code": class_obj.class_code,
            "subject": class_obj.subject,
            "grade_level": class_obj.grade_level,
            "max_students": class_obj.max_students,
            "status": class_obj.status,
            "created_at": class_obj.created_at
        }
    
    async def get_teacher_classes(
        self,
        teacher_id: UUID,
        status: Optional[ClassStatus] = None,
        include_stats: bool = True
    ) -> List[Dict[str, Any]]:
        """获取教师班级列表"""
        
        classes = await self.class_repo.get_teacher_classes(
            teacher_id=teacher_id,
            status=status,
            include_students=True
        )
        
        result = []
        for class_obj in classes:
            class_data = {
                "id": class_obj.id,
                "name": class_obj.name,
                "class_code": class_obj.class_code,
                "subject": class_obj.subject,
                "grade_level": class_obj.grade_level,
                "description": class_obj.description,
                "max_students": class_obj.max_students,
                "status": class_obj.status,
                "created_at": class_obj.created_at
            }
            
            if include_stats:
                # 统计学生数量
                active_students = sum(1 for s in class_obj.students if s.is_active)
                
                # 统计作业数量
                assignments = await self.assignment_repo.get_class_assignments(
                    class_id=class_obj.id,
                    status=AssignmentStatus.PUBLISHED
                )
                
                class_data["statistics"] = {
                    "student_count": active_students,
                    "assignment_count": len(assignments),
                    "capacity_rate": active_students / class_obj.max_students if class_obj.max_students > 0 else 0
                }
            
            result.append(class_data)
        
        return result
    
    async def join_class_by_code(
        self,
        student_id: UUID,
        class_code: str
    ) -> Dict[str, Any]:
        """学生通过班级代码加入班级"""
        
        # 验证学生身份
        student = await self.user_repo.get_by_id(student_id)
        if not student or student.role != UserRole.STUDENT:
            raise ValueError("只有学生可以加入班级")
        
        # 查找班级
        class_obj = await self.class_repo.get_class_by_code(class_code)
        if not class_obj:
            raise ValueError("班级代码不存在")
        
        if class_obj.status != ClassStatus.ACTIVE:
            raise ValueError("班级已关闭，无法加入")
        
        # 添加学生到班级
        success = await self.class_repo.add_student_to_class(
            class_id=class_obj.id,
            student_id=student_id
        )
        
        if not success:
            raise ValueError("无法加入班级，可能班级已满或您已在班级中")
        
        # 更新教师统计
        await self._update_teacher_stats(class_obj.teacher_id)
        
        # 通知教师
        await self.notification_repo.create_notification(
            teacher_id=class_obj.teacher_id,
            title="新学生加入",
            message=f"学生 {student.username} 加入了班级 {class_obj.name}",
            notification_type="student_joined",
            related_id=class_obj.id,
            related_type="class"
        )
        
        return {
            "class_id": class_obj.id,
            "class_name": class_obj.name,
            "teacher_name": class_obj.teacher.username if class_obj.teacher else "",
            "subject": class_obj.subject,
            "joined_at": datetime.utcnow().isoformat()
        }
    
    async def get_class_students(
        self,
        class_id: UUID,
        teacher_id: UUID
    ) -> List[Dict[str, Any]]:
        """获取班级学生列表（教师权限验证）"""
        
        # 验证教师权限
        class_obj = await self.class_repo.get_by_id(class_id)
        if not class_obj or class_obj.teacher_id != teacher_id:
            raise ValueError("无权限访问此班级")
        
        students = await self.class_repo.get_class_students(class_id)
        
        result = []
        for class_student in students:
            student_info = {
                "student_id": class_student.student_id,
                "username": class_student.student.username if class_student.student else "",
                "real_name": class_student.student.real_name if class_student.student else "",
                "role": class_student.role,
                "joined_at": class_student.joined_at,
                "notes": class_student.notes,
                "is_active": class_student.is_active
            }
            result.append(student_info)
        
        return result
    
    # 作业管理
    async def create_assignment(
        self,
        teacher_id: UUID,
        class_id: UUID,
        title: str,
        assignment_type: AssignmentType,
        description: Optional[str] = None,
        due_date: Optional[datetime] = None,
        total_points: int = 100,
        content: Optional[Dict[str, Any]] = None,
        instructions: Optional[str] = None,
        auto_publish: bool = False
    ) -> Dict[str, Any]:
        """创建作业"""
        
        # 验证教师权限
        class_obj = await self.class_repo.get_by_id(class_id)
        if not class_obj or class_obj.teacher_id != teacher_id:
            raise ValueError("无权限在此班级创建作业")
        
        assignment = await self.assignment_repo.create_assignment(
            teacher_id=teacher_id,
            class_id=class_id,
            title=title,
            assignment_type=assignment_type,
            description=description,
            due_date=due_date,
            total_points=total_points,
            content=content,
            instructions=instructions
        )
        
        # 自动发布
        if auto_publish:
            await self.assignment_repo.publish_assignment(assignment.id)
            
            # 通知班级学生（这里简化处理）
            students = await self.class_repo.get_class_students(class_id)
            for class_student in students:
                if class_student.is_active:
                    await self.notification_repo.create_notification(
                        teacher_id=class_student.student_id,
                        title="新作业发布",
                        message=f"班级 {class_obj.name} 发布了新作业：{title}",
                        notification_type="assignment_published",
                        related_id=assignment.id,
                        related_type="assignment"
                    )
        
        return {
            "id": assignment.id,
            "title": assignment.title,
            "assignment_type": assignment.assignment_type,
            "status": assignment.status,
            "due_date": assignment.due_date,
            "total_points": assignment.total_points,
            "created_at": assignment.created_at
        }
    
    async def publish_assignment(
        self,
        assignment_id: UUID,
        teacher_id: UUID
    ) -> Dict[str, Any]:
        """发布作业"""
        
        # 验证权限
        assignment = await self.assignment_repo.get_by_id(assignment_id)
        if not assignment or assignment.teacher_id != teacher_id:
            raise ValueError("无权限操作此作业")
        
        if assignment.status != AssignmentStatus.DRAFT:
            raise ValueError("只有草稿状态的作业可以发布")
        
        success = await self.assignment_repo.publish_assignment(assignment_id)
        if not success:
            raise ValueError("发布作业失败")
        
        # 通知学生
        class_obj = await self.class_repo.get_by_id(assignment.class_id)
        students = await self.class_repo.get_class_students(assignment.class_id)
        
        for class_student in students:
            if class_student.is_active:
                await self.notification_repo.create_notification(
                    teacher_id=class_student.student_id,
                    title="新作业发布",
                    message=f"班级 {class_obj.name} 发布了新作业：{assignment.title}",
                    notification_type="assignment_published",
                    related_id=assignment.id,
                    related_type="assignment"
                )
        
        return {
            "assignment_id": assignment_id,
            "status": AssignmentStatus.PUBLISHED,
            "published_at": datetime.utcnow().isoformat(),
            "notified_students": len([s for s in students if s.is_active])
        }
    
    async def get_assignment_submissions(
        self,
        assignment_id: UUID,
        teacher_id: UUID,
        status: Optional[SubmissionStatus] = None
    ) -> Dict[str, Any]:
        """获取作业提交情况"""
        
        # 验证权限
        assignment = await self.assignment_repo.get_by_id(assignment_id)
        if not assignment or assignment.teacher_id != teacher_id:
            raise ValueError("无权限查看此作业")
        
        # 获取提交列表
        submissions = await self.submission_repo.get_assignment_submissions(
            assignment_id=assignment_id,
            status=status,
            include_student_info=True
        )
        
        # 获取班级学生总数
        students = await self.class_repo.get_class_students(assignment.class_id)
        total_students = len([s for s in students if s.is_active])
        
        # 统计信息
        stats = {
            "total_students": total_students,
            "submitted_count": len(submissions),
            "graded_count": len([s for s in submissions if s.status == SubmissionStatus.GRADED]),
            "late_count": len([s for s in submissions if s.is_late]),
            "submission_rate": len(submissions) / total_students if total_students > 0 else 0,
            "average_score": None
        }
        
        # 计算平均分
        graded_scores = [s.score for s in submissions if s.score is not None]
        if graded_scores:
            stats["average_score"] = sum(graded_scores) / len(graded_scores)
        
        # 格式化提交列表
        submission_list = []
        for submission in submissions:
            submission_data = {
                "id": submission.id,
                "student_id": submission.student_id,
                "student_name": submission.student.username if submission.student else "",
                "submitted_at": submission.submitted_at,
                "is_late": submission.is_late,
                "status": submission.status,
                "score": submission.score,
                "grade_percentage": submission.grade_percentage,
                "attempt_number": submission.attempt_number,
                "graded_at": submission.graded_at
            }
            submission_list.append(submission_data)
        
        return {
            "assignment": {
                "id": assignment.id,
                "title": assignment.title,
                "due_date": assignment.due_date,
                "total_points": assignment.total_points
            },
            "statistics": stats,
            "submissions": submission_list
        }
    
    async def grade_submission(
        self,
        submission_id: UUID,
        teacher_id: UUID,
        score: int,
        feedback: Optional[str] = None,
        grading_details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """评分作业提交"""
        
        # 获取提交信息
        submission = await self.submission_repo.get_by_id(submission_id)
        if not submission:
            raise ValueError("作业提交不存在")
        
        # 验证权限
        assignment = await self.assignment_repo.get_by_id(submission.assignment_id)
        if not assignment or assignment.teacher_id != teacher_id:
            raise ValueError("无权限评分此作业")
        
        # 验证分数
        if score < 0 or score > assignment.total_points:
            raise ValueError(f"分数必须在0到{assignment.total_points}之间")
        
        # 评分
        success = await self.submission_repo.grade_submission(
            submission_id=submission_id,
            grader_id=teacher_id,
            score=score,
            feedback=feedback,
            grading_details=grading_details
        )
        
        if not success:
            raise ValueError("评分失败")
        
        # 计算成绩百分比
        grade_percentage = int((score / assignment.total_points) * 100)
        
        # 通知学生
        await self.notification_repo.create_notification(
            teacher_id=submission.student_id,
            title="作业已评分",
            message=f"您的作业 '{assignment.title}' 已评分，得分：{score}/{assignment.total_points}",
            notification_type="assignment_graded",
            related_id=submission.id,
            related_type="submission"
        )
        
        return {
            "submission_id": submission_id,
            "score": score,
            "grade_percentage": grade_percentage,
            "graded_at": datetime.utcnow().isoformat(),
            "feedback_provided": feedback is not None
        }
    
    # 学生作业管理
    async def get_student_assignments(
        self,
        student_id: UUID,
        status: Optional[str] = None,
        include_submissions: bool = True
    ) -> List[Dict[str, Any]]:
        """获取学生作业列表"""
        
        assignments = await self.assignment_repo.get_student_assignments(
            student_id=student_id,
            include_submissions=include_submissions
        )
        
        result = []
        for assignment in assignments:
            assignment_data = {
                "id": assignment.id,
                "title": assignment.title,
                "description": assignment.description,
                "assignment_type": assignment.assignment_type,
                "due_date": assignment.due_date,
                "total_points": assignment.total_points,
                "instructions": assignment.instructions,
                "class_name": assignment.class_obj.name if assignment.class_obj else "",
                "teacher_name": assignment.teacher.username if assignment.teacher else "",
                "is_overdue": assignment.due_date and datetime.utcnow() > assignment.due_date
            }
            
            # 添加提交状态
            if include_submissions:
                submission = await self.submission_repo.get_student_submission(
                    assignment_id=assignment.id,
                    student_id=student_id
                )
                
                if submission:
                    assignment_data["submission"] = {
                        "id": submission.id,
                        "submitted_at": submission.submitted_at,
                        "status": submission.status,
                        "score": submission.score,
                        "grade_percentage": submission.grade_percentage,
                        "feedback": submission.feedback,
                        "is_late": submission.is_late,
                        "attempt_number": submission.attempt_number
                    }
                else:
                    assignment_data["submission"] = None
            
            result.append(assignment_data)
        
        return result
    
    async def submit_assignment(
        self,
        assignment_id: UUID,
        student_id: UUID,
        content: Optional[Dict[str, Any]] = None,
        attachments: Optional[Dict[str, Any]] = None,
        submission_text: Optional[str] = None
    ) -> Dict[str, Any]:
        """学生提交作业"""
        
        # 验证作业存在且已发布
        assignment = await self.assignment_repo.get_by_id(assignment_id)
        if not assignment:
            raise ValueError("作业不存在")
        
        if assignment.status != AssignmentStatus.PUBLISHED:
            raise ValueError("作业尚未发布")
        
        # 验证学生在班级中
        students = await self.class_repo.get_class_students(assignment.class_id)
        student_in_class = any(
            s.student_id == student_id and s.is_active 
            for s in students
        )
        
        if not student_in_class:
            raise ValueError("您不在此班级中")
        
        # 提交作业
        submission = await self.submission_repo.submit_assignment(
            assignment_id=assignment_id,
            student_id=student_id,
            content=content,
            attachments=attachments,
            submission_text=submission_text
        )
        
        # 通知教师
        await self.notification_repo.create_notification(
            teacher_id=assignment.teacher_id,
            title="新的作业提交",
            message=f"学生提交了作业 '{assignment.title}'",
            notification_type="assignment_submitted",
            related_id=submission.id,
            related_type="submission"
        )
        
        return {
            "submission_id": submission.id,
            "assignment_id": assignment_id,
            "submitted_at": submission.submitted_at,
            "is_late": submission.is_late,
            "attempt_number": submission.attempt_number,
            "status": submission.status
        }
    
    # 教师统计和分析
    async def get_teacher_dashboard(
        self,
        teacher_id: UUID
    ) -> Dict[str, Any]:
        """获取教师仪表板数据"""
        
        # 基础统计
        classes = await self.class_repo.get_teacher_classes(teacher_id)
        total_classes = len(classes)
        
        # 学生统计
        total_students = 0
        for class_obj in classes:
            students = await self.class_repo.get_class_students(class_obj.id)
            total_students += len([s for s in students if s.is_active])
        
        # 作业统计
        assignments = await self.assignment_repo.get_teacher_assignments(teacher_id)
        total_assignments = len(assignments)
        published_assignments = len([a for a in assignments if a.status == AssignmentStatus.PUBLISHED])
        
        # 待评分统计
        pending_grading = 0
        for assignment in assignments:
            if assignment.status == AssignmentStatus.PUBLISHED:
                pending_grading += assignment.submission_count - assignment.graded_count
        
        # 最近活动
        recent_assignments = assignments[:5]  # 最近5个作业
        
        # 通知统计
        unread_notifications = await self.notification_repo.get_unread_count(teacher_id)
        
        return {
            "statistics": {
                "total_classes": total_classes,
                "total_students": total_students,
                "total_assignments": total_assignments,
                "published_assignments": published_assignments,
                "pending_grading": pending_grading,
                "unread_notifications": unread_notifications
            },
            "recent_assignments": [
                {
                    "id": a.id,
                    "title": a.title,
                    "assignment_type": a.assignment_type,
                    "status": a.status,
                    "due_date": a.due_date,
                    "submission_count": a.submission_count,
                    "graded_count": a.graded_count
                }
                for a in recent_assignments
            ],
            "class_overview": [
                {
                    "id": c.id,
                    "name": c.name,
                    "subject": c.subject,
                    "student_count": len([s for s in await self.class_repo.get_class_students(c.id) if s.is_active])
                }
                for c in classes[:5]  # 最多5个班级
            ]
        }
    
    # 私有辅助方法
    async def _update_teacher_stats(self, teacher_id: UUID) -> None:
        """更新教师统计信息"""
        
        classes = await self.class_repo.get_teacher_classes(teacher_id)
        total_classes = len(classes)
        
        total_students = 0
        for class_obj in classes:
            students = await self.class_repo.get_class_students(class_obj.id)
            total_students += len([s for s in students if s.is_active])
        
        await self.teacher_profile_repo.update_teaching_stats(
            user_id=teacher_id,
            total_classes=total_classes,
            total_students=total_students
        )