"""
北冥智学基础数据模型
Base Models for Bei Ming Intelligence
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, String, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.sql import func


@as_declarative()
class Base:
    """基础模型类"""
    
    id: Any
    __name__: str
    
    # 为所有表生成表名
    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower() + 's'


class TimestampMixin:
    """时间戳混入类"""
    
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="创建时间"
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="更新时间"
    )


class UUIDMixin:
    """UUID主键混入类"""
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
        comment="唯一标识符"
    )


class SoftDeleteMixin:
    """软删除混入类"""
    
    is_deleted = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="是否已删除"
    )
    
    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="删除时间"
    )


class BaseModel(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """基础模型，包含所有通用字段"""
    
    __abstract__ = True
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id})>"
    
    def to_dict(self) -> dict:
        """转换为字典"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            elif isinstance(value, uuid.UUID):
                value = str(value)
            result[column.name] = value
        return result


class AuditMixin:
    """审计日志混入类"""
    
    created_by = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="创建者ID"
    )
    
    updated_by = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="更新者ID"
    )
    
    version = Column(
        String(50),
        default="1.0",
        nullable=False,
        comment="版本号"
    )