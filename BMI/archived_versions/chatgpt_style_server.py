#!/usr/bin/env python3
"""
北冥智学 - ChatGPT风格简洁服务器
专门提供简短、直观的AI导师对话体验
"""

import os
import json
import base64
import asyncio
from typing import Dict, Any, Optional
from uuid import uuid4
from datetime import datetime

# FastAPI和相关依赖
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# TTS服务
try:
    import requests
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

# 初始化应用
app = FastAPI(
    title="北冥智学 - ChatGPT风格服务器",
    description="简洁、直观的AI导师对话服务",
    version="2.0.0"
)

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据模型
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    content: str
    message_id: str
    provider: str
    tokens_used: int
    response_time: float

# 全局状态
learner_profiles = {}
session_conversations = {}

def get_chatgpt_style_response(message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    ChatGPT风格的简洁回复生成器
    """
    user_id = context.get("user_id", "demo_user") if context else "demo_user"
    
    # 更新学习者档案
    if user_id not in learner_profiles:
        learner_profiles[user_id] = {
            "current_level": 1.0,
            "subjects": {},
            "interaction_history": [],
            "learning_difficulties": [],
            "strengths": [],
            "last_interaction": datetime.now().isoformat()
        }
    
    profile = learner_profiles[user_id]
    
    # 基于消息内容判断学科和难度
    message_lower = message.lower()
    
    # ChatGPT风格的简洁回复模板
    chatgpt_responses = {
        # 数学相关
        "数学": [
            "让我们一步步来解决这个问题。",
            "这是一个很好的数学问题！",
            "我来帮你理清思路。",
            "让我们从基础概念开始。",
        ],
        "函数": [
            "函数就像是一台机器，输入x，输出y。",
            "想象函数是输入和输出的关系。",
            "让我们看看这个函数的特点。",
        ],
        "方程": [
            "解方程就像找未知数的值。",
            "我们需要让等号两边平衡。",
            "一步步移项，就能找到答案。",
        ],
        
        # 物理相关  
        "物理": [
            "物理帮我们理解世界的运行规律。",
            "让我们从现象入手思考。",
            "这个概念在生活中很常见。",
        ],
        "力": [
            "力是物体间的相互作用。",
            "想想生活中推拉物体的感觉。",
            "牛顿定律帮我们理解力。",
        ],
        
        # 通用回复
        "通用": [
            "这是个好问题！让我来帮你。",
            "我们一起来探讨这个问题。",
            "让我用简单的方式解释。",
            "你的思路很不错，让我们继续。",
            "这个概念确实需要好好理解。",
        ]
    }
    
    # 识别关键词并选择回复
    response_content = "让我们一起来解决这个问题。"
    
    if any(word in message_lower for word in ["函数", "function"]):
        response_content = chatgpt_responses["函数"][len(profile["interaction_history"]) % len(chatgpt_responses["函数"])]
    elif any(word in message_lower for word in ["方程", "equation"]):
        response_content = chatgpt_responses["方程"][len(profile["interaction_history"]) % len(chatgpt_responses["方程"])]
    elif any(word in message_lower for word in ["数学", "math", "计算"]):
        response_content = chatgpt_responses["数学"][len(profile["interaction_history"]) % len(chatgpt_responses["数学"])]
    elif any(word in message_lower for word in ["物理", "physics", "力", "运动"]):
        response_content = chatgpt_responses["物理"][len(profile["interaction_history"]) % len(chatgpt_responses["物理"])]
    else:
        response_content = chatgpt_responses["通用"][len(profile["interaction_history"]) % len(chatgpt_responses["通用"])]
    
    # 根据对话轮次增加深度
    if len(profile["interaction_history"]) > 2:
        follow_ups = [
            "你觉得这个解释清楚吗？",
            "还有什么地方需要我详细说明？", 
            "让我们看看相关的例子。",
            "你能试着用自己的话总结一下吗？"
        ]
        response_content += " " + follow_ups[len(profile["interaction_history"]) % len(follow_ups)]
    
    # 记录交互
    profile["interaction_history"].append({
        "timestamp": datetime.now().isoformat(),
        "message": message,
        "response": response_content
    })
    
    return {
        "content": response_content,
        "message_id": str(uuid4()),
        "provider": "北冥智学ChatGPT风格导师",
        "tokens_used": len(message) + len(response_content),
        "response_time": 0.5
    }

async def convert_text_to_speech(text: str, voice_id: str = None) -> Dict[str, Any]:
    """
    ElevenLabs TTS 转换
    """
    if not TTS_AVAILABLE:
        return {"success": False, "error": "TTS服务不可用"}
    
    api_key = os.getenv("ELEVENLABS_API_KEY", "sk_a8dea6201968b1fa4c5471eca4dde85b0914e92e171473a4")
    default_voice_id = "EXAVITQu4vr4xnSDxMaL"  # Sarah - 温柔女性语音，支持中文
    
    voice_id = voice_id or default_voice_id
    
    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json", 
            "xi-api-key": api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.0,
                "use_speaker_boost": True
            }
        }
        
        response = requests.post(url, json=data, headers=headers, timeout=30)
        
        if response.status_code == 200:
            audio_base64 = base64.b64encode(response.content).decode()
            return {
                "success": True,
                "audio_base64": audio_base64,
                "duration": len(text) * 0.1  # 估算时长
            }
        else:
            return {"success": False, "error": f"TTS API错误: {response.status_code}"}
            
    except Exception as e:
        return {"success": False, "error": f"TTS转换失败: {str(e)}"}

# API路由
@app.post("/api/v1/agents/chat", response_model=ChatResponse)
async def chat_with_ai_tutor(chat_request: ChatRequest):
    """ChatGPT风格AI导师对话"""
    
    context = {"user_id": chat_request.session_id or "demo_user"}
    
    try:
        ai_response = get_chatgpt_style_response(chat_request.message, context)
        return ChatResponse(**ai_response)
    except Exception as e:
        print(f"对话错误: {e}")
        return ChatResponse(
            content="抱歉，我现在无法回答。请稍后再试。",
            message_id=str(uuid4()),
            provider="北冥智学错误处理",
            tokens_used=30,
            response_time=0.1
        )

@app.post("/api/v1/agents/text-to-speech")
async def text_to_speech_endpoint(request: Dict[str, Any]):
    """文本转语音"""
    
    text = request.get("text", "")
    voice_id = request.get("voice_id")
    
    if not text:
        raise HTTPException(status_code=400, detail="文本不能为空")
    
    result = await convert_text_to_speech(text, voice_id)
    return result

@app.get("/api/v1/agents/capabilities")
async def get_capabilities():
    """获取AI能力信息"""
    return {
        "available_models": [
            {
                "name": "ChatGPT Style Tutor",
                "status": "active",
                "description": "ChatGPT风格简洁导师"
            }
        ],
        "current_provider": "ChatGPT风格导师",
        "features": {
            "socratic_dialogue": True,
            "knowledge_extraction": True,
            "personalization": True,
            "voice_support": TTS_AVAILABLE
        }
    }

@app.get("/api/v1/agents/history")
async def get_chat_history():
    """获取对话历史"""
    return {
        "total": len(learner_profiles),
        "conversations": [
            {
                "id": f"msg_{i}",
                "content": "这是ChatGPT风格的简洁对话示例",
                "timestamp": datetime.now().isoformat(),
                "sender": "ai_tutor" if i % 2 else "student"
            }
            for i in range(6)
        ]
    }

# 静态文件服务
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "北冥智学 - ChatGPT风格服务器运行中",
        "version": "2.0.0",
        "features": ["简洁对话", "语音支持", "个性化学习"],
        "frontend": "http://localhost:5177"
    }

# 健康检查
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "tts_available": TTS_AVAILABLE
    }

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 启动北冥智学 - ChatGPT风格服务器")
    print("🎯 特色: 简洁对话 + 语音支持 + 个性化")
    print("🌐 服务地址: http://localhost:8001")
    print("🎵 语音功能:", "✅ 可用" if TTS_AVAILABLE else "❌ 不可用")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        reload=False
    )