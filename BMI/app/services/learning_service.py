"""
学习进度跟踪服务
Learning Progress Tracking Service
"""

from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID
from datetime import datetime, date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.learning_repository import (
    LearningSessionRepository, ProgressRecordRepository,
    AssessmentRepository, LearningGoalRepository
)
from app.repositories.user_repository import UserRepository
from app.models.learning import SessionStatus, PerformanceLevel
from app.models.user import User


class LearningProgressService:
    """学习进度跟踪服务"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.learning_session_repo = LearningSessionRepository(session)
        self.progress_repo = ProgressRecordRepository(session)
        self.assessment_repo = AssessmentRepository(session)
        self.goal_repo = LearningGoalRepository(session)
        self.user_repo = UserRepository(session)
    
    async def start_learning_session(
        self,
        user_id: UUID,
        course_id: UUID,
        lesson_id: Optional[UUID] = None,
        session_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """开始学习会话"""
        
        session = await self.learning_session_repo.start_session(
            user_id=user_id,
            course_id=course_id,
            lesson_id=lesson_id,
            session_name=session_name
        )
        
        return {
            "session_id": session.id,
            "status": session.status,
            "start_time": session.start_time,
            "course_id": session.course_id,
            "lesson_id": session.lesson_id
        }
    
    async def update_session_progress(
        self,
        session_id: UUID,
        progress_percentage: float,
        current_position: Optional[Dict[str, Any]] = None,
        completed_items: Optional[List[str]] = None,
        interaction_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """更新学习会话进度"""
        
        session = await self.learning_session_repo.update_session_progress(
            session_id=session_id,
            progress_percentage=progress_percentage,
            current_position=current_position,
            completed_items=completed_items
        )
        
        if not session:
            raise ValueError("学习会话不存在")
        
        # 如果有交互数据，同时更新
        if interaction_data:
            await self.learning_session_repo.update(session_id, {
                "interaction_data": interaction_data
            })
        
        # 检查是否需要更新学习目标进度
        await self._update_related_goals(session.user_id, progress_percentage)
        
        return {
            "session_id": session.id,
            "progress_percentage": session.progress_percentage,
            "status": session.status,
            "completed_items": session.completed_items
        }
    
    async def pause_session(self, session_id: UUID) -> Dict[str, Any]:
        """暂停学习会话"""
        
        session = await self.learning_session_repo.pause_session(session_id)
        if not session:
            raise ValueError("学习会话不存在")
        
        return {
            "session_id": session.id,
            "status": session.status,
            "duration_seconds": session.duration_seconds
        }
    
    async def resume_session(self, session_id: UUID) -> Dict[str, Any]:
        """恢复学习会话"""
        
        session = await self.learning_session_repo.resume_session(session_id)
        if not session:
            raise ValueError("学习会话不存在")
        
        return {
            "session_id": session.id,
            "status": session.status
        }
    
    async def end_session(
        self,
        session_id: UUID,
        performance_score: Optional[float] = None,
        notes: Optional[str] = None,
        final_analytics: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """结束学习会话"""
        
        session = await self.learning_session_repo.end_session(
            session_id=session_id,
            performance_score=performance_score,
            notes=notes
        )
        
        if not session:
            raise ValueError("学习会话不存在")
        
        # 保存最终分析数据
        if final_analytics:
            await self.learning_session_repo.update(session_id, {
                "learning_analytics": final_analytics
            })
        
        # 更新相关学习目标
        if session.duration_seconds:
            await self._update_study_time_goals(session.user_id, session.duration_seconds)
        
        return {
            "session_id": session.id,
            "status": session.status,
            "duration_seconds": session.duration_seconds,
            "performance_score": session.performance_score,
            "performance_level": session.performance_level,
            "progress_percentage": session.progress_percentage
        }
    
    async def record_progress(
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
    ) -> Dict[str, Any]:
        """记录学习进度"""
        
        record = await self.progress_repo.create_progress_record(
            user_id=user_id,
            action_type=action_type,
            progress_value=progress_value,
            learning_session_id=learning_session_id,
            content_item_id=content_item_id,
            knowledge_point_id=knowledge_point_id,
            score=score,
            accuracy_rate=accuracy_rate,
            time_spent_seconds=time_spent_seconds,
            context_data=context_data
        )
        
        return {
            "record_id": record.id,
            "action_type": record.action_type,
            "progress_value": record.progress_value,
            "completion_status": record.completion_status,
            "score": record.score
        }
    
    async def get_user_dashboard(self, user_id: UUID) -> Dict[str, Any]:
        """获取用户学习仪表板数据"""
        
        # 获取基础统计
        stats = await self.learning_session_repo.get_learning_stats(user_id, days=30)
        
        # 获取活跃会话
        active_session = await self.learning_session_repo.get_active_session(user_id)
        
        # 获取活跃目标
        active_goals = await self.goal_repo.get_active_goals(user_id)
        
        # 获取最近的学习会话
        recent_sessions = await self.learning_session_repo.get_user_sessions(
            user_id=user_id,
            status=SessionStatus.COMPLETED,
            limit=5
        )
        
        # 获取最近的评估
        recent_assessments = await self.assessment_repo.get_user_assessments(
            user_id=user_id,
            limit=5
        )
        
        # 计算学习连续天数
        study_streak = await self._calculate_study_streak(user_id)
        
        # 生成成就数据
        achievements = await self._generate_achievements(user_id, stats)
        
        return {
            "statistics": stats,
            "active_session": {
                "id": active_session.id if active_session else None,
                "status": active_session.status if active_session else None,
                "progress_percentage": active_session.progress_percentage if active_session else 0,
                "start_time": active_session.start_time if active_session else None
            } if active_session else None,
            "active_goals": [
                {
                    "id": goal.id,
                    "title": goal.title,
                    "progress": goal.current_value / goal.target_value * 100,
                    "target_date": goal.target_date,
                    "days_left": self._calculate_days_left(goal.target_date)
                }
                for goal in active_goals
            ],
            "recent_sessions": [
                {
                    "id": session.id,
                    "session_name": session.session_name,
                    "duration_minutes": session.duration_seconds // 60,
                    "performance_score": session.performance_score,
                    "performance_level": session.performance_level,
                    "created_at": session.created_at
                }
                for session in recent_sessions
            ],
            "recent_assessments": [
                {
                    "id": assessment.id,
                    "title": assessment.title,
                    "score": assessment.score,
                    "percentage_score": assessment.percentage_score,
                    "is_passed": assessment.is_passed,
                    "created_at": assessment.created_at
                }
                for assessment in recent_assessments
            ],
            "study_streak": study_streak,
            "achievements": achievements
        }
    
    async def get_progress_analytics(
        self,
        user_id: UUID,
        days: int = 30
    ) -> Dict[str, Any]:
        """获取学习进度分析"""
        
        # 基础统计
        stats = await self.learning_session_repo.get_learning_stats(user_id, days)
        
        # 获取时间范围内的学习会话
        cutoff_date = datetime.now() - timedelta(days=days)
        sessions = await self.learning_session_repo.get_user_sessions(
            user_id=user_id,
            skip=0,
            limit=1000  # 获取所有会话用于分析
        )
        
        # 按日期分组统计
        daily_stats = self._analyze_daily_progress(sessions, days)
        
        # 学习习惯分析
        study_patterns = self._analyze_study_patterns(sessions)
        
        # 表现趋势分析
        performance_trend = self._analyze_performance_trend(sessions)
        
        # 知识点掌握分析
        knowledge_mastery = await self._analyze_knowledge_mastery(user_id)
        
        return {
            "overview": stats,
            "daily_progress": daily_stats,
            "study_patterns": study_patterns,
            "performance_trend": performance_trend,
            "knowledge_mastery": knowledge_mastery,
            "insights": self._generate_learning_insights(stats, study_patterns, performance_trend)
        }
    
    async def create_learning_goal(
        self,
        user_id: UUID,
        title: str,
        description: Optional[str],
        goal_type: str,
        target_value: float,
        unit: Optional[str],
        target_date: str,
        configuration: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """创建学习目标"""
        
        goal = await self.goal_repo.create_goal(
            user_id=user_id,
            title=title,
            description=description,
            goal_type=goal_type,
            target_value=target_value,
            unit=unit,
            target_date=target_date,
            configuration=configuration
        )
        
        return {
            "id": goal.id,
            "title": goal.title,
            "goal_type": goal.goal_type,
            "target_value": goal.target_value,
            "current_value": goal.current_value,
            "target_date": goal.target_date,
            "progress_percentage": goal.current_value / goal.target_value * 100
        }
    
    async def update_goal_progress(
        self,
        goal_id: UUID,
        current_value: float
    ) -> Dict[str, Any]:
        """更新目标进度"""
        
        goal = await self.goal_repo.update_goal_progress(goal_id, current_value)
        if not goal:
            raise ValueError("学习目标不存在")
        
        return {
            "id": goal.id,
            "current_value": goal.current_value,
            "target_value": goal.target_value,
            "is_achieved": goal.is_achieved,
            "achieved_date": goal.achieved_date,
            "progress_percentage": goal.current_value / goal.target_value * 100
        }
    
    # 私有辅助方法
    
    async def _update_related_goals(self, user_id: UUID, progress_value: float) -> None:
        """更新相关的学习目标"""
        
        # 获取进度相关的目标
        progress_goals = await self.goal_repo.get_user_goals(
            user_id=user_id,
            goal_type="course_completion",
            is_achieved=False
        )
        
        # 更新目标进度（这里简化处理，实际应根据具体逻辑）
        for goal in progress_goals:
            if progress_value >= 100.0:
                new_value = min(goal.current_value + 1, goal.target_value)
                await self.goal_repo.update_goal_progress(goal.id, new_value)
    
    async def _update_study_time_goals(self, user_id: UUID, duration_seconds: int) -> None:
        """更新学习时长目标"""
        
        # 获取学习时长相关的目标
        time_goals = await self.goal_repo.get_user_goals(
            user_id=user_id,
            goal_type="study_time",
            is_achieved=False
        )
        
        study_hours = duration_seconds / 3600
        
        for goal in time_goals:
            new_value = min(goal.current_value + study_hours, goal.target_value)
            await self.goal_repo.update_goal_progress(goal.id, new_value)
    
    async def _calculate_study_streak(self, user_id: UUID) -> int:
        """计算学习连续天数"""
        
        sessions = await self.learning_session_repo.get_user_sessions(
            user_id=user_id,
            status=SessionStatus.COMPLETED,
            limit=365  # 最多查看一年的数据
        )
        
        if not sessions:
            return 0
        
        # 按日期分组
        study_dates = set()
        for session in sessions:
            session_date = datetime.fromisoformat(session.created_at).date()
            study_dates.add(session_date)
        
        # 计算连续天数
        streak = 0
        current_date = date.today()
        
        while current_date in study_dates:
            streak += 1
            current_date -= timedelta(days=1)
        
        return streak
    
    def _calculate_days_left(self, target_date: str) -> int:
        """计算距离目标日期的天数"""
        target = date.fromisoformat(target_date)
        today = date.today()
        return (target - today).days
    
    async def _generate_achievements(self, user_id: UUID, stats: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成成就数据"""
        
        achievements = []
        
        # 学习时长成就
        total_hours = stats.get("total_study_hours", 0)
        if total_hours >= 100:
            achievements.append({
                "type": "study_time",
                "title": "学习达人",
                "description": f"累计学习{total_hours:.1f}小时",
                "badge": "🎓",
                "unlocked": True
            })
        
        # 连续学习成就
        streak = await self._calculate_study_streak(user_id)
        if streak >= 7:
            achievements.append({
                "type": "consistency",
                "title": "坚持不懈",
                "description": f"连续学习{streak}天",
                "badge": "🔥",
                "unlocked": True
            })
        
        # 完成率成就
        completion_rate = stats.get("completion_rate", 0)
        if completion_rate >= 0.9:
            achievements.append({
                "type": "completion",
                "title": "完美主义者",
                "description": f"会话完成率{completion_rate*100:.1f}%",
                "badge": "⭐",
                "unlocked": True
            })
        
        return achievements
    
    def _analyze_daily_progress(self, sessions: List, days: int) -> Dict[str, Any]:
        """分析每日学习进度"""
        
        daily_data = {}
        
        for session in sessions:
            session_date = datetime.fromisoformat(session.created_at).date()
            date_str = session_date.isoformat()
            
            if date_str not in daily_data:
                daily_data[date_str] = {
                    "sessions": 0,
                    "total_duration": 0,
                    "total_progress": 0.0,
                    "average_score": 0.0,
                    "scores": []
                }
            
            daily_data[date_str]["sessions"] += 1
            daily_data[date_str]["total_duration"] += session.duration_seconds or 0
            daily_data[date_str]["total_progress"] += session.progress_percentage or 0
            
            if session.performance_score:
                daily_data[date_str]["scores"].append(session.performance_score)
        
        # 计算平均分
        for date_str, data in daily_data.items():
            if data["scores"]:
                data["average_score"] = sum(data["scores"]) / len(data["scores"])
            data["average_progress"] = data["total_progress"] / data["sessions"]
            data["total_hours"] = data["total_duration"] / 3600
        
        return daily_data
    
    def _analyze_study_patterns(self, sessions: List) -> Dict[str, Any]:
        """分析学习习惯"""
        
        if not sessions:
            return {"most_active_hour": None, "average_session_duration": 0}
        
        # 分析最活跃的学习时间
        hour_counts = {}
        durations = []
        
        for session in sessions:
            if session.start_time:
                hour = datetime.fromisoformat(session.start_time).hour
                hour_counts[hour] = hour_counts.get(hour, 0) + 1
            
            if session.duration_seconds:
                durations.append(session.duration_seconds)
        
        most_active_hour = max(hour_counts.keys(), key=hour_counts.get) if hour_counts else None
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        return {
            "most_active_hour": most_active_hour,
            "average_session_duration": avg_duration,
            "hour_distribution": hour_counts
        }
    
    def _analyze_performance_trend(self, sessions: List) -> Dict[str, Any]:
        """分析表现趋势"""
        
        scores = []
        completion_rates = []
        
        for session in sessions:
            if session.performance_score:
                scores.append(session.performance_score)
            if session.progress_percentage:
                completion_rates.append(session.progress_percentage)
        
        if not scores:
            return {"trend": "stable", "average_score": 0, "improvement": 0}
        
        # 简单的趋势计算（比较前半部分和后半部分的平均值）
        mid_point = len(scores) // 2
        if mid_point > 0:
            early_avg = sum(scores[:mid_point]) / mid_point
            later_avg = sum(scores[mid_point:]) / (len(scores) - mid_point)
            improvement = later_avg - early_avg
        else:
            improvement = 0
        
        trend = "improving" if improvement > 5 else "declining" if improvement < -5 else "stable"
        
        return {
            "trend": trend,
            "average_score": sum(scores) / len(scores),
            "improvement": improvement,
            "latest_scores": scores[-10:]  # 最近10次的分数
        }
    
    async def _analyze_knowledge_mastery(self, user_id: UUID) -> Dict[str, Any]:
        """分析知识点掌握情况"""
        
        # 获取进度记录
        records = await self.progress_repo.get_user_progress(
            user_id=user_id,
            limit=500
        )
        
        knowledge_progress = {}
        
        for record in records:
            if record.knowledge_point_id:
                kp_id = str(record.knowledge_point_id)
                if kp_id not in knowledge_progress:
                    knowledge_progress[kp_id] = {
                        "max_progress": 0,
                        "attempts": 0,
                        "average_score": 0,
                        "scores": []
                    }
                
                knowledge_progress[kp_id]["max_progress"] = max(
                    knowledge_progress[kp_id]["max_progress"],
                    record.progress_value
                )
                knowledge_progress[kp_id]["attempts"] += 1
                
                if record.score:
                    knowledge_progress[kp_id]["scores"].append(record.score)
        
        # 计算平均分
        for kp_id, data in knowledge_progress.items():
            if data["scores"]:
                data["average_score"] = sum(data["scores"]) / len(data["scores"])
        
        return knowledge_progress
    
    def _generate_learning_insights(
        self,
        stats: Dict[str, Any],
        patterns: Dict[str, Any],
        performance: Dict[str, Any]
    ) -> List[str]:
        """生成学习洞察"""
        
        insights = []
        
        # 学习时长洞察
        avg_hours = stats.get("total_study_hours", 0) / stats.get("period_days", 30)
        if avg_hours < 0.5:
            insights.append("建议增加每日学习时间，保持稳定的学习节奏")
        elif avg_hours > 3:
            insights.append("学习时间充足，注意劳逸结合，保持学习效率")
        
        # 表现趋势洞察
        trend = performance.get("trend", "stable")
        if trend == "improving":
            insights.append("学习表现持续改善，继续保持良好的学习状态")
        elif trend == "declining":
            insights.append("最近表现有所下降，建议调整学习方法或减少学习强度")
        
        # 完成率洞察
        completion_rate = stats.get("completion_rate", 0)
        if completion_rate < 0.7:
            insights.append("会话完成率偏低，建议合理安排学习计划，避免半途而废")
        
        # 学习习惯洞察
        most_active_hour = patterns.get("most_active_hour")
        if most_active_hour:
            if 6 <= most_active_hour <= 8:
                insights.append("您是早起学习型，这是很好的学习习惯")
            elif 20 <= most_active_hour <= 22:
                insights.append("您习惯晚间学习，注意保证充足的睡眠")
        
        return insights