"""
家长管理数据模式
Parent Management Schemas
"""

from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, validator

from app.models.parent import ParentRelationship, CommunicationPreference, ParentNotificationType


class ParentProfileBase(BaseModel):
    """家长档案基础模式"""
    occupation: Optional[str] = Field(None, max_length=100, description="职业")
    company: Optional[str] = Field(None, max_length=200, description="工作单位")
    education_level: Optional[str] = Field(None, max_length=50, description="教育程度")
    emergency_contact_name: Optional[str] = Field(None, max_length=50, description="紧急联系人姓名")
    emergency_contact_phone: Optional[str] = Field(None, max_length=20, description="紧急联系人电话")
    home_address: Optional[str] = Field(None, description="家庭地址")
    work_address: Optional[str] = Field(None, description="工作地址")
    preferred_communication: Optional[List[CommunicationPreference]] = Field(None, description="首选沟通方式")
    available_times: Optional[Dict[str, Any]] = Field(None, description="可联系时间段")
    language_preference: str = Field("zh", max_length=10, description="语言偏好")
    family_structure: Optional[Dict[str, Any]] = Field(None, description="家庭结构信息")
    siblings_info: Optional[Dict[str, Any]] = Field(None, description="兄弟姐妹信息")
    educational_goals: Optional[str] = Field(None, description="教育目标")
    parenting_style: Optional[str] = Field(None, max_length=50, description="教育方式")
    concerns_and_expectations: Optional[str] = Field(None, description="关注点和期望")
    involvement_level: int = Field(3, ge=1, le=5, description="参与程度(1-5)")
    volunteer_interests: Optional[List[str]] = Field(None, description="志愿活动兴趣")


class ParentProfileCreate(ParentProfileBase):
    """创建家长档案请求模式"""
    pass


class ParentProfileUpdate(BaseModel):
    """更新家长档案请求模式"""
    occupation: Optional[str] = Field(None, max_length=100)
    company: Optional[str] = Field(None, max_length=200)
    education_level: Optional[str] = Field(None, max_length=50)
    emergency_contact_name: Optional[str] = Field(None, max_length=50)
    emergency_contact_phone: Optional[str] = Field(None, max_length=20)
    home_address: Optional[str] = None
    work_address: Optional[str] = None
    preferred_communication: Optional[List[CommunicationPreference]] = None
    available_times: Optional[Dict[str, Any]] = None
    language_preference: Optional[str] = Field(None, max_length=10)
    family_structure: Optional[Dict[str, Any]] = None
    siblings_info: Optional[Dict[str, Any]] = None
    educational_goals: Optional[str] = None
    parenting_style: Optional[str] = Field(None, max_length=50)
    concerns_and_expectations: Optional[str] = None
    involvement_level: Optional[int] = Field(None, ge=1, le=5)
    volunteer_interests: Optional[List[str]] = None


class ParentProfileResponse(BaseModel):
    """家长档案响应模式"""
    id: str
    user_id: str
    occupation: Optional[str]
    company: Optional[str]
    education_level: Optional[str]
    involvement_level: int
    language_preference: str
    total_children: int
    active_children: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ParentChildBase(BaseModel):
    """家长-孩子关系基础模式"""
    child_id: UUID = Field(..., description="孩子用户ID")
    relationship: ParentRelationship = Field(..., description="关系类型")
    is_primary_contact: bool = Field(False, description="是否为主要联系人")
    has_pickup_permission: bool = Field(True, description="是否有接送权限")
    has_academic_access: bool = Field(True, description="是否可查看学习信息")
    notes: Optional[str] = Field(None, description="备注")


class ParentChildCreate(ParentChildBase):
    """添加家长-孩子关系请求模式"""
    pass


class ParentChildResponse(BaseModel):
    """家长-孩子关系响应模式"""
    parent_id: str
    child_id: str
    relationship: str
    is_primary_contact: bool
    has_pickup_permission: bool
    has_academic_access: bool
    verified_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ParentNotificationResponse(BaseModel):
    """家长通知响应模式"""
    id: str
    title: str
    message: str
    type: str
    child_id: Optional[str]
    is_read: bool
    priority: str
    created_at: datetime
    read_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ParentTeacherCommunicationBase(BaseModel):
    """家长-教师沟通基础模式"""
    teacher_id: UUID = Field(..., description="教师ID")
    child_id: UUID = Field(..., description="学生ID")
    subject: str = Field(..., max_length=200, description="主题")
    content: str = Field(..., description="沟通内容")
    communication_type: str = Field("inquiry", max_length=50, description="沟通类型")
    is_urgent: bool = Field(False, description="是否紧急")
    requires_response: bool = Field(True, description="是否需要回复")
    attachments: Optional[Dict[str, Any]] = Field(None, description="附件信息")


class ParentTeacherCommunicationCreate(ParentTeacherCommunicationBase):
    """创建家长-教师沟通请求模式"""
    pass


class ParentTeacherCommunicationResponse(BaseModel):
    """家长-教师沟通响应模式"""
    id: str
    teacher_id: str
    child_id: str
    subject: str
    content: str
    communication_type: str
    status: str
    is_urgent: bool
    requires_response: bool
    response_deadline: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ParentEngagementBase(BaseModel):
    """家长参与度基础模式"""
    child_id: UUID = Field(..., description="孩子ID")
    activity_type: str = Field(..., max_length=50, description="活动类型")
    activity_name: str = Field(..., max_length=200, description="活动名称")
    activity_date: datetime = Field(..., description="活动日期")
    attendance_status: str = Field(..., max_length=20, description="出席状态")
    participation_level: Optional[int] = Field(None, ge=1, le=5, description="参与程度(1-5)")
    feedback: Optional[str] = Field(None, description="反馈意见")
    duration_minutes: Optional[int] = Field(None, ge=0, description="参与时长(分钟)")
    satisfaction_rating: Optional[int] = Field(None, ge=1, le=5, description="满意度评分(1-5)")


