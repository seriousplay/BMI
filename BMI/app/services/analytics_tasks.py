"""
分析任务服务
Analytics Background Tasks Service
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from uuid import UUID

from sqlalchemy import func, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from celery import Celery

from app.core.database import get_db_session
from app.models.analytics import (
    UserBehaviorEvent, UserSession, LearningProgress, 
    UserPerformanceMetrics, SystemUsageStatistics, SessionStatus
)
from app.models.user import User, UserRole
from app.services.analytics_service import BehaviorAnalyticsService
from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# 配置Celery
celery_app = Celery(
    "analytics_tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    beat_schedule={
        # 每小时更新用户性能指标
        'update-hourly-metrics': {
            'task': 'app.services.analytics_tasks.update_user_performance_metrics',
            'schedule': 3600.0,  # 每小时
        },
        # 每天生成系统统计
        'generate-daily-stats': {
            'task': 'app.services.analytics_tasks.generate_system_statistics',
            'schedule': 86400.0,  # 每天
        },
        # 每30分钟清理过期会话
        'cleanup-expired-sessions': {
            'task': 'app.services.analytics_tasks.cleanup_expired_sessions',
            'schedule': 1800.0,  # 30分钟
        },
        # 每周生成用户洞察报告
        'generate-weekly-insights': {
            'task': 'app.services.analytics_tasks.generate_weekly_user_insights',
            'schedule': 604800.0,  # 每周
        }
    }
)


class AnalyticsTaskService:
    """分析任务服务"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def process_batch_events(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """批量处理事件"""
        try:
            async with get_db_session() as db:
                service = BehaviorAnalyticsService(db)
                
                results = {
                    "processed": 0,
                    "errors": 0,
                    "error_details": []
                }
                
                for event_data in events:
                    try:
                        await service.track_event(
                            user_id=UUID(event_data["user_id"]),
                            event_type=event_data["event_type"],
                            event_name=event_data["event_name"],
                            properties=event_data.get("properties"),
                            request_info=event_data.get("request_info")
                        )
                        results["processed"] += 1
                        
                    except Exception as e:
                        results["errors"] += 1
                        results["error_details"].append({
                            "event": event_data,
                            "error": str(e)
                        })
                        logger.error(f"处理事件失败: {str(e)}")
                
                return results
                
        except Exception as e:
            logger.error(f"批量处理事件失败: {str(e)}")
            raise

    async def aggregate_user_data(self, user_id: UUID, date: datetime) -> Dict[str, Any]:
        """聚合用户数据"""
        try:
            async with get_db_session() as db:
                start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
                end_date = start_date + timedelta(days=1)
                
                # 会话统计
                sessions = await db.query(UserSession).filter(
                    and_(
                        UserSession.user_id == user_id,
                        UserSession.start_time >= start_date,
                        UserSession.start_time < end_date
                    )
                ).all()
                
                session_count = len(sessions)
                total_duration = sum(s.duration_minutes or 0 for s in sessions)
                avg_duration = total_duration / session_count if session_count > 0 else 0
                
                # 事件统计
                events = await db.query(UserBehaviorEvent).filter(
                    and_(
                        UserBehaviorEvent.user_id == user_id,
                        UserBehaviorEvent.timestamp >= start_date,
                        UserBehaviorEvent.timestamp < end_date
                    )
                ).all()
                
                event_count = len(events)
                page_views = len([e for e in events if e.event_type.value == "page_view"])
                api_calls = len([e for e in events if e.event_type.value == "api_call"])
                
                # 学习进度统计
                learning_progress = await db.query(LearningProgress).filter(
                    and_(
                        LearningProgress.user_id == user_id,
                        LearningProgress.last_accessed >= start_date,
                        LearningProgress.last_accessed < end_date
                    )
                ).all()
                
                content_accessed = len(learning_progress)
                completed_content = len([p for p in learning_progress if p.is_completed])
                avg_completion = sum(p.completion_percentage for p in learning_progress) / len(learning_progress) if learning_progress else 0
                
                # 性能统计
                response_times = [e.response_time for e in events if e.response_time]
                avg_response_time = sum(response_times) / len(response_times) if response_times else 0
                
                error_count = len([e for e in events if e.event_type.value == "error"])
                
                return {
                    "user_id": str(user_id),
                    "date": date.isoformat(),
                    "sessions": {
                        "count": session_count,
                        "total_duration": total_duration,
                        "average_duration": avg_duration
                    },
                    "events": {
                        "total": event_count,
                        "page_views": page_views,
                        "api_calls": api_calls
                    },
                    "learning": {
                        "content_accessed": content_accessed,
                        "completed_content": completed_content,
                        "average_completion": avg_completion
                    },
                    "performance": {
                        "average_response_time": avg_response_time,
                        "error_count": error_count
                    }
                }
                
        except Exception as e:
            logger.error(f"聚合用户数据失败 {user_id}: {str(e)}")
            raise

    async def generate_user_report(self, user_id: UUID, period_days: int = 30) -> Dict[str, Any]:
        """生成用户报告"""
        try:
            async with get_db_session() as db:
                service = BehaviorAnalyticsService(db)
                
                end_date = datetime.utcnow()
                start_date = end_date - timedelta(days=period_days)
                
                # 获取分析数据
                analytics = await service.get_user_analytics(user_id, start_date, end_date)
                
                # 生成洞察
                insights = await service.generate_user_insights(user_id)
                
                # 生成趋势数据
                trends = await self._generate_user_trends(user_id, start_date, end_date)
                
                # 生成建议
                recommendations = await self._generate_detailed_recommendations(user_id, analytics, insights)
                
                return {
                    "user_id": str(user_id),
                    "period": {
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat(),
                        "days": period_days
                    },
                    "analytics": analytics,
                    "insights": {
                        "engagement_score": insights.engagement_score,
                        "learning_velocity": insights.learning_velocity,
                        "preferred_content_types": insights.preferred_content_types,
                        "peak_activity_hours": insights.peak_activity_hours,
                        "device_preferences": insights.device_preferences,
                        "performance_trend": insights.performance_trend
                    },
                    "trends": trends,
                    "recommendations": recommendations,
                    "generated_at": datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            logger.error(f"生成用户报告失败 {user_id}: {str(e)}")
            raise

    async def _generate_user_trends(
        self, 
        user_id: UUID, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """生成用户趋势数据"""
        try:
            async with get_db_session() as db:
                
                # 每日活动趋势
                daily_trends = []
                current_date = start_date
                
                while current_date < end_date:
                    day_start = current_date.replace(hour=0, minute=0, second=0, microsecond=0)
                    day_end = day_start + timedelta(days=1)
                    
                    # 当日事件数
                    daily_events = await db.query(func.count(UserBehaviorEvent.id)).filter(
                        and_(
                            UserBehaviorEvent.user_id == user_id,
                            UserBehaviorEvent.timestamp >= day_start,
                            UserBehaviorEvent.timestamp < day_end
                        )
                    ).scalar() or 0
                    
                    # 当日学习时间
                    daily_learning_time = await db.query(func.sum(LearningProgress.time_spent_minutes)).filter(
                        and_(
                            LearningProgress.user_id == user_id,
                            LearningProgress.last_accessed >= day_start,
                            LearningProgress.last_accessed < day_end
                        )
                    ).scalar() or 0
                    
                    daily_trends.append({
                        "date": current_date.strftime("%Y-%m-%d"),
                        "events": daily_events,
                        "learning_time": daily_learning_time
                    })
                    
                    current_date += timedelta(days=1)
                
                # 学习进度趋势
                progress_trend = await self._calculate_progress_trend(user_id, start_date, end_date)
                
                # 参与度趋势
                engagement_trend = await self._calculate_engagement_trend(user_id, start_date, end_date)
                
                return {
                    "daily_activity": daily_trends,
                    "progress_trend": progress_trend,
                    "engagement_trend": engagement_trend
                }
                
        except Exception as e:
            logger.error(f"生成用户趋势失败: {str(e)}")
            return {}

    async def _calculate_progress_trend(
        self,
        user_id: UUID,
        start_date: datetime,
        end_date: datetime
    ) -> str:
        """计算进度趋势"""
        try:
            async with get_db_session() as db:
                
                # 分为前半期和后半期
                mid_date = start_date + (end_date - start_date) / 2
                
                # 前半期完成率
                first_half_completion = await db.query(func.avg(LearningProgress.completion_percentage)).filter(
                    and_(
                        LearningProgress.user_id == user_id,
                        LearningProgress.last_accessed >= start_date,
                        LearningProgress.last_accessed < mid_date
                    )
                ).scalar() or 0
                
                # 后半期完成率
                second_half_completion = await db.query(func.avg(LearningProgress.completion_percentage)).filter(
                    and_(
                        LearningProgress.user_id == user_id,
                        LearningProgress.last_accessed >= mid_date,
                        LearningProgress.last_accessed < end_date
                    )
                ).scalar() or 0
                
                # 判断趋势
                if second_half_completion > first_half_completion * 1.1:
                    return "improving"
                elif second_half_completion < first_half_completion * 0.9:
                    return "declining"
                else:
                    return "stable"
                    
        except Exception as e:
            logger.error(f"计算进度趋势失败: {str(e)}")
            return "unknown"

    async def _calculate_engagement_trend(
        self,
        user_id: UUID,
        start_date: datetime,
        end_date: datetime
    ) -> str:
        """计算参与度趋势"""
        try:
            async with get_db_session() as db:
                
                # 分为前半期和后半期
                mid_date = start_date + (end_date - start_date) / 2
                
                # 前半期事件数
                first_half_events = await db.query(func.count(UserBehaviorEvent.id)).filter(
                    and_(
                        UserBehaviorEvent.user_id == user_id,
                        UserBehaviorEvent.timestamp >= start_date,
                        UserBehaviorEvent.timestamp < mid_date
                    )
                ).scalar() or 0
                
                # 后半期事件数
                second_half_events = await db.query(func.count(UserBehaviorEvent.id)).filter(
                    and_(
                        UserBehaviorEvent.user_id == user_id,
                        UserBehaviorEvent.timestamp >= mid_date,
                        UserBehaviorEvent.timestamp < end_date
                    )
                ).scalar() or 0
                
                # 判断趋势
                if second_half_events > first_half_events * 1.2:
                    return "increasing"
                elif second_half_events < first_half_events * 0.8:
                    return "decreasing"
                else:
                    return "stable"
                    
        except Exception as e:
            logger.error(f"计算参与度趋势失败: {str(e)}")
            return "unknown"

    async def _generate_detailed_recommendations(
        self,
        user_id: UUID,
        analytics: Dict[str, Any],
        insights: Any
    ) -> List[Dict[str, Any]]:
        """生成详细建议"""
        recommendations = []
        
        try:
            engagement = analytics.get("engagement", {})
            learning = analytics.get("learning", {})
            
            # 基于参与度的建议
            if insights.engagement_score < 50:
                recommendations.append({
                    "category": "engagement",
                    "priority": "high",
                    "title": "提高学习参与度",
                    "description": "您的学习参与度较低，建议增加学习频率和时长",
                    "actions": [
                        "设置每日学习目标",
                        "加入学习小组",
                        "使用番茄钟学习法"
                    ]
                })
            
            # 基于学习进度的建议
            completion_rate = learning.get("average_completion_rate", 0)
            if completion_rate < 70:
                recommendations.append({
                    "category": "learning",
                    "priority": "medium",
                    "title": "提高内容完成率",
                    "description": f"当前完成率为{completion_rate:.1f}%，建议专注完成已开始的内容",
                    "actions": [
                        "制定学习计划",
                        "分解学习任务",
                        "设置完成奖励"
                    ]
                })
            
            # 基于设备使用的建议
            device_prefs = insights.device_preferences
            if device_prefs.get("mobile", 0) > 70:
                recommendations.append({
                    "category": "device",
                    "priority": "low",
                    "title": "优化学习环境",
                    "description": "您主要使用移动设备学习，建议配合桌面设备以获得更好的学习体验",
                    "actions": [
                        "重要内容使用桌面设备学习",
                        "利用大屏幕提高效率",
                        "避免学习时的其他干扰"
                    ]
                })
            
            # 基于时间模式的建议
            peak_hours = insights.peak_activity_hours
            if peak_hours:
                recommendations.append({
                    "category": "schedule",
                    "priority": "medium", 
                    "title": "优化学习时间",
                    "description": f"您在{peak_hours[0]}点最活跃，建议在此时间安排重要学习内容",
                    "actions": [
                        f"在{peak_hours[0]}点安排核心课程学习",
                        "利用高效时段攻克难点",
                        "保持规律的学习时间"
                    ]
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"生成详细建议失败: {str(e)}")
            return []


# Celery任务定义

@celery_app.task
async def update_user_performance_metrics():
    """更新用户性能指标（小时任务）"""
    try:
        logger.info("开始更新用户性能指标")
        
        async with get_db_session() as db:
            current_time = datetime.utcnow()
            hour_ago = current_time - timedelta(hours=1)
            
            # 获取活跃用户列表
            active_users = await db.query(func.distinct(UserBehaviorEvent.user_id)).filter(
                UserBehaviorEvent.timestamp >= hour_ago
            ).all()
            
            task_service = AnalyticsTaskService()
            
            for user_tuple in active_users:
                user_id = user_tuple[0]
                try:
                    await task_service.aggregate_user_data(user_id, current_time)
                    logger.debug(f"更新用户 {user_id} 性能指标成功")
                except Exception as e:
                    logger.error(f"更新用户 {user_id} 性能指标失败: {str(e)}")
        
        logger.info("用户性能指标更新完成")
        
    except Exception as e:
        logger.error(f"更新用户性能指标任务失败: {str(e)}")


@celery_app.task
async def generate_system_statistics():
    """生成系统统计（日任务）"""
    try:
        logger.info("开始生成系统统计")
        
        async with get_db_session() as db:
            current_date = datetime.utcnow().date()
            
            # 生成系统使用统计
            stats = SystemUsageStatistics(
                date=datetime.combine(current_date, datetime.min.time()),
                period_type="daily"
            )
            
            # TODO: 计算各项统计指标
            # 这里需要实现具体的统计逻辑
            
            db.add(stats)
            await db.commit()
        
        logger.info("系统统计生成完成")
        
    except Exception as e:
        logger.error(f"生成系统统计任务失败: {str(e)}")


@celery_app.task
async def cleanup_expired_sessions():
    """清理过期会话（30分钟任务）"""
    try:
        logger.info("开始清理过期会话")
        
        async with get_db_session() as db:
            # 2小时前的时间
            cutoff_time = datetime.utcnow() - timedelta(hours=2)
            
            # 更新过期会话状态
            expired_sessions = await db.query(UserSession).filter(
                and_(
                    UserSession.status == SessionStatus.ACTIVE,
                    UserSession.last_activity < cutoff_time
                )
            ).all()
            
            for session in expired_sessions:
                session.status = SessionStatus.EXPIRED
                session.end_time = session.last_activity
                session.calculate_duration()
            
            await db.commit()
            
            logger.info(f"清理了 {len(expired_sessions)} 个过期会话")
        
    except Exception as e:
        logger.error(f"清理过期会话任务失败: {str(e)}")


@celery_app.task
async def generate_weekly_user_insights():
    """生成每周用户洞察（周任务）"""
    try:
        logger.info("开始生成每周用户洞察")
        
        async with get_db_session() as db:
            # 获取所有活跃用户
            week_ago = datetime.utcnow() - timedelta(days=7)
            
            active_users = await db.query(func.distinct(UserBehaviorEvent.user_id)).filter(
                UserBehaviorEvent.timestamp >= week_ago
            ).all()
            
            task_service = AnalyticsTaskService()
            
            for user_tuple in active_users:
                user_id = user_tuple[0]
                try:
                    await task_service.generate_user_report(user_id, period_days=7)
                    logger.debug(f"生成用户 {user_id} 周报告成功")
                except Exception as e:
                    logger.error(f"生成用户 {user_id} 周报告失败: {str(e)}")
        
        logger.info("每周用户洞察生成完成")
        
    except Exception as e:
        logger.error(f"生成每周用户洞察任务失败: {str(e)}")


# 工具函数

def start_analytics_worker():
    """启动分析任务工作进程"""
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        '--concurrency=4',
        '--beat'
    ])


def start_analytics_beat():
    """启动分析任务调度器"""
    celery_app.control.purge()
    celery_app.start([
        'beat',
        '--loglevel=info'
    ])