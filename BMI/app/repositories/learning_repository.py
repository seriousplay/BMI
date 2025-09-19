"""
学习记录仓库
Learning Record Repositories
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, date, timedelta
from sqlalchemy import select, func, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.learning import (
    LearningSession, ProgressRecord, Assessment, LearningGoal,
    SessionStatus, PerformanceLevel
)


class LearningSessionRepository(BaseRepository[LearningSession]):
    """学习会话仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(LearningSession, session)
    
    async def get_active_session(self, user_id: UUID) -> Optional[LearningSession]:
        """获取用户当前活跃的学习会话"""
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                or_(
                    self.model.status == SessionStatus.STARTED,
                    self.model.status == SessionStatus.IN_PROGRESS,
                    self.model.status == SessionStatus.PAUSED
                )
            )
        ).order_by(desc(self.model.created_at))
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def get_user_sessions(
        self,
        user_id: UUID,
        course_id: Optional[UUID] = None,
        status: Optional[SessionStatus] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[LearningSession]:
        """获取用户学习会话列表"""
        
        query = select(self.model).where(self.model.user_id == user_id)
        
        if course_id:
            query = query.where(self.model.course_id == course_id)
        
        if status:
            query = query.where(self.model.status == status)
        
        query = query.order_by(desc(self.model.created_at)).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def start_session(
        self,
        user_id: UUID,
        course_id: UUID,
        lesson_id: Optional[UUID] = None,
        session_name: Optional[str] = None
    ) -> LearningSession:
        """开始新的学习会话"""
        
        # 先结束任何活跃的会话
        active_session = await self.get_active_session(user_id)
        if active_session:
            await self.end_session(active_session.id)
        
        # 创建新会话
        session_data = {
            "user_id": user_id,
            "course_id": course_id,
            "lesson_id": lesson_id,
            "session_name": session_name or f"学习会话 {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "status": SessionStatus.STARTED,
            "start_time": datetime.now().isoformat(),
            "duration_seconds": 0,
            "pause_duration_seconds": 0,
            "progress_percentage": 0.0
        }
        
        return await self.create(session_data)
    
    async def update_session_progress(
        self,
        session_id: UUID,
        progress_percentage: float,
        current_position: Optional[Dict[str, Any]] = None,
        completed_items: Optional[List[str]] = None
    ) -> Optional[LearningSession]:
        """更新学习会话进度"""
        
        update_data = {
            "progress_percentage": min(progress_percentage, 100.0),
            "status": SessionStatus.IN_PROGRESS
        }
        
        if current_position:
            update_data["current_position"] = current_position
        
        if completed_items:
            update_data["completed_items"] = completed_items
        
        return await self.update(session_id, update_data)
    
    async def pause_session(self, session_id: UUID) -> Optional[LearningSession]:
        """暂停学习会话"""
        
        session = await self.get_by_id(session_id)
        if not session:
            return None
        
        # 计算当前学习时长
        if session.status == SessionStatus.IN_PROGRESS:
            start_time = datetime.fromisoformat(session.start_time)
            current_duration = int((datetime.now() - start_time).total_seconds())
            
            update_data = {
                "status": SessionStatus.PAUSED,
                "duration_seconds": current_duration - session.pause_duration_seconds
            }
            
            return await self.update(session_id, update_data)
        
        return session
    
    async def resume_session(self, session_id: UUID) -> Optional[LearningSession]:
        """恢复学习会话"""
        
        return await self.update(session_id, {"status": SessionStatus.IN_PROGRESS})
    
    async def end_session(
        self,
        session_id: UUID,
        performance_score: Optional[float] = None,
        notes: Optional[str] = None
    ) -> Optional[LearningSession]:
        """结束学习会话"""
        
        session = await self.get_by_id(session_id)
        if not session:
            return None
        
        # 计算总学习时长
        start_time = datetime.fromisoformat(session.start_time)
        total_duration = int((datetime.now() - start_time).total_seconds())
        actual_study_duration = total_duration - session.pause_duration_seconds
        
        update_data = {
            "status": SessionStatus.COMPLETED,
            "end_time": datetime.now().isoformat(),
            "duration_seconds": actual_study_duration
        }
        
        if performance_score is not None:
            update_data["performance_score"] = performance_score
            update_data["performance_level"] = self._calculate_performance_level(performance_score)
        
        if notes:
            update_data["notes"] = notes
        
        return await self.update(session_id, update_data)
    
    def _calculate_performance_level(self, score: float) -> PerformanceLevel:
        """根据分数计算表现水平"""
        if score >= 90:
            return PerformanceLevel.EXCELLENT
        elif score >= 80:
            return PerformanceLevel.GOOD
        elif score >= 70:
            return PerformanceLevel.AVERAGE
        elif score >= 60:
            return PerformanceLevel.BELOW_AVERAGE
        else:
            return PerformanceLevel.POOR
    
    async def get_learning_stats(
        self,
        user_id: UUID,
        days: int = 30
    ) -> Dict[str, Any]:
        """获取用户学习统计数据"""
        
        cutoff_date = datetime.now() - timedelta(days=days)
        cutoff_str = cutoff_date.isoformat()
        
        # 基础统计查询
        base_query = select(func.count(self.model.id)).where(
            and_(
                self.model.user_id == user_id,
                self.model.created_at >= cutoff_str
            )
        )
        
        # 总会话数
        total_result = await self.session.execute(base_query)
        total_sessions = total_result.scalar() or 0
        
        # 完成的会话数
        completed_query = base_query.where(self.model.status == SessionStatus.COMPLETED)
        completed_result = await self.session.execute(completed_query)
        completed_sessions = completed_result.scalar() or 0
        
        # 总学习时长
        duration_query = select(func.sum(self.model.duration_seconds)).where(
            and_(
                self.model.user_id == user_id,
                self.model.created_at >= cutoff_str,
                self.model.status == SessionStatus.COMPLETED
            )
        )
        duration_result = await self.session.execute(duration_query)
        total_duration = duration_result.scalar() or 0
        
        # 平均分数
        score_query = select(func.avg(self.model.performance_score)).where(
            and_(
                self.model.user_id == user_id,
                self.model.created_at >= cutoff_str,
                self.model.performance_score.isnot(None)
            )
        )
        score_result = await self.session.execute(score_query)
        avg_score = score_result.scalar() or 0.0
        
        return {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "completion_rate": completed_sessions / total_sessions if total_sessions > 0 else 0,
            "total_study_hours": total_duration / 3600,  # 转换为小时
            "average_session_duration": total_duration / completed_sessions if completed_sessions > 0 else 0,
            "average_score": float(avg_score),
            "period_days": days
        }


class ProgressRecordRepository(BaseRepository[ProgressRecord]):
    """进度记录仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(ProgressRecord, session)
    
    async def create_progress_record(
        self,
        user_id: UUID,
        action_type: str,
        progress_value: float,
        learning_session_id: Optional[UUID] = None,
        content_item_id: Optional[UUID] = None,
        knowledge_point_id: Optional[UUID] = None,
        score: Optional[float] = None,
        accuracy_rate: Optional[float] = None,
        time_spent_seconds: Optional[int] = None,
        context_data: Optional[Dict[str, Any]] = None
    ) -> ProgressRecord:
        """创建进度记录"""
        
        record_data = {
            "user_id": user_id,
            "learning_session_id": learning_session_id,
            "content_item_id": content_item_id,
            "knowledge_point_id": knowledge_point_id,
            "action_type": action_type,
            "progress_value": progress_value,
            "completion_status": progress_value >= 100.0,
            "score": score,
            "accuracy_rate": accuracy_rate,
            "time_spent_seconds": time_spent_seconds,
            "context_data": context_data or {}
        }
        
        return await self.create(record_data)
    
    async def get_user_progress(
        self,
        user_id: UUID,
        content_item_id: Optional[UUID] = None,
        knowledge_point_id: Optional[UUID] = None,
        action_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[ProgressRecord]:
        """获取用户进度记录"""
        
        query = select(self.model).where(self.model.user_id == user_id)
        
        if content_item_id:
            query = query.where(self.model.content_item_id == content_item_id)
        
        if knowledge_point_id:
            query = query.where(self.model.knowledge_point_id == knowledge_point_id)
        
        if action_type:
            query = query.where(self.model.action_type == action_type)
        
        query = query.order_by(desc(self.model.created_at)).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_completion_progress(
        self,
        user_id: UUID,
        content_item_ids: List[UUID]
    ) -> Dict[UUID, float]:
        """获取内容项完成进度"""
        
        query = select(
            self.model.content_item_id,
            func.max(self.model.progress_value).label('max_progress')
        ).where(
            and_(
                self.model.user_id == user_id,
                self.model.content_item_id.in_(content_item_ids)
            )
        ).group_by(self.model.content_item_id)
        
        result = await self.session.execute(query)
        
        progress_map = {}
        for item_id, max_progress in result:
            progress_map[item_id] = max_progress
        
        # 为没有记录的内容项设置0进度
        for item_id in content_item_ids:
            if item_id not in progress_map:
                progress_map[item_id] = 0.0
        
        return progress_map


class AssessmentRepository(BaseRepository[Assessment]):
    """评估仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Assessment, session)
    
    async def create_assessment(
        self,
        user_id: UUID,
        title: str,
        assessment_type: str,
        total_questions: int,
        course_id: Optional[UUID] = None,
        lesson_id: Optional[UUID] = None,
        time_limit_seconds: Optional[int] = None,
        passing_score: Optional[float] = None
    ) -> Assessment:
        """创建评估"""
        
        assessment_data = {
            "user_id": user_id,
            "course_id": course_id,
            "lesson_id": lesson_id,
            "title": title,
            "assessment_type": assessment_type,
            "total_questions": total_questions,
            "time_limit_seconds": time_limit_seconds,
            "passing_score": passing_score
        }
        
        return await self.create(assessment_data)
    
    async def start_assessment(self, assessment_id: UUID) -> Optional[Assessment]:
        """开始评估"""
        
        return await self.update(assessment_id, {
            "start_time": datetime.now().isoformat()
        })
    
    async def submit_assessment(
        self,
        assessment_id: UUID,
        answers_data: Dict[str, Any],
        score: float,
        percentage_score: float
    ) -> Optional[Assessment]:
        """提交评估"""
        
        assessment = await self.get_by_id(assessment_id)
        if not assessment:
            return None
        
        is_passed = True
        if assessment.passing_score:
            is_passed = percentage_score >= assessment.passing_score
        
        return await self.update(assessment_id, {
            "end_time": datetime.now().isoformat(),
            "answers_data": answers_data,
            "score": score,
            "percentage_score": percentage_score,
            "is_passed": is_passed
        })
    
    async def get_user_assessments(
        self,
        user_id: UUID,
        course_id: Optional[UUID] = None,
        assessment_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Assessment]:
        """获取用户评估记录"""
        
        query = select(self.model).where(self.model.user_id == user_id)
        
        if course_id:
            query = query.where(self.model.course_id == course_id)
        
        if assessment_type:
            query = query.where(self.model.assessment_type == assessment_type)
        
        query = query.order_by(desc(self.model.created_at)).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()


