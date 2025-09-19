"""
AI服务
AI Service for handling AI provider integrations with domestic model priority
集成混合智能AI导师系统
"""

import json
import asyncio
import sys
import os
from typing import Dict, Any, Optional, List
from uuid import UUID, uuid4
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

# 添加项目根目录到Python路径，以便导入hybrid_ai_tutor
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.core.config import settings
from app.models import AIProvider, MessageRole
from app.repositories.ai_session_repository import AISessionRepository, AIMessageRepository
from app.repositories.ai_model_repository import AIModelConfigRepository
from app.schemas.ai_session import ChatResponse, AISessionResponse, AIMessageResponse
from app.services.ai_providers.base import BaseAIProvider
from app.services.ai_providers.qwen_provider import QwenProvider
from app.services.ai_providers.deepseek_provider import DeepSeekProvider
from app.services.ai_providers.zhipu_provider import ZhipuProvider
from app.services.ai_providers.baidu_provider import BaiduProvider
from app.services.ai_providers.openai_provider import OpenAIProvider
from app.services.ai_providers.anthropic_provider import AnthropicProvider

# 导入混合AI导师
try:
    from hybrid_ai_tutor import HybridAITutor, LLMProvider, TutoringContext
    HYBRID_TUTOR_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import HybridAITutor: {e}")
    HYBRID_TUTOR_AVAILABLE = False


