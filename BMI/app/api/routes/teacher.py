"""
教师管理API路由
Teacher Management API Routes
"""

from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.database import get_db
from app.schemas.teacher import (
    ClassCreate, ClassUpdate, ClassResponse, JoinClassRequest, ClassStudentResponse,
    AssignmentCreate, AssignmentUpdate, AssignmentResponse,
    SubmissionCreate, SubmissionGradeRequest, SubmissionResponse,
    TeacherProfileCreate, TeacherProfileResponse, TeacherNotificationResponse,
    TeacherDashboardResponse, AssignmentSubmissionsResponse, BulkGradeRequest
)
from app.models.teacher import ClassStatus, AssignmentType, AssignmentStatus, SubmissionStatus
from app.models.user import User, UserRole
from app.services.teacher_service import TeacherManagementService
from app.repositories.teacher_repository import (
    ClassRepository, AssignmentRepository, AssignmentSubmissionRepository,
    TeacherProfileRepository, TeacherNotificationRepository
)
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/teacher", tags=["教师管理"])


def require_teacher_role(current_user: User = Depends(get_current_user)):
    """要求教师权限"""
    if current_user.role != UserRole.TEACHER:
        raise HTTPException(status_code=403, detail="需要教师权限")
    return current_user


def require_student_role(current_user: User = Depends(get_current_user)):
    """要求学生权限"""
    if current_user.role != UserRole.STUDENT:
        raise HTTPException(status_code=403, detail="需要学生权限")
    return current_user


