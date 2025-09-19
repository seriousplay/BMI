"""
用户管理路由
User Management Routes
"""

from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.database import get_db_session
from app.api.dependencies.auth import (
    get_current_active_user, require_admin, require_teacher_or_admin
)
from app.api.dependencies.pagination import get_pagination_params, PaginationParams
from app.core.security import get_password_hash
from app.repositories.user_repository import UserRepository, UserProfileRepository
from app.schemas.base import APIResponse, PaginatedResponse, paginated_response
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserSummary,
    UserProfileCreate, UserProfileUpdate, UserProfileResponse,
    UserSearchParams, UserStatsResponse
)
from app.models import User, UserRole, UserStatus

router = APIRouter()


@router.post(
    "",
    response_model=APIResponse[UserResponse],
    summary="创建用户",
    description="创建新用户（管理员权限）",
    status_code=status.HTTP_201_CREATED
)
async def create_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin)
) -> APIResponse[UserResponse]:
    """创建新用户"""
    
    user_repo = UserRepository(session)
    
    # 检查用户名是否已存在
    existing_user = await user_repo.get_by_username(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    existing_email = await user_repo.get_by_email(user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="邮箱已存在"
        )
    
    # 检查手机号是否已存在（如果提供）
    if user_data.phone:
        existing_phone = await user_repo.get_by_phone(user_data.phone)
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="手机号已存在"
            )
    
    # 创建用户数据
    create_data = user_data.model_dump(exclude={"password"})
    create_data["hashed_password"] = get_password_hash(user_data.password)
    create_data["status"] = UserStatus.ACTIVE
    create_data["created_by"] = current_user.id
    
    # 创建用户
    new_user = await user_repo.create(create_data)
    
    return APIResponse(
        success=True,
        message="用户创建成功",
        data=UserResponse.model_validate(new_user)
    )


@router.get(
    "",
    response_model=APIResponse[PaginatedResponse[UserSummary]],
    summary="获取用户列表",
    description="分页获取用户列表（管理员权限）"
)
async def get_users(
    pagination: PaginationParams = Depends(get_pagination_params),
    role: UserRole = Query(None, description="角色过滤"),
    status: UserStatus = Query(None, description="状态过滤"),
    search: str = Query(None, max_length=100, description="搜索关键词"),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_teacher_or_admin)
) -> APIResponse[PaginatedResponse[UserSummary]]:
    """获取用户列表"""
    
    user_repo = UserRepository(session)
    
    # 获取用户列表
    users = await user_repo.search_users(
        search_term=search or "",
        role=role,
        status=status,
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    # 获取总数
    total = await user_repo.count(role=role, status=status)
    
    # 转换为摘要格式
    user_summaries = [UserSummary.model_validate(user) for user in users]
    
    # 创建分页响应
    paginated_data = paginated_response(
        items=user_summaries,
        page=pagination.page,
        size=pagination.size,
        total=total
    )
    
    return APIResponse(
        success=True,
        message="获取用户列表成功",
        data=paginated_data
    )


@router.get(
    "/{user_id}",
    response_model=APIResponse[UserResponse],
    summary="获取用户详情",
    description="根据用户ID获取用户详细信息"
)
async def get_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[UserResponse]:
    """获取用户详情"""
    
    user_repo = UserRepository(session)
    
    # 检查权限：只能查看自己的信息或管理员可以查看所有用户
    if (str(current_user.id) != str(user_id) and 
        current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此用户信息"
        )
    
    # 获取用户信息
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return APIResponse(
        success=True,
        message="获取用户信息成功",
        data=UserResponse.model_validate(user)
    )


@router.put(
    "/{user_id}",
    response_model=APIResponse[UserResponse],
    summary="更新用户信息",
    description="更新用户基本信息"
)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[UserResponse]:
    """更新用户信息"""
    
    user_repo = UserRepository(session)
    
    # 检查权限：只能修改自己的信息或管理员可以修改所有用户
    if (str(current_user.id) != str(user_id) and 
        current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此用户信息"
        )
    
    # 检查用户是否存在
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 检查手机号是否已被其他用户使用
    if user_data.phone and user_data.phone != user.phone:
        existing_phone = await user_repo.get_by_phone(user_data.phone)
        if existing_phone and existing_phone.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="手机号已被其他用户使用"
            )
    
    # 更新用户信息
    update_data = user_data.model_dump(exclude_unset=True, exclude_none=True)
    update_data["updated_by"] = current_user.id
    
    updated_user = await user_repo.update(user_id, update_data)
    
    return APIResponse(
        success=True,
        message="用户信息更新成功",
        data=UserResponse.model_validate(updated_user)
    )


