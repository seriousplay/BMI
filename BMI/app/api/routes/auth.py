"""
认证授权路由
Authentication and Authorization Routes
"""

from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.database import get_db_session
from app.api.dependencies.auth import (
    security, create_access_token, create_refresh_token, verify_token,
    get_current_user, get_current_active_user
)
from app.core.config import settings
from app.core.security import verify_password, get_password_hash
from app.repositories.user_repository import UserRepository
from app.schemas.base import APIResponse, ErrorResponse, ErrorCodes
from app.schemas.user import (
    LoginRequest, LoginResponse, RefreshTokenRequest, RefreshTokenResponse,
    ChangePasswordRequest, ResetPasswordRequest, UserResponse
)
from app.models import User, UserStatus
from app.services.cache_warmer import warm_user_cache

router = APIRouter()


@router.post(
    "/login",
    response_model=APIResponse[LoginResponse],
    summary="用户登录",
    description="使用用户名/邮箱和密码登录系统"
)
async def login(
    request: Request,
    login_data: LoginRequest,
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[LoginResponse]:
    """用户登录"""
    
    user_repo = UserRepository(session)
    
    # 尝试通过用户名或邮箱查找用户
    user = None
    if "@" in login_data.username:
        user = await user_repo.get_by_email(login_data.username)
    else:
        user = await user_repo.get_by_username(login_data.username)
    
    # 验证用户存在且密码正确
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # 检查用户状态
    if user.status == UserStatus.BANNED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被封禁"
        )
    
    if user.status == UserStatus.SUSPENDED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被暂停"
        )
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    # 创建刷新令牌
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    # 更新登录信息
    client_ip = request.client.host if request.client else "unknown"
    from datetime import datetime
    await user_repo.update_login_info(
        user.id,
        datetime.utcnow().isoformat(),
        client_ip
    )
    
    # 构造用户上下文信息用于缓存预热
    user_context = {
        "grade_level": getattr(user, "grade_level", None),
        "subjects": getattr(user, "subjects", []),
        "recent_ai_topics": [],  # 可以从用户历史记录中获取
        "active_courses": []  # 可以从用户活跃课程中获取
    }
    
    # 异步预热用户缓存 (不阻塞登录响应)
    import asyncio
    asyncio.create_task(warm_user_cache(str(user.id), user_context))
    
    # 构造响应
    login_response = LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user)
    )
    
    return APIResponse(
        success=True,
        message="登录成功",
        data=login_response
    )


@router.post(
    "/refresh",
    response_model=APIResponse[RefreshTokenResponse],
    summary="刷新令牌",
    description="使用刷新令牌获取新的访问令牌"
)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[RefreshTokenResponse]:
    """刷新访问令牌"""
    
    try:
        # 验证刷新令牌
        token_data = await verify_token(refresh_data.refresh_token)
        
        if token_data["type"] != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="令牌类型无效"
            )
        
        user_id = token_data["user_id"]
        
        # 验证用户仍然存在且状态正常
        user_repo = UserRepository(session)
        user = await user_repo.get(user_id)
        
        if not user or user.status not in [UserStatus.ACTIVE, UserStatus.INACTIVE]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户状态异常"
            )
        
        # 创建新的访问令牌
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user_id},
            expires_delta=access_token_expires
        )
        
        refresh_response = RefreshTokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
        
        return APIResponse(
            success=True,
            message="令牌刷新成功",
            data=refresh_response
        )
        
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌刷新失败"
        )


@router.post(
    "/logout",
    response_model=APIResponse[dict],
    summary="用户登出",
    description="登出当前用户（使令牌失效）"
)
async def logout(
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[dict]:
    """用户登出"""
    
    # 在实际项目中，这里应该将令牌加入黑名单
    # 或者删除相关的用户会话记录
    
    return APIResponse(
        success=True,
        message="登出成功",
        data={"user_id": str(current_user.id)}
    )


@router.post(
    "/change-password",
    response_model=APIResponse[dict],
    summary="修改密码",
    description="用户修改自己的密码"
)
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[dict]:
    """修改密码"""
    
    # 验证当前密码
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前密码错误"
        )
    
    # 检查新密码是否与当前密码相同
    if verify_password(password_data.new_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="新密码不能与当前密码相同"
        )
    
    # 更新密码
    user_repo = UserRepository(session)
    new_password_hash = get_password_hash(password_data.new_password)
    
    success = await user_repo.change_password(current_user.id, new_password_hash)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="密码更新失败"
        )
    
    return APIResponse(
        success=True,
        message="密码修改成功",
        data={"user_id": str(current_user.id)}
    )


@router.post(
    "/reset-password",
    response_model=APIResponse[dict],
    summary="重置密码请求",
    description="发送密码重置邮件"
)
async def reset_password_request(
    reset_data: ResetPasswordRequest,
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[dict]:
    """重置密码请求"""
    
    user_repo = UserRepository(session)
    user = await user_repo.get_by_email(reset_data.email)
    
    if not user:
        # 为了安全，即使用户不存在也返回成功消息
        return APIResponse(
            success=True,
            message="如果邮箱存在，重置密码邮件已发送",
            data={}
        )
    
    # 这里应该生成重置令牌并发送邮件
    # 暂时返回成功响应
    
    return APIResponse(
        success=True,
        message="如果邮箱存在，重置密码邮件已发送",
        data={}
    )


@router.get(
    "/me",
    response_model=APIResponse[UserResponse],
    summary="获取当前用户信息",
    description="获取当前登录用户的详细信息"
)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[UserResponse]:
    """获取当前用户信息"""
    
    return APIResponse(
        success=True,
        message="获取用户信息成功",
        data=UserResponse.model_validate(current_user)
    )


@router.post(
    "/verify-token",
    response_model=APIResponse[dict],
    summary="验证令牌",
    description="验证访问令牌是否有效"
)
async def verify_access_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[dict]:
    """验证访问令牌"""
    
    try:
        token_data = await verify_token(credentials.credentials)
        
        if token_data["type"] != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="令牌类型无效"
            )
        
        # 验证用户是否存在
        user_repo = UserRepository(session)
        user = await user_repo.get(token_data["user_id"])
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在"
            )
        
        return APIResponse(
            success=True,
            message="令牌验证成功",
            data={
                "user_id": token_data["user_id"],
                "token_type": token_data["type"]
            }
        )
        
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌验证失败"
        )