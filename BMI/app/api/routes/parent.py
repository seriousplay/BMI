"""
家长管理API路由
Parent Management API Routes
"""

from typing import List, Optional
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.database import get_db
from app.services.parent_service import ParentManagementService
from app.schemas.parent import (
    ParentProfileCreate, ParentProfileUpdate, ParentProfileResponse,
    ParentChildCreate, ParentChildResponse, ParentNotificationResponse,
    ParentTeacherCommunicationCreate, ParentTeacherCommunicationResponse,
    ParentEngagementCreate, ParentEngagementResponse, ParentDashboardResponse
)
from app.models.user import User, UserRole
from app.models.parent import ParentNotificationType

router = APIRouter(prefix="/parents", tags=["parents"])


@router.post("/profile", response_model=ParentProfileResponse)
async def create_parent_profile(
    profile_data: ParentProfileCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建家长档案"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有家长才能创建家长档案"
        )
    
    service = ParentManagementService(db)
    
    try:
        result = await service.create_parent_profile(
            user_id=current_user.id,
            profile_data=profile_data.dict()
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/profile", response_model=ParentProfileResponse)
async def update_parent_profile(
    profile_data: ParentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新家长档案"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    try:
        # 获取家长档案ID
        parent_profile = await db.query(ParentProfile).filter(
            ParentProfile.user_id == current_user.id
        ).first()
        
        if not parent_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="家长档案不存在"
            )
        
        result = await service.update_parent_profile(
            parent_id=parent_profile.id,
            update_data=profile_data.dict(exclude_unset=True)
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/children", response_model=ParentChildResponse)
async def add_child_relationship(
    child_data: ParentChildCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """添加家长-孩子关系"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    try:
        # 获取家长档案ID
        parent_profile = await db.query(ParentProfile).filter(
            ParentProfile.user_id == current_user.id
        ).first()
        
        if not parent_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="请先创建家长档案"
            )
        
        result = await service.add_child_relationship(
            parent_id=parent_profile.id,
            child_id=child_data.child_id,
            relationship=child_data.relationship,
            is_primary_contact=child_data.is_primary_contact,
            has_pickup_permission=child_data.has_pickup_permission,
            has_academic_access=child_data.has_academic_access,
            notes=child_data.notes
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/notifications", response_model=List[ParentNotificationResponse])
async def get_parent_notifications(
    unread_only: bool = Query(False, description="是否只显示未读通知"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
    offset: int = Query(0, ge=0, description="偏移量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取家长通知列表"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    notifications = await service.get_parent_notifications(
        parent_id=parent_profile.id,
        unread_only=unread_only,
        limit=limit,
        offset=offset
    )
    
    return notifications


@router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """标记通知为已读"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    success = await service.mark_notification_read(
        notification_id=notification_id,
        parent_id=parent_profile.id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="通知不存在"
        )
    
    return {"success": True}


@router.get("/children/{child_id}/progress")
async def get_child_academic_progress(
    child_id: UUID,
    subject: Optional[str] = Query(None, description="学科筛选"),
    period: Optional[str] = Query(None, description="时间段筛选"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取孩子的学习进度"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    try:
        progress = await service.get_child_academic_progress(
            parent_id=parent_profile.id,
            child_id=child_id,
            subject=subject,
            period=period
        )
        return progress
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post("/communications", response_model=ParentTeacherCommunicationResponse)
async def create_teacher_communication(
    communication_data: ParentTeacherCommunicationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建与教师的沟通"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    try:
        result = await service.create_teacher_communication(
            parent_id=parent_profile.id,
            teacher_id=communication_data.teacher_id,
            child_id=communication_data.child_id,
            subject=communication_data.subject,
            content=communication_data.content,
            communication_type=communication_data.communication_type,
            is_urgent=communication_data.is_urgent,
            requires_response=communication_data.requires_response,
            attachments=communication_data.attachments
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get("/communications", response_model=List[ParentTeacherCommunicationResponse])
async def get_teacher_communications(
    child_id: Optional[UUID] = Query(None, description="孩子ID筛选"),
    status: Optional[str] = Query(None, description="状态筛选"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
    offset: int = Query(0, ge=0, description="偏移量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取与教师的沟通记录"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    communications = await service.get_teacher_communications(
        parent_id=parent_profile.id,
        child_id=child_id,
        status=status,
        limit=limit,
        offset=offset
    )
    
    return communications


@router.post("/engagements", response_model=ParentEngagementResponse)
async def record_engagement(
    engagement_data: ParentEngagementCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """记录家长参与活动"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    result = await service.record_engagement(
        parent_id=parent_profile.id,
        child_id=engagement_data.child_id,
        activity_type=engagement_data.activity_type,
        activity_name=engagement_data.activity_name,
        activity_date=engagement_data.activity_date,
        attendance_status=engagement_data.attendance_status,
        participation_level=engagement_data.participation_level,
        feedback=engagement_data.feedback,
        duration_minutes=engagement_data.duration_minutes,
        satisfaction_rating=engagement_data.satisfaction_rating
    )
    
    return result


@router.get("/dashboard", response_model=ParentDashboardResponse)
async def get_parent_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取家长仪表板统计信息"""
    
    if current_user.role != UserRole.PARENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    service = ParentManagementService(db)
    
    # 获取家长档案ID
    parent_profile = await db.query(ParentProfile).filter(
        ParentProfile.user_id == current_user.id
    ).first()
    
    if not parent_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="家长档案不存在"
        )
    
    try:
        dashboard_stats = await service.get_parent_dashboard_stats(
            parent_id=parent_profile.id
        )
        return dashboard_stats
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# 教师专用端点 - 为教师提供向家长发送通知的功能
@router.post("/notifications/send")
async def send_parent_notification(
    parent_id: UUID,
    title: str,
    message: str,
    notification_type: ParentNotificationType,
    child_id: Optional[UUID] = None,
    priority: str = "normal",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """教师向家长发送通知（仅限教师使用）"""
    
    if current_user.role != UserRole.TEACHER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有教师可以发送家长通知"
        )
    
    service = ParentManagementService(db)
    
    result = await service.create_parent_notification(
        parent_id=parent_id,
        title=title,
        message=message,
        notification_type=notification_type,
        child_id=child_id,
        priority=priority
    )
    
    return result


# 管理员端点 - 批量操作和统计
@router.get("/admin/stats")
async def get_parent_system_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取家长系统统计信息（仅限管理员）"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 统计家长总数、活跃家长数、平均参与度等
    total_parents = await db.execute(
        db.query(func.count(ParentProfile.id))
    )
    
    active_parents = await db.execute(
        db.query(func.count(ParentProfile.id))
        .filter(ParentProfile.last_login_at >= datetime.utcnow() - timedelta(days=30))
    )
    
    avg_involvement = await db.execute(
        db.query(func.avg(ParentProfile.involvement_level))
    )
    
    return {
        "total_parents": total_parents.scalar() or 0,
        "active_parents": active_parents.scalar() or 0,
        "average_involvement_level": round(avg_involvement.scalar() or 0, 2),
        "generated_at": datetime.utcnow().isoformat()
    }