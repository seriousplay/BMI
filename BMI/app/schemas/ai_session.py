"""
AI会话数据模式
AI Session Schemas for API request/response validation
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import UUID
from pydantic import BaseModel, Field, validator

from app.models import AIProvider, MessageRole


class AISessionCreate(BaseModel):
    """创建AI会话请求"""
    title: str = Field(..., min_length=1, max_length=200, description="会话标题")
    context: Optional[Dict[str, Any]] = Field(default={}, description="上下文信息")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "数学学习辅导",
                "context": {
                    "subject": "数学",
                    "grade_level": "高一",
                    "topic": "函数"
                }
            }
        }


class AISessionUpdate(BaseModel):
    """更新AI会话请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="会话标题")
    context: Optional[Dict[str, Any]] = Field(None, description="上下文信息")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "数学函数专题讨论",
                "context": {
                    "subject": "数学",
                    "grade_level": "高一",
                    "topic": "二次函数",
                    "difficulty": "中等"
                }
            }
        }


class AISessionResponse(BaseModel):
    """AI会话响应"""
    id: UUID = Field(..., description="会话ID")
    user_id: UUID = Field(..., description="用户ID")
    title: str = Field(..., description="会话标题")
    context: Dict[str, Any] = Field(..., description="上下文信息")
    message_count: int = Field(..., description="消息数量")
    total_tokens: Optional[int] = Field(None, description="总令牌数")
    last_message_at: Optional[datetime] = Field(None, description="最后消息时间")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": "123e4567-e89b-12d3-a456-426614174001", 
                "title": "数学学习辅导",
                "context": {
                    "subject": "数学",
                    "grade_level": "高一"
                },
                "message_count": 5,
                "total_tokens": 1200,
                "last_message_at": "2024-01-01T12:00:00Z",
                "created_at": "2024-01-01T10:00:00Z",
                "updated_at": "2024-01-01T12:00:00Z"
            }
        }


class AIMessageCreate(BaseModel):
    """创建AI消息请求"""
    content: str = Field(..., min_length=1, description="消息内容")
    message_type: MessageRole = Field(..., description="消息类型")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="元数据")
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "请解释一下二次函数的性质",
                "message_type": "user",
                "metadata": {
                    "timestamp": "2024-01-01T12:00:00Z"
                }
            }
        }


class AIMessageResponse(BaseModel):
    """AI消息响应"""
    id: UUID = Field(..., description="消息ID")
    session_id: UUID = Field(..., description="会话ID")
    message_type: MessageRole = Field(..., description="消息类型")
    content: str = Field(..., description="消息内容")
    provider: Optional[AIProvider] = Field(None, description="AI供应商")
    model_name: Optional[str] = Field(None, description="模型名称")
    tokens_used: Optional[int] = Field(None, description="使用的令牌数")
    response_time: Optional[float] = Field(None, description="响应时间（秒）")
    user_rating: Optional[int] = Field(None, description="用户评分(1-5)")
    user_feedback: Optional[str] = Field(None, description="用户反馈")
    metadata: Dict[str, Any] = Field(..., description="元数据")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174002",
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "message_type": "assistant",
                "content": "二次函数是形如 f(x) = ax² + bx + c 的函数...",
                "provider": "qwen",
                "model_name": "qwen-turbo",
                "tokens_used": 150,
                "response_time": 1.2,
                "user_rating": 5,
                "metadata": {
                    "timestamp": "2024-01-01T12:00:30Z"
                },
                "created_at": "2024-01-01T12:00:30Z"
            }
        }


class ChatRequest(BaseModel):
    """聊天请求"""
    message: str = Field(..., min_length=1, description="用户消息")
    session_id: Optional[UUID] = Field(None, description="会话ID（可选，不提供则创建新会话）")
    context: Optional[Dict[str, Any]] = Field(default={}, description="上下文信息")
    preferred_provider: Optional[AIProvider] = Field(None, description="首选AI供应商")
    
    @validator('message')
    def validate_message(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('消息内容不能为空')
        if len(v) > 5000:
            raise ValueError('消息内容过长，请控制在5000字符以内')
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "请帮我解释一下二次函数的顶点坐标公式",
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "context": {
                    "subject": "数学",
                    "grade_level": "高一",
                    "topic": "二次函数"
                },
                "preferred_provider": "qwen"
            }
        }


class ChatResponse(BaseModel):
    """聊天响应"""
    session_id: UUID = Field(..., description="会话ID")
    message_id: UUID = Field(..., description="消息ID")
    content: str = Field(..., description="AI回复内容")
    provider: AIProvider = Field(..., description="使用的AI供应商")
    model_name: str = Field(..., description="使用的模型名称")
    tokens_used: Optional[int] = Field(None, description="使用的令牌数")
    response_time: Optional[float] = Field(None, description="响应时间（秒）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "message_id": "123e4567-e89b-12d3-a456-426614174003",
                "content": "二次函数 f(x) = ax² + bx + c 的顶点坐标公式是...",
                "provider": "qwen",
                "model_name": "qwen-turbo",
                "tokens_used": 200,
                "response_time": 1.5
            }
        }


class AIPersonalityResponse(BaseModel):
    """AI人格响应"""
    id: UUID = Field(..., description="人格ID")
    name: str = Field(..., description="人格名称")
    description: str = Field(..., description="人格描述")
    category: str = Field(..., description="人格类别")
    traits: str = Field(..., description="人格特征")
    system_prompt: str = Field(..., description="系统提示")
    is_active: bool = Field(..., description="是否激活")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174004",
                "name": "温和导师",
                "description": "温和友善的学习导师，擅长鼓励学生",
                "category": "教育",
                "traits": "温和、耐心、鼓励、专业",
                "system_prompt": "你是一位温和友善的学习导师...",
                "is_active": True
            }
        }


class AIModelConfigResponse(BaseModel):
    """AI模型配置响应"""
    id: UUID = Field(..., description="配置ID")
    provider: AIProvider = Field(..., description="AI供应商")
    model_name: str = Field(..., description="模型名称")
    display_name: str = Field(..., description="显示名称")
    description: Optional[str] = Field(None, description="模型描述")
    max_tokens: int = Field(..., description="最大令牌数")
    performance_score: float = Field(..., description="性能评分")
    creativity_score: float = Field(..., description="创造力评分")
    cost_per_token: Optional[float] = Field(None, description="每令牌成本")
    avg_response_time: Optional[float] = Field(None, description="平均响应时间")
    success_rate: Optional[float] = Field(None, description="成功率")
    avg_user_rating: Optional[float] = Field(None, description="平均用户评分")
    usage_count: int = Field(..., description="使用次数")
    is_active: bool = Field(..., description="是否激活")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174005",
                "provider": "qwen",
                "model_name": "qwen-turbo",
                "display_name": "通义千问-Turbo",
                "description": "阿里云通义千问快速模型",
                "max_tokens": 6000,
                "performance_score": 0.85,
                "creativity_score": 0.75,
                "cost_per_token": 0.0001,
                "avg_response_time": 1.2,
                "success_rate": 0.98,
                "avg_user_rating": 4.3,
                "usage_count": 1500,
                "is_active": True
            }
        }