"""
基础服务类
Base Service Classes
"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Type, Optional, List, Dict, Any, Union
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.base import BaseModel

# 泛型类型变量
ModelType = TypeVar("ModelType", bound=BaseModel)
RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)


class BaseService(Generic[ModelType, RepositoryType], ABC):
    """基础服务类，封装业务逻辑"""
    
    def __init__(self, repository: RepositoryType):
        self.repository = repository
    
    async def get_by_id(self, id: Union[UUID, str]) -> Optional[ModelType]:
        """根据ID获取单个记录"""
        return await self.repository.get(id)
    
    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        **filters
    ) -> List[ModelType]:
        """获取多个记录"""
        return await self.repository.get_multi(skip=skip, limit=limit, **filters)
    
    async def create(self, obj_data: Dict[str, Any], **kwargs) -> ModelType:
        """创建新记录"""
        return await self.repository.create(obj_data, **kwargs)
    
    async def update(
        self,
        id: Union[UUID, str],
        obj_data: Dict[str, Any],
        **kwargs
    ) -> Optional[ModelType]:
        """更新记录"""
        return await self.repository.update(id, obj_data, **kwargs)
    
    async def delete(self, id: Union[UUID, str], soft_delete: bool = True) -> bool:
        """删除记录"""
        return await self.repository.delete(id, soft_delete=soft_delete)
    
    async def count(self, **filters) -> int:
        """计算记录数量"""
        return await self.repository.count(**filters)
    
    async def exists(self, id: Union[UUID, str]) -> bool:
        """检查记录是否存在"""
        return await self.repository.exists(id)
    
    @abstractmethod
    async def validate_create_data(self, obj_data: Dict[str, Any]) -> Dict[str, Any]:
        """验证创建数据"""
        pass
    
    @abstractmethod
    async def validate_update_data(
        self,
        id: Union[UUID, str],
        obj_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """验证更新数据"""
        pass


class CacheableService(BaseService[ModelType, RepositoryType]):
    """支持缓存的服务基类"""
    
    def __init__(self, repository: RepositoryType, cache_client=None):
        super().__init__(repository)
        self.cache_client = cache_client
        self.cache_ttl = 3600  # 默认缓存1小时
    
    def _get_cache_key(self, prefix: str, identifier: str) -> str:
        """生成缓存键"""
        return f"beiming:{prefix}:{identifier}"
    
    async def get_from_cache(self, cache_key: str) -> Optional[Any]:
        """从缓存获取数据"""
        if not self.cache_client:
            return None
        
        try:
            cached_data = await self.cache_client.get(cache_key)
            if cached_data:
                import json
                return json.loads(cached_data)
        except Exception:
            # 缓存错误不影响主要功能
            pass
        
        return None
    
    async def set_to_cache(self, cache_key: str, data: Any, ttl: int = None) -> None:
        """设置缓存数据"""
        if not self.cache_client:
            return
        
        try:
            import json
            cached_data = json.dumps(data, default=str)
            await self.cache_client.setex(
                cache_key,
                ttl or self.cache_ttl,
                cached_data
            )
        except Exception:
            # 缓存错误不影响主要功能
            pass
    
    async def invalidate_cache(self, pattern: str) -> None:
        """清除缓存"""
        if not self.cache_client:
            return
        
        try:
            keys = await self.cache_client.keys(pattern)
            if keys:
                await self.cache_client.delete(*keys)
        except Exception:
            # 缓存错误不影响主要功能
            pass


class TransactionalService:
    """事务服务基类"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def begin_transaction(self):
        """开始事务"""
        return await self.session.begin()
    
    async def commit(self):
        """提交事务"""
        await self.session.commit()
    
    async def rollback(self):
        """回滚事务"""
        await self.session.rollback()
    
    async def flush(self):
        """刷新会话"""
        await self.session.flush()


class BusinessRuleValidator:
    """业务规则验证器"""
    
    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> None:
        """验证必需字段"""
        missing_fields = [field for field in required_fields if field not in data or data[field] is None]
        if missing_fields:
            raise ValueError(f"缺少必需字段: {', '.join(missing_fields)}")
    
    @staticmethod
    def validate_field_length(data: Dict[str, Any], field_limits: Dict[str, int]) -> None:
        """验证字段长度"""
        for field, max_length in field_limits.items():
            if field in data and data[field] and len(str(data[field])) > max_length:
                raise ValueError(f"字段 {field} 长度不能超过 {max_length} 字符")
    
    @staticmethod
    def validate_enum_values(data: Dict[str, Any], enum_fields: Dict[str, List[str]]) -> None:
        """验证枚举值"""
        for field, valid_values in enum_fields.items():
            if field in data and data[field] and data[field] not in valid_values:
                raise ValueError(f"字段 {field} 的值必须是以下之一: {', '.join(valid_values)}")
    
    @staticmethod
    def validate_unique_constraint(
        existing_record: Optional[Any],
        field_name: str,
        field_value: Any,
        current_id: Optional[Union[UUID, str]] = None
    ) -> None:
        """验证唯一性约束"""
        if existing_record and (not current_id or str(existing_record.id) != str(current_id)):
            raise ValueError(f"{field_name} '{field_value}' 已存在")


class ServiceException(Exception):
    """服务层异常基类"""
    
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}


class ValidationException(ServiceException):
    """数据验证异常"""
    
    def __init__(self, message: str, field_errors: Dict[str, str] = None):
        super().__init__(message, "VALIDATION_ERROR")
        self.field_errors = field_errors or {}


class BusinessException(ServiceException):
    """业务逻辑异常"""
    
    def __init__(self, message: str, business_code: str = None):
        super().__init__(message, business_code)


class ExternalServiceException(ServiceException):
    """外部服务异常"""
    
    def __init__(self, service_name: str, message: str, status_code: int = None):
        super().__init__(f"{service_name}: {message}", "EXTERNAL_SERVICE_ERROR")
        self.service_name = service_name
        self.status_code = status_code


# 服务结果封装
class ServiceResult:
    """服务结果封装"""
    
    def __init__(self, success: bool, data: Any = None, message: str = None, errors: List[str] = None):
        self.success = success
        self.data = data
        self.message = message
        self.errors = errors or []
    
    @classmethod
    def success(cls, data: Any = None, message: str = "操作成功") -> "ServiceResult":
        """创建成功结果"""
        return cls(success=True, data=data, message=message)
    
    @classmethod
    def failure(cls, message: str = "操作失败", errors: List[str] = None) -> "ServiceResult":
        """创建失败结果"""
        return cls(success=False, message=message, errors=errors)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "success": self.success,
            "data": self.data,
            "message": self.message,
            "errors": self.errors
        }