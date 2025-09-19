# 北冥智学 - 数据模型和响应模式

from typing import List, Optional
from pydantic import BaseModel


class UserResponse(BaseModel):
    """用户信息响应模型"""
    id: str
    username: str
    email: str
    real_name: str
    role: str


class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """聊天响应模型"""
    content: str
    message_id: str
    provider: str
    tokens_used: int
    response_time: float


class RecommendationResponse(BaseModel):
    """推荐响应模型"""
    item_id: str
    title: str
    type: str
    score: float
    reasons: List[str]