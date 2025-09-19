"""
用户行为分析数据模型
User Behavior Analytics Models
"""

from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, Text, JSON, ForeignKey, Index, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property

from app.core.database import BaseModel, AuditMixin
from app.models.user import UserRole
import enum


class EventType(str, enum.Enum):
    """事件类型枚举"""
    LOGIN = "login"
    LOGOUT = "logout"
    PAGE_VIEW = "page_view"
    API_CALL = "api_call"
    CONTENT_ACCESS = "content_access"
    ASSIGNMENT_START = "assignment_start"
    ASSIGNMENT_SUBMIT = "assignment_submit"
    QUIZ_ATTEMPT = "quiz_attempt"
    VIDEO_WATCH = "video_watch"
    DOCUMENT_DOWNLOAD = "document_download"
    SEARCH_QUERY = "search_query"
    INTERACTION = "interaction"
    ERROR = "error"
    PERFORMANCE_METRIC = "performance_metric"


class SessionStatus(str, enum.Enum):
    """会话状态枚举"""
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"


class UserBehaviorEvent(BaseModel, AuditMixin):
    """用户行为事件记录"""
    __tablename__ = "user_behavior_events"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4, comment="事件ID")
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, comment="用户ID")
    session_id = Column(String(64), nullable=False, comment="会话ID")
    
    # 事件基本信息
    event_type = Column(SQLEnum(EventType), nullable=False, comment="事件类型")
    event_name = Column(String(100), nullable=False, comment="事件名称")
    event_description = Column(Text, nullable=True, comment="事件描述")
    
    # 页面/端点信息
    page_url = Column(String(500), nullable=True, comment="页面URL")
    page_title = Column(String(200), nullable=True, comment="页面标题")
    referrer_url = Column(String(500), nullable=True, comment="来源页面")
    api_endpoint = Column(String(200), nullable=True, comment="API端点")
    http_method = Column(String(10), nullable=True, comment="HTTP方法")
    
    # 设备和浏览器信息
    user_agent = Column(String(500), nullable=True, comment="用户代理")
    ip_address = Column(String(45), nullable=True, comment="IP地址")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    browser_name = Column(String(50), nullable=True, comment="浏览器名称")
    browser_version = Column(String(50), nullable=True, comment="浏览器版本")
    screen_resolution = Column(String(20), nullable=True, comment="屏幕分辨率")
    
    # 性能指标
    load_time = Column(Float, nullable=True, comment="页面加载时间(毫秒)")
    response_time = Column(Float, nullable=True, comment="API响应时间(毫秒)")
    
    # 交互数据
    interaction_data = Column(JSON, nullable=True, comment="交互数据")
    event_properties = Column(JSON, nullable=True, comment="事件属性")
    
    # 地理位置信息
    country = Column(String(100), nullable=True, comment="国家")
    region = Column(String(100), nullable=True, comment="地区")
    city = Column(String(100), nullable=True, comment="城市")
    
    # 时间戳
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, comment="事件时间戳")
    
    # 关联关系
    user = relationship("User", back_populates="behavior_events")
    
    # 索引
    __table_args__ = (
        Index('idx_user_behavior_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_user_behavior_event_type_timestamp', 'event_type', 'timestamp'),
        Index('idx_user_behavior_session', 'session_id', 'timestamp'),
    )


class UserSession(BaseModel, AuditMixin):
    """用户会话记录"""
    __tablename__ = "user_sessions"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4, comment="会话ID")
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, comment="用户ID")
    session_token = Column(String(64), nullable=False, unique=True, comment="会话令牌")
    
    # 会话基本信息
    start_time = Column(DateTime, nullable=False, default=datetime.utcnow, comment="会话开始时间")
    end_time = Column(DateTime, nullable=True, comment="会话结束时间")
    last_activity = Column(DateTime, nullable=False, default=datetime.utcnow, comment="最后活动时间")
    duration_minutes = Column(Integer, nullable=True, comment="会话时长(分钟)")
    status = Column(SQLEnum(SessionStatus), nullable=False, default=SessionStatus.ACTIVE, comment="会话状态")
    
    # 设备信息
    user_agent = Column(String(500), nullable=True, comment="用户代理")
    ip_address = Column(String(45), nullable=True, comment="IP地址")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    
    # 会话统计
    page_views = Column(Integer, default=0, comment="页面浏览数")
    api_calls = Column(Integer, default=0, comment="API调用数")
    events_count = Column(Integer, default=0, comment="事件总数")
    
    # 关联关系
    user = relationship("User", back_populates="sessions")
    
    # 索引
    __table_args__ = (
        Index('idx_user_sessions_user_start_time', 'user_id', 'start_time'),
        Index('idx_user_sessions_token', 'session_token'),
        Index('idx_user_sessions_status_last_activity', 'status', 'last_activity'),
    )

    @hybrid_property
    def is_active(self) -> bool:
        """检查会话是否活跃"""
        return self.status == SessionStatus.ACTIVE

    def update_last_activity(self):
        """更新最后活动时间"""
        self.last_activity = datetime.utcnow()

    def calculate_duration(self):
        """计算会话时长"""
        if self.end_time:
            duration = self.end_time - self.start_time
            self.duration_minutes = int(duration.total_seconds() / 60)


