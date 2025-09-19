"""
DeepSeek AI供应商
DeepSeek AI Provider implementation
"""

import json
import aiohttp
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.core.config import settings
from app.models import AIProvider
from .base import BaseAIProvider, AIResponse


class DeepSeekProvider(BaseAIProvider):
    """DeepSeek AI供应商"""
    
    def __init__(self):
        super().__init__()
        self.provider_type = AIProvider.DEEPSEEK
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.default_model = "deepseek-chat"
        self.max_tokens = 4000
        self.temperature = 0.7
    
    def is_available(self) -> bool:
        """检查DeepSeek是否可用"""
        return bool(self.api_key)
    
    async def health_check(self) -> bool:
        """检查DeepSeek服务健康状态"""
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
        """与DeepSeek进行对话"""
        
        if not self.is_available():
            raise ValueError("DeepSeek API密钥未配置")
        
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
            if subject in ["数学", "物理", "化学", "计算机"]:
                temperature = 0.2  # 理科和编程需要精确答案
                model = "deepseek-coder"  # 如果是编程相关，使用代码模型
            elif subject in ["语文", "英语", "历史", "地理"]:
                temperature = 0.8  # 文科可以更有创造性
            
            # 根据年级调整回答长度
            grade = user_context.get("grade_level", "")
            if "小学" in grade:
                max_tokens = 1500  # 小学生回答要简洁明了
            elif "初中" in grade:
                max_tokens = 2500  # 初中生适中详细度
            elif "高中" in grade:
                max_tokens = 4000  # 高中生可以详细解释
        
        request_data = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.9,
            "frequency_penalty": 0.1,
            "presence_penalty": 0.1,
            "stream": False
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
                        raise ValueError(f"DeepSeek API调用失败: {response.status} - {error_text}")
                    
                    response_data = await response.json()
                    
                    # 检查是否有错误
                    if "error" in response_data:
                        error_msg = response_data["error"].get("message", "未知错误")
                        raise ValueError(f"DeepSeek返回错误: {error_msg}")
                    
                    # 提取回复内容
                    choices = response_data.get("choices", [])
                    if not choices:
                        raise ValueError("DeepSeek返回空回复")
                    
                    content = choices[0].get("message", {}).get("content", "")
                    if not content:
                        raise ValueError("DeepSeek回复内容为空")
                    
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
            raise ValueError(f"DeepSeek网络请求失败: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"DeepSeek响应解析失败: {str(e)}")
        except Exception as e:
            raise ValueError(f"DeepSeek调用异常: {str(e)}")