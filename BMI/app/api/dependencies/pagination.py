"""
分页依赖
Pagination Dependencies
"""

from typing import Optional, Dict, Any
from fastapi import Query, HTTPException, status
from pydantic import BaseModel, Field

from app.core.config import settings


class PaginationParams(BaseModel):
    """分页参数模型"""
    page: int = Field(1, ge=1, description="页码，从1开始")
    size: int = Field(20, ge=1, le=100, description="每页大小，最大100")
    
    @property
    def offset(self) -> int:
        """计算偏移量"""
        return (self.page - 1) * self.size
    
    @property
    def limit(self) -> int:
        """获取限制数量"""
        return self.size


class PaginationResponse(BaseModel):
    """分页响应模型"""
    page: int = Field(description="当前页码")
    size: int = Field(description="每页大小")
    total: int = Field(description="总记录数")
    pages: int = Field(description="总页数")
    has_next: bool = Field(description="是否有下一页")
    has_prev: bool = Field(description="是否有上一页")
    
    @classmethod
    def create(cls, page: int, size: int, total: int) -> "PaginationResponse":
        """创建分页响应"""
        pages = (total + size - 1) // size  # 向上取整
        
        return cls(
            page=page,
            size=size,
            total=total,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1
        )


async def get_pagination_params(
    page: int = Query(1, ge=1, description="页码，从1开始"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE, description="每页大小")
) -> PaginationParams:
    """获取分页参数依赖"""
    return PaginationParams(page=page, size=size)


class SortParams(BaseModel):
    """排序参数模型"""
    sort_by: Optional[str] = Field(None, description="排序字段")
    sort_order: str = Field("asc", pattern="^(asc|desc)$", description="排序方向")
    
    def get_order_by_clause(self, allowed_fields: Dict[str, str]) -> Optional[str]:
        """获取排序子句"""
        if not self.sort_by or self.sort_by not in allowed_fields:
            return None
        
        field_name = allowed_fields[self.sort_by]
        return f"{field_name} {self.sort_order.upper()}"


async def get_sort_params(
    sort_by: Optional[str] = Query(None, description="排序字段"),
    sort_order: str = Query("asc", regex="^(asc|desc)$", description="排序方向")
) -> SortParams:
    """获取排序参数依赖"""
    return SortParams(sort_by=sort_by, sort_order=sort_order)


class FilterParams(BaseModel):
    """过滤参数模型"""
    search: Optional[str] = Field(None, max_length=100, description="搜索关键词")
    
    def get_search_conditions(self, search_fields: list) -> Optional[str]:
        """获取搜索条件"""
        if not self.search or not search_fields:
            return None
        
        search_term = f"%{self.search}%"
        conditions = [f"{field} ILIKE :search" for field in search_fields]
        return " OR ".join(conditions)


async def get_filter_params(
    search: Optional[str] = Query(None, max_length=100, description="搜索关键词")
) -> FilterParams:
    """获取过滤参数依赖"""
    return FilterParams(search=search)


class CombinedParams(BaseModel):
    """组合查询参数"""
    pagination: PaginationParams
    sort: SortParams
    filter: FilterParams
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "offset": self.pagination.offset,
            "limit": self.pagination.limit,
            "search": self.filter.search,
            "sort_by": self.sort.sort_by,
            "sort_order": self.sort.sort_order
        }


async def get_combined_params(
    pagination: PaginationParams = Query(...),
    sort: SortParams = Query(...),
    filter: FilterParams = Query(...)
) -> CombinedParams:
    """获取组合查询参数依赖"""
    return CombinedParams(
        pagination=pagination,
        sort=sort,
        filter=filter
    )


# 预定义的排序字段映射
COMMON_SORT_FIELDS = {
    "created_at": "created_at",
    "updated_at": "updated_at", 
    "name": "name",
    "title": "title",
    "id": "id"
}

USER_SORT_FIELDS = {
    **COMMON_SORT_FIELDS,
    "username": "username",
    "email": "email",
    "full_name": "full_name",
    "role": "role",
    "status": "status",
    "last_login": "last_login_at"
}

COURSE_SORT_FIELDS = {
    **COMMON_SORT_FIELDS,
    "subject": "subject",
    "grade": "grade_level",
    "difficulty": "difficulty_level",
    "rating": "average_rating",
    "enrollment": "enrollment_count",
    "completion": "completion_rate"
}

AI_SESSION_SORT_FIELDS = {
    **COMMON_SORT_FIELDS,
    "session_type": "session_type",
    "provider": "ai_provider",
    "model": "model_name",
    "activity": "last_activity_at",
    "messages": "message_count"
}


class QueryBuilder:
    """SQL查询构建器"""
    
    def __init__(self, base_query: str):
        self.base_query = base_query
        self.conditions = []
        self.params = {}
    
    def add_search_condition(self, search_condition: str, search_term: str):
        """添加搜索条件"""
        if search_condition:
            self.conditions.append(f"({search_condition})")
            self.params["search"] = search_term
    
    def add_filter_condition(self, field: str, value: Any, operator: str = "="):
        """添加过滤条件"""
        if value is not None:
            param_name = f"filter_{field}"
            self.conditions.append(f"{field} {operator} :{param_name}")
            self.params[param_name] = value
    
    def add_date_range_filter(self, field: str, start_date: str = None, end_date: str = None):
        """添加日期范围过滤"""
        if start_date:
            self.conditions.append(f"{field} >= :start_date")
            self.params["start_date"] = start_date
        
        if end_date:
            self.conditions.append(f"{field} <= :end_date")
            self.params["end_date"] = end_date
    
    def build_query(self, sort_clause: str = None, limit: int = None, offset: int = 0) -> tuple:
        """构建最终查询"""
        query = self.base_query
        
        # 添加WHERE条件
        if self.conditions:
            query += " WHERE " + " AND ".join(self.conditions)
        
        # 添加排序
        if sort_clause:
            query += f" ORDER BY {sort_clause}"
        
        # 添加分页
        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"
        
        return query, self.params
    
    def build_count_query(self) -> tuple:
        """构建计数查询"""
        # 从基础查询中提取FROM部分
        from_index = self.base_query.upper().find("FROM")
        if from_index == -1:
            raise ValueError("Invalid base query: missing FROM clause")
        
        count_query = "SELECT COUNT(*) " + self.base_query[from_index:]
        
        # 添加WHERE条件
        if self.conditions:
            count_query += " WHERE " + " AND ".join(self.conditions)
        
        return count_query, self.params