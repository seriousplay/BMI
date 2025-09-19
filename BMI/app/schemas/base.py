"""
基础响应模式
Base Response Schemas
"""

from typing import Any, Dict, Generic, List, Optional, TypeVar
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

# 泛型类型变量
T = TypeVar('T')


class BaseSchema(BaseModel):
    """基础Schema配置"""
    model_config = ConfigDict(
        from_attributes=True,
        use_enum_values=True,
        str_strip_whitespace=True,
        validate_assignment=True
    )


class TimestampSchema(BaseSchema):
    """时间戳Schema混入"""
    created_at: datetime = Field(description="创建时间")
    updated_at: datetime = Field(description="更新时间")


class UUIDSchema(BaseSchema):
    """UUID Schema混入"""
    id: UUID = Field(description="唯一标识符")


class SoftDeleteSchema(BaseSchema):
    """软删除Schema混入"""
    is_deleted: bool = Field(False, description="是否已删除")
    deleted_at: Optional[datetime] = Field(None, description="删除时间")


class BaseResponseSchema(UUIDSchema, TimestampSchema):
    """基础响应Schema"""
    pass


class PaginationMeta(BaseSchema):
    """分页元数据"""
    page: int = Field(description="当前页码")
    size: int = Field(description="每页大小")
    total: int = Field(description="总记录数")
    pages: int = Field(description="总页数")
    has_next: bool = Field(description="是否有下一页")
    has_prev: bool = Field(description="是否有上一页")


class PaginatedResponse(BaseSchema, Generic[T]):
    """分页响应模式"""
    items: List[T] = Field(description="数据项列表")
    meta: PaginationMeta = Field(description="分页元数据")


class APIResponse(BaseSchema, Generic[T]):
    """统一API响应模式"""
    success: bool = Field(True, description="请求是否成功")
    message: str = Field("操作成功", description="响应消息")
    data: Optional[T] = Field(None, description="响应数据")
    error_code: Optional[str] = Field(None, description="错误代码")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="响应时间")


class ErrorResponse(BaseSchema):
    """错误响应模式"""
    success: bool = Field(False, description="请求是否成功")
    message: str = Field(description="错误消息")
    error_code: str = Field(description="错误代码")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详情")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="响应时间")


class ValidationErrorDetail(BaseSchema):
    """验证错误详情"""
    field: str = Field(description="字段名")
    message: str = Field(description="错误消息")
    value: Any = Field(description="错误值")


class ValidationErrorResponse(ErrorResponse):
    """验证错误响应"""
    validation_errors: List[ValidationErrorDetail] = Field(description="验证错误列表")


class HealthCheckResponse(BaseSchema):
    """健康检查响应"""
    status: str = Field(description="服务状态")
    version: str = Field(description="版本号")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="检查时间")
    services: Dict[str, str] = Field(description="各服务状态")


class OperationResult(BaseSchema):
    """操作结果"""
    success: bool = Field(description="操作是否成功")
    message: str = Field(description="操作消息")
    affected_rows: Optional[int] = Field(None, description="影响的行数")
    details: Optional[Dict[str, Any]] = Field(None, description="操作详情")


class BulkOperationResult(BaseSchema):
    """批量操作结果"""
    total: int = Field(description="总操作数")
    success_count: int = Field(description="成功数量")
    failed_count: int = Field(description="失败数量")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="错误列表")


class SearchParams(BaseSchema):
    """搜索参数"""
    q: Optional[str] = Field(None, max_length=100, description="搜索关键词")
    fields: Optional[List[str]] = Field(None, description="搜索字段")
    page: int = Field(1, ge=1, description="页码")
    size: int = Field(20, ge=1, le=100, description="每页大小")
    sort_by: Optional[str] = Field(None, description="排序字段")
    sort_order: str = Field("asc", pattern="^(asc|desc)$", description="排序方向")


class FilterParams(BaseSchema):
    """过滤参数基类"""
    created_after: Optional[datetime] = Field(None, description="创建时间起始")
    created_before: Optional[datetime] = Field(None, description="创建时间结束")
    updated_after: Optional[datetime] = Field(None, description="更新时间起始")
    updated_before: Optional[datetime] = Field(None, description="更新时间结束")


