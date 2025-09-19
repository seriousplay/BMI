"""
分析数据模式
Analytics Schemas
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import UUID
from pydantic import BaseModel, Field, validator

from app.models.analytics import EventType


class EventTrackingRequest(BaseModel):
    """事件追踪请求模式"""
    event_type: EventType = Field(..., description="事件类型")
    event_name: str = Field(..., min_length=1, max_length=100, description="事件名称")
    page_url: Optional[str] = Field(None, max_length=500, description="页面URL")
    properties: Optional[Dict[str, Any]] = Field(None, description="事件属性")
    
    class Config:
        schema_extra = {
            "example": {
                "event_type": "page_view",
                "event_name": "课程详情页访问",
                "page_url": "/courses/123",
                "properties": {
                    "course_id": "123",
                    "subject": "数学",
                    "load_time": 1200
                }
            }
        }


class LearningProgressRequest(BaseModel):
    """学习进度请求模式"""
    content_type: str = Field(..., max_length=50, description="内容类型")
    content_id: str = Field(..., max_length=100, description="内容ID")
    time_spent_minutes: int = Field(..., ge=0, description="花费时间(分钟)")
    completion_percentage: Optional[float] = Field(None, ge=0, le=100, description="完成百分比")
    score: Optional[float] = Field(None, ge=0, description="得分")
    interaction_count: int = Field(0, ge=0, description="交互次数")
    
    class Config:
        schema_extra = {
            "example": {
                "content_type": "video",
                "content_id": "math_lesson_01",
                "time_spent_minutes": 25,
                "completion_percentage": 80.5,
                "score": 85.0,
                "interaction_count": 12
            }
        }


class EngagementMetrics(BaseModel):
    """参与度指标模式"""
    total_events: int = Field(..., description="总事件数")
    total_sessions: int = Field(..., description="总会话数")
    total_time_minutes: int = Field(..., description="总在线时间(分钟)")
    average_session_duration: float = Field(..., description="平均会话时长(分钟)")


class LearningMetrics(BaseModel):
    """学习指标模式"""
    content_accessed: int = Field(..., description="访问内容数")
    completed_content: int = Field(..., description="完成内容数")
    average_completion_rate: float = Field(..., description="平均完成率")
    total_learning_time: int = Field(..., description="总学习时间(分钟)")


class PerformanceMetrics(BaseModel):
    """性能指标模式"""
    average_load_time: Optional[float] = Field(None, description="平均加载时间(毫秒)")
    average_response_time: Optional[float] = Field(None, description="平均响应时间(毫秒)")
    error_count: int = Field(0, description="错误次数")


class PeriodInfo(BaseModel):
    """时间段信息模式"""
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")


class AnalyticsResponse(BaseModel):
    """用户分析响应模式"""
    user_id: str = Field(..., description="用户ID")
    period: PeriodInfo = Field(..., description="时间段信息")
    engagement: EngagementMetrics = Field(..., description="参与度指标")
    learning: LearningMetrics = Field(..., description="学习指标")
    devices: Dict[str, Any] = Field(..., description="设备使用统计")
    activity_patterns: Dict[str, Any] = Field(..., description="活动模式")
    content_preferences: Dict[str, Any] = Field(..., description="内容偏好")
    performance: PerformanceMetrics = Field(..., description="性能指标")
    generated_at: str = Field(..., description="生成时间")
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "period": {
                    "start_date": "2024-01-01T00:00:00",
                    "end_date": "2024-01-31T23:59:59"
                },
                "engagement": {
                    "total_events": 150,
                    "total_sessions": 25,
                    "total_time_minutes": 1200,
                    "average_session_duration": 48.0
                },
                "learning": {
                    "content_accessed": 20,
                    "completed_content": 15,
                    "average_completion_rate": 85.5,
                    "total_learning_time": 800
                },
                "devices": {
                    "desktop": 60.0,
                    "mobile": 35.0,
                    "tablet": 5.0
                },
                "activity_patterns": {
                    "peak_hours": [14, 20],
                    "most_active_days": ["Tuesday", "Thursday"]
                },
                "content_preferences": {
                    "video": 45.0,
                    "text": 30.0,
                    "interactive": 25.0
                },
                "performance": {
                    "average_load_time": 1200.5,
                    "average_response_time": 800.3,
                    "error_count": 2
                },
                "generated_at": "2024-02-01T10:30:00"
            }
        }


class UserInsightResponse(BaseModel):
    """用户洞察响应模式"""
    user_id: str = Field(..., description="用户ID")
    engagement_score: float = Field(..., ge=0, le=100, description="参与度得分(0-100)")
    learning_velocity: float = Field(..., ge=0, description="学习速度")
    preferred_content_types: List[str] = Field(..., description="偏好内容类型")
    peak_activity_hours: List[int] = Field(..., description="活跃时间段")
    device_preferences: Dict[str, float] = Field(..., description="设备偏好")
    performance_trend: str = Field(..., description="性能趋势")
    recommendations: List[str] = Field(..., description="个性化建议")
    generated_at: datetime = Field(..., description="生成时间")
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "engagement_score": 78.5,
                "learning_velocity": 12.3,
                "preferred_content_types": ["video", "interactive"],
                "peak_activity_hours": [14, 20],
                "device_preferences": {
                    "desktop": 65.0,
                    "mobile": 35.0
                },
                "performance_trend": "improving",
                "recommendations": [
                    "建议在14-15点时间段安排重要学习",
                    "可以尝试更多交互式内容"
                ],
                "generated_at": "2024-02-01T10:30:00"
            }
        }


class SystemUserStats(BaseModel):
    """系统用户统计模式"""
    total_users: int = Field(..., description="总用户数")
    active_users: int = Field(..., description="活跃用户数")
    new_users: int = Field(..., description="新用户数")
    returning_users: int = Field(..., description="回访用户数")
    by_role: Dict[str, int] = Field(..., description="按角色统计")


class SystemContentStats(BaseModel):
    """系统内容统计模式"""
    total_content_accessed: int = Field(..., description="总内容访问数")
    unique_content_accessed: int = Field(..., description="唯一内容访问数")
    average_completion_rate: float = Field(..., description="平均完成率")
    popular_content_types: List[Dict[str, Any]] = Field(..., description="热门内容类型")


class SystemPerformanceStats(BaseModel):
    """系统性能统计模式"""
    average_response_time: float = Field(..., description="平均响应时间")
    error_rate: float = Field(..., description="错误率")
    uptime_percentage: float = Field(..., description="正常运行时间百分比")
    peak_concurrent_users: int = Field(..., description="峰值并发用户数")


class SystemAnalyticsResponse(BaseModel):
    """系统分析响应模式"""
    period: PeriodInfo = Field(..., description="时间段信息")
    users: SystemUserStats = Field(..., description="用户统计")
    content: SystemContentStats = Field(..., description="内容统计")
    performance: SystemPerformanceStats = Field(..., description="性能统计")
    platforms: Dict[str, Any] = Field(..., description="平台统计")
    geography: Dict[str, Any] = Field(..., description="地理分布")
    generated_at: str = Field(..., description="生成时间")


class RealTimeMetrics(BaseModel):
    """实时指标模式"""
    active_users: int = Field(..., description="活跃用户数")
    current_sessions: int = Field(..., description="当前会话数")
    recent_events: int = Field(..., description="最近事件数")
    performance: Dict[str, float] = Field(..., description="性能指标")


class SystemHealthStatus(BaseModel):
    """系统健康状态模式"""
    status: str = Field(..., description="系统状态")
    metrics: Dict[str, Any] = Field(..., description="健康指标")
    alerts: List[Dict[str, Any]] = Field(..., description="告警信息")


class RealTimeDashboardResponse(BaseModel):
    """实时仪表板响应模式"""
    timestamp: str = Field(..., description="时间戳")
    real_time: RealTimeMetrics = Field(..., description="实时指标")
    trends: Dict[str, Any] = Field(..., description="趋势数据")
    system_health: SystemHealthStatus = Field(..., description="系统健康状态")


class EventTypeStats(BaseModel):
    """事件类型统计模式"""
    event_type: str = Field(..., description="事件类型")
    count: int = Field(..., description="事件数量")
    percentage: float = Field(..., description="占比百分比")


class ActivityHourStats(BaseModel):
    """活动时间统计模式"""
    hour: int = Field(..., ge=0, le=23, description="小时(0-23)")
    event_count: int = Field(..., description="事件数量")
    user_count: int = Field(..., description="用户数量")
    
    @validator('hour')
    def validate_hour(cls, v):
        if not 0 <= v <= 23:
            raise ValueError('小时必须在0-23之间')
        return v


class ContentAccessStats(BaseModel):
    """内容访问统计模式"""
    content_type: str = Field(..., description="内容类型")
    content_id: str = Field(..., description="内容ID")
    access_count: int = Field(..., description="访问次数")
    unique_users: int = Field(..., description="唯一用户数")
    average_completion: float = Field(..., description="平均完成率")
    total_time_spent: int = Field(..., description="总花费时间(分钟)")


class GeographicStats(BaseModel):
    """地理统计模式"""
    country: Optional[str] = Field(None, description="国家")
    region: Optional[str] = Field(None, description="地区")
    city: Optional[str] = Field(None, description="城市")
    user_count: int = Field(..., description="用户数量")
    percentage: float = Field(..., description="占比百分比")


class DeviceStats(BaseModel):
    """设备统计模式"""
    device_type: str = Field(..., description="设备类型")
    browser_name: Optional[str] = Field(None, description="浏览器名称")
    os_name: Optional[str] = Field(None, description="操作系统名称")
    user_count: int = Field(..., description="用户数量")
    session_count: int = Field(..., description="会话数量")
    percentage: float = Field(..., description="占比百分比")


class UserActivitySummary(BaseModel):
    """用户活动摘要模式"""
    user_id: str = Field(..., description="用户ID")
    total_sessions: int = Field(..., description="总会话数")
    total_events: int = Field(..., description="总事件数")
    total_time_minutes: int = Field(..., description="总时间(分钟)")
    last_activity: datetime = Field(..., description="最后活动时间")
    engagement_score: Optional[float] = Field(None, description="参与度得分")


class LearningPathAnalysis(BaseModel):
    """学习路径分析模式"""
    user_id: str = Field(..., description="用户ID")
    content_sequence: List[Dict[str, Any]] = Field(..., description="内容序列")
    completion_pattern: str = Field(..., description="完成模式")
    difficulty_progression: str = Field(..., description="难度进展")
    time_efficiency: float = Field(..., description="时间效率")
    recommendations: List[str] = Field(..., description="路径建议")


class AlertDefinition(BaseModel):
    """告警定义模式"""
    alert_type: str = Field(..., description="告警类型")
    threshold: float = Field(..., description="阈值")
    severity: str = Field(..., description="严重程度")
    message_template: str = Field(..., description="消息模板")
    is_enabled: bool = Field(True, description="是否启用")


class CustomMetricDefinition(BaseModel):
    """自定义指标定义模式"""
    metric_name: str = Field(..., description="指标名称")
    metric_type: str = Field(..., description="指标类型")
    calculation_method: str = Field(..., description="计算方法")
    filters: Optional[Dict[str, Any]] = Field(None, description="筛选条件")
    aggregation_period: str = Field("daily", description="聚合周期")
    is_active: bool = Field(True, description="是否激活")


class AnalyticsExportRequest(BaseModel):
    """分析数据导出请求模式"""
    export_type: str = Field(..., description="导出类型")
    format: str = Field("json", description="导出格式")
    start_date: Optional[datetime] = Field(None, description="开始日期")
    end_date: Optional[datetime] = Field(None, description="结束日期")
    filters: Optional[Dict[str, Any]] = Field(None, description="筛选条件")
    include_personal_data: bool = Field(False, description="是否包含个人数据")
    
    @validator('format')
    def validate_format(cls, v):
        allowed_formats = ['json', 'csv', 'xlsx', 'pdf']
        if v not in allowed_formats:
            raise ValueError(f'格式必须是以下之一: {", ".join(allowed_formats)}')
        return v
    
    @validator('export_type')
    def validate_export_type(cls, v):
        allowed_types = ['user_analytics', 'system_analytics', 'learning_progress', 'events']
        if v not in allowed_types:
            raise ValueError(f'导出类型必须是以下之一: {", ".join(allowed_types)}')
        return v