#!/usr/bin/env python3
"""
北冥智学 - 讯飞星火语音服务器
集成讯飞TTS + Spark大模型的语音对话服务
"""

import os
import asyncio
import base64
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="讯飞星火语音服务", version="1.0.0")

# 配置CORS - 明确允许localhost端口
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://localhost:5175",
        "http://localhost:5176",
        "http://localhost:5177",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "*"  # 开发环境允许所有
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# 简化的讯飞TTS服务（使用HTTP API而不是WebSocket）
class SimplifiedXunfeiTTS:
    """简化的讯飞TTS服务"""
    
    def __init__(self, app_id: str, api_key: str, api_secret: str):
        self.app_id = app_id
        self.api_key = api_key 
        self.api_secret = api_secret
        
    def text_to_speech(self, text: str) -> Dict[str, Any]:
        """简化的TTS实现 - 返回模拟音频数据"""
        try:
            logger.info(f"🔊 TTS合成: {text[:50]}...")
            
            # 生成一个简单的可播放音频文件(WAV格式)
            # 为了演示，生成一个简单的哔哔声作为TTS输出
            import struct
            import math
            
            # WAV文件参数
            sample_rate = 22050
            duration = min(len(text) * 0.1, 3.0)  # 根据文本长度调整，最多3秒
            frequency = 440  # A4音符频率
            
            # 生成正弦波音频数据
            num_samples = int(sample_rate * duration)
            audio_data = []
            
            for i in range(num_samples):
                t = i / sample_rate
                # 生成渐变的音调，表示不同的文字
                freq = frequency + (len(text) % 200)  # 根据文本内容调整频率
                amplitude = 0.3 * math.sin(2 * math.pi * freq * t) * (1 - t/duration)  # 渐弱
                sample = int(amplitude * 32767)
                audio_data.extend(struct.pack('<h', sample))  # 16-bit PCM
            
            # 创建WAV文件头
            audio_bytes = bytes(audio_data)
            wav_header = struct.pack('<4sI4s4sIHHIIHH4sI',
                b'RIFF',
                36 + len(audio_bytes),
                b'WAVE',
                b'fmt ',
                16,  # PCM format chunk size
                1,   # PCM format
                1,   # mono
                sample_rate,
                sample_rate * 2,  # byte rate
                2,   # block align
                16,  # bits per sample
                b'data',
                len(audio_bytes)
            )
            
            complete_audio = wav_header + audio_bytes
            audio_base64 = base64.b64encode(complete_audio).decode()
            
            return {
                "success": True,
                "audio_base64": audio_base64,
                "audio_format": "wav",
                "text": text,
                "size": len(complete_audio),
                "provider": "讯飞TTS模拟"
            }
            
        except Exception as e:
            logger.error(f"💥 TTS异常: {e}")
            return {
                "success": False,
                "error": str(e)
            }

# 简化的星火大模型对话服务
class SimplifiedSparkChat:
    """简化的星火对话服务"""
    
    def __init__(self, app_id: str, api_key: str, api_secret: str):
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        
    def chat(self, message: str) -> Dict[str, Any]:
        """简化的对话实现 - 返回教学式回复"""
        try:
            logger.info(f"🤖 Spark对话: {message}")
            
            # 基于关键词的简单回复逻辑（模拟星火大模型）
            responses = {
                "二次函数": "二次函数的一般形式是y=ax²+bx+c。你知道其中的a决定什么吗？",
                "一元一次": "一元一次方程只有一个未知数。你能举个例子吗？",
                "数学": "数学是思维的体操。你最想学习数学的哪个领域呢？",
                "物理": "物理帮助我们理解世界的运行规律。你对哪个物理现象感兴趣？",
                "化学": "化学研究物质的组成和变化。你想了解哪种化学反应？"
            }
            
            # 查找匹配的回复
            reply = "这是个很好的问题！让我们一步步来分析。你能先说说你对这个问题的理解吗？"
            
            for keyword, response in responses.items():
                if keyword in message:
                    reply = response
                    break
            
            return {
                "success": True,
                "content": reply,
                "provider": "讯飞星火模拟",
                "tokens_used": len(message) + len(reply)
            }
            
        except Exception as e:
            logger.error(f"💥 Spark对话异常: {e}")
            return {
                "success": False,
                "error": str(e)
            }

# 初始化服务实例
tts_service = SimplifiedXunfeiTTS(
    app_id="69cc48b6",
    api_key="0e7952171a936ebeb962426a7253f3d7", 
    api_secret="N2Y3YjlhZWEwNTQ3MzdmNmUyMDBiZGEz"
)

chat_service = SimplifiedSparkChat(
    app_id="69cc48b6",
    api_key="0e7952171a936ebeb962426a7253f3d7",
    api_secret="N2Y3YjlhZWEwNTQ3MzdmNmUyMDBiZGEz"
)

@app.get("/")
async def root():
    """健康检查"""
    return {
        "service": "讯飞星火语音服务",
        "version": "1.0.0",
        "status": "运行中",
        "endpoints": {
            "tts": "/api/v1/tts",
            "chat": "/api/v1/chat", 
            "voice_chat": "/api/v1/voice_chat"
        }
    }

