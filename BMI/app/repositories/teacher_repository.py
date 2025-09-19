"""
教师管理仓库
Teacher Management Repositories
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy import select, func, and_, or_, desc, asc, update
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.teacher import (
    Class, ClassStudent, Assignment, AssignmentSubmission,
    TeacherProfile, TeacherNotification,
    ClassStatus, AssignmentType, AssignmentStatus, SubmissionStatus
)


class ClassRepository(BaseRepository[Class]):
    """班级仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Class, session)
    
    async def create_class(
        self,
        teacher_id: UUID,
        name: str,
        subject: str,
        grade_level: str,
        class_code: Optional[str] = None,
        description: Optional[str] = None,
        max_students: int = 50,
        settings: Optional[Dict[str, Any]] = None
    ) -> Class:
        """创建班级"""
        
        import random
        import string
        
        # 如果没有提供班级代码，生成一个
        if not class_code:
            class_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        class_data = {
            "teacher_id": teacher_id,
            "name": name,
            "subject": subject,
            "grade_level": grade_level,
            "class_code": class_code,
            "description": description,
            "max_students": max_students,
            "status": ClassStatus.ACTIVE,
            "settings": settings or {}
        }
        
        return await self.create(class_data)
    
    async def get_teacher_classes(
        self,
        teacher_id: UUID,
        status: Optional[ClassStatus] = None,
        include_students: bool = False
    ) -> List[Class]:
        """获取教师的班级列表"""
        
        query = select(self.model).where(self.model.teacher_id == teacher_id)
        
        if status:
            query = query.where(self.model.status == status)
        
        if include_students:
            query = query.options(selectinload(self.model.students))
        
        query = query.order_by(desc(self.model.created_at))
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_class_by_code(self, class_code: str) -> Optional[Class]:
        """根据班级代码获取班级"""
        
        query = select(self.model).where(self.model.class_code == class_code)
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def add_student_to_class(
        self,
        class_id: UUID,
        student_id: UUID,
        role: str = "student",
        notes: Optional[str] = None
    ) -> bool:
        """添加学生到班级"""
        
        # 检查班级是否存在且未满
        class_obj = await self.get_by_id(class_id)
        if not class_obj:
            return False
        
        # 检查当前学生数量
        student_count_query = select(func.count(ClassStudent.id)).where(
            and_(
                ClassStudent.class_id == class_id,
                ClassStudent.is_active == True
            )
        )
        student_count_result = await self.session.execute(student_count_query)
        current_count = student_count_result.scalar() or 0
        
        if current_count >= class_obj.max_students:
            return False
        
        # 检查学生是否已经在班级中
        existing_query = select(ClassStudent).where(
            and_(
                ClassStudent.class_id == class_id,
                ClassStudent.student_id == student_id,
                ClassStudent.is_active == True
            )
        )
        existing_result = await self.session.execute(existing_query)
        
        if existing_result.scalars().first():
            return False  # 学生已在班级中
        
        # 添加学生到班级
        class_student = ClassStudent(
            class_id=class_id,
            student_id=student_id,
            role=role,
            notes=notes,
            joined_at=datetime.utcnow()
        )
        
        self.session.add(class_student)
        await self.session.commit()
        return True
    
    async def remove_student_from_class(
        self,
        class_id: UUID,
        student_id: UUID
    ) -> bool:
        """从班级移除学生"""
        
        query = update(ClassStudent).where(
            and_(
                ClassStudent.class_id == class_id,
                ClassStudent.student_id == student_id
            )
        ).values(is_active=False)
        
        result = await self.session.execute(query)
        await self.session.commit()
        
        return result.rowcount > 0
    
    async def get_class_students(
        self,
        class_id: UUID,
        include_inactive: bool = False
    ) -> List[ClassStudent]:
        """获取班级学生列表"""
        
        query = select(ClassStudent).where(ClassStudent.class_id == class_id)
        
        if not include_inactive:
            query = query.where(ClassStudent.is_active == True)
        
        query = query.order_by(ClassStudent.joined_at)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_student_classes(self, student_id: UUID) -> List[Class]:
        """获取学生所在的班级列表"""
        
        query = select(Class).join(ClassStudent).where(
            and_(
                ClassStudent.student_id == student_id,
                ClassStudent.is_active == True,
                Class.status == ClassStatus.ACTIVE
            )
        ).order_by(desc(Class.created_at))
        
        result = await self.session.execute(query)
        return result.scalars().all()


