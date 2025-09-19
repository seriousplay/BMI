"""
AI人格仓库
AI Personality Repository for managing AI assistant personalities
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.ai_session import AIPersonality


class AIPersonalityRepository(BaseRepository[AIPersonality]):
    """AI人格仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(AIPersonality, session)
    
    async def get_active_personalities(self) -> List[AIPersonality]:
        """获取所有激活的AI人格"""
        
        query = select(self.model).where(
            and_(
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        ).order_by(self.model.name.asc())
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_by_name(self, name: str) -> Optional[AIPersonality]:
        """根据名称获取AI人格"""
        
        query = select(self.model).where(
            and_(
                self.model.name == name,
                self.model.is_deleted == False
            )
        )
        
        result = await self.session.execute(query)
        return result.scalars().first()
    
    async def get_by_category(self, category: str) -> List[AIPersonality]:
        """根据类别获取AI人格"""
        
        query = select(self.model).where(
            and_(
                self.model.category == category,
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        ).order_by(self.model.name.asc())
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def search_personalities(
        self,
        keyword: str,
        category: Optional[str] = None
    ) -> List[AIPersonality]:
        """搜索AI人格"""
        
        query = select(self.model).where(
            and_(
                self.model.is_active == True,
                self.model.is_deleted == False
            )
        )
        
        if keyword:
            search_filter = (
                self.model.name.ilike(f"%{keyword}%") |
                self.model.description.ilike(f"%{keyword}%") |
                self.model.traits.ilike(f"%{keyword}%")
            )
            query = query.where(search_filter)
        
        if category:
            query = query.where(self.model.category == category)
        
        query = query.order_by(self.model.name.asc())
        
        result = await self.session.execute(query)
        return result.scalars().all()