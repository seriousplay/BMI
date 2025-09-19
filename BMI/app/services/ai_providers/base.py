"""
AI供应商基类
Base AI Provider interface for unified AI service integration
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime

from app.models import AIProvider


@dataclass
class AIResponse:
    """AI响应数据类"""
    content: str
    model_name: str
    tokens_used: Optional[int] = None
    response_time: Optional[float] = None
    raw_response: Optional[Dict[str, Any]] = None


class BaseAIProvider(ABC):
    """AI供应商基类"""
    
    def __init__(self):
        self.provider_type: AIProvider = None
        self.api_key: Optional[str] = None
        self.base_url: Optional[str] = None
        self.default_model: str = ""
        self.max_tokens: int = 4000
        self.temperature: float = 0.7
    
    @abstractmethod
    async def chat(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        chat_history: Optional[List[Dict[str, str]]] = None,
        user_context: Optional[Dict[str, Any]] = None
    ) -> AIResponse:
        """
        发送聊天消息并获取回复
        
        Args:
            message: 用户消息
            system_prompt: 系统提示
            chat_history: 聊天历史记录
            user_context: 用户上下文信息
            
        Returns:
            AI响应对象
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """
        检查AI服务健康状态
        
        Returns:
            服务是否健康
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        检查供应商是否可用（API密钥等配置是否齐全）
        
        Returns:
            供应商是否可用
        """
        pass
    
    def _build_messages(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        """构建消息列表"""
        
        messages = []
        
        # 添加系统消息
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        # 添加历史消息
        if chat_history:
            messages.extend(chat_history)
        
        # 添加当前用户消息
        messages.append({
            "role": "user", 
            "content": message
        })
        
        return messages
    
    def _extract_usage_info(self, response: Dict[str, Any]) -> Dict[str, int]:
        """提取令牌使用信息"""
        
        usage = response.get("usage", {})
        return {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0)
        }
    
    def _calculate_response_time(self, start_time: datetime) -> float:
        """计算响应时间（秒）"""
        return (datetime.now() - start_time).total_seconds()