class AssignmentRepository(BaseRepository[Assignment]):
    """作业仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Assignment, session)
    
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
        instructions: Optional[str] = None
    ) -> Assignment:
        """创建作业"""
        
        assignment_data = {
            "teacher_id": teacher_id,
            "class_id": class_id,
            "title": title,
            "description": description,
            "assignment_type": assignment_type,
            "due_date": due_date,
            "total_points": total_points,
            "content": content or {},
            "instructions": instructions,
            "status": AssignmentStatus.DRAFT
        }
        
        return await self.create(assignment_data)
    
    async def publish_assignment(self, assignment_id: UUID) -> bool:
        """发布作业"""
        
        update_data = {
            "status": AssignmentStatus.PUBLISHED,
            "published_at": datetime.utcnow()
        }
        
        return await self.update(assignment_id, update_data) is not None
    
    async def get_class_assignments(
        self,
        class_id: UUID,
        status: Optional[AssignmentStatus] = None,
        assignment_type: Optional[AssignmentType] = None,
        include_submissions: bool = False
    ) -> List[Assignment]:
        """获取班级作业列表"""
        
        query = select(self.model).where(self.model.class_id == class_id)
        
        if status:
            query = query.where(self.model.status == status)
        
        if assignment_type:
            query = query.where(self.model.assignment_type == assignment_type)
        
        if include_submissions:
            query = query.options(selectinload(self.model.submissions))
        
        query = query.order_by(desc(self.model.created_at))
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_teacher_assignments(
        self,
        teacher_id: UUID,
        status: Optional[AssignmentStatus] = None,
        days: int = 30
    ) -> List[Assignment]:
        """获取教师的作业列表"""
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        query = select(self.model).where(
            and_(
                self.model.teacher_id == teacher_id,
                self.model.created_at >= cutoff_date
            )
        )
        
        if status:
            query = query.where(self.model.status == status)
        
        query = query.order_by(desc(self.model.created_at))
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_student_assignments(
        self,
        student_id: UUID,
        status: Optional[AssignmentStatus] = None,
        include_submissions: bool = False
    ) -> List[Assignment]:
        """获取学生的作业列表"""
        
        # 先获取学生所在的班级
        class_query = select(ClassStudent.class_id).where(
            and_(
                ClassStudent.student_id == student_id,
                ClassStudent.is_active == True
            )
        )
        class_result = await self.session.execute(class_query)
        class_ids = [row[0] for row in class_result.all()]
        
        if not class_ids:
            return []
        
        query = select(self.model).where(
            and_(
                self.model.class_id.in_(class_ids),
                self.model.status == AssignmentStatus.PUBLISHED
            )
        )
        
        if include_submissions:
            query = query.options(selectinload(self.model.submissions))
        
        query = query.order_by(desc(self.model.due_date))
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def update_submission_counts(self, assignment_id: UUID) -> None:
        """更新作业提交统计"""
        
        # 统计提交数量
        submission_count_query = select(func.count(AssignmentSubmission.id)).where(
            AssignmentSubmission.assignment_id == assignment_id
        )
        submission_count_result = await self.session.execute(submission_count_query)
        submission_count = submission_count_result.scalar() or 0
        
        # 统计已评分数量
        graded_count_query = select(func.count(AssignmentSubmission.id)).where(
            and_(
                AssignmentSubmission.assignment_id == assignment_id,
                AssignmentSubmission.status == SubmissionStatus.GRADED
            )
        )
        graded_count_result = await self.session.execute(graded_count_query)
        graded_count = graded_count_result.scalar() or 0
        
        # 更新作业统计
        await self.update(assignment_id, {
            "submission_count": submission_count,
            "graded_count": graded_count
        })


class AssignmentSubmissionRepository(BaseRepository[AssignmentSubmission]):
    """作业提交仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(AssignmentSubmission, session)
    
    async def submit_assignment(
        self,
        assignment_id: UUID,
        student_id: UUID,
        content: Optional[Dict[str, Any]] = None,
        attachments: Optional[Dict[str, Any]] = None,
        submission_text: Optional[str] = None
    ) -> AssignmentSubmission:
        """提交作业"""
        
        # 检查作业是否过期
        assignment_query = select(Assignment).where(Assignment.id == assignment_id)
        assignment_result = await self.session.execute(assignment_query)
        assignment = assignment_result.scalars().first()
        
        is_late = False
        if assignment and assignment.due_date:
            is_late = datetime.utcnow() > assignment.due_date
        
        # 检查是否已有提交
        existing_query = select(self.model).where(
            and_(
                self.model.assignment_id == assignment_id,
                self.model.student_id == student_id
            )
        ).order_by(desc(self.model.attempt_number))
        
        existing_result = await self.session.execute(existing_query)
        existing_submission = existing_result.scalars().first()
        
        attempt_number = 1
        parent_submission_id = None
        
        if existing_submission:
            attempt_number = existing_submission.attempt_number + 1
            parent_submission_id = existing_submission.id
        
        submission_data = {
            "assignment_id": assignment_id,
            "student_id": student_id,
            "content": content or {},
            "attachments": attachments or {},
            "submission_text": submission_text,
            "is_late": is_late,
            "attempt_number": attempt_number,
            "parent_submission_id": parent_submission_id,
            "status": SubmissionStatus.LATE if is_late else SubmissionStatus.SUBMITTED
        }
        
        submission = await self.create(submission_data)
        
        # 更新作业统计
        assignment_repo = AssignmentRepository(self.session)
        await assignment_repo.update_submission_counts(assignment_id)
        
        return submission
    
    async def grade_submission(
        self,
        submission_id: UUID,
        grader_id: UUID,
        score: int,
        feedback: Optional[str] = None,
        grading_details: Optional[Dict[str, Any]] = None
    ) -> bool:
        """评分作业提交"""
        
        submission = await self.get_by_id(submission_id)
        if not submission:
            return False
        
        # 计算成绩百分比
        assignment_query = select(Assignment.total_points).where(
            Assignment.id == submission.assignment_id
        )
        assignment_result = await self.session.execute(assignment_query)
        total_points = assignment_result.scalar() or 100
        
        grade_percentage = int((score / total_points) * 100)
        
        # 如果是逾期提交且有扣分设置
        if submission.is_late:
            assignment_query = select(Assignment.late_penalty_percent).where(
                Assignment.id == submission.assignment_id
            )
            penalty_result = await self.session.execute(assignment_query)
            penalty_percent = penalty_result.scalar() or 0
            
            if penalty_percent > 0:
                grade_percentage = max(0, grade_percentage - penalty_percent)
                score = int((grade_percentage / 100) * total_points)
        
        update_data = {
            "score": score,
            "grade_percentage": grade_percentage,
            "feedback": feedback,
            "grading_details": grading_details or {},
            "graded_at": datetime.utcnow(),
            "graded_by": grader_id,
            "status": SubmissionStatus.GRADED
        }
        
        success = await self.update(submission_id, update_data) is not None
        
        if success:
            # 更新作业统计
            assignment_repo = AssignmentRepository(self.session)
            await assignment_repo.update_submission_counts(submission.assignment_id)
        
        return success
    
    async def get_assignment_submissions(
        self,
        assignment_id: UUID,
        status: Optional[SubmissionStatus] = None,
        include_student_info: bool = False
    ) -> List[AssignmentSubmission]:
        """获取作业的所有提交"""
        
        query = select(self.model).where(self.model.assignment_id == assignment_id)
        
        if status:
            query = query.where(self.model.status == status)
        
        if include_student_info:
            query = query.options(selectinload(self.model.student))
        
        query = query.order_by(desc(self.model.submitted_at))
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_student_submission(
        self,
        assignment_id: UUID,
        student_id: UUID,
        latest_only: bool = True
    ) -> Optional[AssignmentSubmission]:
        """获取学生的作业提交"""
        
        query = select(self.model).where(
            and_(
                self.model.assignment_id == assignment_id,
                self.model.student_id == student_id
            )
        )
        
        if latest_only:
            query = query.order_by(desc(self.model.attempt_number)).limit(1)
        
        result = await self.session.execute(query)
        return result.scalars().first()


