"""
学习进度跟踪API路由
Learning Progress Tracking API Routes
"""

from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.database import get_db
from app.schemas.learning import (
    LearningSessionCreate, LearningSessionUpdate, LearningSessionResponse,
    ProgressRecordCreate, ProgressRecordResponse,
    AssessmentCreate, AssessmentSubmit, AssessmentResponse,
    LearningGoalCreate, LearningGoalUpdate, LearningGoalResponse,
    SessionEndRequest, LearningDashboardResponse, LearningAnalyticsResponse
)
from app.models.learning import SessionStatus, PerformanceLevel
from app.models.user import User
from app.services.learning_service import LearningProgressService
from app.repositories.learning_repository import (
    LearningSessionRepository, ProgressRecordRepository,
    AssessmentRepository, LearningGoalRepository
)
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/learning", tags=["学习进度跟踪"])


# 学习会话管理
@router.post("/sessions", response_model=dict)
async def start_learning_session(
    session_data: LearningSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """开始学习会话"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.start_learning_session(
            user_id=current_user.id,
            course_id=session_data.course_id,
            lesson_id=session_data.lesson_id,
            session_name=session_data.session_name
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"开始学习会话失败: {str(e)}")


@router.get("/sessions", response_model=List[LearningSessionResponse])
async def get_learning_sessions(
    course_id: Optional[UUID] = Query(None, description="课程ID"),
    status: Optional[SessionStatus] = Query(None, description="会话状态"),
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(20, ge=1, le=100, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户学习会话列表"""
    session_repo = LearningSessionRepository(db)
    
    sessions = await session_repo.get_user_sessions(
        user_id=current_user.id,
        course_id=course_id,
        status=status,
        skip=skip,
        limit=limit
    )
    
    return sessions


@router.get("/sessions/active", response_model=Optional[LearningSessionResponse])
async def get_active_session(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户当前活跃的学习会话"""
    session_repo = LearningSessionRepository(db)
    
    active_session = await session_repo.get_active_session(current_user.id)
    return active_session


@router.put("/sessions/{session_id}", response_model=dict)
async def update_session_progress(
    session_id: UUID,
    update_data: LearningSessionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新学习会话进度"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.update_session_progress(
            session_id=session_id,
            progress_percentage=update_data.progress_percentage,
            current_position=update_data.current_position,
            completed_items=update_data.completed_items,
            interaction_data=update_data.interaction_data
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新会话进度失败: {str(e)}")


@router.post("/sessions/{session_id}/pause", response_model=dict)
async def pause_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """暂停学习会话"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.pause_session(session_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"暂停会话失败: {str(e)}")


@router.post("/sessions/{session_id}/resume", response_model=dict)
async def resume_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """恢复学习会话"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.resume_session(session_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"恢复会话失败: {str(e)}")


@router.post("/sessions/{session_id}/end", response_model=dict)
async def end_session(
    session_id: UUID,
    end_data: SessionEndRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """结束学习会话"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.end_session(
            session_id=session_id,
            performance_score=end_data.performance_score,
            notes=end_data.notes,
            final_analytics=end_data.final_analytics
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"结束会话失败: {str(e)}")


# 进度记录管理
@router.post("/progress", response_model=dict)
async def record_progress(
    progress_data: ProgressRecordCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """记录学习进度"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.record_progress(
            user_id=current_user.id,
            action_type=progress_data.action_type,
            progress_value=progress_data.progress_value,
            learning_session_id=progress_data.learning_session_id,
            content_item_id=progress_data.content_item_id,
            knowledge_point_id=progress_data.knowledge_point_id,
            score=progress_data.score,
            accuracy_rate=progress_data.accuracy_rate,
            time_spent_seconds=progress_data.time_spent_seconds,
            context_data=progress_data.context_data
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"记录进度失败: {str(e)}")


@router.get("/progress", response_model=List[ProgressRecordResponse])
async def get_progress_records(
    content_item_id: Optional[UUID] = Query(None, description="内容项ID"),
    knowledge_point_id: Optional[UUID] = Query(None, description="知识点ID"),
    action_type: Optional[str] = Query(None, description="行为类型"),
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(50, ge=1, le=200, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户进度记录"""
    progress_repo = ProgressRecordRepository(db)
    
    records = await progress_repo.get_user_progress(
        user_id=current_user.id,
        content_item_id=content_item_id,
        knowledge_point_id=knowledge_point_id,
        action_type=action_type,
        skip=skip,
        limit=limit
    )
    
    return records


# 评估管理
@router.post("/assessments", response_model=AssessmentResponse)
async def create_assessment(
    assessment_data: AssessmentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建评估"""
    assessment_repo = AssessmentRepository(db)
    
    assessment = await assessment_repo.create_assessment(
        user_id=current_user.id,
        title=assessment_data.title,
        assessment_type=assessment_data.assessment_type,
        total_questions=assessment_data.total_questions,
        course_id=assessment_data.course_id,
        lesson_id=assessment_data.lesson_id,
        time_limit_seconds=assessment_data.time_limit_seconds,
        passing_score=assessment_data.passing_score
    )
    
    return assessment


@router.get("/assessments", response_model=List[AssessmentResponse])
async def get_assessments(
    course_id: Optional[UUID] = Query(None, description="课程ID"),
    assessment_type: Optional[str] = Query(None, description="评估类型"),
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(20, ge=1, le=100, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户评估记录"""
    assessment_repo = AssessmentRepository(db)
    
    assessments = await assessment_repo.get_user_assessments(
        user_id=current_user.id,
        course_id=course_id,
        assessment_type=assessment_type,
        skip=skip,
        limit=limit
    )
    
    return assessments


@router.post("/assessments/{assessment_id}/start", response_model=AssessmentResponse)
async def start_assessment(
    assessment_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """开始评估"""
    assessment_repo = AssessmentRepository(db)
    
    assessment = await assessment_repo.start_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    
    return assessment


@router.post("/assessments/{assessment_id}/submit", response_model=AssessmentResponse)
async def submit_assessment(
    assessment_id: UUID,
    submit_data: AssessmentSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """提交评估"""
    assessment_repo = AssessmentRepository(db)
    
    assessment = await assessment_repo.submit_assessment(
        assessment_id=assessment_id,
        answers_data=submit_data.answers_data,
        score=submit_data.score,
        percentage_score=submit_data.percentage_score
    )
    
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    
    return assessment


# 学习目标管理
@router.post("/goals", response_model=dict)
async def create_learning_goal(
    goal_data: LearningGoalCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建学习目标"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.create_learning_goal(
            user_id=current_user.id,
            title=goal_data.title,
            description=goal_data.description,
            goal_type=goal_data.goal_type,
            target_value=goal_data.target_value,
            unit=goal_data.unit,
            target_date=goal_data.target_date,
            configuration=goal_data.configuration
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建学习目标失败: {str(e)}")


@router.get("/goals", response_model=List[LearningGoalResponse])
async def get_learning_goals(
    goal_type: Optional[str] = Query(None, description="目标类型"),
    is_achieved: Optional[bool] = Query(None, description="是否已达成"),
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(20, ge=1, le=100, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户学习目标"""
    goal_repo = LearningGoalRepository(db)
    
    goals = await goal_repo.get_user_goals(
        user_id=current_user.id,
        goal_type=goal_type,
        is_achieved=is_achieved,
        skip=skip,
        limit=limit
    )
    
    return goals


@router.get("/goals/active", response_model=List[LearningGoalResponse])
async def get_active_goals(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户活跃的学习目标"""
    goal_repo = LearningGoalRepository(db)
    
    goals = await goal_repo.get_active_goals(current_user.id)
    return goals


@router.put("/goals/{goal_id}/progress", response_model=dict)
async def update_goal_progress(
    goal_id: UUID,
    progress_data: LearningGoalUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新学习目标进度"""
    learning_service = LearningProgressService(db)
    
    try:
        result = await learning_service.update_goal_progress(
            goal_id=goal_id,
            current_value=progress_data.current_value
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新目标进度失败: {str(e)}")


# 学习分析和仪表板
@router.get("/dashboard", response_model=LearningDashboardResponse)
async def get_learning_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户学习仪表板"""
    learning_service = LearningProgressService(db)
    
    try:
        dashboard_data = await learning_service.get_user_dashboard(current_user.id)
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取仪表板数据失败: {str(e)}")


@router.get("/analytics", response_model=LearningAnalyticsResponse)
async def get_learning_analytics(
    days: int = Query(30, ge=1, le=365, description="分析天数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取学习进度分析"""
    learning_service = LearningProgressService(db)
    
    try:
        analytics_data = await learning_service.get_progress_analytics(
            user_id=current_user.id,
            days=days
        )
        return analytics_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分析数据失败: {str(e)}")


@router.get("/statistics", response_model=dict)
async def get_learning_statistics(
    days: int = Query(30, ge=1, le=365, description="统计天数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户学习统计数据"""
    session_repo = LearningSessionRepository(db)
    
    try:
        stats = await session_repo.get_learning_stats(current_user.id, days)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")


# 辅助功能
@router.get("/sessions/{session_id}", response_model=LearningSessionResponse)
async def get_session_detail(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取学习会话详情"""
    session_repo = LearningSessionRepository(db)
    
    session = await session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    
    # 验证用户权限
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限访问此会话")
    
    return session


@router.get("/goals/{goal_id}", response_model=LearningGoalResponse)
async def get_goal_detail(
    goal_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取学习目标详情"""
    goal_repo = LearningGoalRepository(db)
    
    goal = await goal_repo.get_by_id(goal_id)
    if not goal:
        raise HTTPException(status_code=404, detail="学习目标不存在")
    
    # 验证用户权限
    if goal.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限访问此目标")
    
    return goal