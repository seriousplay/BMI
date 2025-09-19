"""
AI智能体路由
AI Agent Routes
"""

from typing import List, Dict, Any, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.database import get_db_session
from app.api.dependencies.auth import get_current_active_user, require_teacher_or_admin
from app.api.dependencies.pagination import get_pagination_params, PaginationParams
from app.repositories.ai_session_repository import AISessionRepository, AIMessageRepository
from app.schemas.base import APIResponse, PaginatedResponse, paginated_response
from app.schemas.ai_session import (
    AISessionCreate, AISessionResponse, AISessionUpdate,
    AIMessageCreate, AIMessageResponse, ChatRequest, ChatResponse,
    AIPersonalityResponse, AIModelConfigResponse
)
from app.services.ai_service import AIService
from app.models import User, AIProvider

router = APIRouter()


@router.post(
    "/chat",
    response_model=APIResponse[ChatResponse],
    summary="AI对话",
    description="与AI智能体进行对话交流"
)
async def chat_with_ai(
    chat_request: ChatRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[ChatResponse]:
    """与AI进行对话"""
    
    ai_service = AIService(session)
    
    try:
        # 创建或获取会话
        ai_session = None
        if chat_request.session_id:
            session_repo = AISessionRepository(session)
            ai_session = await session_repo.get(chat_request.session_id)
            
            if not ai_session or ai_session.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="会话不存在或无权访问"
                )
        
        # 发送消息并获取回复
        response = await ai_service.chat(
            message=chat_request.message,
            user_id=current_user.id,
            session_id=chat_request.session_id,
            context=chat_request.context,
            preferred_provider=chat_request.preferred_provider
        )
        
        return APIResponse(
            success=True,
            message="对话成功",
            data=response
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"对话失败: {str(e)}"
        )