class TeacherProfileRepository(BaseRepository[TeacherProfile]):
    """教师档案仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(TeacherProfile, session)
    
    async def get_by_user_id(self, user_id: UUID) -> Optional[TeacherProfile]:
        """根据用户ID获取教师档案"""
        
        query = select(self.model).where(self.model.user_id == user_id)
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def create_or_update_profile(
        self,
        user_id: UUID,
        profile_data: Dict[str, Any]
    ) -> TeacherProfile:
        """创建或更新教师档案"""
        
        existing = await self.get_by_user_id(user_id)
        
        if existing:
            updated = await self.update(existing.id, profile_data)
            return updated
        else:
            profile_data["user_id"] = user_id
            return await self.create(profile_data)
    
    async def update_teaching_stats(
        self,
        user_id: UUID,
        total_classes: Optional[int] = None,
        total_students: Optional[int] = None
    ) -> bool:
        """更新教学统计信息"""
        
        profile = await self.get_by_user_id(user_id)
        if not profile:
            return False
        
        update_data = {}
        
        if total_classes is not None:
            update_data["total_classes"] = total_classes
        
        if total_students is not None:
            update_data["total_students"] = total_students
        
        if update_data:
            await self.update(profile.id, update_data)
        
        return True


class TeacherNotificationRepository(BaseRepository[TeacherNotification]):
    """教师通知仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(TeacherNotification, session)
    
    async def create_notification(
        self,
        teacher_id: UUID,
        title: str,
        message: str,
        notification_type: str,
        related_id: Optional[UUID] = None,
        related_type: Optional[str] = None,
        priority: str = "normal"
    ) -> TeacherNotification:
        """创建通知"""
        
        notification_data = {
            "teacher_id": teacher_id,
            "title": title,
            "message": message,
            "notification_type": notification_type,
            "related_id": related_id,
            "related_type": related_type,
            "priority": priority
        }
        
        return await self.create(notification_data)
    
    async def get_teacher_notifications(
        self,
        teacher_id: UUID,
        is_read: Optional[bool] = None,
        notification_type: Optional[str] = None,
        limit: int = 20
    ) -> List[TeacherNotification]:
        """获取教师通知列表"""
        
        query = select(self.model).where(self.model.teacher_id == teacher_id)
        
        if is_read is not None:
            query = query.where(self.model.is_read == is_read)
        
        if notification_type:
            query = query.where(self.model.notification_type == notification_type)
        
        query = query.order_by(desc(self.model.created_at)).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def mark_as_read(self, notification_id: UUID) -> bool:
        """标记通知为已读"""
        
        return await self.update(notification_id, {
            "is_read": True,
            "read_at": datetime.utcnow()
        }) is not None
    
    async def mark_all_as_read(self, teacher_id: UUID) -> int:
        """标记所有通知为已读"""
        
        stmt = update(self.model).where(
            and_(
                self.model.teacher_id == teacher_id,
                self.model.is_read == False
            )
        ).values(
            is_read=True,
            read_at=datetime.utcnow()
        )
        
        result = await self.session.execute(stmt)
        await self.session.commit()
        
        return result.rowcount
    
    async def get_unread_count(self, teacher_id: UUID) -> int:
        """获取未读通知数量"""
        
        query = select(func.count(self.model.id)).where(
            and_(
                self.model.teacher_id == teacher_id,
                self.model.is_read == False
            )
        )
        
        result = await self.session.execute(query)
        return result.scalar() or 0