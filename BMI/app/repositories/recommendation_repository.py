"""
推荐系统仓库
Recommendation System Repositories
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy import select, func, and_, or_, desc, asc
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.recommendation import (
    UserPreference, UserLearningProfile, RecommendationItem,
    RecommendationModel, UserSimilarity, ItemSimilarity,
    RecommendationType, RecommendationReason
)


class UserPreferenceRepository(BaseRepository[UserPreference]):
    """用户偏好仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(UserPreference, session)
    
    async def get_by_user_id(self, user_id: UUID) -> Optional[UserPreference]:
        """根据用户ID获取偏好设置"""
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def create_or_update_preference(
        self,
        user_id: UUID,
        preference_data: Dict[str, Any]
    ) -> UserPreference:
        """创建或更新用户偏好"""
        
        existing = await self.get_by_user_id(user_id)
        
        if existing:
            # 更新现有偏好
            updated = await self.update(existing.id, preference_data)
            return updated
        else:
            # 创建新偏好
            preference_data["user_id"] = user_id
            return await self.create(preference_data)


class UserLearningProfileRepository(BaseRepository[UserLearningProfile]):
    """用户学习画像仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(UserLearningProfile, session)
    
    async def get_by_user_id(self, user_id: UUID) -> Optional[UserLearningProfile]:
        """根据用户ID获取学习画像"""
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def update_profile_analysis(
        self,
        user_id: UUID,
        analysis_data: Dict[str, Any]
    ) -> UserLearningProfile:
        """更新学习画像分析"""
        
        existing = await self.get_by_user_id(user_id)
        
        analysis_data["last_analyzed_at"] = datetime.utcnow()
        
        if existing:
            return await self.update(existing.id, analysis_data)
        else:
            analysis_data["user_id"] = user_id
            return await self.create(analysis_data)
    
    async def get_profiles_for_similarity(
        self,
        exclude_user_id: Optional[UUID] = None,
        limit: int = 100
    ) -> List[UserLearningProfile]:
        """获取用于相似度计算的学习画像"""
        
        query = select(self.model).where(
            and_(
                self.model.is_deleted == False,
                self.model.last_analyzed_at.isnot(None)
            )
        )
        
        if exclude_user_id:
            query = query.where(self.model.user_id != exclude_user_id)
        
        query = query.order_by(desc(self.model.last_analyzed_at)).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()


class RecommendationItemRepository(BaseRepository[RecommendationItem]):
    """推荐项目仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(RecommendationItem, session)
    
    async def get_user_recommendations(
        self,
        user_id: UUID,
        recommendation_type: Optional[RecommendationType] = None,
        include_viewed: bool = True,
        skip: int = 0,
        limit: int = 20
    ) -> List[RecommendationItem]:
        """获取用户推荐列表"""
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_deleted == False,
                or_(
                    self.model.expires_at.is_(None),
                    self.model.expires_at > datetime.utcnow()
                )
            )
        )
        
        if recommendation_type:
            query = query.where(self.model.recommendation_type == recommendation_type.value)
        
        if not include_viewed:
            query = query.where(self.model.is_viewed == False)
        
        query = query.order_by(desc(self.model.score), desc(self.model.created_at))
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def mark_as_viewed(self, recommendation_id: UUID) -> bool:
        """标记推荐为已查看"""
        
        return await self.update(recommendation_id, {
            "is_viewed": True,
            "viewed_at": datetime.utcnow()
        }) is not None
    
    async def mark_as_accepted(self, recommendation_id: UUID) -> bool:
        """标记推荐为已采纳"""
        
        return await self.update(recommendation_id, {
            "is_accepted": True,
            "accepted_at": datetime.utcnow()
        }) is not None
    
    async def submit_feedback(
        self,
        recommendation_id: UUID,
        rating: int,
        feedback: Optional[str] = None
    ) -> bool:
        """提交用户反馈"""
        
        return await self.update(recommendation_id, {
            "user_rating": rating,
            "user_feedback": feedback
        }) is not None
    
    async def clean_expired_recommendations(self) -> int:
        """清理过期推荐"""
        
        from sqlalchemy import update
        
        stmt = update(self.model).where(
            and_(
                self.model.expires_at < datetime.utcnow(),
                self.model.is_deleted == False
            )
        ).values(is_deleted=True, deleted_at=datetime.utcnow())
        
        result = await self.session.execute(stmt)
        await self.session.commit()
        
        return result.rowcount
    
    async def get_recommendation_stats(
        self,
        user_id: Optional[UUID] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """获取推荐统计信息"""
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        base_query = select(func.count(self.model.id)).where(
            and_(
                self.model.created_at >= cutoff_date,
                self.model.is_deleted == False
            )
        )
        
        if user_id:
            base_query = base_query.where(self.model.user_id == user_id)
        
        # 总推荐数
        total_result = await self.session.execute(base_query)
        total_recommendations = total_result.scalar() or 0
        
        # 查看率
        viewed_query = base_query.where(self.model.is_viewed == True)
        viewed_result = await self.session.execute(viewed_query)
        viewed_count = viewed_result.scalar() or 0
        
        # 采纳率
        accepted_query = base_query.where(self.model.is_accepted == True)
        accepted_result = await self.session.execute(accepted_query)
        accepted_count = accepted_result.scalar() or 0
        
        # 按类型统计
        type_query = select(
            self.model.recommendation_type,
            func.count(self.model.id)
        ).where(
            and_(
                self.model.created_at >= cutoff_date,
                self.model.is_deleted == False
            )
        )
        
        if user_id:
            type_query = type_query.where(self.model.user_id == user_id)
        
        type_query = type_query.group_by(self.model.recommendation_type)
        type_result = await self.session.execute(type_query)
        type_stats = {rec_type: count for rec_type, count in type_result.all()}
        
        # 平均评分
        rating_query = select(func.avg(self.model.user_rating)).where(
            and_(
                self.model.created_at >= cutoff_date,
                self.model.user_rating.isnot(None),
                self.model.is_deleted == False
            )
        )
        
        if user_id:
            rating_query = rating_query.where(self.model.user_id == user_id)
        
        rating_result = await self.session.execute(rating_query)
        avg_rating = rating_result.scalar() or 0.0
        
        return {
            "total_recommendations": total_recommendations,
            "viewed_count": viewed_count,
            "accepted_count": accepted_count,
            "view_rate": viewed_count / total_recommendations if total_recommendations > 0 else 0,
            "acceptance_rate": accepted_count / total_recommendations if total_recommendations > 0 else 0,
            "avg_rating": float(avg_rating),
            "type_distribution": type_stats,
            "period_days": days
        }


class RecommendationModelRepository(BaseRepository[RecommendationModel]):
    """推荐模型仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(RecommendationModel, session)
    
    async def get_active_models(
        self,
        model_type: Optional[str] = None
    ) -> List[RecommendationModel]:
        """获取激活的推荐模型"""
        
        query = select(self.model).where(
            and_(
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        )
        
        if model_type:
            query = query.where(self.model.model_type == model_type)
        
        query = query.order_by(desc(self.model.weight), self.model.name)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_by_name(self, name: str) -> Optional[RecommendationModel]:
        """根据名称获取模型"""
        
        query = select(self.model).where(
            and_(
                self.model.name == name,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def update_performance_metrics(
        self,
        model_id: UUID,
        metrics: Dict[str, Any]
    ) -> bool:
        """更新模型性能指标"""
        
        return await self.update(model_id, {
            "performance_metrics": metrics,
            "last_trained_at": datetime.utcnow()
        }) is not None


class UserSimilarityRepository(BaseRepository[UserSimilarity]):
    """用户相似度仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(UserSimilarity, session)
    
    async def get_similar_users(
        self,
        user_id: UUID,
        min_similarity: float = 0.5,
        limit: int = 20
    ) -> List[UserSimilarity]:
        """获取相似用户"""
        
        query = select(self.model).where(
            and_(
                or_(
                    self.model.user_a_id == user_id,
                    self.model.user_b_id == user_id
                ),
                self.model.similarity_score >= min_similarity,
                self.model.is_deleted == False
            )
        ).order_by(desc(self.model.similarity_score)).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def upsert_similarity(
        self,
        user_a_id: UUID,
        user_b_id: UUID,
        similarity_score: float,
        calculation_method: str,
        similarity_dimensions: Optional[Dict[str, Any]] = None
    ) -> UserSimilarity:
        """插入或更新用户相似度"""
        
        # 确保 user_a_id < user_b_id 以避免重复记录
        if user_a_id > user_b_id:
            user_a_id, user_b_id = user_b_id, user_a_id
        
        query = select(self.model).where(
            and_(
                self.model.user_a_id == user_a_id,
                self.model.user_b_id == user_b_id,
                self.model.calculation_method == calculation_method,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        existing = result.scalars().first()
        
        data = {
            "similarity_score": similarity_score,
            "similarity_dimensions": similarity_dimensions,
            "calculated_at": datetime.utcnow()
        }
        
        if existing:
            return await self.update(existing.id, data)
        else:
            data.update({
                "user_a_id": user_a_id,
                "user_b_id": user_b_id,
                "calculation_method": calculation_method
            })
            return await self.create(data)


class ItemSimilarityRepository(BaseRepository[ItemSimilarity]):
    """项目相似度仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(ItemSimilarity, session)
    
    async def get_similar_items(
        self,
        item_id: UUID,
        item_type: str,
        min_similarity: float = 0.5,
        limit: int = 20
    ) -> List[ItemSimilarity]:
        """获取相似项目"""
        
        query = select(self.model).where(
            and_(
                or_(
                    and_(
                        self.model.item_a_id == item_id,
                        self.model.item_a_type == item_type
                    ),
                    and_(
                        self.model.item_b_id == item_id,
                        self.model.item_b_type == item_type
                    )
                ),
                self.model.similarity_score >= min_similarity,
                self.model.is_deleted == False
            )
        ).order_by(desc(self.model.similarity_score)).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def upsert_similarity(
        self,
        item_a_id: UUID,
        item_a_type: str,
        item_b_id: UUID,
        item_b_type: str,
        similarity_score: float,
        calculation_method: str,
        similarity_details: Optional[Dict[str, Any]] = None
    ) -> ItemSimilarity:
        """插入或更新项目相似度"""
        
        # 确保一致的排序以避免重复记录
        if (item_a_id, item_a_type) > (item_b_id, item_b_type):
            item_a_id, item_a_type, item_b_id, item_b_type = item_b_id, item_b_type, item_a_id, item_a_type
        
        query = select(self.model).where(
            and_(
                self.model.item_a_id == item_a_id,
                self.model.item_a_type == item_a_type,
                self.model.item_b_id == item_b_id,
                self.model.item_b_type == item_b_type,
                self.model.calculation_method == calculation_method,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        existing = result.scalars().first()
        
        data = {
            "similarity_score": similarity_score,
            "similarity_details": similarity_details,
            "calculated_at": datetime.utcnow()
        }
        
        if existing:
            return await self.update(existing.id, data)
        else:
            data.update({
                "item_a_id": item_a_id,
                "item_a_type": item_a_type,
                "item_b_id": item_b_id,
                "item_b_type": item_b_type,
                "calculation_method": calculation_method
            })
            return await self.create(data)