class LearningProgress(BaseModel, AuditMixin):
    """学习进度追踪"""
    __tablename__ = "learning_progress"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4, comment="进度ID")
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, comment="用户ID")
    
    # 学习内容信息
    content_type = Column(String(50), nullable=False, comment="内容类型")
    content_id = Column(String(100), nullable=False, comment="内容ID")
    content_title = Column(String(200), nullable=True, comment="内容标题")
    subject = Column(String(100), nullable=True, comment="学科")
    grade_level = Column(String(20), nullable=True, comment="年级")
    
    # 进度信息
    start_time = Column(DateTime, nullable=False, default=datetime.utcnow, comment="开始时间")
    last_accessed = Column(DateTime, nullable=False, default=datetime.utcnow, comment="最后访问时间")
    completion_percentage = Column(Float, default=0.0, comment="完成百分比")
    time_spent_minutes = Column(Integer, default=0, comment="花费时间(分钟)")
    
    # 学习成果
    score = Column(Float, nullable=True, comment="得分")
    max_score = Column(Float, nullable=True, comment="最高分")
    attempts_count = Column(Integer, default=1, comment="尝试次数")
    is_completed = Column(Boolean, default=False, comment="是否完成")
    
    # 学习行为
    interaction_count = Column(Integer, default=0, comment="交互次数")
    hint_used = Column(Integer, default=0, comment="使用提示次数")
    help_requested = Column(Integer, default=0, comment="请求帮助次数")
    
    # 附加数据
    progress_data = Column(JSON, nullable=True, comment="进度详细数据")
    
    # 关联关系
    user = relationship("User", back_populates="learning_progress")
    
    # 索引
    __table_args__ = (
        Index('idx_learning_progress_user_content', 'user_id', 'content_type', 'content_id'),
        Index('idx_learning_progress_subject_grade', 'subject', 'grade_level'),
        Index('idx_learning_progress_completion', 'is_completed', 'completion_percentage'),
    )

    def update_progress(self, time_spent: int, completion: float = None, score: float = None):
        """更新学习进度"""
        self.last_accessed = datetime.utcnow()
        self.time_spent_minutes += time_spent
        
        if completion is not None:
            self.completion_percentage = min(completion, 100.0)
            self.is_completed = self.completion_percentage >= 100.0
        
        if score is not None:
            self.score = score
            if self.max_score is None or score > self.max_score:
                self.max_score = score


class UserPerformanceMetrics(BaseModel, AuditMixin):
    """用户性能指标"""
    __tablename__ = "user_performance_metrics"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4, comment="指标ID")
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, comment="用户ID")
    
    # 时间范围
    date = Column(DateTime, nullable=False, comment="日期")
    period_type = Column(String(20), nullable=False, comment="周期类型(daily/weekly/monthly)")
    
    # 活跃度指标
    session_count = Column(Integer, default=0, comment="会话数")
    total_time_minutes = Column(Integer, default=0, comment="总在线时间(分钟)")
    average_session_duration = Column(Float, default=0.0, comment="平均会话时长(分钟)")
    
    # 学习指标
    content_accessed = Column(Integer, default=0, comment="访问内容数")
    assignments_completed = Column(Integer, default=0, comment="完成作业数")
    quizzes_taken = Column(Integer, default=0, comment="参加测验数")
    average_score = Column(Float, nullable=True, comment="平均得分")
    
    # 互动指标
    page_views = Column(Integer, default=0, comment="页面浏览数")
    api_calls = Column(Integer, default=0, comment="API调用数")
    search_queries = Column(Integer, default=0, comment="搜索查询数")
    
    # 设备使用情况
    desktop_usage_percentage = Column(Float, default=0.0, comment="桌面端使用比例")
    mobile_usage_percentage = Column(Float, default=0.0, comment="移动端使用比例")
    
    # 性能指标
    average_load_time = Column(Float, nullable=True, comment="平均加载时间(毫秒)")
    error_count = Column(Integer, default=0, comment="错误次数")
    
    # 关联关系
    user = relationship("User", back_populates="performance_metrics")
    
    # 索引
    __table_args__ = (
        Index('idx_user_performance_user_date', 'user_id', 'date'),
        Index('idx_user_performance_period_date', 'period_type', 'date'),
    )


class SystemUsageStatistics(BaseModel, AuditMixin):
    """系统使用统计"""
    __tablename__ = "system_usage_statistics"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4, comment="统计ID")
    
    # 时间信息
    date = Column(DateTime, nullable=False, comment="统计日期")
    period_type = Column(String(20), nullable=False, comment="周期类型")
    
    # 用户统计
    total_users = Column(Integer, default=0, comment="总用户数")
    active_users = Column(Integer, default=0, comment="活跃用户数")
    new_users = Column(Integer, default=0, comment="新用户数")
    returning_users = Column(Integer, default=0, comment="回访用户数")
    
    # 按角色统计
    student_count = Column(Integer, default=0, comment="学生数")
    teacher_count = Column(Integer, default=0, comment="教师数")
    parent_count = Column(Integer, default=0, comment="家长数")
    admin_count = Column(Integer, default=0, comment="管理员数")
    
    # 会话统计
    total_sessions = Column(Integer, default=0, comment="总会话数")
    average_session_duration = Column(Float, default=0.0, comment="平均会话时长")
    total_page_views = Column(Integer, default=0, comment="总页面浏览数")
    
    # 内容使用统计
    content_accessed_count = Column(Integer, default=0, comment="内容访问数")
    assignments_submitted = Column(Integer, default=0, comment="作业提交数")
    quizzes_completed = Column(Integer, default=0, comment="测验完成数")
    
    # 系统性能
    average_response_time = Column(Float, nullable=True, comment="平均响应时间")
    error_rate = Column(Float, default=0.0, comment="错误率")
    uptime_percentage = Column(Float, default=100.0, comment="正常运行时间百分比")
    
    # 详细统计数据
    detailed_stats = Column(JSON, nullable=True, comment="详细统计数据")
    
    # 索引
    __table_args__ = (
        Index('idx_system_usage_date_period', 'date', 'period_type'),
    )