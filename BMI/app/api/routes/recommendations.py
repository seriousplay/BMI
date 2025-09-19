"""
个性化推荐API路由
Personalized Recommendation API Routes
"""

from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.database import get_db
from app.schemas.recommendation import (
    UserPreferenceCreate, UserPreferenceUpdate, UserPreferenceResponse,
    UserLearningProfileResponse, RecommendationItemResponse,
    RecommendationRequest, GenerateRecommendationRequest,
    RecommendationFeedbackRequest, RecommendationStatsResponse,
    SimilarUsersResponse, SimilarItemsResponse
)
from app.models.recommendation import RecommendationType
from app.models.user import User
from app.services.recommendation_service_simple import RecommendationService
from app.repositories.recommendation_repository import (
    UserPreferenceRepository, UserLearningProfileRepository,
    RecommendationItemRepository, UserSimilarityRepository,
    ItemSimilarityRepository
)
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/recommendations", tags=["个性化推荐"])


# 用户偏好管理
@router.post("/preferences", response_model=UserPreferenceResponse)
async def create_user_preference(
    preference_data: UserPreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建或更新用户偏好设置"""
    preference_repo = UserPreferenceRepository(db)
    
    preference = await preference_repo.create_or_update_preference(
        user_id=current_user.id,
        preference_data=preference_data.model_dump(exclude_unset=True)
    )
    
    return preference


@router.get("/preferences", response_model=UserPreferenceResponse)
async def get_user_preference(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取当前用户的偏好设置"""
    preference_repo = UserPreferenceRepository(db)
    
    preference = await preference_repo.get_by_user_id(current_user.id)
    if not preference:
        raise HTTPException(status_code=404, detail="用户偏好设置不存在")
    
    return preference


@router.put("/preferences", response_model=UserPreferenceResponse)
async def update_user_preference(
    preference_update: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新用户偏好设置"""
    preference_repo = UserPreferenceRepository(db)
    
    preference = await preference_repo.create_or_update_preference(
        user_id=current_user.id,
        preference_data=preference_update.model_dump(exclude_unset=True)
    )
    
    return preference


# 学习画像管理
@router.get("/profile", response_model=UserLearningProfileResponse)
async def get_learning_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户学习画像"""
    profile_repo = UserLearningProfileRepository(db)
    
    profile = await profile_repo.get_by_user_id(current_user.id)
    if not profile:
        raise HTTPException(status_code=404, detail="用户学习画像不存在")
    
    return profile


@router.post("/profile/analyze")
async def analyze_learning_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """分析并更新用户学习画像"""
    recommendation_service = RecommendationService(db)
    
    try:
        await recommendation_service.analyze_user_profile(current_user.id)
        return {"message": "学习画像分析完成"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"学习画像分析失败: {str(e)}")


# 推荐获取
@router.get("/", response_model=List[RecommendationItemResponse])
async def get_recommendations(
    recommendation_type: Optional[RecommendationType] = Query(None, description="推荐类型"),
    include_viewed: bool = Query(True, description="是否包含已查看"),
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(20, ge=1, le=50, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户推荐列表"""
    recommendation_repo = RecommendationItemRepository(db)
    
    recommendations = await recommendation_repo.get_user_recommendations(
        user_id=current_user.id,
        recommendation_type=recommendation_type,
        include_viewed=include_viewed,
        skip=skip,
        limit=limit
    )
    
    return recommendations


@router.post("/generate", response_model=List[RecommendationItemResponse])
async def generate_recommendations(
    request: GenerateRecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """生成新的个性化推荐"""
    recommendation_service = RecommendationService(db)
    
    try:
        recommendations = await recommendation_service.generate_recommendations(
            user_id=current_user.id,
            recommendation_type=request.recommendation_type,
            algorithm=request.algorithm,
            limit=request.limit,
            context=request.context
        )
        return recommendations
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"推荐生成失败: {str(e)}")


# 推荐交互
@router.post("/{recommendation_id}/view")
async def mark_recommendation_viewed(
    recommendation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """标记推荐为已查看"""
    recommendation_repo = RecommendationItemRepository(db)
    
    success = await recommendation_repo.mark_as_viewed(recommendation_id)
    if not success:
        raise HTTPException(status_code=404, detail="推荐不存在")
    
    return {"message": "已标记为查看"}


@router.post("/{recommendation_id}/accept")
async def mark_recommendation_accepted(
    recommendation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """标记推荐为已采纳"""
    recommendation_repo = RecommendationItemRepository(db)
    
    success = await recommendation_repo.mark_as_accepted(recommendation_id)
    if not success:
        raise HTTPException(status_code=404, detail="推荐不存在")
    
    return {"message": "已标记为采纳"}


@router.post("/{recommendation_id}/feedback")
async def submit_recommendation_feedback(
    recommendation_id: UUID,
    feedback: RecommendationFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """提交推荐反馈"""
    recommendation_repo = RecommendationItemRepository(db)
    
    success = await recommendation_repo.submit_feedback(
        recommendation_id=recommendation_id,
        rating=feedback.rating,
        feedback=feedback.feedback
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="推荐不存在")
    
    return {"message": "反馈提交成功"}


# 推荐统计
@router.get("/stats", response_model=RecommendationStatsResponse)
async def get_recommendation_stats(
    days: int = Query(30, ge=1, le=365, description="统计天数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户推荐统计信息"""
    recommendation_repo = RecommendationItemRepository(db)
    
    stats = await recommendation_repo.get_recommendation_stats(
        user_id=current_user.id,
        days=days
    )
    
    return stats


# 相似度查询
@router.get("/similar-users", response_model=List[SimilarUsersResponse])
async def get_similar_users(
    min_similarity: float = Query(0.5, ge=0.0, le=1.0, description="最小相似度"),
    limit: int = Query(20, ge=1, le=50, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取相似用户列表"""
    similarity_repo = UserSimilarityRepository(db)
    
    similarities = await similarity_repo.get_similar_users(
        user_id=current_user.id,
        min_similarity=min_similarity,
        limit=limit
    )
    
    # 转换响应格式
    results = []
    for sim in similarities:
        other_user_id = sim.user_b_id if sim.user_a_id == current_user.id else sim.user_a_id
        results.append(SimilarUsersResponse(
            user_id=other_user_id,
            similarity_score=sim.similarity_score,
            similarity_dimensions=sim.similarity_dimensions or {},
            calculation_method=sim.calculation_method,
            calculated_at=sim.calculated_at
        ))
    
    return results


@router.get("/similar-items", response_model=List[SimilarItemsResponse])
async def get_similar_items(
    item_id: UUID = Query(..., description="项目ID"),
    item_type: str = Query(..., description="项目类型"),
    min_similarity: float = Query(0.5, ge=0.0, le=1.0, description="最小相似度"),
    limit: int = Query(20, ge=1, le=50, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取相似项目列表"""
    similarity_repo = ItemSimilarityRepository(db)
    
    similarities = await similarity_repo.get_similar_items(
        item_id=item_id,
        item_type=item_type,
        min_similarity=min_similarity,
        limit=limit
    )
    
    # 转换响应格式
    results = []
    for sim in similarities:
        if sim.item_a_id == item_id and sim.item_a_type == item_type:
            other_item_id = sim.item_b_id
            other_item_type = sim.item_b_type
        else:
            other_item_id = sim.item_a_id
            other_item_type = sim.item_a_type
            
        results.append(SimilarItemsResponse(
            item_id=other_item_id,
            item_type=other_item_type,
            similarity_score=sim.similarity_score,
            similarity_details=sim.similarity_details or {},
            calculation_method=sim.calculation_method,
            calculated_at=sim.calculated_at
        ))
    
    return results


# 管理接口
@router.post("/cleanup")
async def cleanup_expired_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """清理过期推荐（仅管理员可用）"""
    # 这里应该添加管理员权限检查
    # if not current_user.is_admin:
    #     raise HTTPException(status_code=403, detail="需要管理员权限")
    
    recommendation_repo = RecommendationItemRepository(db)
    
    cleaned_count = await recommendation_repo.clean_expired_recommendations()
    
    return {"message": f"已清理 {cleaned_count} 条过期推荐"}


@router.post("/calculate-similarities")
async def calculate_user_similarities(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """计算用户相似度（仅管理员可用）"""
    # 这里应该添加管理员权限检查
    # if not current_user.is_admin:
    #     raise HTTPException(status_code=403, detail="需要管理员权限")
    
    recommendation_service = RecommendationService(db)
    
    try:
        await recommendation_service.calculate_user_similarities()
        return {"message": "用户相似度计算完成"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"相似度计算失败: {str(e)}")