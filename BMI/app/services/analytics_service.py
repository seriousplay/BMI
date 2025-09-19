"""
用户行为分析服务
User Behavior Analytics Service
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from uuid import UUID
from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy import func, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.analytics import (
    UserBehaviorEvent, UserSession, LearningProgress, 
    UserPerformanceMetrics, SystemUsageStatistics,
    EventType, SessionStatus
)
from app.models.user import User, UserRole
from app.core.cache_manager import cache_manager
from app.utils.device_detector import DeviceDetector
from app.utils.geolocation import GeolocationService

logger = logging.getLogger(__name__)


@dataclass
class AnalyticsEvent:
    """分析事件数据类"""
    user_id: UUID
    event_type: str
    event_name: str
    properties: Dict[str, Any]
    timestamp: datetime = None
    session_id: str = None
    page_url: str = None
    api_endpoint: str = None


@dataclass
class UserInsight:
    """用户洞察数据类"""
    user_id: UUID
    engagement_score: float
    learning_velocity: float
    preferred_content_types: List[str]
    peak_activity_hours: List[int]
    device_preferences: Dict[str, float]
    performance_trend: str
    recommendations: List[str]


class BehaviorAnalyticsService:
    """行为分析服务"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.device_detector = DeviceDetector()
        self.geo_service = GeolocationService()
        self.cache = cache_manager

    async def track_event(
        self,
        user_id: UUID,
        event_type: EventType,
        event_name: str,
        properties: Dict[str, Any] = None,
        request_info: Dict[str, Any] = None
    ) -> UserBehaviorEvent:
        """记录用户行为事件"""
        try:
            # 获取或创建会话
            session_id = await self._get_or_create_session(user_id, request_info)
            
            # 解析设备和位置信息
            device_info = {}
            geo_info = {}
            
            if request_info:
                user_agent = request_info.get('user_agent')
                ip_address = request_info.get('ip_address')
                
                if user_agent:
                    device_info = await self.device_detector.parse(user_agent)
                
                if ip_address:
                    geo_info = await self.geo_service.get_location(ip_address)

            # 创建事件记录
            event = UserBehaviorEvent(
                user_id=user_id,
                session_id=session_id,
                event_type=event_type,
                event_name=event_name,
                event_description=properties.get('description') if properties else None,
                page_url=request_info.get('page_url') if request_info else None,
                page_title=properties.get('page_title') if properties else None,
                referrer_url=request_info.get('referrer') if request_info else None,
                api_endpoint=request_info.get('api_endpoint') if request_info else None,
                http_method=request_info.get('http_method') if request_info else None,
                user_agent=request_info.get('user_agent') if request_info else None,
                ip_address=request_info.get('ip_address') if request_info else None,
                device_type=device_info.get('device_type'),
                browser_name=device_info.get('browser_name'),
                browser_version=device_info.get('browser_version'),
                screen_resolution=properties.get('screen_resolution') if properties else None,
                load_time=properties.get('load_time') if properties else None,
                response_time=properties.get('response_time') if properties else None,
                interaction_data=properties.get('interaction_data') if properties else None,
                event_properties=properties,
                country=geo_info.get('country'),
                region=geo_info.get('region'),
                city=geo_info.get('city'),
                timestamp=datetime.utcnow()
            )
            
            self.db.add(event)
            
            # 更新会话统计
            await self._update_session_stats(session_id, event_type)
            
            # 异步更新实时指标
            asyncio.create_task(self._update_real_time_metrics(user_id, event_type))
            
            await self.db.commit()
            
            logger.info(f"Tracked event {event_name} for user {user_id}")
            return event
            
        except Exception as e:
            logger.error(f"Error tracking event {event_name} for user {user_id}: {str(e)}")
            await self.db.rollback()
            raise

    async def track_learning_progress(
        self,
        user_id: UUID,
        content_type: str,
        content_id: str,
        time_spent: int,
        completion_percentage: float = None,
        score: float = None,
        interaction_count: int = 0
    ) -> LearningProgress:
        """追踪学习进度"""
        try:
            # 查找现有进度记录
            progress = await self.db.query(LearningProgress).filter(
                and_(
                    LearningProgress.user_id == user_id,
                    LearningProgress.content_type == content_type,
                    LearningProgress.content_id == content_id
                )
            ).first()
            
            if progress:
                # 更新现有记录
                progress.update_progress(
                    time_spent=time_spent,
                    completion=completion_percentage,
                    score=score
                )
                progress.interaction_count += interaction_count
            else:
                # 创建新记录
                progress = LearningProgress(
                    user_id=user_id,
                    content_type=content_type,
                    content_id=content_id,
                    time_spent_minutes=time_spent,
                    completion_percentage=completion_percentage or 0.0,
                    score=score,
                    interaction_count=interaction_count,
                    is_completed=completion_percentage >= 100.0 if completion_percentage else False
                )
                self.db.add(progress)
            
            await self.db.commit()
            
            # 异步触发学习分析
            asyncio.create_task(self._analyze_learning_patterns(user_id))
            
            return progress
            
        except Exception as e:
            logger.error(f"Error tracking learning progress for user {user_id}: {str(e)}")
            await self.db.rollback()
            raise

    async def get_user_analytics(
        self,
        user_id: UUID,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> Dict[str, Any]:
        """获取用户分析数据"""
        try:
            cache_key = f"user_analytics_{user_id}_{start_date}_{end_date}"
            cached_result = await self.cache.get(cache_key)
            if cached_result:
                return cached_result
            
            if not start_date:
                start_date = datetime.utcnow() - timedelta(days=30)
            if not end_date:
                end_date = datetime.utcnow()
            
            # 基础统计
            events_query = self.db.query(UserBehaviorEvent).filter(
                and_(
                    UserBehaviorEvent.user_id == user_id,
                    UserBehaviorEvent.timestamp >= start_date,
                    UserBehaviorEvent.timestamp <= end_date
                )
            )
            
            total_events = await events_query.count()
            
            # 会话分析
            sessions_query = self.db.query(UserSession).filter(
                and_(
                    UserSession.user_id == user_id,
                    UserSession.start_time >= start_date,
                    UserSession.start_time <= end_date
                )
            )
            
            sessions = await sessions_query.all()
            total_sessions = len(sessions)
            total_time = sum(s.duration_minutes or 0 for s in sessions)
            avg_session_duration = total_time / total_sessions if total_sessions > 0 else 0
            
            # 学习进度分析
            learning_progress = await self.db.query(LearningProgress).filter(
                and_(
                    LearningProgress.user_id == user_id,
                    LearningProgress.last_accessed >= start_date,
                    LearningProgress.last_accessed <= end_date
                )
            ).all()
            
            completed_content = sum(1 for p in learning_progress if p.is_completed)
            avg_completion_rate = sum(p.completion_percentage for p in learning_progress) / len(learning_progress) if learning_progress else 0
            
            # 设备使用分析
            device_stats = await self._analyze_device_usage(user_id, start_date, end_date)
            
            # 活动时间分析
            activity_patterns = await self._analyze_activity_patterns(user_id, start_date, end_date)
            
            # 内容偏好分析
            content_preferences = await self._analyze_content_preferences(user_id, start_date, end_date)
            
            # 性能指标
            performance_metrics = await self._calculate_performance_metrics(user_id, start_date, end_date)
            
            analytics_data = {
                "user_id": str(user_id),
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "engagement": {
                    "total_events": total_events,
                    "total_sessions": total_sessions,
                    "total_time_minutes": total_time,
                    "average_session_duration": round(avg_session_duration, 2)
                },
                "learning": {
                    "content_accessed": len(learning_progress),
                    "completed_content": completed_content,
                    "average_completion_rate": round(avg_completion_rate, 2),
                    "total_learning_time": sum(p.time_spent_minutes for p in learning_progress)
                },
                "devices": device_stats,
                "activity_patterns": activity_patterns,
                "content_preferences": content_preferences,
                "performance": performance_metrics,
                "generated_at": datetime.utcnow().isoformat()
            }
            
            # 缓存结果
            await self.cache.set(cache_key, analytics_data, expire=3600)
            
            return analytics_data
            
        except Exception as e:
            logger.error(f"Error getting user analytics for {user_id}: {str(e)}")
            raise

    async def generate_user_insights(self, user_id: UUID) -> UserInsight:
        """生成用户洞察"""
        try:
            # 获取用户最近30天的数据
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=30)
            
            analytics = await self.get_user_analytics(user_id, start_date, end_date)
            
            # 计算参与度得分
            engagement_score = await self._calculate_engagement_score(analytics)
            
            # 计算学习速度
            learning_velocity = await self._calculate_learning_velocity(user_id, start_date, end_date)
            
            # 分析内容偏好
            preferred_content = await self._get_preferred_content_types(user_id, start_date, end_date)
            
            # 分析活跃时间段
            peak_hours = await self._get_peak_activity_hours(user_id, start_date, end_date)
            
            # 设备偏好
            device_prefs = analytics.get("devices", {})
            
            # 性能趋势
            performance_trend = await self._analyze_performance_trend(user_id, start_date, end_date)
            
            # 生成建议
            recommendations = await self._generate_recommendations(user_id, analytics)
            
            return UserInsight(
                user_id=user_id,
                engagement_score=engagement_score,
                learning_velocity=learning_velocity,
                preferred_content_types=preferred_content,
                peak_activity_hours=peak_hours,
                device_preferences=device_prefs,
                performance_trend=performance_trend,
                recommendations=recommendations
            )
            
        except Exception as e:
            logger.error(f"Error generating user insights for {user_id}: {str(e)}")
            raise

    async def get_system_analytics(
        self,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> Dict[str, Any]:
        """获取系统分析数据"""
        try:
            if not start_date:
                start_date = datetime.utcnow() - timedelta(days=30)
            if not end_date:
                end_date = datetime.utcnow()
            
            # 用户统计
            user_stats = await self._get_user_statistics(start_date, end_date)
            
            # 内容使用统计
            content_stats = await self._get_content_statistics(start_date, end_date)
            
            # 性能统计
            performance_stats = await self._get_performance_statistics(start_date, end_date)
            
            # 设备和平台统计
            platform_stats = await self._get_platform_statistics(start_date, end_date)
            
            # 地理分布统计
            geo_stats = await self._get_geographic_statistics(start_date, end_date)
            
            return {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "users": user_stats,
                "content": content_stats,
                "performance": performance_stats,
                "platforms": platform_stats,
                "geography": geo_stats,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting system analytics: {str(e)}")
            raise

    async def _get_or_create_session(
        self,
        user_id: UUID,
        request_info: Dict[str, Any] = None
    ) -> str:
        """获取或创建用户会话"""
        try:
            # 查找活跃会话
            active_session = await self.db.query(UserSession).filter(
                and_(
                    UserSession.user_id == user_id,
                    UserSession.status == SessionStatus.ACTIVE,
                    UserSession.last_activity >= datetime.utcnow() - timedelta(hours=2)
                )
            ).order_by(desc(UserSession.last_activity)).first()
            
            if active_session:
                # 更新最后活动时间
                active_session.update_last_activity()
                await self.db.commit()
                return active_session.session_token
            
            # 创建新会话
            import secrets
            session_token = secrets.token_urlsafe(32)
            
            device_info = {}
            if request_info and request_info.get('user_agent'):
                device_info = await self.device_detector.parse(request_info['user_agent'])
            
            new_session = UserSession(
                user_id=user_id,
                session_token=session_token,
                user_agent=request_info.get('user_agent') if request_info else None,
                ip_address=request_info.get('ip_address') if request_info else None,
                device_type=device_info.get('device_type')
            )
            
            self.db.add(new_session)
            await self.db.commit()
            
            return session_token
            
        except Exception as e:
            logger.error(f"Error getting/creating session for user {user_id}: {str(e)}")
            raise

    async def _update_session_stats(self, session_id: str, event_type: EventType):
        """更新会话统计"""
        try:
            session = await self.db.query(UserSession).filter(
                UserSession.session_token == session_id
            ).first()
            
            if session:
                session.events_count += 1
                
                if event_type == EventType.PAGE_VIEW:
                    session.page_views += 1
                elif event_type == EventType.API_CALL:
                    session.api_calls += 1
                
                session.update_last_activity()
                await self.db.commit()
                
        except Exception as e:
            logger.error(f"Error updating session stats: {str(e)}")

    async def _calculate_engagement_score(self, analytics: Dict[str, Any]) -> float:
        """计算用户参与度得分"""
        try:
            engagement = analytics.get("engagement", {})
            learning = analytics.get("learning", {})
            
            # 基础得分因子
            session_score = min(engagement.get("total_sessions", 0) / 30 * 20, 20)  # 最高20分
            time_score = min(engagement.get("total_time_minutes", 0) / 1800 * 30, 30)  # 最高30分
            completion_score = learning.get("average_completion_rate", 0) / 100 * 30  # 最高30分
            content_score = min(learning.get("content_accessed", 0) / 50 * 20, 20)  # 最高20分
            
            total_score = session_score + time_score + completion_score + content_score
            return round(total_score, 2)
            
        except Exception as e:
            logger.error(f"Error calculating engagement score: {str(e)}")
            return 0.0

    async def _calculate_learning_velocity(
        self,
        user_id: UUID,
        start_date: datetime,
        end_date: datetime
    ) -> float:
        """计算学习速度"""
        try:
            progress_records = await self.db.query(LearningProgress).filter(
                and_(
                    LearningProgress.user_id == user_id,
                    LearningProgress.last_accessed >= start_date,
                    LearningProgress.last_accessed <= end_date
                )
            ).all()
            
            if not progress_records:
                return 0.0
            
            total_completion = sum(p.completion_percentage for p in progress_records)
            days = (end_date - start_date).days
            
            velocity = total_completion / days if days > 0 else 0
            return round(velocity, 2)
            
        except Exception as e:
            logger.error(f"Error calculating learning velocity: {str(e)}")
            return 0.0

    async def _generate_recommendations(
        self,
        user_id: UUID,
        analytics: Dict[str, Any]
    ) -> List[str]:
        """生成个性化建议"""
        recommendations = []
        
        try:
            engagement = analytics.get("engagement", {})
            learning = analytics.get("learning", {})
            
            # 基于参与度的建议
            if engagement.get("total_sessions", 0) < 10:
                recommendations.append("建议增加学习频率，每天至少登录一次")
            
            if engagement.get("average_session_duration", 0) < 15:
                recommendations.append("建议延长每次学习时间，保持专注")
            
            # 基于学习进度的建议
            completion_rate = learning.get("average_completion_rate", 0)
            if completion_rate < 70:
                recommendations.append("建议完成更多学习内容，提高完成率")
            
            if learning.get("content_accessed", 0) < 5:
                recommendations.append("建议尝试更多类型的学习内容")
            
            # 基于时间模式的建议
            activity_patterns = analytics.get("activity_patterns", {})
            if activity_patterns.get("peak_hours"):
                peak_hour = activity_patterns["peak_hours"][0]
                recommendations.append(f"您在{peak_hour}点最活跃，建议在此时间段安排重要学习")
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return ["系统分析出现问题，请稍后再试"]


class RealTimeMonitoringService:
    """实时监控服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.cache = cache_manager
        self.alert_thresholds = {
            "high_error_rate": 0.05,  # 5%错误率
            "slow_response": 2000,     # 2秒响应时间
            "low_engagement": 0.3      # 30%参与度
        }
    
    async def monitor_system_health(self) -> Dict[str, Any]:
        """监控系统健康状态"""
        try:
            current_time = datetime.utcnow()
            last_hour = current_time - timedelta(hours=1)
            
            # 错误率监控
            total_events = await self.db.query(func.count(UserBehaviorEvent.id)).filter(
                UserBehaviorEvent.timestamp >= last_hour
            ).scalar()
            
            error_events = await self.db.query(func.count(UserBehaviorEvent.id)).filter(
                and_(
                    UserBehaviorEvent.timestamp >= last_hour,
                    UserBehaviorEvent.event_type == EventType.ERROR
                )
            ).scalar()
            
            error_rate = error_events / total_events if total_events > 0 else 0
            
            # 响应时间监控
            avg_response_time = await self.db.query(func.avg(UserBehaviorEvent.response_time)).filter(
                and_(
                    UserBehaviorEvent.timestamp >= last_hour,
                    UserBehaviorEvent.response_time.isnot(None)
                )
            ).scalar() or 0
            
            # 活跃用户监控
            active_users = await self.db.query(func.count(func.distinct(UserBehaviorEvent.user_id))).filter(
                UserBehaviorEvent.timestamp >= last_hour
            ).scalar()
            
            # 生成告警
            alerts = []
            if error_rate > self.alert_thresholds["high_error_rate"]:
                alerts.append({
                    "type": "high_error_rate",
                    "message": f"错误率过高: {error_rate:.2%}",
                    "severity": "critical"
                })
            
            if avg_response_time > self.alert_thresholds["slow_response"]:
                alerts.append({
                    "type": "slow_response",
                    "message": f"响应时间过慢: {avg_response_time:.2f}ms",
                    "severity": "warning"
                })
            
            return {
                "timestamp": current_time.isoformat(),
                "metrics": {
                    "error_rate": round(error_rate, 4),
                    "average_response_time": round(avg_response_time, 2),
                    "active_users": active_users,
                    "total_events": total_events
                },
                "alerts": alerts,
                "status": "critical" if any(a["severity"] == "critical" for a in alerts) else 
                         "warning" if alerts else "healthy"
            }
            
        except Exception as e:
            logger.error(f"Error monitoring system health: {str(e)}")
            return {
                "timestamp": datetime.utcnow().isoformat(),
                "status": "error",
                "message": str(e)
            }
    
    async def get_real_time_dashboard(self) -> Dict[str, Any]:
        """获取实时仪表板数据"""
        try:
            current_time = datetime.utcnow()
            last_24h = current_time - timedelta(hours=24)
            last_hour = current_time - timedelta(hours=1)
            
            # 实时指标
            metrics = await asyncio.gather(
                self._get_active_users_count(last_hour),
                self._get_current_sessions_count(),
                self._get_recent_events_count(last_hour),
                self._get_system_performance_metrics(last_hour)
            )
            
            active_users, current_sessions, recent_events, performance = metrics
            
            # 24小时趋势数据
            hourly_stats = await self._get_hourly_statistics(last_24h, current_time)
            
            return {
                "timestamp": current_time.isoformat(),
                "real_time": {
                    "active_users": active_users,
                    "current_sessions": current_sessions,
                    "recent_events": recent_events,
                    "performance": performance
                },
                "trends": {
                    "hourly_stats": hourly_stats
                },
                "system_health": await self.monitor_system_health()
            }
            
        except Exception as e:
            logger.error(f"Error getting real-time dashboard: {str(e)}")
            raise
    
    async def _get_active_users_count(self, since: datetime) -> int:
        """获取活跃用户数"""
        return await self.db.query(func.count(func.distinct(UserBehaviorEvent.user_id))).filter(
            UserBehaviorEvent.timestamp >= since
        ).scalar() or 0
    
    async def _get_current_sessions_count(self) -> int:
        """获取当前会话数"""
        return await self.db.query(func.count(UserSession.id)).filter(
            and_(
                UserSession.status == SessionStatus.ACTIVE,
                UserSession.last_activity >= datetime.utcnow() - timedelta(minutes=30)
            )
        ).scalar() or 0
    
    async def _get_recent_events_count(self, since: datetime) -> int:
        """获取最近事件数"""
        return await self.db.query(func.count(UserBehaviorEvent.id)).filter(
            UserBehaviorEvent.timestamp >= since
        ).scalar() or 0
    
    async def _get_system_performance_metrics(self, since: datetime) -> Dict[str, float]:
        """获取系统性能指标"""
        avg_response_time = await self.db.query(func.avg(UserBehaviorEvent.response_time)).filter(
            and_(
                UserBehaviorEvent.timestamp >= since,
                UserBehaviorEvent.response_time.isnot(None)
            )
        ).scalar() or 0
        
        avg_load_time = await self.db.query(func.avg(UserBehaviorEvent.load_time)).filter(
            and_(
                UserBehaviorEvent.timestamp >= since,
                UserBehaviorEvent.load_time.isnot(None)
            )
        ).scalar() or 0
        
        return {
            "average_response_time": round(avg_response_time, 2),
            "average_load_time": round(avg_load_time, 2)
        }