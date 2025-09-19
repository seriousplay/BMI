"""
AI会话仓库
AI Session Repository for managing AI conversation sessions and messages
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.ai_session import AISession, AIMessage, MessageRole


class AISessionRepository(BaseRepository[AISession]):
    """AI会话仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(AISession, session)
    
    async def get_user_sessions(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100,
        include_messages: bool = False
    ) -> List[AISession]:
        """获取用户的AI会话列表"""
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_deleted == False
            )
        ).order_by(self.model.last_message_at.desc().nullslast(), self.model.created_at.desc())
        
        if include_messages:
            query = query.options(selectinload(self.model.messages))
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_recent_sessions(
        self,
        user_id: UUID,
        days: int = 7,
        limit: int = 10
    ) -> List[AISession]:
        """获取用户最近的会话"""
        
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_deleted == False,
                self.model.last_message_at >= cutoff_date
            )
        ).order_by(self.model.last_message_at.desc()).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_sessions_by_context(
        self,
        user_id: UUID,
        context_key: str,
        context_value: Any
    ) -> List[AISession]:
        """根据上下文查找会话"""
        
        query = select(self.model).where(
            and_(
                self.model.user_id == user_id,
                self.model.is_deleted == False,
                self.model.context[context_key].astext == str(context_value)
            )
        ).order_by(self.model.created_at.desc())
        
        result = await self.session.execute(query)
        return result.scalars().all()


class AIMessageRepository(BaseRepository[AIMessage]):
    """AI消息仓库"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(AIMessage, session)
    
    async def get_session_messages(
        self,
        session_id: UUID,
        skip: int = 0,
        limit: int = 100,
        order_by: str = "created_at"
    ) -> List[AIMessage]:
        """获取会话的消息记录"""
        
        query = select(self.model).where(
            and_(
                self.model.session_id == session_id,
                self.model.is_deleted == False
            )
        )
        
        # 排序
        if order_by == "created_at":
            query = query.order_by(self.model.created_at.asc())
        elif order_by == "-created_at":
            query = query.order_by(self.model.created_at.desc())
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def get_conversation_history(
        self,
        session_id: UUID,
        limit: int = 10,
        exclude_system: bool = True
    ) -> List[AIMessage]:
        """获取对话历史（用于AI上下文）"""
        
        query = select(self.model).where(
            and_(
                self.model.session_id == session_id,
                self.model.is_deleted == False
            )
        )
        
        if exclude_system:
            query = query.where(
                self.model.message_type != MessageRole.SYSTEM
            )
        
        query = query.order_by(self.model.created_at.desc()).limit(limit)
        
        result = await self.session.execute(query)
        messages = result.scalars().all()
        
        # 返回正序（最早的在前）
        return list(reversed(messages))
    
    async def get_user_message_stats(
        self,
        user_id: UUID,
        days: int = 30
    ) -> Dict[str, Any]:
        """获取用户消息统计"""
        
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # 总消息数
        total_query = select(func.count(self.model.id)).select_from(
            self.model.__table__.join(AISession.__table__)
        ).where(
            and_(
                AISession.user_id == user_id,
                self.model.created_at >= cutoff_date,
                self.model.is_deleted == False
            )
        )
        
        total_result = await self.session.execute(total_query)
        total_messages = total_result.scalar() or 0
        
        # 按消息类型统计
        type_query = select(
            self.model.message_type,
            func.count(self.model.id)
        ).select_from(
            self.model.__table__.join(AISession.__table__)
        ).where(
            and_(
                AISession.user_id == user_id,
                self.model.created_at >= cutoff_date,
                self.model.is_deleted == False
            )
        ).group_by(self.model.message_type)
        
        type_result = await self.session.execute(type_query)
        type_stats = {msg_type.value: count for msg_type, count in type_result.all()}
        
        # 按供应商统计
        provider_query = select(
            self.model.provider,
            func.count(self.model.id),
            func.sum(self.model.tokens_used),
            func.avg(self.model.response_time)
        ).select_from(
            self.model.__table__.join(AISession.__table__)
        ).where(
            and_(
                AISession.user_id == user_id,
                self.model.created_at >= cutoff_date,
                self.model.message_type == MessageRole.ASSISTANT,
                self.model.is_deleted == False
            )
        ).group_by(self.model.provider)
        
        provider_result = await self.session.execute(provider_query)
        provider_stats = {}
        for provider, count, total_tokens, avg_time in provider_result.all():
            if provider:
                provider_stats[provider.value] = {
                    "count": count,
                    "total_tokens": total_tokens or 0,
                    "avg_response_time": float(avg_time) if avg_time else 0
                }
        
        return {
            "total_messages": total_messages,
            "message_types": type_stats,
            "provider_usage": provider_stats,
            "period_days": days
        }
    
    async def get_feedback_stats(
        self,
        session_id: Optional[UUID] = None,
        user_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """获取用户反馈统计"""
        
        query = select(
            func.count(self.model.id).label("total_feedbacks"),
            func.avg(self.model.user_rating).label("avg_rating"),
            func.count(self.model.id).filter(self.model.user_rating >= 4).label("positive_feedbacks"),
            func.count(self.model.id).filter(self.model.user_rating <= 2).label("negative_feedbacks")
        ).where(
            and_(
                self.model.user_rating.isnot(None),
                self.model.is_deleted == False
            )
        )
        
        if session_id:
            query = query.where(self.model.session_id == session_id)
        
        if user_id:
            query = query.select_from(
                self.model.__table__.join(AISession.__table__)
            ).where(AISession.user_id == user_id)
        
        result = await self.session.execute(query)
        row = result.first()
        
        total = row.total_feedbacks or 0
        
        return {
            "total_feedbacks": total,
            "average_rating": float(row.avg_rating) if row.avg_rating else 0,
            "positive_rate": (row.positive_feedbacks / total) if total > 0 else 0,
            "negative_rate": (row.negative_feedbacks / total) if total > 0 else 0
        }