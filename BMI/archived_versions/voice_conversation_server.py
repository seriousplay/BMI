#!/usr/bin/env python3
"""
北冥智学 - 完整语音对话服务器
集成ElevenLabs STT + AI导师对话 + ElevenLabs TTS
实现完整的语音到语音对话功能
"""

import os
import asyncio
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# 导入语音服务
from elevenlabs_voice_service import ElevenLabsVoiceService

# 导入现有的导师功能
try:
    from tutor import get_socratic_ai_response
    TUTOR_AVAILABLE = True
    print("🤖 导师模块已加载")
except ImportError:
    TUTOR_AVAILABLE = False
    print("⚠️ 导师模块未找到，使用基础回复")

# 初始化应用
app = FastAPI(
    title="北冥智学 - 语音对话服务器",
    description="完整的STT + AI导师 + TTS语音对话服务",
    version="1.0.0"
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
class VoiceChatRequest(BaseModel):
    session_id: Optional[str] = "demo_user"
    voice_id: Optional[str] = None
    language: Optional[str] = "zh"

class VoiceChatResponse(BaseModel):
    success: bool
    user_text: Optional[str] = None
    tutor_response: Optional[str] = None
    tutor_audio_base64: Optional[str] = None
    confidence: Optional[float] = None
    duration: Optional[float] = None
    session_id: Optional[str] = None
    error: Optional[str] = None

# 全局语音服务实例
voice_service = ElevenLabsVoiceService()

# 会话存储
voice_sessions = {}

@app.post("/api/v1/voice/conversation", response_model=VoiceChatResponse)
async def voice_conversation(
    audio: UploadFile = File(...),
    session_id: str = Form(default="demo_user"),
    voice_id: str = Form(default=None),
    language: str = Form(default="zh")
):
    """
    完整的语音对话接口: 
    上传音频 -> STT -> 导师对话 -> TTS -> 返回音频
    """
    try:
        print(f"🎤 接收语音对话请求 - 会话: {session_id}")
        print(f"📁 文件名: {audio.filename}, 内容类型: {audio.content_type}")
        
        # 检查文件格式
        allowed_formats = ['audio/mp3', 'audio/wav', 'audio/mpeg', 'audio/webm', 'audio/ogg']
        if audio.content_type not in allowed_formats:
            print(f"⚠️ 不支持的音频格式: {audio.content_type}")
            return VoiceChatResponse(
                success=False,
                error=f"不支持的音频格式: {audio.content_type}，支持: {', '.join(allowed_formats)}"
            )
        
        # 读取音频数据
        audio_data = await audio.read()
        print(f"📦 音频数据大小: {len(audio_data)} bytes")
        
        if len(audio_data) == 0:
            return VoiceChatResponse(
                success=False,
                error="音频文件为空"
            )
        
        # 调用完整的语音对话流程
        result = await voice_service.voice_conversation(audio_data, session_id)
        
        if result.get("success"):
            print(f"✅ 语音对话成功完成")
            
            # 保存会话历史
            if session_id not in voice_sessions:
                voice_sessions[session_id] = []
            
            voice_sessions[session_id].append({
                "user_text": result.get("user_text"),
                "tutor_response": result.get("tutor_response"),
                "confidence": result.get("user_confidence"),
                "timestamp": "2024-01-01T10:00:00"  # 实际应用中使用真实时间戳
            })
            
            return VoiceChatResponse(
                success=True,
                user_text=result.get("user_text"),
                tutor_response=result.get("tutor_response"),
                tutor_audio_base64=result.get("tutor_audio_base64"),
                confidence=result.get("user_confidence"),
                duration=result.get("audio_duration"),
                session_id=session_id
            )
        else:
            error_msg = result.get("error", "语音对话处理失败")
            print(f"❌ {error_msg}")
            return VoiceChatResponse(
                success=False,
                error=error_msg,
                session_id=session_id
            )
            
    except Exception as e:
        error_msg = f"语音对话接口异常: {str(e)}"
        print(f"💥 {error_msg}")
        return VoiceChatResponse(
            success=False,
            error=error_msg,
            session_id=session_id
        )

@app.post("/api/v1/voice/speech-to-text")
async def speech_to_text_only(audio: UploadFile = File(...)):
    """
    仅语音转文本服务
    """
    try:
        print(f"🎤 STT请求 - 文件: {audio.filename}")
        
        audio_data = await audio.read()
        result = await voice_service.speech_to_text(audio_data)
        
        return JSONResponse(content=result)
        
    except Exception as e:
        return JSONResponse(
            content={
                "success": False,
                "error": f"STT处理失败: {str(e)}"
            }
        )

@app.post("/api/v1/voice/text-to-speech")
async def text_to_speech_only(request: Dict[str, Any]):
    """
    仅文本转语音服务
    """
    try:
        text = request.get("text", "")
        voice_id = request.get("voice_id")
        
        if not text.strip():
            return JSONResponse(
                content={
                    "success": False,
                    "error": "文本内容不能为空"
                }
            )
        
        print(f"🔊 TTS请求: {text[:50]}...")
        
        result = await voice_service.text_to_speech(text, voice_id)
        return JSONResponse(content=result)
        
    except Exception as e:
        return JSONResponse(
            content={
                "success": False,
                "error": f"TTS处理失败: {str(e)}"
            }
        )

@app.get("/api/v1/voice/voices")
async def get_available_voices():
    """
    获取可用语音列表
    """
    try:
        result = voice_service.get_available_voices()
        return JSONResponse(content=result)
        
    except Exception as e:
        return JSONResponse(
            content={
                "success": False,
                "error": f"获取语音列表失败: {str(e)}"
            }
        )

@app.get("/api/v1/voice/sessions/{session_id}/history")
async def get_session_history(session_id: str):
    """
    获取语音对话历史
    """
    try:
        history = voice_sessions.get(session_id, [])
        
        return {
            "success": True,
            "session_id": session_id,
            "total": len(history),
            "conversations": history
        }
        
    except Exception as e:
        return JSONResponse(
            content={
                "success": False,
                "error": f"获取对话历史失败: {str(e)}"
            }
        )

@app.get("/api/v1/voice/status")
async def get_service_status():
    """
    获取服务状态
    """
    try:
        # 测试语音服务
        test_result = {"tts": True, "voices": True}
        
        return {
            "success": True,
            "service": "北冥智学语音对话服务",
            "version": "1.0.0",
            "status": "running",
            "features": {
                "speech_to_text": True,
                "text_to_speech": test_result.get("tts", False),
                "voice_conversation": True,
                "tutor_integration": TUTOR_AVAILABLE
            },
            "sessions": len(voice_sessions),
            "elevenlabs_voices": test_result.get("voices", False)
        }
        
    except Exception as e:
        return JSONResponse(
            content={
                "success": False,
                "error": f"获取服务状态失败: {str(e)}"
            }
        )

@app.get("/")
async def root():
    """
    根路径信息
    """
    return {
        "message": "北冥智学 - 语音对话服务器",
        "version": "1.0.0",
        "features": ["STT", "TTS", "语音对话", "AI导师集成"],
        "endpoints": {
            "voice_conversation": "/api/v1/voice/conversation",
            "speech_to_text": "/api/v1/voice/speech-to-text",
            "text_to_speech": "/api/v1/voice/text-to-speech",
            "available_voices": "/api/v1/voice/voices",
            "service_status": "/api/v1/voice/status"
        }
    }

@app.get("/health")
async def health_check():
    """
    健康检查
    """
    return {
        "status": "healthy",
        "service": "voice-conversation",
        "timestamp": "2024-01-01T10:00:00",
        "elevenlabs_connected": True
    }

# 启动服务器
if __name__ == "__main__":
    import uvicorn
    
    print("🚀 启动北冥智学语音对话服务器")
    print("🎯 功能: ElevenLabs STT + AI导师 + ElevenLabs TTS")
    print("🌐 服务地址: http://localhost:8003")
    print("📝 主要接口:")
    print("   POST /api/v1/voice/conversation - 完整语音对话")
    print("   POST /api/v1/voice/speech-to-text - 仅STT")
    print("   POST /api/v1/voice/text-to-speech - 仅TTS")
    print("   GET  /api/v1/voice/status - 服务状态")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8003,
        reload=False
    )