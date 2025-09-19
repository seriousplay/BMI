#!/usr/bin/env python3
"""
北冥智学 - 真实LLM服务器
Real LLM Server for Bei Ming Intelligence
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
from uuid import uuid4
import asyncio

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel
from typing import Optional

# 首先加载环境变量
from dotenv import load_dotenv
load_dotenv()
print("✅ 环境变量已加载")

# 导入混合智能AI导师
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider
print("🚀 混合智能AI导师模块加载成功")

# 初始化真实LLM
if os.getenv("QWEN_API_KEY"):
    hybrid_tutor = HybridAITutor(LLMProvider.QWEN)
    print("🎯 真实LLM系统启动: 使用千问大模型 (Qwen)")
elif os.getenv("DEEPSEEK_API_KEY"):
    hybrid_tutor = HybridAITutor(LLMProvider.DEEPSEEK)
    print("🎯 真实LLM系统启动: 使用DeepSeek大模型")
else:
    hybrid_tutor = HybridAITutor(LLMProvider.MOCK)
    print("⚠️  回退到模拟模式")

# Pydantic模型
class LoginRequest(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = {}

class ChatResponse(BaseModel):
    content: str
    message_id: str
    provider: str
    tokens_used: int
    response_time: float

class ConceptExtractionRequest(BaseModel):
    user_message: str
    ai_response: str
    context: Optional[Dict[str, Any]] = {}

class ConceptExtractionResponse(BaseModel):
    concepts: List[Dict[str, Any]]
    extraction_method: str
    processing_time: float

class BridgeQuestionRequest(BaseModel):
    current_topic: str
    next_topic: str
    student_level: float
    context: Optional[Dict[str, Any]] = {}

class BridgeQuestionResponse(BaseModel):
    bridge_questions: List[Dict[str, Any]]
    generation_method: str
    processing_time: float

class KnowledgeGraphUpdateRequest(BaseModel):
    user_id: str
    learning_data: Dict[str, Any]

class KnowledgeGraphUpdateResponse(BaseModel):
    optimization_result: Dict[str, Any]
    optimization_method: str
    processing_time: float

class LearningPathRequest(BaseModel):
    user_id: str
    target_concept: str
    current_mastery: Dict[str, float]

class LearningPathResponse(BaseModel):
    learning_path: List[str]
    path_length: int
    estimated_duration: str

# FastAPI应用
app = FastAPI(title="北冥智学真实LLM API", version="1.0.0")

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 简单存储
active_sessions = {}
demo_messages = {}

@app.get("/")
async def root():
    provider_name = getattr(hybrid_tutor, 'provider', LLMProvider.MOCK).value
    return {"message": "北冥智学真实LLM API服务器", "llm_provider": provider_name}

@app.post("/api/v1/auth/login")
async def login(login_request: LoginRequest):
    """简化登录"""
    token = str(uuid4())
    
    demo_users = {
        "student@bmi.demo": {
            "id": "demo-student-123", 
            "username": "student@bmi.demo",
            "email": "student@bmi.demo",
            "role": "student", 
            "profile": {
                "first_name": "演示",
                "last_name": "学生",
                "avatar_url": None,
                "date_of_birth": None,
                "grade_level": 8,
                "school_id": None,
                "language_preference": "zh"
            },
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z"
        },
        "teacher@bmi.demo": {
            "id": "demo-teacher-456", 
            "username": "teacher@bmi.demo",
            "email": "teacher@bmi.demo",
            "role": "teacher", 
            "profile": {
                "first_name": "演示",
                "last_name": "教师",
                "avatar_url": None,
                "date_of_birth": None,
                "grade_level": None,
                "school_id": None,
                "language_preference": "zh"
            },
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z"
        },
        "parent@bmi.demo": {
            "id": "demo-parent-789", 
            "username": "parent@bmi.demo",
            "email": "parent@bmi.demo",
            "role": "parent", 
            "profile": {
                "first_name": "演示",
                "last_name": "家长",
                "avatar_url": None,
                "date_of_birth": None,
                "grade_level": None,
                "school_id": None,
                "language_preference": "zh"
            },
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z"
        }
    }
    
    user = demo_users.get(login_request.username)
    if not user or login_request.password != "demo123":
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    active_sessions[token] = user
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }

@app.get("/api/v1/auth/me")
async def get_current_user(authorization: str = Header(None)):
    """获取当前用户信息"""
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token)
    
    if not user_info:
        raise HTTPException(status_code=401, detail="无效的令牌")
    
    return user_info

@app.post("/api/v1/auth/logout")
async def logout(authorization: str = Header(None)):
    """用户登出"""
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    token = authorization.replace("Bearer ", "")
    if token in active_sessions:
        del active_sessions[token]
    
    return {"message": "登出成功"}

@app.post("/api/v1/agents/chat", response_model=ChatResponse)
async def real_llm_chat(chat_request: ChatRequest, authorization: str = Header(None)):
    """真实LLM聊天接口"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 获取用户信息
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token, {})
    
    # 创建导师上下文
    context = TutoringContext(
        user_id=user_info.get("id", "unknown"),
        subject=chat_request.context.get("subject", "数学"),
        current_topic=chat_request.context.get("topic", "通用概念"),
        learning_level=0.5,
        emotional_state="neutral",
        session_history=[],
        knowledge_gaps=[],
        preferred_learning_style="visual"
    )
    
    # 使用真实LLM生成回复
    try:
        start_time = datetime.now()
        response = await hybrid_tutor.generate_response(chat_request.message, context)
        end_time = datetime.now()
        
        response_time = (end_time - start_time).total_seconds()
        
        # 构造响应
        # 获取提供商信息
        provider_name = getattr(hybrid_tutor, 'provider', LLMProvider.MOCK).value
        
        chat_response = ChatResponse(
            content=response['content'],
            message_id=str(uuid4()),
            provider=f"混合智能AI导师 ({provider_name})",
            tokens_used=len(response['content']) // 4,  # 估算
            response_time=response_time
        )
        
        return chat_response
        
    except Exception as e:
        print(f"LLM调用错误: {e}")
        raise HTTPException(status_code=500, detail=f"AI服务暂时不可用: {str(e)}")

