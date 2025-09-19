"""
百度文心AI供应商
Baidu Wenxin AI Provider implementation
"""

import json
import aiohttp
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.core.config import settings
from app.models import AIProvider
from .base import BaseAIProvider, AIResponse


class BaiduProvider(BaseAIProvider):
    """百度文心AI供应商"""
    
    def __init__(self):
        super().__init__()
        self.provider_type = AIProvider.BAIDU
        self.api_key = settings.BAIDU_API_KEY
        self.secret_key = settings.BAIDU_SECRET_KEY
        self.base_url = "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions"
        self.default_model = "ernie-bot-turbo"
        self.max_tokens = 4000
        self.temperature = 0.7
        self._access_token = None
    
    def is_available(self) -> bool:
        """检查百度文心是否可用"""
        return bool(self.api_key and self.secret_key)
    
    async def _get_access_token(self) -> str:
        """获取访问令牌"""
        if self._access_token:
            return self._access_token
        
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(token_url, params=params) as response:
                    if response.status != 200:
                        raise ValueError(f"获取百度访问令牌失败: {response.status}")
                    
                    data = await response.json()
                    if "access_token" not in data:
                        raise ValueError(f"百度返回无效令牌响应: {data}")
                    
                    self._access_token = data["access_token"]
                    return self._access_token
                    
        except Exception as e:
            raise ValueError(f"获取百度访问令牌异常: {str(e)}")
    
    async def health_check(self) -> bool:
        """检查百度文心服务健康状态"""
        if not self.is_available():
            return False
        
        try:
            # 先获取访问令牌
            access_token = await self._get_access_token()
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}?access_token={access_token}"
                
                # 发送简单的健康检查请求
                test_data = {
                    "messages": [
                        {"role": "user", "content": "hello"}
                    ],
                    "max_output_tokens": 10,
                    "temperature": 0.1
                }
                
                async with session.post(
                    url,
                    headers={"Content-Type": "application/json"},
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
        """与百度文心进行对话"""
        
        if not self.is_available():
            raise ValueError("百度文心API密钥未配置")
        
        start_time = datetime.now()
        
        # 获取访问令牌
        access_token = await self._get_access_token()
        
        # 构建消息（百度API格式稍有不同）
        messages = []
        
        # 百度API的system消息需要特殊处理
        if system_prompt:
            messages.append({
                "role": "assistant",
                "content": f"我明白了，我将按照以下要求回答：{system_prompt}"
            })
        
        # 添加历史消息
        if chat_history:
            messages.extend(chat_history)
        
        # 添加当前用户消息
        messages.append({
            "role": "user",
            "content": message
        })
        
        # 根据用户上下文调整参数
        temperature = self.temperature
        max_tokens = self.max_tokens
        
        if user_context:
            # 根据学科调整参数
            subject = user_context.get("subject", "")
            if subject in ["数学", "物理", "化学"]:
                temperature = 0.3  # 理科需要准确答案
            elif subject in ["语文", "英语", "历史"]:
                temperature = 0.8  # 文科可以更有创造性
            
            # 根据年级调整回答长度
            grade = user_context.get("grade_level", "")
            if "小学" in grade:
                max_tokens = 1500
            elif "初中" in grade:
                max_tokens = 2500
            elif "高中" in grade:
                max_tokens = 4000
        
        request_data = {
            "messages": messages,
            "max_output_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.9,
            "penalty_score": 1.1
        }
        
        url = f"{self.base_url}?access_token={access_token}"
        headers = {"Content-Type": "application/json"}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    headers=headers,
                    json=request_data,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        raise ValueError(f"百度文心API调用失败: {response.status} - {error_text}")
                    
                    response_data = await response.json()
                    
                    # 检查是否有错误
                    if "error_code" in response_data:
                        error_msg = response_data.get("error_msg", "未知错误")
                        raise ValueError(f"百度文心返回错误: {error_msg}")
                    
                    # 提取回复内容
                    content = response_data.get("result", "")
                    if not content:
                        raise ValueError("百度文心回复内容为空")
                    
                    # 提取使用信息
                    usage = response_data.get("usage", {})
                    tokens_used = usage.get("total_tokens", 0)
                    
                    response_time = self._calculate_response_time(start_time)
                    
                    return AIResponse(
                        content=content.strip(),
                        model_name=self.default_model,
                        tokens_used=tokens_used,
                        response_time=response_time,
                        raw_response=response_data
                    )
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"百度文心网络请求失败: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"百度文心响应解析失败: {str(e)}")
        except Exception as e:
            raise ValueError(f"百度文心调用异常: {str(e)}")