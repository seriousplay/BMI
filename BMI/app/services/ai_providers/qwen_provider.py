"""
通义千问AI供应商
Qwen (Tongyi Qianwen) AI Provider implementation
"""

import json
import aiohttp
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.core.config import settings
from app.models import AIProvider
from .base import BaseAIProvider, AIResponse


class QwenProvider(BaseAIProvider):
    """通义千问AI供应商"""
    
    def __init__(self):
        super().__init__()
        self.provider_type = AIProvider.QWEN
        self.api_key = settings.QWEN_API_KEY
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.default_model = "qwen-turbo"
        self.max_tokens = 6000
        self.temperature = 0.8
    
    def is_available(self) -> bool:
        """检查通义千问是否可用"""
        return bool(self.api_key)
    
    async def health_check(self) -> bool:
        """检查通义千问服务健康状态"""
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
                    "input": {
                        "messages": [
                            {"role": "user", "content": "hello"}
                        ]
                    },
                    "parameters": {
                        "max_tokens": 10,
                        "temperature": 0.1
                    }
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
        """与通义千问进行对话"""
        
        if not self.is_available():
            raise ValueError("通义千问API密钥未配置")
        
        start_time = datetime.now()
        
        # 构建消息
        messages = self._build_messages(message, system_prompt, chat_history)
        
        # 根据用户上下文调整参数
        model = self.default_model
        temperature = self.temperature
        max_tokens = self.max_tokens
        
        if user_context:
            # 根据学科调整模型
            if user_context.get("subject") in ["数学", "物理", "化学"]:
                temperature = 0.3  # 理科需要更准确的答案
            elif user_context.get("subject") in ["语文", "英语", "历史"]:
                temperature = 0.8  # 文科可以更有创造性
            
            # 根据年级调整复杂度
            grade = user_context.get("grade_level", "")
            if "小学" in grade:
                max_tokens = 2000  # 小学生回答要简洁
            elif "高中" in grade:
                max_tokens = 8000  # 高中生可以详细解释
        
        request_data = {
            "model": model,
            "input": {
                "messages": messages
            },
            "parameters": {
                "max_tokens": max_tokens,
                "temperature": temperature,
                "top_p": 0.8,
                "repetition_penalty": 1.1
            }
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-DashScope-SSE": "disable"  # 禁用服务器推送事件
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
                        raise ValueError(f"通义千问API调用失败: {response.status} - {error_text}")
                    
                    response_data = await response.json()
                    
                    # 检查响应状态
                    if response_data.get("code") and response_data["code"] != "200":
                        raise ValueError(f"通义千问返回错误: {response_data.get('message', '未知错误')}")
                    
                    # 提取回复内容
                    output = response_data.get("output", {})
                    choices = output.get("choices", [])
                    
                    if not choices:
                        raise ValueError("通义千问返回空回复")
                    
                    content = choices[0].get("message", {}).get("content", "")
                    if not content:
                        raise ValueError("通义千问回复内容为空")
                    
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
            raise ValueError(f"通义千问网络请求失败: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"通义千问响应解析失败: {str(e)}")
        except Exception as e:
            raise ValueError(f"通义千问调用异常: {str(e)}")