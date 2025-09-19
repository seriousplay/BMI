"""
AI模型配置仓库
AI Model Configuration Repository for managing AI model settings
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.ai_session import AIModelConfig
from app.models import AIProvider


class AIModelConfigRepository(BaseRepository[AIModelConfig]):
    """AI模型配置仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(AIModelConfig, session)
    
    async def get_active_models(self) -> List[AIModelConfig]:
        """获取所有激活的AI模型配置"""
        
        query = select(self.model).where(
            and_(
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        ).order_by(self.model.provider.asc(), self.model.performance_score.desc())
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_by_provider(self, provider: AIProvider) -> List[AIModelConfig]:
        """根据供应商获取模型配置"""
        
        query = select(self.model).where(
            and_(
                self.model.provider == provider,
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        ).order_by(self.model.performance_score.desc())
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_by_model_name(self, model_name: str) -> Optional[AIModelConfig]:
        """根据模型名称获取配置"""
        
        query = select(self.model).where(
            and_(
                self.model.model_name == model_name,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def get_best_model_for_task(
        self,
        task_type: str,
        provider: Optional[AIProvider] = None
    ) -> Optional[AIModelConfig]:
        """根据任务类型获取最佳模型"""
        
        query = select(self.model).where(
            and_(
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        )
        
        if provider:
            query = query.where(self.model.provider == provider)
        
        # 根据任务类型筛选合适的模型
        if task_type in ["math", "science", "coding"]:
            # 理科任务需要高精度模型
            query = query.where(self.model.performance_score >= 0.8)
        elif task_type in ["creative", "writing", "art"]:
            # 创意任务可以使用更有创造性的模型
            query = query.where(self.model.creativity_score >= 0.7)
        
        query = query.order_by(self.model.performance_score.desc()).limit(1)
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def get_domestic_models(self) -> List[AIModelConfig]:
        """获取国内AI模型配置"""
        
        domestic_providers = [
            AIProvider.QWEN,
            AIProvider.DEEPSEEK,
            AIProvider.ZHIPU,
            AIProvider.BAIDU
        ]
        
        query = select(self.model).where(
            and_(
                self.model.provider.in_(domestic_providers),
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        ).order_by(self.model.provider.asc(), self.model.performance_score.desc())
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def update_performance_metrics(
        self,
        model_id: UUID,
        response_time: float,
        success_rate: float,
        user_rating: Optional[float] = None
    ) -> bool:
        """更新模型性能指标"""
        
        model = await self.get(model_id)
        if not model:
            return False
        
        # 计算新的平均值
        current_response_time = model.avg_response_time or 0
        current_success_rate = model.success_rate or 0
        usage_count = model.usage_count or 0
        
        new_usage_count = usage_count + 1
        new_avg_response_time = (current_response_time * usage_count + response_time) / new_usage_count
        new_success_rate = (current_success_rate * usage_count + success_rate) / new_usage_count
        
        update_data = {
            "usage_count": new_usage_count,
            "avg_response_time": new_avg_response_time,
            "success_rate": new_success_rate,
            "last_used_at": self.session.bind.dialect.name == 'postgresql' and 'NOW()' or 'datetime("now")'
        }
        
        if user_rating is not None:
            current_rating = model.avg_user_rating or 0
            new_avg_rating = (current_rating * usage_count + user_rating) / new_usage_count
            update_data["avg_user_rating"] = new_avg_rating
        
        await self.update(model_id, update_data)
        return True