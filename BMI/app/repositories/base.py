"""
基础仓库类
Base Repository Classes
"""

from typing import TypeVar, Generic, Type, Optional, List, Dict, Any, Union
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, text
from sqlalchemy.orm import selectinload, joinedload

from app.models.base import BaseModel

# 泛型类型变量
ModelType = TypeVar("ModelType", bound=BaseModel)


class BaseRepository(Generic[ModelType]):
    """基础仓库类，提供通用的CRUD操作"""
    
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session
    
    async def get(self, id: Union[UUID, str], include_deleted: bool = False) -> Optional[ModelType]:
        """根据ID获取单个记录"""
        stmt = select(self.model).where(self.model.id == id)
        
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_field(
        self, 
        field_name: str, 
        field_value: Any, 
        include_deleted: bool = False
    ) -> Optional[ModelType]:
        """根据指定字段获取单个记录"""
        field = getattr(self.model, field_name)
        stmt = select(self.model).where(field == field_value)
        
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
        **filters
    ) -> List[ModelType]:
        """获取多个记录"""
        stmt = select(self.model)
        
        # 添加过滤条件
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        for field_name, field_value in filters.items():
            if hasattr(self.model, field_name) and field_value is not None:
                field = getattr(self.model, field_name)
                stmt = stmt.where(field == field_value)
        
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def create(self, obj_in: Dict[str, Any], **kwargs) -> ModelType:
        """创建新记录"""
        # 合并输入数据和额外参数
        create_data = {**obj_in, **kwargs}
        
        # 创建模型实例
        db_obj = self.model(**create_data)
        
        self.session.add(db_obj)
        await self.session.flush()
        await self.session.refresh(db_obj)
        
        return db_obj
    
    async def update(
        self, 
        id: Union[UUID, str], 
        obj_in: Dict[str, Any],
        **kwargs
    ) -> Optional[ModelType]:
        """更新记录"""
        # 获取现有记录
        db_obj = await self.get(id)
        if not db_obj:
            return None
        
        # 合并更新数据
        update_data = {**obj_in, **kwargs}
        
        # 过滤掉None值
        update_data = {k: v for k, v in update_data.items() if v is not None}
        
        if update_data:
            stmt = update(self.model).where(self.model.id == id).values(**update_data)
            await self.session.execute(stmt)
            await self.session.flush()
            await self.session.refresh(db_obj)
        
        return db_obj
    
    async def delete(self, id: Union[UUID, str], soft_delete: bool = True) -> bool:
        """删除记录"""
        db_obj = await self.get(id)
        if not db_obj:
            return False
        
        if soft_delete and hasattr(self.model, 'is_deleted'):
            # 软删除
            from datetime import datetime
            await self.update(id, {
                "is_deleted": True,
                "deleted_at": datetime.utcnow()
            })
        else:
            # 硬删除
            stmt = delete(self.model).where(self.model.id == id)
            await self.session.execute(stmt)
        
        return True
    
    async def count(self, include_deleted: bool = False, **filters) -> int:
        """计算记录数量"""
        stmt = select(func.count(self.model.id))
        
        # 添加过滤条件
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        for field_name, field_value in filters.items():
            if hasattr(self.model, field_name) and field_value is not None:
                field = getattr(self.model, field_name)
                stmt = stmt.where(field == field_value)
        
        result = await self.session.execute(stmt)
        return result.scalar()
    
    async def exists(self, id: Union[UUID, str], include_deleted: bool = False) -> bool:
        """检查记录是否存在"""
        stmt = select(func.count(self.model.id)).where(self.model.id == id)
        
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        result = await self.session.execute(stmt)
        count = result.scalar()
        return count > 0
    
    async def get_with_relations(
        self, 
        id: Union[UUID, str], 
        relations: List[str],
        include_deleted: bool = False
    ) -> Optional[ModelType]:
        """获取带关联关系的记录"""
        stmt = select(self.model).where(self.model.id == id)
        
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        # 添加关联查询
        for relation in relations:
            if hasattr(self.model, relation):
                stmt = stmt.options(selectinload(getattr(self.model, relation)))
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def bulk_create(self, objects_in: List[Dict[str, Any]]) -> List[ModelType]:
        """批量创建记录"""
        db_objects = [self.model(**obj_data) for obj_data in objects_in]
        
        self.session.add_all(db_objects)
        await self.session.flush()
        
        return db_objects
    
    async def bulk_update(
        self, 
        updates: List[Dict[str, Any]], 
        id_field: str = "id"
    ) -> int:
        """批量更新记录"""
        if not updates:
            return 0
        
        # 构建批量更新语句
        stmt = update(self.model)
        
        # 使用case when进行条件更新
        for update_data in updates:
            record_id = update_data.pop(id_field)
            stmt = stmt.where(self.model.id == record_id).values(**update_data)
        
        result = await self.session.execute(stmt)
        return result.rowcount
    
    async def search(
        self,
        search_term: str,
        search_fields: List[str],
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False
    ) -> List[ModelType]:
        """全文搜索"""
        stmt = select(self.model)
        
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        # 构建搜索条件
        search_conditions = []
        for field_name in search_fields:
            if hasattr(self.model, field_name):
                field = getattr(self.model, field_name)
                search_conditions.append(field.ilike(f"%{search_term}%"))
        
        if search_conditions:
            from sqlalchemy import or_
            stmt = stmt.where(or_(*search_conditions))
        
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def execute_raw_query(
        self, 
        query: str, 
        params: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """执行原生SQL查询"""
        if params is None:
            params = {}
        
        result = await self.session.execute(text(query), params)
        
        # 将结果转换为字典列表
        columns = result.keys()
        rows = result.fetchall()
        
        return [dict(zip(columns, row)) for row in rows]
    
    async def get_paginated(
        self,
        page: int = 1,
        page_size: int = 20,
        include_deleted: bool = False,
        order_by: str = None,
        **filters
    ) -> Dict[str, Any]:
        """分页查询"""
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 获取总数
        total = await self.count(include_deleted=include_deleted, **filters)
        
        # 构建查询
        stmt = select(self.model)
        
        if not include_deleted and hasattr(self.model, 'is_deleted'):
            stmt = stmt.where(self.model.is_deleted == False)
        
        # 添加过滤条件
        for field_name, field_value in filters.items():
            if hasattr(self.model, field_name) and field_value is not None:
                field = getattr(self.model, field_name)
                stmt = stmt.where(field == field_value)
        
        # 添加排序
        if order_by and hasattr(self.model, order_by):
            field = getattr(self.model, order_by)
            stmt = stmt.order_by(field)
        
        # 添加分页
        stmt = stmt.offset(offset).limit(page_size)
        
        result = await self.session.execute(stmt)
        items = result.scalars().all()
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size
        
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }