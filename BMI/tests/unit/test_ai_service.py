"""
AI服务单元测试
AI Service Unit Tests
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai_service import AIService
from app.repositories.ai_repository import AISessionRepository, AIMessageRepository
from app.models.ai_session import AIProvider, MessageRole
from app.models.user import User


@pytest.mark.asyncio
class TestAIService:
    """AI服务测试"""
    
    async def test_create_session(self, async_session: AsyncSession, test_user):
        """测试创建AI会话"""
        ai_service = AIService(async_session)
        
        session_data = await ai_service.create_session(
            user_id=test_user.id,
            title="测试会话",
            context={"subject": "数学"}
        )
        
        assert session_data["title"] == "测试会话"
        assert session_data["context"]["subject"] == "数学"
        assert "session_id" in session_data
    
    async def test_get_user_sessions(self, async_session: AsyncSession, test_user):
        """测试获取用户会话列表"""
        ai_service = AIService(async_session)
        
        # 创建几个会话
        await ai_service.create_session(test_user.id, "会话1")
        await ai_service.create_session(test_user.id, "会话2")
        
        sessions = await ai_service.get_user_sessions(test_user.id)
        
        assert len(sessions) >= 2
        assert any(s["title"] == "会话1" for s in sessions)
        assert any(s["title"] == "会话2" for s in sessions)
    
    @patch('app.services.ai_providers.qwen_provider.QwenProvider.chat')
    async def test_chat_with_provider(self, mock_chat, async_session: AsyncSession, test_user):
        """测试与AI提供商对话"""
        # Mock AI响应
        mock_chat.return_value = {
            "content": "这是AI的回复",
            "tokens_used": 100,
            "response_time": 1.2
        }
        
        ai_service = AIService(async_session)
        
        # 创建会话
        session = await ai_service.create_session(test_user.id, "测试会话")
        
        # 发送消息
        response = await ai_service.chat(
            session_id=session["session_id"],
            message="你好，AI",
            user_id=test_user.id
        )
        
        assert response["content"] == "这是AI的回复"
        assert response["provider"] == AIProvider.QWEN
        assert "message_id" in response
        
        # 验证调用参数
        mock_chat.assert_called_once()
        call_args = mock_chat.call_args[1]
        assert call_args["message"] == "你好，AI"
    
    @patch('app.services.ai_providers.qwen_provider.QwenProvider.chat')
    async def test_chat_with_context(self, mock_chat, async_session: AsyncSession, test_user):
        """测试带上下文的对话"""
        mock_chat.return_value = {
            "content": "根据上下文的回复",
            "tokens_used": 150,
            "response_time": 1.5
        }
        
        ai_service = AIService(async_session)
        
        # 创建带上下文的会话
        session = await ai_service.create_session(
            user_id=test_user.id,
            title="数学辅导",
            context={
                "subject": "数学",
                "grade_level": "高一",
                "topic": "函数"
            }
        )
        
        # 发送消息
        response = await ai_service.chat(
            session_id=session["session_id"],
            message="请解释二次函数",
            user_id=test_user.id
        )
        
        assert response["content"] == "根据上下文的回复"
        
        # 验证上下文传递
        call_args = mock_chat.call_args[1]
        assert "subject" in call_args["context"]
        assert call_args["context"]["subject"] == "数学"
    
    async def test_chat_history_context(self, async_session: AsyncSession, test_user):
        """测试对话历史作为上下文"""
        with patch('app.services.ai_providers.qwen_provider.QwenProvider.chat') as mock_chat:
            mock_chat.return_value = {
                "content": "回复",
                "tokens_used": 100,
                "response_time": 1.0
            }
            
            ai_service = AIService(async_session)
            
            # 创建会话
            session = await ai_service.create_session(test_user.id, "测试会话")
            session_id = session["session_id"]
            
            # 发送第一条消息
            await ai_service.chat(session_id, "你好", test_user.id)
            
            # 发送第二条消息
            await ai_service.chat(session_id, "请继续", test_user.id)
            
            # 验证第二次调用时包含了历史消息
            assert mock_chat.call_count == 2
            second_call_args = mock_chat.call_args_list[1][1]
            assert "history" in second_call_args
            assert len(second_call_args["history"]) >= 2  # 包含用户消息和AI回复
    
    async def test_get_session_messages(self, async_session: AsyncSession, test_user):
        """测试获取会话消息"""
        with patch('app.services.ai_providers.qwen_provider.QwenProvider.chat') as mock_chat:
            mock_chat.return_value = {
                "content": "AI回复",
                "tokens_used": 100,
                "response_time": 1.0
            }
            
            ai_service = AIService(async_session)
            
            # 创建会话并发送消息
            session = await ai_service.create_session(test_user.id, "测试会话")
            await ai_service.chat(session["session_id"], "测试消息", test_user.id)
            
            # 获取会话消息
            messages = await ai_service.get_session_messages(session["session_id"])
            
            assert len(messages) == 2  # 用户消息 + AI回复
            assert messages[0]["message_type"] == MessageRole.USER
            assert messages[0]["content"] == "测试消息"
            assert messages[1]["message_type"] == MessageRole.ASSISTANT
            assert messages[1]["content"] == "AI回复"
    
    async def test_update_session(self, async_session: AsyncSession, test_user):
        """测试更新会话"""
        ai_service = AIService(async_session)
        
        # 创建会话
        session = await ai_service.create_session(test_user.id, "原标题")
        
        # 更新会话
        updated = await ai_service.update_session(
            session_id=session["session_id"],
            user_id=test_user.id,
            title="新标题",
            context={"updated": True}
        )
        
        assert updated["title"] == "新标题"
        assert updated["context"]["updated"] == True
    
    @patch('app.services.ai_providers.qwen_provider.QwenProvider.chat')
    async def test_provider_failover(self, mock_qwen_chat, async_session: AsyncSession, test_user):
        """测试AI提供商故障转移"""
        # 模拟主要提供商失败
        mock_qwen_chat.side_effect = Exception("Provider unavailable")
        
        with patch('app.services.ai_providers.deepseek_provider.DeepSeekProvider.chat') as mock_deepseek_chat:
            mock_deepseek_chat.return_value = {
                "content": "备用提供商回复",
                "tokens_used": 120,
                "response_time": 1.8
            }
            
            ai_service = AIService(async_session)
            session = await ai_service.create_session(test_user.id, "测试会话")
            
            # 发送消息，应该自动切换到备用提供商
            response = await ai_service.chat(
                session_id=session["session_id"],
                message="测试消息",
                user_id=test_user.id
            )
            
            assert response["content"] == "备用提供商回复"
            assert response["provider"] == AIProvider.DEEPSEEK
            
            # 验证尝试了主要提供商
            mock_qwen_chat.assert_called_once()
            mock_deepseek_chat.assert_called_once()
    
    async def test_chat_unauthorized(self, async_session: AsyncSession, test_user):
        """测试未授权访问会话"""
        from app.models.user import User
        from app.core.security import get_password_hash
        
        # 创建另一个用户
        other_user = User(
            username="otheruser",
            email="other@example.com",
            hashed_password=get_password_hash("password"),
            real_name="其他用户",
            role="student"
        )
        async_session.add(other_user)
        await async_session.commit()
        await async_session.refresh(other_user)
        
        ai_service = AIService(async_session)
        
        # test_user创建会话
        session = await ai_service.create_session(test_user.id, "私有会话")
        
        # other_user尝试访问
        with pytest.raises(ValueError, match="无权限访问此会话"):
            await ai_service.chat(
                session_id=session["session_id"],
                message="尝试访问",
                user_id=other_user.id
            )


@pytest.mark.asyncio 
class TestAIProviders:
    """AI提供商测试"""
    
    @patch('aiohttp.ClientSession.post')
    async def test_qwen_provider(self, mock_post):
        """测试通义千问提供商"""
        # Mock HTTP响应
        mock_response = AsyncMock()
        mock_response.json.return_value = {
            "output": {
                "choices": [
                    {
                        "message": {
                            "content": "通义千问的回复"
                        }
                    }
                ]
            },
            "usage": {
                "total_tokens": 100
            }
        }
        mock_response.status = 200
        mock_post.return_value.__aenter__.return_value = mock_response
        
        from app.services.ai_providers.qwen_provider import QwenProvider
        provider = QwenProvider()
        
        response = await provider.chat(
            message="你好",
            context={"subject": "数学"},
            history=[]
        )
        
        assert response["content"] == "通义千问的回复"
        assert response["tokens_used"] == 100
        assert "response_time" in response
    
    @patch('aiohttp.ClientSession.post')
    async def test_deepseek_provider(self, mock_post):
        """测试DeepSeek提供商"""
        mock_response = AsyncMock()
        mock_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": "DeepSeek的回复"
                    }
                }
            ],
            "usage": {
                "total_tokens": 120
            }
        }
        mock_response.status = 200
        mock_post.return_value.__aenter__.return_value = mock_response
        
        from app.services.ai_providers.deepseek_provider import DeepSeekProvider
        provider = DeepSeekProvider()
        
        response = await provider.chat(
            message="你好",
            context={"subject": "编程"},
            history=[]
        )
        
        assert response["content"] == "DeepSeek的回复"
        assert response["tokens_used"] == 120
    
    async def test_provider_health_check(self):
        """测试提供商健康检查"""
        from app.services.ai_providers.qwen_provider import QwenProvider
        
        provider = QwenProvider()
        
        with patch.object(provider, '_make_request') as mock_request:
            mock_request.return_value = {"status": "healthy"}
            
            is_healthy = await provider.health_check()
            assert is_healthy == True
            
            # 测试不健康情况
            mock_request.side_effect = Exception("Network error")
            is_healthy = await provider.health_check()
            assert is_healthy == False


class TestAIAPI:
    """AI API测试"""
    
    @patch('app.services.ai_service.AIService.create_session')
    def test_create_session_api(self, mock_create, client, auth_headers):
        """测试创建会话API"""
        mock_create.return_value = {
            "session_id": "test-session-id",
            "title": "测试会话",
            "context": {}
        }
        
        response = client.post(
            "/api/v1/agents/sessions",
            json={"title": "测试会话"},
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "测试会话"
    
    @patch('app.services.ai_service.AIService.chat')
    def test_chat_api(self, mock_chat, client, auth_headers):
        """测试对话API"""
        mock_chat.return_value = {
            "content": "AI回复",
            "message_id": "msg-123",
            "provider": "qwen",
            "tokens_used": 100
        }
        
        response = client.post(
            "/api/v1/agents/chat",
            json={
                "message": "你好",
                "session_id": "session-123"
            },
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["content"] == "AI回复"
    
    def test_chat_unauthorized(self, client):
        """测试未授权对话"""
        response = client.post(
            "/api/v1/agents/chat",
            json={"message": "你好"}
        )
        
        assert response.status_code == 401
    
    @patch('app.services.ai_service.AIService.get_user_sessions')
    def test_get_sessions_api(self, mock_get_sessions, client, auth_headers):
        """测试获取会话列表API"""
        mock_get_sessions.return_value = [
            {
                "id": "session-1",
                "title": "会话1",
                "created_at": "2024-01-01T00:00:00Z"
            }
        ]
        
        response = client.get("/api/v1/agents/sessions", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "会话1"


@pytest.mark.asyncio
class TestAIMessageRepository:
    """AI消息仓库测试"""
    
    async def test_create_message(self, async_session: AsyncSession, test_user):
        """测试创建消息"""
        from app.models.ai_session import AISession
        
        # 创建会话
        session = AISession(
            user_id=test_user.id,
            title="测试会话",
            context={}
        )
        async_session.add(session)
        await async_session.commit()
        await async_session.refresh(session)
        
        # 创建消息
        message_repo = AIMessageRepository(async_session)
        
        message = await message_repo.create_message(
            session_id=session.id,
            message_type=MessageRole.USER,
            content="用户消息",
            content_metadata={"timestamp": "2024-01-01T00:00:00Z"}
        )
        
        assert message.content == "用户消息"
        assert message.message_type == MessageRole.USER
        assert message.session_id == session.id
    
    async def test_get_session_messages(self, async_session: AsyncSession, test_user):
        """测试获取会话消息"""
        from app.models.ai_session import AISession
        
        # 创建会话
        session = AISession(
            user_id=test_user.id,
            title="测试会话",
            context={}
        )
        async_session.add(session)
        await async_session.commit()
        await async_session.refresh(session)
        
        message_repo = AIMessageRepository(async_session)
        
        # 创建几条消息
        await message_repo.create_message(
            session_id=session.id,
            message_type=MessageRole.USER,
            content="消息1"
        )
        await message_repo.create_message(
            session_id=session.id,
            message_type=MessageRole.ASSISTANT,
            content="回复1"
        )
        
        # 获取消息
        messages = await message_repo.get_session_messages(session.id)
        
        assert len(messages) == 2
        assert messages[0].content == "消息1"
        assert messages[1].content == "回复1"