class ParentEngagementCreate(ParentEngagementBase):
    """记录家长参与活动请求模式"""
    pass


class ParentEngagementResponse(BaseModel):
    """家长参与活动响应模式"""
    id: str
    activity_type: str
    activity_name: str
    attendance_status: str
    participation_level: Optional[int]
    satisfaction_rating: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class StudentProgressReport(BaseModel):
    """学生进度报告模式"""
    id: str
    subject: str
    period: str
    current_grade: Optional[float]
    grade_trend: Optional[str]
    class_ranking: Optional[int]
    grade_ranking: Optional[int]
    attendance_rate: Optional[float]
    homework_completion_rate: Optional[float]
    participation_score: Optional[int]
    strengths: Optional[List[str]]
    areas_for_improvement: Optional[List[str]]
    teacher_comments: Optional[str]
    recommendations: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True


class StudentAssignmentSummary(BaseModel):
    """学生作业摘要模式"""
    assignment_title: str
    score: Optional[int]
    grade_percentage: Optional[int]
    status: str
    submitted_at: datetime
    feedback: Optional[str]


class ChildAcademicProgress(BaseModel):
    """孩子学习进度模式"""
    child_id: str
    reports: List[StudentProgressReport]
    recent_assignments: List[StudentAssignmentSummary]


class ParentChildInfo(BaseModel):
    """家长孩子信息模式"""
    id: str
    name: str
    relationship: str
    is_primary_contact: bool


class ParentInfo(BaseModel):
    """家长信息模式"""
    id: str
    total_children: int
    active_children: int
    involvement_level: int
    language_preference: str


class NotificationSummary(BaseModel):
    """通知摘要模式"""
    unread_count: int


class RecentActivity(BaseModel):
    """最近活动模式"""
    activity_name: str
    activity_type: str
    activity_date: datetime
    attendance_status: str


class ParentDashboardResponse(BaseModel):
    """家长仪表板响应模式"""
    parent_info: ParentInfo
    children: List[ParentChildInfo]
    notifications: NotificationSummary
    recent_activities: List[RecentActivity]
    
    class Config:
        from_attributes = True


class TeacherNotificationCreate(BaseModel):
    """教师创建家长通知请求模式"""
    parent_id: UUID = Field(..., description="家长ID")
    title: str = Field(..., max_length=200, description="通知标题")
    message: str = Field(..., description="通知内容")
    notification_type: ParentNotificationType = Field(..., description="通知类型")
    child_id: Optional[UUID] = Field(None, description="相关孩子ID")
    priority: str = Field("normal", description="优先级")
    
    @validator("priority")
    def validate_priority(cls, v):
        if v not in ["low", "normal", "high", "urgent"]:
            raise ValueError("优先级必须是 low, normal, high, urgent 之一")
        return v


class SystemStatsResponse(BaseModel):
    """系统统计响应模式"""
    total_parents: int
    active_parents: int
    average_involvement_level: float
    generated_at: datetime
    
    class Config:
        from_attributes = True


# 高级功能模式

class ParentCommunicationPreferences(BaseModel):
    """家长沟通偏好设置"""
    email_notifications: bool = Field(True, description="邮件通知")
    sms_notifications: bool = Field(False, description="短信通知")
    app_notifications: bool = Field(True, description="应用通知")
    notification_types: List[ParentNotificationType] = Field(
        default_factory=lambda: list(ParentNotificationType),
        description="接收的通知类型"
    )
    quiet_hours_start: Optional[str] = Field(None, description="免打扰开始时间")
    quiet_hours_end: Optional[str] = Field(None, description="免打扰结束时间")
    emergency_contact_only: bool = Field(False, description="仅紧急联系")


class ParentReportPreferences(BaseModel):
    """家长报告偏好设置"""
    frequency: str = Field("weekly", description="报告频率: daily, weekly, monthly")
    subjects: Optional[List[str]] = Field(None, description="关注的学科")
    include_comparisons: bool = Field(True, description="是否包含同龄比较")
    detailed_feedback: bool = Field(True, description="是否需要详细反馈")
    language: str = Field("zh", description="报告语言")
    
    @validator("frequency")
    def validate_frequency(cls, v):
        if v not in ["daily", "weekly", "monthly"]:
            raise ValueError("频率必须是 daily, weekly, monthly 之一")
        return v


class BulkNotificationRequest(BaseModel):
    """批量通知请求模式（管理员使用）"""
    parent_ids: List[UUID] = Field(..., description="家长ID列表")
    title: str = Field(..., max_length=200, description="通知标题")
    message: str = Field(..., description="通知内容")
    notification_type: ParentNotificationType = Field(..., description="通知类型")
    priority: str = Field("normal", description="优先级")
    send_via_email: bool = Field(False, description="是否通过邮件发送")
    send_via_sms: bool = Field(False, description="是否通过短信发送")
    scheduled_at: Optional[datetime] = Field(None, description="定时发送时间")


class ParentAnalyticsResponse(BaseModel):
    """家长数据分析响应模式"""
    parent_id: str
    engagement_score: float
    communication_frequency: int
    last_login_days_ago: Optional[int]
    children_performance_summary: Dict[str, Any]
    recommended_actions: List[str]
    generated_at: datetime
    
    class Config:
        from_attributes = True