@app.post("/api/v1/agents/extract-concepts", response_model=ConceptExtractionResponse)
async def extract_concepts(request: ConceptExtractionRequest, authorization: str = Header(None)):
    """LLM智能知识概念提取接口"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 获取用户信息
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token, {})
    
    # 创建导师上下文
    context = TutoringContext(
        user_id=user_info.get("id", "unknown"),
        subject=request.context.get("subject", "数学"),
        current_topic=request.context.get("topic", "通用概念"),
        learning_level=request.context.get("learning_level", 0.5),
        emotional_state="neutral",
        session_history=[],
        knowledge_gaps=[],
        preferred_learning_style="visual"
    )
    
    try:
        start_time = datetime.now()
        
        # 使用混合AI导师进行概念提取
        concepts = await hybrid_tutor.extract_knowledge_concepts(
            request.user_message, 
            request.ai_response, 
            context
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # 确定使用的提取方法
        extraction_method = "LLM智能分析" if hybrid_tutor.provider.value != "mock" else "规则引擎"
        
        return ConceptExtractionResponse(
            concepts=concepts,
            extraction_method=extraction_method,
            processing_time=processing_time
        )
        
    except Exception as e:
        print(f"概念提取错误: {e}")
        raise HTTPException(status_code=500, detail=f"概念提取服务暂时不可用: {str(e)}")

@app.post("/api/v1/agents/generate-bridge-questions", response_model=BridgeQuestionResponse)
async def generate_bridge_questions(request: BridgeQuestionRequest, authorization: str = Header(None)):
    """AI生成个性化桥梁问题接口"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 获取用户信息
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token, {})
    
    # 创建导师上下文
    context = TutoringContext(
        user_id=user_info.get("id", "unknown"),
        subject=request.context.get("subject", "数学"),
        current_topic=request.current_topic,
        learning_level=request.student_level,
        emotional_state=request.context.get("emotional_state", "neutral"),
        session_history=request.context.get("session_history", []),
        knowledge_gaps=request.context.get("knowledge_gaps", []),
        preferred_learning_style=request.context.get("learning_style", "visual")
    )
    
    try:
        start_time = datetime.now()
        
        # 使用混合AI导师生成桥梁问题
        bridge_questions = await hybrid_tutor.generate_bridge_questions(
            context,
            request.current_topic,
            request.next_topic,
            request.student_level
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # 确定使用的生成方法
        generation_method = "LLM智能生成" if hybrid_tutor.provider.value != "mock" else "规则引擎生成"
        
        return BridgeQuestionResponse(
            bridge_questions=bridge_questions,
            generation_method=generation_method,
            processing_time=processing_time
        )
        
    except Exception as e:
        print(f"桥梁问题生成错误: {e}")
        raise HTTPException(status_code=500, detail=f"桥梁问题生成服务暂时不可用: {str(e)}")

@app.post("/api/v1/agents/update-knowledge-graph", response_model=KnowledgeGraphUpdateResponse)
async def update_knowledge_graph(request: KnowledgeGraphUpdateRequest, authorization: str = Header(None)):
    """AI优化知识图谱接口"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 获取用户信息
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token, {})
    
    try:
        start_time = datetime.now()
        
        # 使用混合AI导师优化知识图谱
        optimization_result = await hybrid_tutor.update_adaptive_knowledge_graph(
            request.user_id,
            request.learning_data
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # 确定使用的优化方法
        optimization_method = "LLM智能优化" if hybrid_tutor.provider.value != "mock" else "规则引擎优化"
        
        return KnowledgeGraphUpdateResponse(
            optimization_result=optimization_result,
            optimization_method=optimization_method,
            processing_time=processing_time
        )
        
    except Exception as e:
        print(f"知识图谱优化错误: {e}")
        raise HTTPException(status_code=500, detail=f"知识图谱优化服务暂时不可用: {str(e)}")

@app.post("/api/v1/agents/get-learning-path", response_model=LearningPathResponse)
async def get_learning_path(request: LearningPathRequest, authorization: str = Header(None)):
    """获取个性化学习路径接口"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 获取用户信息
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token, {})
    
    try:
        start_time = datetime.now()
        
        # 使用混合AI导师生成学习路径
        learning_path = hybrid_tutor.get_personalized_learning_path(
            request.user_id,
            request.target_concept,
            request.current_mastery
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # 估算学习时长
        estimated_hours = len(learning_path) * 2  # 假设每个知识点需要2小时
        if estimated_hours < 2:
            estimated_duration = f"{estimated_hours * 60}分钟"
        elif estimated_hours < 24:
            estimated_duration = f"{estimated_hours}小时"
        else:
            estimated_duration = f"{estimated_hours // 24}天"
        
        return LearningPathResponse(
            learning_path=learning_path,
            path_length=len(learning_path),
            estimated_duration=estimated_duration
        )
        
    except Exception as e:
        print(f"学习路径生成错误: {e}")
        raise HTTPException(status_code=500, detail=f"学习路径生成服务暂时不可用: {str(e)}")

@app.get("/api/v1/agents/capabilities")
async def get_capabilities():
    """获取系统能力"""
    return {
        "hybrid_ai_available": True,
        "current_provider": hybrid_tutor.provider.value,
        "capabilities": {
            "emotion_detection": True,
            "context_awareness": True,
            "real_time_adaptation": True,
            "knowledge_base_enhanced": True,
            "concept_extraction": True,
            "zpd_analysis": True,
            "bridge_question_generation": True,
            "adaptive_knowledge_graph": True,
            "personalized_learning_path": True
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动北冥智学真实LLM服务器")
    print("🌐 访问地址: http://localhost:8002")
    print("📖 API文档: http://localhost:8002/docs")
    uvicorn.run(app, host="0.0.0.0", port=8002)