@router.delete(
    "/{user_id}",
    response_model=APIResponse[dict],
    summary="删除用户",
    description="删除用户（软删除，管理员权限）"
)
async def delete_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin)
) -> APIResponse[dict]:
    """删除用户"""
    
    user_repo = UserRepository(session)
    
    # 检查用户是否存在
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 不能删除自己
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户"
        )
    
    # 执行软删除
    success = await user_repo.delete(user_id, soft_delete=True)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除用户失败"
        )
    
    return APIResponse(
        success=True,
        message="用户删除成功",
        data={"user_id": str(user_id)}
    )


@router.patch(
    "/{user_id}/status",
    response_model=APIResponse[UserResponse],
    summary="更新用户状态",
    description="更新用户状态（管理员权限）"
)
async def update_user_status(
    user_id: UUID,
    new_status: UserStatus,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin)
) -> APIResponse[UserResponse]:
    """更新用户状态"""
    
    user_repo = UserRepository(session)
    
    # 检查用户是否存在
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 不能修改自己的状态
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能修改自己的状态"
        )
    
    # 更新状态
    success = await user_repo.update_status(user_id, new_status)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="状态更新失败"
        )
    
    # 获取更新后的用户信息
    updated_user = await user_repo.get(user_id)
    
    return APIResponse(
        success=True,
        message=f"用户状态已更新为: {new_status.value}",
        data=UserResponse.model_validate(updated_user)
    )


@router.get(
    "/{user_id}/profile",
    response_model=APIResponse[UserProfileResponse],
    summary="获取用户档案",
    description="获取用户详细档案信息"
)
async def get_user_profile(
    user_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[UserProfileResponse]:
    """获取用户档案"""
    
    # 检查权限
    if (str(current_user.id) != str(user_id) and 
        current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此用户档案"
        )
    
    profile_repo = UserProfileRepository(session)
    profile = await profile_repo.get_by_user_id(user_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户档案不存在"
        )
    
    return APIResponse(
        success=True,
        message="获取用户档案成功",
        data=UserProfileResponse.model_validate(profile)
    )


@router.put(
    "/{user_id}/profile",
    response_model=APIResponse[UserProfileResponse],
    summary="更新用户档案",
    description="创建或更新用户详细档案"
)
async def update_user_profile(
    user_id: UUID,
    profile_data: UserProfileUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[UserProfileResponse]:
    """更新用户档案"""
    
    # 检查权限
    if (str(current_user.id) != str(user_id) and 
        current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此用户档案"
        )
    
    # 检查用户是否存在
    user_repo = UserRepository(session)
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 创建或更新档案
    profile_repo = UserProfileRepository(session)
    update_data = profile_data.model_dump(exclude_unset=True, exclude_none=True)
    
    profile = await profile_repo.create_or_update_profile(user_id, update_data)
    
    return APIResponse(
        success=True,
        message="用户档案更新成功",
        data=UserProfileResponse.model_validate(profile)
    )


@router.get(
    "/stats/overview",
    response_model=APIResponse[UserStatsResponse],
    summary="获取用户统计",
    description="获取用户统计信息（管理员权限）"
)
async def get_user_statistics(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin)
) -> APIResponse[UserStatsResponse]:
    """获取用户统计信息"""
    
    user_repo = UserRepository(session)
    stats = await user_repo.get_user_statistics()
    
    return APIResponse(
        success=True,
        message="获取统计信息成功",
        data=UserStatsResponse.model_validate(stats)
    )