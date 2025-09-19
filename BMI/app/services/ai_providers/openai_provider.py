"""
OpenAI供应商
OpenAI Provider implementation (backup option)
"""

import json
import aiohttp
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.core.config import settings
from app.models import AIProvider
from .base import BaseAIProvider, AIResponse


class OpenAIProvider(BaseAIProvider):
    """OpenAI供应商（备用选项）"""
    
    def __init__(self):
        super().__init__()
        self.provider_type = AIProvider.OPENAI
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = "https://api.openai.com/v1/chat/completions"
        self.default_model = "gpt-3.5-turbo"
        self.max_tokens = 4000
        self.temperature = 0.7
    
    def is_available(self) -> bool:
        """检查OpenAI是否可用"""
        return bool(self.api_key)
    
    async def health_check(self) -> bool:
        """检查OpenAI服务健康状态"""
        if not self.is_available():
            return False
        
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                # 发送简单的健康检查请求
                test_data = {
                    "model": self.default_model,
                    "messages": [
                        {"role": "user", "content": "hello"}
                    ],
                    "max_tokens": 10,
                    "temperature": 0.1
                }
                
                async with session.post(
                    self.base_url,
                    headers=headers,
                    json=test_data,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    return response.status == 200
                    
        except Exception:
            return False
    
    async def chat(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        chat_history: Optional[List[Dict[str, str]]] = None,
        user_context: Optional[Dict[str, Any]] = None
    ) -> AIResponse:
        """与OpenAI进行对话"""
        
        if not self.is_available():
            raise ValueError("OpenAI API密钥未配置")
        
        start_time = datetime.now()
        
        # 构建消息
        messages = self._build_messages(message, system_prompt, chat_history)
        
        # 根据用户上下文调整参数
        model = self.default_model
        temperature = self.temperature
        max_tokens = self.max_tokens
        
        if user_context:
            # 根据学科调整参数
            subject = user_context.get("subject", "")
            if subject in ["数学", "物理", "化学"]:
                temperature = 0.3  # 理科需要准确答案
                model = "gpt-4" if settings.OPENAI_API_KEY else self.default_model
            elif subject in ["语文", "英语", "历史"]:
                temperature = 0.8  # 文科可以更有创造性
            elif subject in ["编程", "计算机"]:
                model = "gpt-4" if settings.OPENAI_API_KEY else self.default_model
                temperature = 0.2
            
            # 根据年级调整回答长度
            grade = user_context.get("grade_level", "")
            if "小学" in grade:
                max_tokens = 1500
            elif "初中" in grade:
                max_tokens = 2500
            elif "高中" in grade:
                max_tokens = 4000
        
        request_data = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.9,
            "frequency_penalty": 0.1,
            "presence_penalty": 0.1
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.base_url,
                    headers=headers,
                    json=request_data,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        raise ValueError(f"OpenAI API调用失败: {response.status} - {error_text}")
                    
                    response_data = await response.json()
                    
                    # 检查是否有错误
                    if "error" in response_data:
                        error_msg = response_data["error"].get("message", "未知错误")
                        raise ValueError(f"OpenAI返回错误: {error_msg}")
                    
                    # 提取回复内容
                    choices = response_data.get("choices", [])
                    if not choices:
                        raise ValueError("OpenAI返回空回复")
                    
                    content = choices[0].get("message", {}).get("content", "")
                    if not content:
                        raise ValueError("OpenAI回复内容为空")
                    
                    # 提取使用信息
                    usage = response_data.get("usage", {})
                    tokens_used = usage.get("total_tokens", 0)
                    
                    response_time = self._calculate_response_time(start_time)
                    
                    return AIResponse(
                        content=content.strip(),
                        model_name=model,
                        tokens_used=tokens_used,
                        response_time=response_time,
                        raw_response=response_data
                    )
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"OpenAI网络请求失败: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"OpenAI响应解析失败: {str(e)}")
        except Exception as e:
            raise ValueError(f"OpenAI调用异常: {str(e)}")