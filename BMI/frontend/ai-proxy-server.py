#!/usr/bin/env python3
"""
AI API代理服务器
解决前端直接调用外部AI API的CORS问题
"""

import asyncio
import httpx
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn

app = FastAPI(title="AI API 代理服务", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API配置
API_CONFIGS = {
    "qianwen": {
        "url": "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
        "key": "sk-f10b8c11c8dc4b57a1942285944608ee",
        "model": "qwen-turbo"
    },
    "deepseek": {
        "url": "https://api.deepseek.com/v1/chat/completions",
        "key": "sk-db384454793f4282be3ebd0201f89a30",
        "model": "deepseek-chat"
    }
}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    provider: str = "qianwen"
    messages: List[ChatMessage]
    system_prompt: Optional[str] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2048

class ChatResponse(BaseModel):
    provider: str
    content: str
    usage: Optional[Dict[str, Any]] = None

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "ok", "service": "AI API代理服务"}

@app.post("/chat", response_model=ChatResponse)
async def chat_completion(request: ChatRequest):
    """
    统一的AI聊天接口
    支持通义千问和DeepSeek
    """
    try:
        if request.provider not in API_CONFIGS:
            raise HTTPException(status_code=400, detail=f"不支持的AI提供商: {request.provider}")
        
        config = API_CONFIGS[request.provider]
        
        # 构建请求消息
        messages = []
        
        # 添加系统提示
        if request.system_prompt:
            if request.provider == "qianwen":
                messages.append({"role": "system", "content": request.system_prompt})
            else:  # deepseek
                messages.append({"role": "system", "content": request.system_prompt})
        
        # 添加对话消息
        for msg in request.messages:
            messages.append({"role": msg.role, "content": msg.content})
        
        # 根据不同提供商构建请求体
        if request.provider == "qianwen":
            payload = {
                "model": config["model"],
                "input": {
                    "messages": messages
                },
                "parameters": {
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens
                }
            }
        else:  # deepseek
            payload = {
                "model": config["model"],
                "messages": messages,
                "temperature": request.temperature,
                "max_tokens": request.max_tokens
            }
        
        # 发送API请求
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                config["url"],
                headers={
                    "Authorization": f"Bearer {config['key']}",
                    "Content-Type": "application/json"
                },
                json=payload
            )
            
            if response.status_code != 200:
                error_text = response.text
                raise HTTPException(
                    status_code=response.status_code, 
                    detail=f"API调用失败: {error_text}"
                )
            
            result = response.json()
            
            # 解析响应
            if request.provider == "qianwen":
                content = result["output"]["text"]
                usage = result.get("usage", {})
            else:  # deepseek
                content = result["choices"][0]["message"]["content"]
                usage = result.get("usage", {})
            
            return ChatResponse(
                provider=request.provider,
                content=content,
                usage=usage
            )
            
    except httpx.TimeoutException:
        # 如果当前提供商超时，尝试切换到另一个
        fallback_provider = "deepseek" if request.provider == "qianwen" else "qianwen"
        if fallback_provider in API_CONFIGS:
            print(f"⚠️ {request.provider} 超时，切换到 {fallback_provider}")
            request.provider = fallback_provider
            return await chat_completion(request)
        else:
            raise HTTPException(status_code=408, detail="请求超时")
    
    except Exception as e:
        print(f"❌ {request.provider} API调用失败: {str(e)}")
        
        # 尝试切换到另一个提供商
        fallback_provider = "deepseek" if request.provider == "qianwen" else "qianwen"
        if fallback_provider in API_CONFIGS and fallback_provider != request.provider:
            print(f"🔄 切换到 {fallback_provider}")
            try:
                request.provider = fallback_provider
                return await chat_completion(request)
            except Exception as fallback_error:
                print(f"❌ 后备提供商 {fallback_provider} 也失败: {str(fallback_error)}")
        
        # 返回本地处理的响应
        return ChatResponse(
            provider="local",
            content=f"很抱歉，AI服务暂时不可用。您的问题是：{request.messages[-1].content if request.messages else ''}。请稍后再试或联系技术支持。",
            usage=None
        )

@app.get("/providers")
async def get_providers():
    """获取可用的AI提供商列表"""
    return {
        "providers": [
            {
                "id": "qianwen",
                "name": "通义千问",
                "model": "qwen-turbo",
                "available": True
            },
            {
                "id": "deepseek", 
                "name": "DeepSeek",
                "model": "deepseek-chat",
                "available": True
            }
        ]
    }

@app.post("/test/{provider}")
async def test_provider(provider: str):
    """测试特定AI提供商的连接"""
    if provider not in API_CONFIGS:
        raise HTTPException(status_code=400, detail=f"不支持的提供商: {provider}")
    
    test_request = ChatRequest(
        provider=provider,
        messages=[ChatMessage(role="user", content="你好，请简单介绍一下你自己")],
        system_prompt="你是一个专业的AI助手",
        max_tokens=100
    )
    
    try:
        response = await chat_completion(test_request)
        return {
            "provider": provider,
            "status": "success",
            "response": response.content[:100] + "..." if len(response.content) > 100 else response.content
        }
    except Exception as e:
        return {
            "provider": provider, 
            "status": "failed",
            "error": str(e)
        }

if __name__ == "__main__":
    print("🚀 启动AI API代理服务器")
    print("🌐 服务地址: http://localhost:8002")
    print("📋 支持的AI提供商:")
    for provider_id, config in API_CONFIGS.items():
        print(f"   - {provider_id}: {config['model']}")
    print("🔧 解决CORS问题，支持前端直接调用")
    
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info")