class AIService:
    """AI服务类，统一管理各个AI供应商"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.session_repo = AISessionRepository(session)
        self.message_repo = AIMessageRepository(session)
        self.model_repo = AIModelConfigRepository(session)
        
        # 初始化AI供应商（按国内优先级排序）
        self.providers: Dict[AIProvider, BaseAIProvider] = {}
        self._init_providers()
        
        # 初始化混合AI导师
        self.hybrid_tutor = None
        if HYBRID_TUTOR_AVAILABLE:
            try:
                self.hybrid_tutor = HybridAITutor(LLMProvider.MOCK)  # 使用MOCK模式进行演示
                print("✅ 混合AI导师初始化成功")
            except Exception as e:
                print(f"❌ 混合AI导师初始化失败: {e}")
                self.hybrid_tutor = None
    
    def _init_providers(self):
        """初始化AI供应商"""
        
        # 按配置的优先级初始化供应商
        provider_classes = {
            AIProvider.QWEN: QwenProvider,
            AIProvider.DEEPSEEK: DeepSeekProvider,
            AIProvider.ZHIPU: ZhipuProvider,
            AIProvider.BAIDU: BaiduProvider,
            AIProvider.OPENAI: OpenAIProvider,
            AIProvider.ANTHROPIC: AnthropicProvider
        }
        
        for provider_type in settings.AI_PROVIDER_PRIORITY:
            if provider_type in provider_classes:
                try:
                    provider_class = provider_classes[provider_type]
                    provider_instance = provider_class()
                    if provider_instance.is_available():
                        self.providers[provider_type] = provider_instance
                except Exception as e:
                    print(f"Failed to initialize {provider_type.value}: {e}")
    
    async def chat(
        self,
        message: str,
        user_id: UUID,
        session_id: Optional[UUID] = None,
        context: Optional[Dict[str, Any]] = None,
        preferred_provider: Optional[AIProvider] = None
    ) -> ChatResponse:
        """进行AI对话"""
        
        # 创建或获取会话
        if session_id:
            ai_session = await self.session_repo.get(session_id)
            if not ai_session or ai_session.user_id != user_id:
                raise ValueError("会话不存在或无权访问")
        else:
            # 创建新会话
            session_data = {
                "user_id": user_id,
                "title": message[:50] + "..." if len(message) > 50 else message,
                "context": context or {}
            }
            ai_session = await self.session_repo.create(session_data)
            session_id = ai_session.id
        
        # 保存用户消息
        user_message = await self.message_repo.create({
            "session_id": session_id,
            "message_type": MessageRole.USER,
            "content": message,
            "metadata": {"timestamp": datetime.utcnow().isoformat()}
        })
        
        try:
            # 优先使用混合AI导师
            if self.hybrid_tutor:
                ai_response = await self._use_hybrid_tutor(message, context, session_id)
            else:
                # 回退到传统AI供应商
                ai_response = await self._use_traditional_provider(message, context, session_id, preferred_provider)
            
            # 保存AI回复
            ai_message = await self.message_repo.create({
                "session_id": session_id,
                "message_type": MessageRole.ASSISTANT,
                "content": ai_response.content,
                "provider": provider.provider_type,
                "model_name": ai_response.model_name,
                "tokens_used": ai_response.tokens_used,
                "response_time": ai_response.response_time,
                "metadata": {
                    "timestamp": datetime.utcnow().isoformat(),
                    "provider_response": ai_response.raw_response
                }
            })
            
            # 更新会话信息
            await self.session_repo.update(session_id, {
                "last_message_at": datetime.utcnow(),
                "message_count": ai_session.message_count + 2,  # 用户消息 + AI回复
                "total_tokens": (ai_session.total_tokens or 0) + (ai_response.tokens_used or 0)
            })
            
            return ChatResponse(
                session_id=session_id,
                message_id=ai_message.id,
                content=ai_response.content,
                provider=provider.provider_type,
                model_name=ai_response.model_name,
                tokens_used=ai_response.tokens_used,
                response_time=ai_response.response_time
            )
            
        except Exception as e:
            # 保存错误消息
            await self.message_repo.create({
                "session_id": session_id,
                "message_type": MessageRole.SYSTEM,
                "content": f"系统错误: {str(e)}",
                "metadata": {
                    "timestamp": datetime.utcnow().isoformat(),
                    "error": True,
                    "error_detail": str(e)
                }
            })
            raise
    
    async def _select_provider(
        self,
        preferred_provider: Optional[AIProvider] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[BaseAIProvider]:
        """选择AI供应商"""
        
        # 如果指定了首选供应商且可用，优先使用
        if preferred_provider and preferred_provider in self.providers:
            provider = self.providers[preferred_provider]
            if await provider.health_check():
                return provider
        
        # 按优先级选择可用的供应商（国内优先）
        for provider_type in settings.AI_PROVIDER_PRIORITY:
            if provider_type in self.providers:
                provider = self.providers[provider_type]
                if await provider.health_check():
                    return provider
        
        return None
    
    async def _get_chat_history(
        self,
        session_id: UUID,
        limit: int = 10
    ) -> List[Dict[str, str]]:
        """获取聊天历史"""
        
        messages = await self.message_repo.get_session_messages(
            session_id=session_id,
            limit=limit,
            order_by="created_at"
        )
        
        history = []
        for msg in messages:
            if msg.message_type in [MessageRole.USER, MessageRole.ASSISTANT]:
                role = "user" if msg.message_type == MessageRole.USER else "assistant"
                history.append({
                    "role": role,
                    "content": msg.content
                })
        
        return history
    
    async def _build_system_prompt(
        self,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """构建系统提示信息"""
        
        base_prompt = """你是北冥智学的AI学习助手，专注于K12教育领域。你的任务是：

1. 提供个性化的学习指导和答疑
2. 根据学生的学习进度和能力调整教学内容
3. 鼓励学生独立思考，培养批判性思维
4. 使用温和友善的语气，营造积极的学习氛围
5. 遵循教育部的教学大纲和课程标准