# 教师仪表板
@router.get("/dashboard", response_model=TeacherDashboardResponse)
async def get_teacher_dashboard(
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取教师仪表板数据"""
    teacher_service = TeacherManagementService(db)
    
    try:
        dashboard_data = await teacher_service.get_teacher_dashboard(current_user.id)
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取仪表板数据失败: {str(e)}")


# 班级管理
@router.post("/classes", response_model=dict)
async def create_class(
    class_data: ClassCreate,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """创建班级"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.create_class(
            teacher_id=current_user.id,
            name=class_data.name,
            subject=class_data.subject,
            grade_level=class_data.grade_level,
            description=class_data.description,
            max_students=class_data.max_students,
            class_code=class_data.class_code,
            settings=class_data.settings
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建班级失败: {str(e)}")


@router.get("/classes", response_model=List[ClassResponse])
async def get_teacher_classes(
    status: Optional[ClassStatus] = Query(None, description="班级状态"),
    include_stats: bool = Query(True, description="是否包含统计信息"),
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取教师班级列表"""
    teacher_service = TeacherManagementService(db)
    
    try:
        classes = await teacher_service.get_teacher_classes(
            teacher_id=current_user.id,
            status=status,
            include_stats=include_stats
        )
        return classes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级列表失败: {str(e)}")


@router.get("/classes/{class_id}/students", response_model=List[ClassStudentResponse])
async def get_class_students(
    class_id: UUID,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取班级学生列表"""
    teacher_service = TeacherManagementService(db)
    
    try:
        students = await teacher_service.get_class_students(
            class_id=class_id,
            teacher_id=current_user.id
        )
        return students
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取学生列表失败: {str(e)}")


@router.put("/classes/{class_id}")
async def update_class(
    class_id: UUID,
    class_update: ClassUpdate,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """更新班级信息"""
    class_repo = ClassRepository(db)
    
    # 验证权限
    class_obj = await class_repo.get_by_id(class_id)
    if not class_obj or class_obj.teacher_id != current_user.id:
        raise HTTPException(status_code=404, detail="班级不存在或无权限")
    
    try:
        updated_class = await class_repo.update(
            class_id, class_update.model_dump(exclude_unset=True)
        )
        return updated_class
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新班级失败: {str(e)}")


# 学生加入班级
@router.post("/join-class", response_model=dict)
async def join_class(
    join_request: JoinClassRequest,
    current_user: User = Depends(require_student_role),
    db: AsyncSession = Depends(get_db)
):
    """学生加入班级"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.join_class_by_code(
            student_id=current_user.id,
            class_code=join_request.class_code
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"加入班级失败: {str(e)}")


@router.get("/student/classes", response_model=List[ClassResponse])
async def get_student_classes(
    current_user: User = Depends(require_student_role),
    db: AsyncSession = Depends(get_db)
):
    """获取学生所在的班级列表"""
    class_repo = ClassRepository(db)
    
    try:
        classes = await class_repo.get_student_classes(current_user.id)
        return classes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级列表失败: {str(e)}")


# 作业管理
@router.post("/classes/{class_id}/assignments", response_model=dict)
async def create_assignment(
    class_id: UUID,
    assignment_data: AssignmentCreate,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """创建作业"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.create_assignment(
            teacher_id=current_user.id,
            class_id=class_id,
            title=assignment_data.title,
            assignment_type=assignment_data.assignment_type,
            description=assignment_data.description,
            due_date=assignment_data.due_date,
            total_points=assignment_data.total_points,
            content=assignment_data.content,
            instructions=assignment_data.instructions,
            auto_publish=assignment_data.auto_publish
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建作业失败: {str(e)}")


@router.get("/assignments", response_model=List[AssignmentResponse])
async def get_teacher_assignments(
    status: Optional[AssignmentStatus] = Query(None, description="作业状态"),
    days: int = Query(30, ge=1, le=365, description="查询天数"),
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取教师作业列表"""
    assignment_repo = AssignmentRepository(db)
    
    try:
        assignments = await assignment_repo.get_teacher_assignments(
            teacher_id=current_user.id,
            status=status,
            days=days
        )
        return assignments
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取作业列表失败: {str(e)}")


@router.get("/classes/{class_id}/assignments", response_model=List[AssignmentResponse])
async def get_class_assignments(
    class_id: UUID,
    status: Optional[AssignmentStatus] = Query(None, description="作业状态"),
    assignment_type: Optional[AssignmentType] = Query(None, description="作业类型"),
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取班级作业列表"""
    # 验证权限
    class_repo = ClassRepository(db)
    class_obj = await class_repo.get_by_id(class_id)
    if not class_obj or class_obj.teacher_id != current_user.id:
        raise HTTPException(status_code=404, detail="班级不存在或无权限")
    
    assignment_repo = AssignmentRepository(db)
    
    try:
        assignments = await assignment_repo.get_class_assignments(
            class_id=class_id,
            status=status,
            assignment_type=assignment_type
        )
        return assignments
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取作业列表失败: {str(e)}")


@router.post("/assignments/{assignment_id}/publish", response_model=dict)
async def publish_assignment(
    assignment_id: UUID,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """发布作业"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.publish_assignment(
            assignment_id=assignment_id,
            teacher_id=current_user.id
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"发布作业失败: {str(e)}")


@router.get("/assignments/{assignment_id}/submissions", response_model=AssignmentSubmissionsResponse)
async def get_assignment_submissions(
    assignment_id: UUID,
    status: Optional[SubmissionStatus] = Query(None, description="提交状态"),
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取作业提交情况"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.get_assignment_submissions(
            assignment_id=assignment_id,
            teacher_id=current_user.id,
            status=status
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取提交情况失败: {str(e)}")


@router.post("/submissions/{submission_id}/grade", response_model=dict)
async def grade_submission(
    submission_id: UUID,
    grade_request: SubmissionGradeRequest,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """评分作业提交"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.grade_submission(
            submission_id=submission_id,
            teacher_id=current_user.id,
            score=grade_request.score,
            feedback=grade_request.feedback,
            grading_details=grade_request.grading_details
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"评分失败: {str(e)}")


# 学生作业相关接口
@router.get("/student/assignments", response_model=List[AssignmentResponse])
async def get_student_assignments(
    status: Optional[str] = Query(None, description="作业状态过滤"),
    include_submissions: bool = Query(True, description="是否包含提交信息"),
    current_user: User = Depends(require_student_role),
    db: AsyncSession = Depends(get_db)
):
    """获取学生作业列表"""
    teacher_service = TeacherManagementService(db)
    
    try:
        assignments = await teacher_service.get_student_assignments(
            student_id=current_user.id,
            status=status,
            include_submissions=include_submissions
        )
        return assignments
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取作业列表失败: {str(e)}")


@router.post("/assignments/{assignment_id}/submit", response_model=dict)
async def submit_assignment(
    assignment_id: UUID,
    submission_data: SubmissionCreate,
    current_user: User = Depends(require_student_role),
    db: AsyncSession = Depends(get_db)
):
    """学生提交作业"""
    teacher_service = TeacherManagementService(db)
    
    try:
        result = await teacher_service.submit_assignment(
            assignment_id=assignment_id,
            student_id=current_user.id,
            content=submission_data.content,
            attachments=submission_data.attachments,
            submission_text=submission_data.submission_text
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"提交作业失败: {str(e)}")


# 教师档案管理
@router.post("/profile", response_model=TeacherProfileResponse)
async def create_teacher_profile(
    profile_data: TeacherProfileCreate,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """创建教师档案"""
    profile_repo = TeacherProfileRepository(db)
    
    try:
        profile = await profile_repo.create_or_update_profile(
            user_id=current_user.id,
            profile_data=profile_data.model_dump(exclude_unset=True)
        )
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建教师档案失败: {str(e)}")


@router.get("/profile", response_model=TeacherProfileResponse)
async def get_teacher_profile(
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取教师档案"""
    profile_repo = TeacherProfileRepository(db)
    
    profile = await profile_repo.get_by_user_id(current_user.id)
    if not profile:
        raise HTTPException(status_code=404, detail="教师档案不存在")
    
    return profile


@router.put("/profile", response_model=TeacherProfileResponse)
async def update_teacher_profile(
    profile_update: TeacherProfileCreate,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """更新教师档案"""
    profile_repo = TeacherProfileRepository(db)
    
    try:
        profile = await profile_repo.create_or_update_profile(
            user_id=current_user.id,
            profile_data=profile_update.model_dump(exclude_unset=True)
        )
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新教师档案失败: {str(e)}")


# 通知管理
@router.get("/notifications", response_model=List[TeacherNotificationResponse])
async def get_teacher_notifications(
    is_read: Optional[bool] = Query(None, description="是否已读"),
    notification_type: Optional[str] = Query(None, description="通知类型"),
    limit: int = Query(20, ge=1, le=100, description="返回数量"),
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取教师通知列表"""
    notification_repo = TeacherNotificationRepository(db)
    
    try:
        notifications = await notification_repo.get_teacher_notifications(
            teacher_id=current_user.id,
            is_read=is_read,
            notification_type=notification_type,
            limit=limit
        )
        return notifications
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取通知列表失败: {str(e)}")


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: UUID,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """标记通知为已读"""
    notification_repo = TeacherNotificationRepository(db)
    
    success = await notification_repo.mark_as_read(notification_id)
    if not success:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    return {"message": "通知已标记为已读"}


@router.post("/notifications/read-all")
async def mark_all_notifications_read(
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """标记所有通知为已读"""
    notification_repo = TeacherNotificationRepository(db)
    
    count = await notification_repo.mark_all_as_read(current_user.id)
    return {"message": f"已标记{count}条通知为已读"}


@router.get("/notifications/unread-count")
async def get_unread_notifications_count(
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """获取未读通知数量"""
    notification_repo = TeacherNotificationRepository(db)
    
    count = await notification_repo.get_unread_count(current_user.id)
    return {"unread_count": count}


# 批量操作
@router.post("/assignments/{assignment_id}/bulk-grade")
async def bulk_grade_submissions(
    assignment_id: UUID,
    bulk_grade_request: BulkGradeRequest,
    current_user: User = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db)
):
    """批量评分作业提交"""
    # 验证权限
    assignment_repo = AssignmentRepository(db)
    assignment = await assignment_repo.get_by_id(assignment_id)
    if not assignment or assignment.teacher_id != current_user.id:
        raise HTTPException(status_code=404, detail="作业不存在或无权限")
    
    teacher_service = TeacherManagementService(db)
    results = []
    
    for grade_data in bulk_grade_request.grades:
        try:
            result = await teacher_service.grade_submission(
                submission_id=UUID(grade_data["submission_id"]),
                teacher_id=current_user.id,
                score=grade_data["score"],
                feedback=grade_data.get("feedback"),
                grading_details=grade_data.get("grading_details", {})
            )
            results.append({
                "submission_id": grade_data["submission_id"],
                "status": "success",
                "result": result
            })
        except Exception as e:
            results.append({
                "submission_id": grade_data["submission_id"],
                "status": "error",
                "error": str(e)
            })
    
    return {"results": results}


# 辅助接口
@router.get("/assignments/{assignment_id}", response_model=AssignmentResponse)
async def get_assignment_detail(
    assignment_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取作业详情"""
    assignment_repo = AssignmentRepository(db)
    
    assignment = await assignment_repo.get_by_id(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="作业不存在")
    
    # 权限检查：教师可以查看自己的作业，学生可以查看已发布的作业
    if current_user.role == UserRole.TEACHER:
        if assignment.teacher_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权限查看此作业")
    elif current_user.role == UserRole.STUDENT:
        if assignment.status != AssignmentStatus.PUBLISHED:
            raise HTTPException(status_code=403, detail="作业尚未发布")
        
        # 检查学生是否在班级中
        class_repo = ClassRepository(db)
        students = await class_repo.get_class_students(assignment.class_id)
        student_in_class = any(
            s.student_id == current_user.id and s.is_active for s in students
        )
        if not student_in_class:
            raise HTTPException(status_code=403, detail="您不在此班级中")
    
    return assignment