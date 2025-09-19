# 北冥智学 - AI代理相关API路由

from typing import Dict, Any, List, Optional
from uuid import uuid4
from fastapi import APIRouter, HTTPException, Header
from models.schemas import ChatRequest, ChatResponse

# 导入AI导师功能
try:
    from tutor import get_hybrid_ai_response, get_optimized_hybrid_ai_response
    from tutor.utils import concept_extract
    TUTOR_AVAILABLE = True
except ImportError:
    TUTOR_AVAILABLE = False
    print("⚠️  无法导入tutor模块，使用基础响应")

# 导入TTS服务
try:
    from services import convert_text_to_speech, get_available_voices, VOICE_PRESETS
    TTS_AVAILABLE = True
    print("🎵 TTS语音服务已加载")
except ImportError:
    TTS_AVAILABLE = False
    print("⚠️  TTS语音服务未加载")

# 导入混合AI导师
try:
    from hybrid_ai_tutor import HybridAITutor, LLMProvider
    HYBRID_AI_AVAILABLE = True
    
    # 全局混合AI导师实例
    hybrid_tutor = None
    import os
    if os.getenv("QWEN_API_KEY"):
        hybrid_tutor = HybridAITutor(LLMProvider.QWEN)
        print("🎯 混合智能系统启动: 使用千问大模型 (Qwen)")
    elif os.getenv("DEEPSEEK_API_KEY"):
        hybrid_tutor = HybridAITutor(LLMProvider.DEEPSEEK)
        print("🎯 混合智能系统启动: 使用DeepSeek大模型")
    else:
        hybrid_tutor = HybridAITutor(LLMProvider.GPT4)  # 使用GPT4作为默认值
        print("⚠️  混合智能系统启动: 使用GPT4模式 (请确保配置了相应API密钥)")
        
except ImportError:
    HYBRID_AI_AVAILABLE = False
    print("⚠️  混合智能AI导师模块未加载")

router = APIRouter(prefix="/api/v1/agents", tags=["ai-agents"])

# 会话存储
demo_sessions = {}
demo_messages = {}


@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai_tutor(chat_request: ChatRequest):
    """与AI导师对话"""
    
    context = {"user_id": chat_request.session_id or "demo_user"}
    
    try:
        # 优先使用混合AI导师
        if HYBRID_AI_AVAILABLE and hybrid_tutor:
            from hybrid_ai_tutor import TutoringContext
            tutor_context = TutoringContext(
                user_id=context["user_id"],
                subject="数学",
                current_topic="通用话题",
                learning_level=0.5,
                emotional_state="neutral",
                session_history=[],
                knowledge_gaps=[],
                preferred_learning_style="adaptive"
            )
            
            ai_response_obj = await hybrid_tutor.generate_response(
                chat_request.message, 
                tutor_context
            )
            
            ai_response = {
                "content": ai_response_obj["content"],
                "message_id": str(uuid4()),
                "provider": f"北冥智学混合AI导师 ({hybrid_tutor.llm_provider.name})",
                "tokens_used": len(chat_request.message) + len(ai_response_obj["content"]),
                "response_time": 1.5
            }
        elif TUTOR_AVAILABLE:
            # 降级到tutor模块（如果可用）
            if HYBRID_AI_AVAILABLE:
                ai_response = await get_hybrid_ai_response(chat_request.message, context)
            else:
                from tutor import get_socratic_ai_response
                ai_response = get_socratic_ai_response(chat_request.message, context)
        else:
            # 苏格拉底式降级响应
            ai_response = {
                "content": f"关于「{chat_request.message}」这个问题很有趣。你觉得这个问题的关键点是什么呢？让我们一起来思考一下。",
                "message_id": str(uuid4()),
                "provider": "北冥智学苏格拉底导师",
                "tokens_used": len(chat_request.message) + 50,
                "response_time": 1.0
            }
        
        return ChatResponse(**ai_response)
    except Exception as e:
        print(f"AI导师对话错误: {e}")
        return ChatResponse(
            content="抱歉，我遇到了一些技术问题。请稍后再试。",
            message_id=str(uuid4()),
            provider="北冥智学错误处理",
            tokens_used=50,
            response_time=0.1
        )