@router.get(
    "/sessions",
    response_model=APIResponse[PaginatedResponse[AISessionResponse]],
    summary="获取AI会话列表",
    description="获取当前用户的AI会话列表"
)
async def get_user_sessions(
    pagination: PaginationParams = Depends(get_pagination_params),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[PaginatedResponse[AISessionResponse]]:
    """获取用户的AI会话列表"""
    
    session_repo = AISessionRepository(session)
    
    # 获取用户的会话列表
    sessions = await session_repo.get_user_sessions(
        user_id=current_user.id,
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    # 获取总数
    total = await session_repo.count(user_id=current_user.id)
    
    # 转换为响应格式
    session_responses = [AISessionResponse.model_validate(s) for s in sessions]
    
    # 创建分页响应
    paginated_data = paginated_response(
        items=session_responses,
        page=pagination.page,
        size=pagination.size,
        total=total
    )
    
    return APIResponse(
        success=True,
        message="获取会话列表成功",
        data=paginated_data
    )


@router.post(
    "/sessions",
    response_model=APIResponse[AISessionResponse],
    summary="创建AI会话",
    description="创建新的AI对话会话",
    status_code=status.HTTP_201_CREATED
)
async def create_session(
    session_data: AISessionCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[AISessionResponse]:
    """创建新的AI会话"""
    
    session_repo = AISessionRepository(session)
    
    # 创建会话数据
    create_data = session_data.model_dump()
    create_data["user_id"] = current_user.id
    
    # 创建会话
    new_session = await session_repo.create(create_data)
    
    return APIResponse(
        success=True,
        message="会话创建成功",
        data=AISessionResponse.model_validate(new_session)
    )


@router.get(
    "/sessions/{session_id}",
    response_model=APIResponse[AISessionResponse],
    summary="获取AI会话详情",
    description="获取指定AI会话的详细信息"
)
async def get_session(
    session_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[AISessionResponse]:
    """获取AI会话详情"""
    
    session_repo = AISessionRepository(session)
    ai_session = await session_repo.get(session_id)
    
    if not ai_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    # 检查权限
    if ai_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )
    
    return APIResponse(
        success=True,
        message="获取会话详情成功",
        data=AISessionResponse.model_validate(ai_session)
    )


@router.put(
    "/sessions/{session_id}",
    response_model=APIResponse[AISessionResponse],
    summary="更新AI会话",
    description="更新AI会话信息"
)
async def update_session(
    session_id: UUID,
    session_data: AISessionUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[AISessionResponse]:
    """更新AI会话"""
    
    session_repo = AISessionRepository(session)
    ai_session = await session_repo.get(session_id)
    
    if not ai_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    # 检查权限
    if ai_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此会话"
        )
    
    # 更新会话
    update_data = session_data.model_dump(exclude_unset=True, exclude_none=True)
    updated_session = await session_repo.update(session_id, update_data)
    
    return APIResponse(
        success=True,
        message="会话更新成功",
        data=AISessionResponse.model_validate(updated_session)
    )


@router.delete(
    "/sessions/{session_id}",
    response_model=APIResponse[dict],
    summary="删除AI会话",
    description="删除指定的AI会话"
)
async def delete_session(
    session_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[dict]:
    """删除AI会话"""
    
    session_repo = AISessionRepository(session)
    ai_session = await session_repo.get(session_id)
    
    if not ai_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    # 检查权限
    if ai_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此会话"
        )
    
    # 删除会话
    success = await session_repo.delete(session_id, soft_delete=True)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除会话失败"
        )
    
    return APIResponse(
        success=True,
        message="会话删除成功",
        data={"session_id": str(session_id)}
    )


@router.get(
    "/sessions/{session_id}/messages",
    response_model=APIResponse[PaginatedResponse[AIMessageResponse]],
    summary="获取会话消息",
    description="获取指定会话的消息记录"
)
async def get_session_messages(
    session_id: UUID,
    pagination: PaginationParams = Depends(get_pagination_params),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[PaginatedResponse[AIMessageResponse]]:
    """获取会话消息记录"""
    
    # 检查会话权限
    session_repo = AISessionRepository(session)
    ai_session = await session_repo.get(session_id)
    
    if not ai_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    if ai_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )
    
    # 获取消息列表
    message_repo = AIMessageRepository(session)
    messages = await message_repo.get_session_messages(
        session_id=session_id,
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    # 获取总数
    total = await message_repo.count(session_id=session_id)
    
    # 转换为响应格式
    message_responses = [AIMessageResponse.model_validate(msg) for msg in messages]
    
    # 创建分页响应
    paginated_data = paginated_response(
        items=message_responses,
        page=pagination.page,
        size=pagination.size,
        total=total
    )
    
    return APIResponse(
        success=True,
        message="获取消息记录成功",
        data=paginated_data
    )


@router.get(
    "/providers",
    response_model=APIResponse[List[Dict[str, Any]]],
    summary="获取AI供应商列表",
    description="获取可用的AI供应商及其配置信息"
)
async def get_ai_providers(
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[List[Dict[str, Any]]]:
    """获取AI供应商列表"""
    
    providers = []
    for provider in AIProvider:
        provider_info = {
            "name": provider.value,
            "display_name": {
                AIProvider.QWEN: "通义千问",
                AIProvider.DEEPSEEK: "DeepSeek",
                AIProvider.ZHIPU: "智谱AI", 
                AIProvider.BAIDU: "百度文心",
                AIProvider.OPENAI: "OpenAI",
                AIProvider.ANTHROPIC: "Anthropic Claude"
            }.get(provider, provider.value),
            "priority": provider.priority if hasattr(provider, 'priority') else 999,
            "is_domestic": provider in [AIProvider.QWEN, AIProvider.DEEPSEEK, AIProvider.ZHIPU, AIProvider.BAIDU]
        }
        providers.append(provider_info)
    
    # 按优先级排序（国内模型优先）
    providers.sort(key=lambda x: x["priority"])
    
    return APIResponse(
        success=True,
        message="获取供应商列表成功",
        data=providers
    )


@router.get(
    "/personalities",
    response_model=APIResponse[List[AIPersonalityResponse]],
    summary="获取AI人格列表",
    description="获取可用的AI人格类型（管理员权限）"
)
async def get_ai_personalities(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_teacher_or_admin)
) -> APIResponse[List[AIPersonalityResponse]]:
    """获取AI人格列表"""
    
    from app.repositories.ai_personality_repository import AIPersonalityRepository
    
    personality_repo = AIPersonalityRepository(session)
    personalities = await personality_repo.get_active_personalities()
    
    personality_responses = [
        AIPersonalityResponse.model_validate(p) for p in personalities
    ]
    
    return APIResponse(
        success=True,
        message="获取AI人格列表成功",
        data=personality_responses
    )


@router.get(
    "/models",
    response_model=APIResponse[List[AIModelConfigResponse]],
    summary="获取AI模型配置",
    description="获取可用的AI模型配置信息（管理员权限）"
)
async def get_ai_models(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_teacher_or_admin)
) -> APIResponse[List[AIModelConfigResponse]]:
    """获取AI模型配置"""
    
    from app.repositories.ai_model_repository import AIModelConfigRepository
    
    model_repo = AIModelConfigRepository(session)
    models = await model_repo.get_active_models()
    
    model_responses = [
        AIModelConfigResponse.model_validate(m) for m in models
    ]
    
    # 按供应商优先级和模型权重排序
    model_responses.sort(key=lambda x: (x.provider.priority, -x.performance_score))
    
    return APIResponse(
        success=True,
        message="获取AI模型配置成功",
        data=model_responses
    )


@router.post(
    "/feedback",
    response_model=APIResponse[dict],
    summary="提交AI反馈",
    description="对AI回复质量进行评价反馈"
)
async def submit_feedback(
    message_id: UUID,
    rating: int,
    feedback: Optional[str] = None,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[dict]:
    """提交AI反馈"""
    
    if not (1 <= rating <= 5):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="评分必须在1-5之间"
        )
    
    message_repo = AIMessageRepository(session)
    message = await message_repo.get(message_id)
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="消息不存在"
        )
    
    # 检查消息是否属于当前用户的会话
    session_repo = AISessionRepository(session)
    ai_session = await session_repo.get(message.session_id)
    
    if not ai_session or ai_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权对此消息进行反馈"
        )
    
    # 更新消息反馈
    feedback_data = {
        "user_rating": rating,
        "user_feedback": feedback
    }
    
    await message_repo.update(message_id, feedback_data)
    
    return APIResponse(
        success=True,
        message="反馈提交成功",
        data={"message_id": str(message_id), "rating": rating}
    )