class LearningGoalRepository(BaseRepository[LearningGoal]):
    """学习目标仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(LearningGoal, session)
    
    async def create_goal(
        self,
        user_id: UUID,
        title: str,
        description: Optional[str],
        goal_type: str,
        target_value: float,
        unit: Optional[str],
        target_date: str,
        configuration: Optional[Dict[str, Any]] = None
    ) -> LearningGoal:
        """创建学习目标"""
        
        goal_data = {
            "user_id": user_id,
            "title": title,
            "description": description,
            "goal_type": goal_type,
            "target_value": target_value,
            "current_value": 0.0,
            "unit": unit,
            "start_date": date.today().isoformat(),
            "target_date": target_date,
            "is_achieved": False,
            "configuration": configuration or {}
        }
        
        return await self.create(goal_data)
    
    async def update_goal_progress(
        self,
        goal_id: UUID,
        current_value: float
    ) -> Optional[LearningGoal]:
        """更新目标进度"""
        
        goal = await self.get_by_id(goal_id)
        if not goal:
            return None
        
        update_data = {"current_value": current_value}
        
        # 检查是否达成目标
        if current_value >= goal.target_value and not goal.is_achieved:
            update_data["is_achieved"] = True
            update_data["achieved_date"] = date.today().isoformat()
        
        return await self.update(goal_id, update_data)
    
    async def get_user_goals(
        self,
        user_id: UUID,
        goal_type: Optional[str] = None,
        is_achieved: Optional[bool] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[LearningGoal]:
        """获取用户学习目标"""
        
        query = select(self.model).where(self.model.user_id == user_id)
        
        if goal_type:
            query = query.where(self.model.goal_type == goal_type)
        
        if is_achieved is not None:
            query = query.where(self.model.is_achieved == is_achieved)
        
        query = query.order_by(desc(self.model.created_at)).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_active_goals(self, user_id: UUID) -> List[LearningGoal]:
        """获取用户活跃的学习目标"""
        
        today = date.today().isoformat()
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_achieved == False,
                self.model.target_date >= today
            )
        ).order_by(asc(self.model.target_date))
        
        result = await self.session.execute(query)
        return result.scalars().all()