@router.post("/hybrid-chat", response_model=ChatResponse)
async def hybrid_chat_with_ai_tutor(chat_request: ChatRequest):
    """使用混合AI导师对话（优化版本）"""
    
    context = {"user_id": chat_request.session_id or "demo_user"}
    
    try:
        if TUTOR_AVAILABLE and HYBRID_AI_AVAILABLE and hybrid_tutor:
            ai_response = await get_optimized_hybrid_ai_response(chat_request.message, context)
        elif TUTOR_AVAILABLE:
            from tutor import get_socratic_ai_response
            ai_response = get_socratic_ai_response(chat_request.message, context)
        else:
            # 降级响应
            ai_response = {
                "content": f"关于「{chat_request.message}」，让我们一起探讨一下。您觉得这个问题的核心是什么？",
                "message_id": str(uuid4()),
                "provider": "北冥智学苏格拉底导师",
                "tokens_used": len(chat_request.message) + 30,
                "response_time": 1.2
            }
        
        return ChatResponse(**ai_response)
    except Exception as e:
        print(f"混合AI导师对话错误: {e}")
        return ChatResponse(
            content="抱歉，AI导师暂时无法回应。请稍后重试。",
            message_id=str(uuid4()),
            provider="北冥智学错误处理",
            tokens_used=50,
            response_time=0.1
        )


@router.get("/capabilities")
async def get_ai_capabilities():
    """获取AI代理能力信息"""
    
    capabilities = {
        "available_models": [],
        "features": {
            "socratic_dialogue": True,
            "knowledge_extraction": True,
            "personalization": True,
            "multilingual": True,
            "real_time_adaptation": True
        },
        "subjects": ["数学", "物理", "化学", "生物", "语文", "英语", "历史", "地理"],
        "grade_levels": ["小学", "初中", "高中"],
        "learning_styles": ["视觉型", "听觉型", "动觉型", "阅读写作型"]
    }
    
    if HYBRID_AI_AVAILABLE and hybrid_tutor:
        capabilities["available_models"].append({
            "name": hybrid_tutor.llm_provider.name,
            "status": "active",
            "description": "混合智能AI导师"
        })
        capabilities["current_provider"] = hybrid_tutor.llm_provider.name
    else:
        capabilities["current_provider"] = "NONE"
        capabilities["available_models"].append({
            "name": "Socratic Tutor",
            "status": "active", 
            "description": "苏格拉底式AI导师"
        })
    
    return capabilities