class FileInfo(BaseSchema):
    """文件信息"""
    filename: str = Field(description="文件名")
    content_type: str = Field(description="文件类型")
    size: int = Field(description="文件大小(字节)")
    url: str = Field(description="文件URL")
    upload_time: datetime = Field(default_factory=datetime.utcnow, description="上传时间")


class UploadResponse(BaseSchema):
    """文件上传响应"""
    files: List[FileInfo] = Field(description="上传的文件列表")
    message: str = Field("文件上传成功", description="响应消息")


# 创建常用响应的便捷函数
def success_response(data: Any = None, message: str = "操作成功") -> APIResponse:
    """创建成功响应"""
    return APIResponse(
        success=True,
        message=message,
        data=data
    )


def error_response(
    message: str = "操作失败",
    error_code: str = "UNKNOWN_ERROR",
    details: Optional[Dict[str, Any]] = None
) -> ErrorResponse:
    """创建错误响应"""
    return ErrorResponse(
        success=False,
        message=message,
        error_code=error_code,
        details=details
    )


def validation_error_response(
    message: str = "数据验证失败",
    validation_errors: List[ValidationErrorDetail] = None
) -> ValidationErrorResponse:
    """创建验证错误响应"""
    return ValidationErrorResponse(
        success=False,
        message=message,
        error_code="VALIDATION_ERROR",
        validation_errors=validation_errors or []
    )


def paginated_response(
    items: List[Any],
    page: int,
    size: int,
    total: int
) -> PaginatedResponse:
    """创建分页响应"""
    pages = (total + size - 1) // size
    
    return PaginatedResponse(
        items=items,
        meta=PaginationMeta(
            page=page,
            size=size,
            total=total,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1
        )
    )


# 常用错误代码
class ErrorCodes:
    """错误代码常量"""
    # 通用错误
    UNKNOWN_ERROR = "UNKNOWN_ERROR"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    DUPLICATE_RESOURCE = "DUPLICATE_RESOURCE"
    
    # 认证相关
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    TOKEN_INVALID = "TOKEN_INVALID"
    
    # 用户相关
    USER_NOT_FOUND = "USER_NOT_FOUND"
    USER_ALREADY_EXISTS = "USER_ALREADY_EXISTS"
    USER_INACTIVE = "USER_INACTIVE"
    USER_BANNED = "USER_BANNED"
    
    # 密码相关
    PASSWORD_TOO_WEAK = "PASSWORD_TOO_WEAK"
    PASSWORD_INCORRECT = "PASSWORD_INCORRECT"
    
    # 业务相关
    COURSE_NOT_FOUND = "COURSE_NOT_FOUND"
    LESSON_NOT_FOUND = "LESSON_NOT_FOUND"
    AI_SERVICE_ERROR = "AI_SERVICE_ERROR"
    
    # 系统相关
    DATABASE_ERROR = "DATABASE_ERROR"
    EXTERNAL_SERVICE_ERROR = "EXTERNAL_SERVICE_ERROR"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"


# HTTP状态码映射
STATUS_CODE_MAPPING = {
    ErrorCodes.VALIDATION_ERROR: 400,
    ErrorCodes.AUTHENTICATION_FAILED: 401,
    ErrorCodes.TOKEN_EXPIRED: 401,
    ErrorCodes.TOKEN_INVALID: 401,
    ErrorCodes.PERMISSION_DENIED: 403,
    ErrorCodes.RESOURCE_NOT_FOUND: 404,
    ErrorCodes.USER_NOT_FOUND: 404,
    ErrorCodes.COURSE_NOT_FOUND: 404,
    ErrorCodes.LESSON_NOT_FOUND: 404,
    ErrorCodes.USER_ALREADY_EXISTS: 409,
    ErrorCodes.DUPLICATE_RESOURCE: 409,
    ErrorCodes.RATE_LIMIT_EXCEEDED: 429,
    ErrorCodes.DATABASE_ERROR: 500,
    ErrorCodes.AI_SERVICE_ERROR: 500,
    ErrorCodes.EXTERNAL_SERVICE_ERROR: 502,
    ErrorCodes.UNKNOWN_ERROR: 500,
}