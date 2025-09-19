"""
家长管理服务
Parent Management Service
"""

from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, or_, desc, func

from app.repositories.user_repository import UserRepository
from app.models.parent import (
    ParentProfile, ParentChild, ParentNotification, ParentTeacherCommunication,
    ParentEngagement, StudentProgressReport, ParentRelationship, 
    CommunicationPreference, ParentNotificationType
)
from app.models.user import User, UserRole
from app.models.teacher import Assignment, AssignmentSubmission
from app.repositories.teacher_repository import AssignmentRepository, AssignmentSubmissionRepository


class ParentManagementService:
    """家长管理服务"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.assignment_repo = AssignmentRepository(session)
        self.submission_repo = AssignmentSubmissionRepository(session)
    
    # 家长档案管理
    async def create_parent_profile(
        self,
        user_id: UUID,
        profile_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """创建家长档案"""
        
        # 验证用户存在且为家长角色
        user = await self.user_repo.get_by_id(user_id)
        if not user or user.role != UserRole.PARENT:
            raise ValueError("用户不存在或非家长角色")
        
        # 检查是否已存在档案
        existing_profile = await self.session.get(ParentProfile, {"user_id": user_id})
        if existing_profile:
            raise ValueError("家长档案已存在")
        
        # 创建档案
        parent_profile = ParentProfile(
            user_id=user_id,
            occupation=profile_data.get('occupation'),
            company=profile_data.get('company'),
            education_level=profile_data.get('education_level'),
            emergency_contact_name=profile_data.get('emergency_contact_name'),
            emergency_contact_phone=profile_data.get('emergency_contact_phone'),
            home_address=profile_data.get('home_address'),
            work_address=profile_data.get('work_address'),
            preferred_communication=profile_data.get('preferred_communication'),
            available_times=profile_data.get('available_times'),
            language_preference=profile_data.get('language_preference', 'zh'),
            family_structure=profile_data.get('family_structure'),
            siblings_info=profile_data.get('siblings_info'),
            educational_goals=profile_data.get('educational_goals'),
            parenting_style=profile_data.get('parenting_style'),
            concerns_and_expectations=profile_data.get('concerns_and_expectations'),
            involvement_level=profile_data.get('involvement_level', 3),
            volunteer_interests=profile_data.get('volunteer_interests')
        )
        
        self.session.add(parent_profile)
        await self.session.commit()
        await self.session.refresh(parent_profile)
        
        return {
            "id": str(parent_profile.id),
            "user_id": str(parent_profile.user_id),
            "created_at": parent_profile.created_at.isoformat(),
            "involvement_level": parent_profile.involvement_level,
            "language_preference": parent_profile.language_preference
        }
    
    async def update_parent_profile(
        self,
        parent_id: UUID,
        update_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """更新家长档案"""
        
        parent_profile = await self.session.get(ParentProfile, parent_id)
        if not parent_profile:
            raise ValueError("家长档案不存在")
        
        # 更新字段
        updateable_fields = [
            'occupation', 'company', 'education_level', 'emergency_contact_name',
            'emergency_contact_phone', 'home_address', 'work_address',
            'preferred_communication', 'available_times', 'language_preference',
            'family_structure', 'siblings_info', 'educational_goals',
            'parenting_style', 'concerns_and_expectations', 'involvement_level',
            'volunteer_interests'
        ]
        
        for field in updateable_fields:
            if field in update_data:
                setattr(parent_profile, field, update_data[field])
        
        await self.session.commit()
        await self.session.refresh(parent_profile)
        
        return {
            "id": str(parent_profile.id),
            "updated_at": parent_profile.updated_at.isoformat(),
            "involvement_level": parent_profile.involvement_level
        }
    
    # 家长-孩子关系管理
    async def add_child_relationship(
        self,
        parent_id: UUID,
        child_id: UUID,
        relationship: ParentRelationship,
        is_primary_contact: bool = False,
        has_pickup_permission: bool = True,
        has_academic_access: bool = True,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """添加家长-孩子关系"""
        
        # 验证家长和孩子存在
        parent_profile = await self.session.get(ParentProfile, parent_id)
        if not parent_profile:
            raise ValueError("家长档案不存在")
        
        child = await self.user_repo.get_by_id(child_id)
        if not child or child.role != UserRole.STUDENT:
            raise ValueError("学生不存在")
        
        # 检查关系是否已存在
        existing = await self.session.execute(
            self.session.query(ParentChild).filter(
                and_(
                    ParentChild.parent_id == parent_id,
                    ParentChild.child_id == child_id
                )
            )
        )
        if existing.first():
            raise ValueError("家长-孩子关系已存在")
        
        # 如果设为主要联系人，取消其他主要联系人
        if is_primary_contact:
            await self.session.execute(
                self.session.query(ParentChild)
                .filter(ParentChild.child_id == child_id)
                .update({"is_primary_contact": False})
            )
        
        # 创建关系
        parent_child = ParentChild(
            parent_id=parent_id,
            child_id=child_id,
            relationship=relationship,
            is_primary_contact=is_primary_contact,
            has_pickup_permission=has_pickup_permission,
            has_academic_access=has_academic_access,
            notes=notes,
            verified_at=datetime.utcnow()
        )
        
        self.session.add(parent_child)
        
        # 更新家长档案统计
        parent_profile.total_children = parent_profile.total_children + 1
        parent_profile.active_children = parent_profile.active_children + 1
        
        await self.session.commit()
        
        return {
            "parent_id": str(parent_id),
            "child_id": str(child_id),
            "relationship": relationship.value,
            "is_primary_contact": is_primary_contact,
            "verified_at": parent_child.verified_at.isoformat()
        }
    
    # 通知管理
    async def create_parent_notification(
        self,
        parent_id: UUID,
        title: str,
        message: str,
        notification_type: ParentNotificationType,
        child_id: Optional[UUID] = None,
        related_id: Optional[UUID] = None,
        related_type: Optional[str] = None,
        priority: str = "normal"
    ) -> Dict[str, Any]:
        """创建家长通知"""
        
        notification = ParentNotification(
            parent_id=parent_id,
            child_id=child_id,
            title=title,
            message=message,
            notification_type=notification_type,
            related_id=related_id,
            related_type=related_type,
            priority=priority
        )
        
        self.session.add(notification)
        await self.session.commit()
        await self.session.refresh(notification)
        
        return {
            "id": str(notification.id),
            "title": notification.title,
            "type": notification.notification_type.value,
            "priority": notification.priority,
            "created_at": notification.created_at.isoformat()
        }
    
    async def get_parent_notifications(
        self,
        parent_id: UUID,
        unread_only: bool = False,
        limit: int = 20,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """获取家长通知列表"""
        
        query = self.session.query(ParentNotification).filter(
            ParentNotification.parent_id == parent_id
        )
        
        if unread_only:
            query = query.filter(ParentNotification.is_read == False)
        
        notifications = await query.order_by(
            desc(ParentNotification.created_at)
        ).limit(limit).offset(offset).all()
        
        return [
            {
                "id": str(n.id),
                "title": n.title,
                "message": n.message,
                "type": n.notification_type.value,
                "child_id": str(n.child_id) if n.child_id else None,
                "is_read": n.is_read,
                "priority": n.priority,
                "created_at": n.created_at.isoformat()
            }
            for n in notifications
        ]
    
    async def mark_notification_read(
        self,
        notification_id: UUID,
        parent_id: UUID
    ) -> bool:
        """标记通知为已读"""
        
        notification = await self.session.get(ParentNotification, notification_id)
        if not notification or notification.parent_id != parent_id:
            return False
        
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        
        await self.session.commit()
        return True
    
    # 学生进度查看
    async def get_child_academic_progress(
        self,
        parent_id: UUID,
        child_id: UUID,
        subject: Optional[str] = None,
        period: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取孩子的学习进度"""
        
        # 验证家长权限
        parent_child = await self.session.execute(
            self.session.query(ParentChild).filter(
                and_(
                    ParentChild.parent_id == parent_id,
                    ParentChild.child_id == child_id,
                    ParentChild.has_academic_access == True
                )
            )
        )
        
        if not parent_child.first():
            raise ValueError("无权限查看该学生信息")
        
        # 获取进度报告
        query = self.session.query(StudentProgressReport).filter(
            StudentProgressReport.student_id == child_id
        )
        
        if subject:
            query = query.filter(StudentProgressReport.subject == subject)
        
        if period:
            query = query.filter(StudentProgressReport.report_period == period)
        
        reports = await query.order_by(
            desc(StudentProgressReport.created_at)
        ).limit(10).all()
        
        # 获取最近的作业情况
        recent_assignments = await self.session.execute(
            self.session.query(AssignmentSubmission)
            .filter(AssignmentSubmission.student_id == child_id)
            .order_by(desc(AssignmentSubmission.submitted_at))
            .limit(5)
        )
        
        return {
            "child_id": str(child_id),
            "reports": [
                {
                    "id": str(r.id),
                    "subject": r.subject,
                    "period": r.report_period,
                    "current_grade": r.current_grade,
                    "grade_trend": r.grade_trend,
                    "class_ranking": r.class_ranking,
                    "attendance_rate": r.attendance_rate,
                    "homework_completion_rate": r.homework_completion_rate,
                    "teacher_comments": r.teacher_comments,
                    "strengths": r.strengths,
                    "areas_for_improvement": r.areas_for_improvement,
                    "created_at": r.created_at.isoformat()
                }
                for r in reports
            ],
            "recent_assignments": [
                {
                    "assignment_title": s.assignment.title if s.assignment else "N/A",
                    "score": s.score,
                    "grade_percentage": s.grade_percentage,
                    "status": s.status.value,
                    "submitted_at": s.submitted_at.isoformat(),
                    "feedback": s.feedback
                }
                for s in recent_assignments
            ]
        }
    
    # 家长-教师沟通
    async def create_teacher_communication(
        self,
        parent_id: UUID,
        teacher_id: UUID,
        child_id: UUID,
        subject: str,
        content: str,
        communication_type: str = "inquiry",
        is_urgent: bool = False,
        requires_response: bool = True,
        attachments: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """创建与教师的沟通"""
        
        # 验证权限
        parent_child = await self.session.execute(
            self.session.query(ParentChild).filter(
                and_(
                    ParentChild.parent_id == parent_id,
                    ParentChild.child_id == child_id
                )
            )
        )
        
        if not parent_child.first():
            raise ValueError("无权限与该学生的教师沟通")
        
        # 创建沟通记录
        communication = ParentTeacherCommunication(
            parent_id=parent_id,
            teacher_id=teacher_id,
            child_id=child_id,
            subject=subject,
            content=content,
            communication_type=communication_type,
            initiated_by="parent",
            is_urgent=is_urgent,
            requires_response=requires_response,
            response_deadline=datetime.utcnow() + timedelta(days=3) if requires_response else None,
            attachments=attachments
        )
        
        self.session.add(communication)
        await self.session.commit()
        await self.session.refresh(communication)
        
        # 通知教师
        # 这里可以调用通知服务发送通知给教师
        
        return {
            "id": str(communication.id),
            "subject": communication.subject,
            "status": communication.status,
            "is_urgent": communication.is_urgent,
            "created_at": communication.created_at.isoformat()
        }
    
    async def get_teacher_communications(
        self,
        parent_id: UUID,
        child_id: Optional[UUID] = None,
        status: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """获取与教师的沟通记录"""
        
        query = self.session.query(ParentTeacherCommunication).filter(
            ParentTeacherCommunication.parent_id == parent_id
        )
        
        if child_id:
            query = query.filter(ParentTeacherCommunication.child_id == child_id)
        
        if status:
            query = query.filter(ParentTeacherCommunication.status == status)
        
        communications = await query.order_by(
            desc(ParentTeacherCommunication.created_at)
        ).limit(limit).offset(offset).all()
        
        return [
            {
                "id": str(c.id),
                "teacher_id": str(c.teacher_id),
                "child_id": str(c.child_id),
                "subject": c.subject,
                "content": c.content,
                "communication_type": c.communication_type,
                "status": c.status,
                "is_urgent": c.is_urgent,
                "created_at": c.created_at.isoformat(),
                "requires_response": c.requires_response,
                "response_deadline": c.response_deadline.isoformat() if c.response_deadline else None
            }
            for c in communications
        ]
    
    # 参与度记录
    async def record_engagement(
        self,
        parent_id: UUID,
        child_id: UUID,
        activity_type: str,
        activity_name: str,
        activity_date: datetime,
        attendance_status: str,
        participation_level: Optional[int] = None,
        feedback: Optional[str] = None,
        duration_minutes: Optional[int] = None,
        satisfaction_rating: Optional[int] = None
    ) -> Dict[str, Any]:
        """记录家长参与活动"""
        
        engagement = ParentEngagement(
            parent_id=parent_id,
            child_id=child_id,
            activity_type=activity_type,
            activity_name=activity_name,
            activity_date=activity_date,
            attendance_status=attendance_status,
            participation_level=participation_level,
            feedback=feedback,
            duration_minutes=duration_minutes,
            satisfaction_rating=satisfaction_rating
        )
        
        self.session.add(engagement)
        await self.session.commit()
        await self.session.refresh(engagement)
        
        # 更新参与度评分
        await self._update_involvement_level(parent_id)
        
        return {
            "id": str(engagement.id),
            "activity_type": engagement.activity_type,
            "activity_name": engagement.activity_name,
            "attendance_status": engagement.attendance_status,
            "participation_level": engagement.participation_level,
            "created_at": engagement.created_at.isoformat()
        }
    
    async def _update_involvement_level(self, parent_id: UUID):
        """更新家长参与度等级"""
        
        # 计算最近3个月的参与情况
        three_months_ago = datetime.utcnow() - timedelta(days=90)
        
        engagement_stats = await self.session.execute(
            self.session.query(
                func.count(ParentEngagement.id).label('total_activities'),
                func.avg(ParentEngagement.participation_level).label('avg_participation'),
                func.avg(ParentEngagement.satisfaction_rating).label('avg_satisfaction')
            )
            .filter(
                and_(
                    ParentEngagement.parent_id == parent_id,
                    ParentEngagement.activity_date >= three_months_ago
                )
            )
        )
        
        stats = engagement_stats.first()
        
        if stats.total_activities > 0:
            # 基于活动数量、参与度和满意度计算综合评分
            activity_score = min(stats.total_activities * 0.5, 2.0)  # 最高2分
            participation_score = (stats.avg_participation or 0) * 0.6  # 最高3分  
            satisfaction_score = (stats.avg_satisfaction or 0) * 0.4  # 最高2分
            
            involvement_level = min(int(activity_score + participation_score + satisfaction_score), 5)
            
            # 更新家长档案
            parent_profile = await self.session.get(ParentProfile, parent_id)
            if parent_profile:
                parent_profile.involvement_level = involvement_level
                await self.session.commit()
    
    # 统计分析
    async def get_parent_dashboard_stats(
        self,
        parent_id: UUID
    ) -> Dict[str, Any]:
        """获取家长仪表板统计信息"""
        
        parent_profile = await self.session.get(ParentProfile, parent_id)
        if not parent_profile:
            raise ValueError("家长档案不存在")
        
        # 获取孩子列表
        children = await self.session.execute(
            self.session.query(ParentChild)
            .filter(ParentChild.parent_id == parent_id)
            .join(User, ParentChild.child_id == User.id)
        )
        
        children_data = []
        for child_rel in children:
            child = child_rel.child
            children_data.append({
                "id": str(child.id),
                "name": child.real_name,
                "relationship": child_rel.relationship.value,
                "is_primary_contact": child_rel.is_primary_contact
            })
        
        # 获取未读通知数
        unread_count = await self.session.execute(
            self.session.query(func.count(ParentNotification.id))
            .filter(
                and_(
                    ParentNotification.parent_id == parent_id,
                    ParentNotification.is_read == False
                )
            )
        )
        
        # 获取最近活动参与情况
        recent_engagements = await self.session.execute(
            self.session.query(ParentEngagement)
            .filter(ParentEngagement.parent_id == parent_id)
            .filter(ParentEngagement.activity_date >= datetime.utcnow() - timedelta(days=30))
            .order_by(desc(ParentEngagement.activity_date))
            .limit(5)
        )
        
        return {
            "parent_info": {
                "id": str(parent_profile.id),
                "total_children": parent_profile.total_children,
                "active_children": parent_profile.active_children,
                "involvement_level": parent_profile.involvement_level,
                "language_preference": parent_profile.language_preference
            },
            "children": children_data,
            "notifications": {
                "unread_count": unread_count.scalar() or 0
            },
            "recent_activities": [
                {
                    "activity_name": e.activity_name,
                    "activity_type": e.activity_type,
                    "activity_date": e.activity_date.isoformat(),
                    "attendance_status": e.attendance_status
                }
                for e in recent_engagements
            ]
        }