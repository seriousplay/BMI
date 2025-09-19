"""
分析数据API路由
Analytics API Routes
"""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.database import get_db
from app.services.analytics_service import BehaviorAnalyticsService, RealTimeMonitoringService
from app.models.user import User, UserRole
from app.models.analytics import EventType
from app.schemas.analytics import (
    EventTrackingRequest, AnalyticsResponse, UserInsightResponse,
    SystemAnalyticsResponse, RealTimeDashboardResponse, LearningProgressRequest
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/track")
async def track_event(
    event_data: EventTrackingRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """记录用户行为事件"""
    
    service = BehaviorAnalyticsService(db)
    
    # 构建请求信息
    request_info = {
        'user_agent': request.headers.get('user-agent'),
        'ip_address': request.client.host if request.client else None,
        'page_url': event_data.page_url,
        'referrer': request.headers.get('referer'),
        'api_endpoint': str(request.url),
        'http_method': request.method
    }
    
    try:
        event = await service.track_event(
            user_id=current_user.id,
            event_type=event_data.event_type,
            event_name=event_data.event_name,
            properties=event_data.properties,
            request_info=request_info
        )
        
        return {
            "success": True,
            "event_id": str(event.id),
            "message": "事件记录成功"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录事件失败: {str(e)}"
        )


@router.post("/learning/progress")
async def track_learning_progress(
    progress_data: LearningProgressRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """记录学习进度"""
    
    service = BehaviorAnalyticsService(db)
    
    try:
        progress = await service.track_learning_progress(
            user_id=current_user.id,
            content_type=progress_data.content_type,
            content_id=progress_data.content_id,
            time_spent=progress_data.time_spent_minutes,
            completion_percentage=progress_data.completion_percentage,
            score=progress_data.score,
            interaction_count=progress_data.interaction_count
        )
        
        return {
            "success": True,
            "progress_id": str(progress.id),
            "completion_percentage": progress.completion_percentage,
            "is_completed": progress.is_completed,
            "message": "学习进度记录成功"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录学习进度失败: {str(e)}"
        )


@router.get("/user/{user_id}", response_model=AnalyticsResponse)
async def get_user_analytics(
    user_id: UUID,
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户分析数据"""
    
    # 权限检查
    if current_user.role not in [UserRole.ADMIN, UserRole.TEACHER] and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = BehaviorAnalyticsService(db)
    
    try:
        analytics = await service.get_user_analytics(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return AnalyticsResponse(**analytics)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户分析数据失败: {str(e)}"
        )


@router.get("/user/{user_id}/insights", response_model=UserInsightResponse)
async def get_user_insights(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户洞察"""
    
    # 权限检查
    if current_user.role not in [UserRole.ADMIN, UserRole.TEACHER] and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = BehaviorAnalyticsService(db)
    
    try:
        insights = await service.generate_user_insights(user_id)
        
        return UserInsightResponse(
            user_id=str(insights.user_id),
            engagement_score=insights.engagement_score,
            learning_velocity=insights.learning_velocity,
            preferred_content_types=insights.preferred_content_types,
            peak_activity_hours=insights.peak_activity_hours,
            device_preferences=insights.device_preferences,
            performance_trend=insights.performance_trend,
            recommendations=insights.recommendations,
            generated_at=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成用户洞察失败: {str(e)}"
        )


@router.get("/my", response_model=AnalyticsResponse)
async def get_my_analytics(
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取当前用户的分析数据"""
    
    service = BehaviorAnalyticsService(db)
    
    try:
        analytics = await service.get_user_analytics(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return AnalyticsResponse(**analytics)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取分析数据失败: {str(e)}"
        )


@router.get("/my/insights", response_model=UserInsightResponse)
async def get_my_insights(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取当前用户的洞察"""
    
    service = BehaviorAnalyticsService(db)
    
    try:
        insights = await service.generate_user_insights(current_user.id)
        
        return UserInsightResponse(
            user_id=str(insights.user_id),
            engagement_score=insights.engagement_score,
            learning_velocity=insights.learning_velocity,
            preferred_content_types=insights.preferred_content_types,
            peak_activity_hours=insights.peak_activity_hours,
            device_preferences=insights.device_preferences,
            performance_trend=insights.performance_trend,
            recommendations=insights.recommendations,
            generated_at=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成用户洞察失败: {str(e)}"
        )


@router.get("/system", response_model=SystemAnalyticsResponse)
async def get_system_analytics(
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取系统分析数据（仅限管理员）"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="仅管理员可访问系统分析数据"
        )
    
    service = BehaviorAnalyticsService(db)
    
    try:
        analytics = await service.get_system_analytics(
            start_date=start_date,
            end_date=end_date
        )
        
        return SystemAnalyticsResponse(**analytics)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统分析数据失败: {str(e)}"
        )


@router.get("/realtime/dashboard", response_model=RealTimeDashboardResponse)
async def get_realtime_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取实时监控仪表板（仅限管理员）"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="仅管理员可访问实时监控仪表板"
        )
    
    monitoring_service = RealTimeMonitoringService(db)
    
    try:
        dashboard_data = await monitoring_service.get_real_time_dashboard()
        
        return RealTimeDashboardResponse(**dashboard_data)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取实时监控数据失败: {str(e)}"
        )


@router.get("/realtime/health")
async def get_system_health(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取系统健康状态"""
    
    if current_user.role not in [UserRole.ADMIN, UserRole.TEACHER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    monitoring_service = RealTimeMonitoringService(db)
    
    try:
        health_data = await monitoring_service.monitor_system_health()
        return health_data
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统健康状态失败: {str(e)}"
        )


@router.get("/export/user/{user_id}")
async def export_user_data(
    user_id: UUID,
    format: str = Query("json", description="导出格式: json, csv, xlsx"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """导出用户数据"""
    
    # 权限检查
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    if format not in ["json", "csv", "xlsx"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的导出格式"
        )
    
    service = BehaviorAnalyticsService(db)
    
    try:
        # 获取用户分析数据
        analytics = await service.get_user_analytics(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        if format == "json":
            from fastapi.responses import JSONResponse
            return JSONResponse(
                content=analytics,
                headers={
                    "Content-Disposition": f"attachment; filename=user_analytics_{user_id}.json"
                }
            )
        else:
            # TODO: 实现CSV和XLSX格式的导出
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail=f"暂不支持{format}格式导出"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导出用户数据失败: {str(e)}"
        )


# 批量操作端点

@router.post("/batch/track")
async def batch_track_events(
    events: List[EventTrackingRequest],
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """批量记录事件"""
    
    if len(events) > 100:  # 限制批量大小
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="批量事件数量不能超过100个"
        )
    
    service = BehaviorAnalyticsService(db)
    results = []
    
    # 构建请求信息
    request_info = {
        'user_agent': request.headers.get('user-agent'),
        'ip_address': request.client.host if request.client else None,
        'referrer': request.headers.get('referer'),
        'api_endpoint': str(request.url),
        'http_method': request.method
    }
    
    try:
        for event_data in events:
            try:
                event = await service.track_event(
                    user_id=current_user.id,
                    event_type=event_data.event_type,
                    event_name=event_data.event_name,
                    properties=event_data.properties,
                    request_info={**request_info, 'page_url': event_data.page_url}
                )
                
                results.append({
                    "success": True,
                    "event_id": str(event.id),
                    "event_name": event_data.event_name
                })
                
            except Exception as e:
                results.append({
                    "success": False,
                    "error": str(e),
                    "event_name": event_data.event_name
                })
        
        success_count = sum(1 for r in results if r["success"])
        
        return {
            "success": True,
            "total_events": len(events),
            "successful_events": success_count,
            "failed_events": len(events) - success_count,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量记录事件失败: {str(e)}"
        )


# 管理员统计端点

@router.get("/admin/user-stats")
async def get_user_statistics(
    days: int = Query(30, ge=1, le=365, description="统计天数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户统计数据（仅限管理员）"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="仅管理员可访问用户统计数据"
        )
    
    service = BehaviorAnalyticsService(db)
    
    try:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        analytics = await service.get_system_analytics(
            start_date=start_date,
            end_date=end_date
        )
        
        return {
            "period_days": days,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "statistics": analytics
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户统计数据失败: {str(e)}"
        )


@router.get("/admin/popular-content")
async def get_popular_content(
    limit: int = Query(20, ge=1, le=100, description="返回数量"),
    days: int = Query(7, ge=1, le=90, description="统计天数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取热门内容统计（仅限管理员）"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="仅管理员可访问内容统计数据"
        )
    
    try:
        from sqlalchemy import func, desc
        from app.models.analytics import UserBehaviorEvent, LearningProgress
        
        # 统计最近访问的内容
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # 查询学习进度中最受欢迎的内容
        popular_content = await db.query(
            LearningProgress.content_type,
            LearningProgress.content_id,
            func.count(LearningProgress.id).label('access_count'),
            func.avg(LearningProgress.completion_percentage).label('avg_completion'),
            func.sum(LearningProgress.time_spent_minutes).label('total_time_spent')
        ).filter(
            LearningProgress.last_accessed >= start_date
        ).group_by(
            LearningProgress.content_type,
            LearningProgress.content_id
        ).order_by(
            desc('access_count')
        ).limit(limit).all()
        
        results = []
        for content in popular_content:
            results.append({
                "content_type": content.content_type,
                "content_id": content.content_id,
                "access_count": content.access_count,
                "average_completion": round(content.avg_completion or 0, 2),
                "total_time_spent_minutes": content.total_time_spent or 0
            })
        
        return {
            "period_days": days,
            "popular_content": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取热门内容统计失败: {str(e)}"
        )