@router.post("/switch-model")
async def switch_ai_model(model_config: Dict[str, str], authorization: str = Header(None)):
    """切换AI模型"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要授权")
    
    model_name = model_config.get("model_name")
    
    global hybrid_tutor
    
    if model_name == "qwen" and HYBRID_AI_AVAILABLE:
        try:
            provider = LLMProvider.QWEN
            hybrid_tutor = HybridAITutor(provider)
            return {"message": f"已切换到千问大模型", "current_model": "qwen"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"切换模型失败: {e}")
    elif model_name == "deepseek" and HYBRID_AI_AVAILABLE:
        try:
            provider = LLMProvider.DEEPSEEK
            hybrid_tutor = HybridAITutor(provider)
            return {"message": f"已切换到DeepSeek大模型", "current_model": "deepseek"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"切换模型失败: {e}")
    else:
        raise HTTPException(status_code=400, detail=f"不支持的模型: {model_name}")


@router.post("/sessions")
async def create_chat_session():
    """创建新的对话会话"""
    
    session_id = str(uuid4())
    demo_sessions[session_id] = {
        "id": session_id,
        "user_id": "demo_user",
        "created_at": "2024-01-01T10:00:00",
        "last_activity": "2024-01-01T10:00:00",
        "message_count": 0,
        "status": "active"
    }
    
    return {
        "session_id": session_id,
        "message": "对话会话创建成功"
    }


@router.get("/history")
async def get_agent_history():
    """获取AI代理对话历史"""
    
    # 模拟对话历史
    history = []
    demo_conversations = [
        "老师，什么是二次函数？",
        "你觉得函数是什么呢？", 
        "函数就是有输入和输出的关系吧？",
        "很好！那二次函数有什么特别之处？",
        "二次函数有平方项，图像是抛物线",
        "非常准确！你能举个具体例子吗？"
    ]
    
    for i, content in enumerate(demo_conversations):
        history.append({
            "id": f"msg_{i+1}",
            "content": content,
            "timestamp": "2024-01-01T10:00:00",
            "sender": "student" if i % 2 == 0 else "ai_tutor",
            "metadata": {
                "confidence": 0.8 + (i * 0.03),
                "subject": "数学",
                "concepts": ["函数", "二次函数", "抛物线"] if i >= 4 else ["函数"]
            }
        })
    
    return {
        "total": len(history),
        "conversations": history
    }


@router.get("/profile")
async def get_agent_profile():
    """获取AI代理档案信息"""
    
    return {
        "agent_name": "北冥导师",
        "version": "1.0.0",
        "specialties": ["数学", "物理", "个性化教学"],
        "teaching_style": "苏格拉底式对话",
        "languages": ["中文", "英文"],
        "experience_level": "专家级",
        "student_count": 10000,
        "success_rate": 0.95,
        "response_time_avg": "1.5s",
        "last_updated": "2024-01-01T00:00:00",
        "status": "active",
        "description": "北冥导师是一位专业的AI教育导师，擅长使用苏格拉底式教学方法，帮助学生深度理解概念。"
    }


@router.post("/extract-concepts")
async def extract_concepts_from_text(data: Dict[str, str]):
    """从文本中提取概念"""
    
    text = data.get("text", "")
    subject = data.get("subject", "通用")
    
    if not text:
        raise HTTPException(status_code=400, detail="文本内容不能为空")
    
    try:
        if TUTOR_AVAILABLE:
            # 使用导师模块的概念提取功能
            concepts = concept_extract(text, subject)
        else:
            # 基础概念提取
            basic_concepts = {
                "数学": ["函数", "方程", "几何", "代数", "微积分"],
                "物理": ["力学", "电磁学", "光学", "热学", "量子力学"],
                "化学": ["原子", "分子", "化学反应", "元素", "化合物"]
            }
            
            concepts = {}
            if subject in basic_concepts:
                for concept in basic_concepts[subject]:
                    if concept in text:
                        concepts[concept] = {
                            "type": "concept",
                            "confidence": 0.8,
                            "difficulty": 0.5
                        }
        
        return {
            "text": text,
            "subject": subject,
            "concepts": concepts,
            "total_concepts": len(concepts)
        }
        
    except Exception as e:
        print(f"概念提取错误: {e}")
        return {
            "text": text,
            "subject": subject, 
            "concepts": {},
            "total_concepts": 0,
            "error": str(e)
        }


@router.post("/chat-with-voice")
async def chat_with_voice_response(chat_request: ChatRequest, voice_id: Optional[str] = None):
    """与AI导师对话并返回语音响应"""
    
    context = {"user_id": chat_request.session_id or "demo_user"}
    
    try:
        # 获取文本回答
        if TUTOR_AVAILABLE:
            if HYBRID_AI_AVAILABLE and hybrid_tutor:
                ai_response = await get_hybrid_ai_response(chat_request.message, context)
            else:
                from tutor import get_socratic_ai_response
                ai_response = get_socratic_ai_response(chat_request.message, context)
        else:
            ai_response = {
                "content": f"关于「{chat_request.message}」，让我们一起思考一下。您觉得这个问题的关键是什么？",
                "message_id": str(uuid4()),
                "provider": "北冥智学导师",
                "tokens_used": len(chat_request.message) + 30,
                "response_time": 1.2
            }
        
        # 生成语音
        voice_result = {"success": False}
        if TTS_AVAILABLE:
            voice_result = await convert_text_to_speech(
                ai_response["content"], 
                voice_id
            )
        
        # 组合响应
        response_data = {
            **ai_response,
            "voice": voice_result,
            "voice_enabled": TTS_AVAILABLE
        }
        
        return response_data
        
    except Exception as e:
        print(f"语音对话错误: {e}")
        return {
            "content": "抱歉，我遇到了一些技术问题。",
            "message_id": str(uuid4()),
            "provider": "北冥智学错误处理",
            "tokens_used": 30,
            "response_time": 0.1,
            "voice": {"success": False, "error": str(e)},
            "voice_enabled": TTS_AVAILABLE
        }


@router.post("/text-to-speech")
async def convert_text_to_speech_endpoint(data: Dict[str, Any]):
    """文本转语音接口"""
    
    text = data.get("text", "")
    voice_id = data.get("voice_id")
    
    if not text:
        raise HTTPException(status_code=400, detail="文本内容不能为空")
    
    if not TTS_AVAILABLE:
        raise HTTPException(status_code=503, detail="TTS服务不可用")
    
    try:
        result = await convert_text_to_speech(text, voice_id)
        return result
        
    except Exception as e:
        print(f"TTS转换错误: {e}")
        raise HTTPException(status_code=500, detail=f"语音转换失败: {e}")


@router.get("/voices")
async def get_voice_list():
    """获取可用语音列表"""
    
    if not TTS_AVAILABLE:
        return {
            "success": False,
            "error": "TTS服务不可用",
            "voices": [],
            "presets": {}
        }
    
    try:
        # 获取ElevenLabs语音列表
        voices_result = await get_available_voices()
        
        return {
            **voices_result,
            "presets": VOICE_PRESETS,
            "service": "ElevenLabs"
        }
        
    except Exception as e:
        print(f"获取语音列表错误: {e}")
        return {
            "success": False,
            "error": f"获取语音列表失败: {e}",
            "voices": [],
            "presets": VOICE_PRESETS
        }


@router.get("/voice-presets")
async def get_voice_presets():
    """获取预设语音配置"""
    
    return {
        "success": True,
        "presets": VOICE_PRESETS,
        "default_voice": "teacher_male",
        "description": "预设的教学场景语音配置"
    }


@router.post("/speech-to-text")
async def convert_speech_to_text(audio_data: bytes):
    """语音转文本接口 - 使用ElevenLabs STT"""
    
    if not audio_data:
        raise HTTPException(status_code=400, detail="音频数据不能为空")
    
    try:
        # 导入ElevenLabs语音服务
        from elevenlabs_voice_service import voice_service
        
        # 调用ElevenLabs STT
        stt_result = await voice_service.speech_to_text(audio_data, "mp3")
        
        if stt_result.get("success"):
            return {
                "success": True,
                "text": stt_result.get("text", ""),
                "confidence": stt_result.get("confidence", 0.8),
                "language": stt_result.get("language", "zh"),
                "provider": "ElevenLabs STT"
            }
        else:
            return {
                "success": False,
                "error": stt_result.get("error", "STT转换失败"),
                "provider": "ElevenLabs STT"
            }
        
    except ImportError:
        # 降级到模拟STT
        print("⚠️ ElevenLabs服务不可用，使用模拟STT")
        
        # 基于音频数据长度模拟识别结果
        audio_length = len(audio_data) if audio_data else 0
        
        if audio_length < 1000:
            simulated_text = "你好"
        elif audio_length < 2000:
            simulated_text = "什么是函数？"
        elif audio_length < 3000:
            simulated_text = "请解释一下二次函数的性质"
        else:
            simulated_text = "老师，能不能详细讲解一下这个概念？"
        
        return {
            "success": True,
            "text": simulated_text,
            "confidence": 0.8,
            "language": "zh",
            "provider": "模拟STT服务",
            "note": "使用模拟STT，真实应用中集成ElevenLabs API"
        }
        
    except Exception as e:
        print(f"STT转换错误: {e}")
        raise HTTPException(status_code=500, detail=f"语音转文本失败: {e}")


@router.post("/voice-conversation")
async def complete_voice_conversation(audio_data: bytes, session_id: Optional[str] = None):
    """完整的语音对话流程: STT -> AI回复 -> TTS"""
    
    if not audio_data:
        raise HTTPException(status_code=400, detail="音频数据不能为空")
    
    import time
    session_id = session_id or f"voice_{int(time.time() * 1000)}"
    
    try:
        # 导入ElevenLabs语音服务
        from elevenlabs_voice_service import voice_service
        
        # 完整语音对话流程
        conversation_result = await voice_service.voice_conversation(audio_data, session_id)
        
        return conversation_result
        
    except ImportError:
        raise HTTPException(status_code=503, detail="语音对话服务不可用")
    except Exception as e:
        print(f"语音对话错误: {e}")
        raise HTTPException(status_code=500, detail=f"语音对话失败: {e}")