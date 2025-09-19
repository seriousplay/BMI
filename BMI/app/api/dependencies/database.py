"""
数据库依赖注入
Database Dependencies for Dependency Injection
"""

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status

from app.core.database import get_db
from app.models import User


async def get_database_session() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话依赖"""
    async for session in get_db():
        yield session


async def get_db_session(
    session: AsyncSession = Depends(get_database_session)
) -> AsyncSession:
    """数据库会话依赖的便捷包装"""
    return session


class DatabaseTransactionManager:
    """数据库事务管理器"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self._transaction = None
    
    async def __aenter__(self):
        """开始事务"""
        self._transaction = await self.session.begin()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """结束事务"""
        if exc_type is not None:
            # 发生异常时回滚
            await self._transaction.rollback()
        else:
            # 正常情况下提交
            await self._transaction.commit()


async def get_transaction_manager(
    session: AsyncSession = Depends(get_db_session)
) -> DatabaseTransactionManager:
    """获取事务管理器依赖"""
    return DatabaseTransactionManager(session)


# 数据库健康检查依赖
async def check_database_health(
    session: AsyncSession = Depends(get_db_session)
) -> bool:
    """检查数据库连接健康状态"""
    try:
        # 执行简单查询测试连接
        await session.execute("SELECT 1")
        return True
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="数据库连接异常"
        )