请始终记住：
- 教育的本质是启发和引导，而非灌输
- 每个学生都有自己的学习节奏和方式
- 学习应该是快乐和有意义的体验"""

        # 根据上下文调整提示
        if context:
            if "grade_level" in context:
                grade = context["grade_level"]
                base_prompt += f"\n\n当前学生年级：{grade}，请调整语言复杂度和教学内容难度。"
            
            if "subject" in context:
                subject = context["subject"]
                base_prompt += f"\n\n当前学科：{subject}，请专注于该学科的知识点和学习方法。"
            
            if "learning_style" in context:
                style = context["learning_style"]
                base_prompt += f"\n\n学生学习风格：{style}，请采用相应的教学方法。"
            
            if "personality" in context:
                personality = context["personality"]
                base_prompt += f"\n\nAI助手人格特征：{personality}"
        
        return base_prompt
    
    async def get_provider_status(self) -> Dict[str, Any]:
        """获取所有供应商状态"""
        
        status = {}
        for provider_type, provider in self.providers.items():
            try:
                is_healthy = await provider.health_check()
                status[provider_type.value] = {
                    "available": True,
                    "healthy": is_healthy,
                    "priority": provider_type.priority if hasattr(provider_type, 'priority') else 999
                }
            except Exception as e:
                status[provider_type.value] = {
                    "available": False,
                    "healthy": False,
                    "error": str(e)
                }
        
        return status
    
    async def get_session_analytics(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """获取会话分析数据"""
        
        session = await self.session_repo.get(session_id)
        if not session:
            raise ValueError("会话不存在")
        
        messages = await self.message_repo.get_session_messages(session_id)
        
        # 统计数据
        total_messages = len(messages)
        user_messages = sum(1 for msg in messages if msg.message_type == MessageRole.USER)
        ai_messages = sum(1 for msg in messages if msg.message_type == MessageRole.ASSISTANT)
        
        # 供应商使用统计
        provider_usage = {}
        total_tokens = 0
        total_response_time = 0
        
        for msg in messages:
            if msg.message_type == MessageRole.ASSISTANT:
                provider = msg.provider.value if msg.provider else "unknown"
                provider_usage[provider] = provider_usage.get(provider, 0) + 1
                
                if msg.tokens_used:
                    total_tokens += msg.tokens_used
                if msg.response_time:
                    total_response_time += msg.response_time
        
        avg_response_time = total_response_time / ai_messages if ai_messages > 0 else 0
        
        return {
            "session_id": str(session_id),
            "total_messages": total_messages,
            "user_messages": user_messages,
            "ai_messages": ai_messages,
            "total_tokens": total_tokens,
            "avg_response_time": avg_response_time,
            "provider_usage": provider_usage,
            "session_duration": (datetime.utcnow() - session.created_at).total_seconds(),
            "created_at": session.created_at.isoformat(),
            "last_activity": session.last_message_at.isoformat() if session.last_message_at else None
        }
    
    async def _use_hybrid_tutor(self, message: str, context: Optional[Dict[str, Any]], session_id: UUID):
        """使用混合AI导师生成响应"""
        
        # 构建导师上下文
        tutoring_context = TutoringContext(
            user_id=str(session_id),  # 使用session_id作为用户标识
            subject=context.get('subject', '数学') if context else '数学',
            current_topic=context.get('topic', '基础概念') if context else '基础概念',
            learning_level=0.6,  # 默认中等水平
            emotional_state="neutral",
            session_history=[],  # 可以从数据库加载历史
            knowledge_gaps=[],
            preferred_learning_style="visual"
        )
        
        # 调用混合AI导师
        tutor_response = await self.hybrid_tutor.generate_response(message, tutoring_context)
        
        # 构建标准的AI响应格式
        class MockAIResponse:
            def __init__(self, content: str):
                self.content = content
                self.model_name = "hybrid-ai-tutor"
                self.tokens_used = len(content.split())  # 简单估算
                self.response_time = 0.5  # 固定响应时间
                self.raw_response = tutor_response
        
        return MockAIResponse(tutor_response.get('content', '抱歉，我现在无法回答您的问题。'))
    
    async def _use_traditional_provider(self, message: str, context: Optional[Dict[str, Any]], session_id: UUID, preferred_provider: Optional[AIProvider]):
        """使用传统AI供应商生成响应"""
        
        # 选择AI供应商
        provider = await self._select_provider(preferred_provider, context)
        if not provider:
            raise ValueError("没有可用的AI供应商")
        
        # 获取会话历史
        chat_history = await self._get_chat_history(session_id, limit=10)
        
        # 构建提示信息
        system_prompt = await self._build_system_prompt(context)
        
        # 调用AI供应商
        ai_response = await provider.chat(
            message=message,
            system_prompt=system_prompt,
            chat_history=chat_history,
            user_context=context
        )
        
        return ai_response