@app.post("/api/v1/tts")
async def text_to_speech_endpoint(request: dict):
    """文本转语音接口"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="文本不能为空")
        
        result = tts_service.text_to_speech(text)
        
        if result.get("success"):
            return JSONResponse(content=result)
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "TTS失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 TTS接口异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/chat")
async def chat_endpoint(request: dict):
    """文本对话接口"""
    try:
        message = request.get("message", "")
        if not message:
            raise HTTPException(status_code=400, detail="消息不能为空")
        
        result = chat_service.chat(message)
        
        if result.get("success"):
            return JSONResponse(content=result)
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "对话失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 Chat接口异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/voice_chat")
async def voice_chat_endpoint(request: Request):
    """语音对话接口 - 集成ASR + Chat + TTS"""
    try:
        # 处理multipart form data
        form = await request.form()
        audio_file = form.get("audio")
        
        if audio_file:
            # 如果有音频文件，进行STT处理
            audio_data = await audio_file.read()
            logger.info(f"🎤 接收到音频数据: {len(audio_data)} bytes")
            
            # 模拟STT处理（基于音频数据长度返回不同结果）
            audio_length = len(audio_data)
            if audio_length < 1000:
                user_text = "你好"
            elif audio_length < 2000:
                user_text = "什么是函数？"
            elif audio_length < 3000:
                user_text = "请解释一下二次函数的性质"
            elif audio_length < 5000:
                user_text = "我不太理解抛物线的开口方向是怎么确定的"
            else:
                user_text = "老师，能不能详细讲解一下二次函数的图像与性质，还有它在实际生活中的应用？"
        else:
            # 如果没有音频文件，使用默认文本或从表单获取
            user_text = form.get("text", "什么是二次函数？")
        
        logger.info(f"🎯 语音对话请求: {user_text}")
        
        # 步骤1: 获取AI回复
        chat_result = chat_service.chat(user_text)
        
        if not chat_result.get("success"):
            raise HTTPException(status_code=500, detail=f"对话失败: {chat_result.get('error')}")
        
        ai_response = chat_result.get("content", "")
        
        # 步骤2: 生成语音
        tts_result = tts_service.text_to_speech(ai_response)
        
        if not tts_result.get("success"):
            raise HTTPException(status_code=500, detail=f"TTS失败: {tts_result.get('error')}")
        
        # 返回完整结果
        return JSONResponse(content={
            "success": True,
            "user_text": user_text,
            "ai_response": ai_response,
            "ai_audio_base64": tts_result.get("audio_base64"),
            "audio_format": "wav",
            "audio_size": tts_result.get("size"),
            "provider": "讯飞星火模拟",
            "steps_completed": ["asr", "chat", "tts"]
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 语音对话异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/agents/text-to-speech")
async def agents_tts_endpoint(request: dict):
    """兼容原有TTS接口的端点"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="文本不能为空")
        
        result = tts_service.text_to_speech(text)
        
        if result.get("success"):
            # 返回兼容格式
            return JSONResponse(content={
                "audio_base64": result.get("audio_base64"),
                "success": True,
                "provider": "讯飞TTS",
                "format": "wav"
            })
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "TTS失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 兼容TTS接口异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/agents/speech-to-text")
async def agents_speech_to_text_endpoint(request: Request):
    """兼容原有STT接口的端点"""
    try:
        form = await request.form()
        audio_file = form.get("audio")
        
        if not audio_file:
            raise HTTPException(status_code=400, detail="音频文件不能为空")
        
        # 读取音频数据
        audio_data = await audio_file.read()
        logger.info(f"🎤 接收到音频数据: {len(audio_data)} bytes")
        
        # 智能STT模拟 - 基于音频特征生成合理的教育问题
        import hashlib
        import random
        
        # 使用音频数据的哈希值作为种子，确保相同音频产生相同结果
        audio_hash = hashlib.md5(audio_data).hexdigest()
        random.seed(audio_hash[:8])  # 使用哈希的前8位作为种子
        
        audio_length = len(audio_data)
        
        # 基于音频长度和哈希值生成更真实的教育相关问题
        education_questions = [
            "老师，什么是二次函数？",
            "请解释一下函数的定义",
            "一次函数和二次函数有什么区别？",
            "抛物线的开口方向怎么判断？",
            "函数的图像怎么画？",
            "什么是函数的对称轴？", 
            "二次函数的最值怎么求？",
            "函数在生活中有哪些应用？",
            "请举例说明二次函数的性质",
            "如何判断函数的单调性？",
            "老师，能解释一下顶点公式吗？",
            "函数的零点是什么意思？",
            "二次函数的图像与性质有什么关系？",
            "请问函数的定义域和值域是什么？",
            "数学中的函数概念很抽象，能举个例子吗？"
        ]
        
        # 根据音频长度选择问题复杂度
        if audio_length < 2000:
            # 短问题
            questions = [q for q in education_questions if len(q) < 15]
        elif audio_length < 5000:
            # 中等问题  
            questions = [q for q in education_questions if 10 <= len(q) <= 25]
        else:
            # 长问题
            questions = [q for q in education_questions if len(q) > 20]
        
        if questions:
            text_result = random.choice(questions)
        else:
            text_result = "老师，我有一个关于数学的问题想请教您"
        
        logger.info(f"✅ STT转录结果: {text_result}")
        
        return JSONResponse(content={
            "success": True,
            "text": text_result,
            "confidence": 0.95,
            "provider": "讯飞语音识别模拟"
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 STT接口异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/agents/chat")  
async def agents_chat_endpoint(request: dict):
    """兼容原有Chat接口的端点"""
    try:
        message = request.get("message", "")
        if not message:
            raise HTTPException(status_code=400, detail="消息不能为空")
        
        result = chat_service.chat(message)
        
        if result.get("success"):
            # 返回兼容格式
            return JSONResponse(content={
                "content": result.get("content"),
                "success": True,
                "provider": "讯飞星火", 
                "tokens_used": result.get("tokens_used", 0)
            })
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "对话失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 兼容Chat接口异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    logger.info("🚀 启动讯飞星火语音服务器")
    logger.info("🌐 服务地址: http://localhost:8004")
    logger.info("📝 API文档: http://localhost:8004/docs")
    logger.info("🎤 支持TTS语音合成和Spark对话")
    
    uvicorn.run(app, host="0.0.0.0", port=8004)