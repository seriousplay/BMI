#!/usr/bin/env python3
"""
北冥智学演示服务器
Bei Ming Intelligence Demo Server

不依赖数据库的演示版本，用于测试API功能
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel
import asyncio
from typing import Optional

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ 环境变量已加载")
except ImportError:
    print("⚠️  python-dotenv未安装，使用系统环境变量")

# 导入TTS服务
TTS_AVAILABLE = False
try:
    from services import convert_text_to_speech, get_available_voices, ElevenLabsTTSService
    TTS_AVAILABLE = True
    print("🎵 TTS语音服务已加载")
except ImportError:
    print("⚠️  TTS语音服务未加载")

# 导入混合智能AI导师
try:
    from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider
    HYBRID_AI_AVAILABLE = True
    print("🚀 混合智能AI导师模块加载成功")
except ImportError as e:
    HYBRID_AI_AVAILABLE = False
    print(f"⚠️  混合智能AI导师模块未加载: {e}")

# 全局混合AI导师实例
hybrid_tutor = None
if HYBRID_AI_AVAILABLE:
    # 优先使用真实LLM，如果API密钥不可用则回退到MOCK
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

# 简单的会话存储 (生产环境应使用Redis等)
active_sessions = {}

# 学习者个人档案存储 (用于苏格拉底式教学)
learner_profiles = {}

# 对话历史和学习轨迹
conversation_history = {}

# 创建FastAPI应用
app = FastAPI(
    title="北冥智学 - 演示版",
    description="AI驱动的K12个性化学习平台演示API",
    version="1.0.0-demo",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 导入并注册API路由模块
try:
    from api import agents, auth, learning, recommendations, system, teacher
    
    # 注册所有API路由
    app.include_router(agents.router)
    app.include_router(auth.router)
    app.include_router(learning.router)
    app.include_router(recommendations.router)
    app.include_router(system.router)
    app.include_router(teacher.router)
    
    print("✅ 模块化API路由注册成功 (包含语音功能)")
except ImportError as e:
    print(f"⚠️  模块化API路由未加载，使用内置路由: {e}")
    # 继续使用下面的内置路由作为回退

# 模拟数据存储
demo_users = {}
demo_sessions = {}
demo_messages = {}
demo_recommendations = {}
demo_classes = {}

# 响应模型
class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    real_name: str
    role: str

class ChatRequest(BaseModel):
    message: str
    session_id: str = None

class ChatResponse(BaseModel):
    content: str
    message_id: str
    provider: str
    tokens_used: int
    response_time: float

class RecommendationResponse(BaseModel):
    item_id: str
    title: str
    type: str
    score: float
    reasons: List[str]

# 苏格拉底式AI导师 - 真正的个性化对话教学
async def get_hybrid_ai_response(message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """混合智能AI导师响应（新版本）"""
    if not HYBRID_AI_AVAILABLE or not hybrid_tutor:
        # 降级到原有系统
        return get_socratic_ai_response(message, context)
    
    user_id = context.get("user_id", "unknown") if context else "unknown"
    
    # 获取或创建学习者档案
    profile = get_or_create_learner_profile(user_id)
    
    # 创建导师上下文
    tutoring_context = TutoringContext(
        user_id=user_id,
        subject=detect_subject_advanced(message) if message else "通用",
        current_topic=extract_current_concept_from_history(get_conversation_history(user_id)) or "通用概念",
        learning_level=profile.get("current_level", 0.5),
        emotional_state=detect_emotional_state_advanced(message),
        session_history=get_conversation_history(user_id),
        knowledge_gaps=profile.get("learning_difficulties", []),
        preferred_learning_style=profile.get("learning_style", "visual")
    )
    
    # 使用混合AI导师生成响应
    try:
        response = await hybrid_tutor.generate_response(message, tutoring_context)
        
        # 更新学习者档案
        update_learner_profile_from_hybrid(user_id, response["metadata"]["analysis"])
        
        # 保存对话历史
        save_conversation_turn(user_id, message, response["content"], response["metadata"]["analysis"])
        
        return {
            "content": response["content"],
            "message_id": str(uuid4()),
            "provider": "北冥智学混合智能导师",
            "tokens_used": len(response["content"]),
            "response_time": 1.5,
            "metadata": {
                **response["metadata"],
                "teaching_method": "hybrid_socratic_dialogue",
                "learner_level": tutoring_context.learning_level,
                "emotional_state": tutoring_context.emotional_state
            }
        }
    except Exception as e:
        print(f"混合AI导师错误: {e}")
        # 降级到原有系统
        return get_socratic_ai_response(message, context)

def detect_emotional_state_advanced(message: str) -> str:
    """高级情感状态检测"""
    if not message:
        return "neutral"
    
    message_lower = message.lower()
    
    # 挫折感指标
    frustration_words = ["难", "烦", "不会", "太复杂", "看不懂", "impossible", "difficult"]
    if any(word in message_lower for word in frustration_words):
        return "frustrated"
    
    # 困惑指标
    confusion_words = ["困惑", "迷糊", "不明白", "unclear", "confused", "不懂"]
    if any(word in message_lower for word in confusion_words):
        return "confused"
    
    # 自信指标
    confidence_words = ["明白", "懂了", "简单", "easy", "clear", "理解了"]
    if any(word in message_lower for word in confidence_words):
        return "confident"
    
    # 寻求帮助
    help_words = ["帮助", "help", "请教", "指导"]
    if any(word in message_lower for word in help_words):
        return "seeking_help"
    
    return "neutral"

def update_learner_profile_from_hybrid(user_id: str, analysis: Dict[str, Any]):
    """基于混合AI分析更新学习者档案"""
    if user_id not in learner_profiles:
        return
    
    profile = learner_profiles[user_id]
    
    # 更新情感状态历史
    if "emotional_history" not in profile:
        profile["emotional_history"] = []
    
    profile["emotional_history"].append({
        "timestamp": datetime.now().isoformat(),
        "state": analysis.get("emotional_state", "neutral"),
        "confidence": analysis.get("confidence", 0.5)
    })
    
    # 保留最近20条记录
    profile["emotional_history"] = profile["emotional_history"][-20:]
    
    # 更新整体状态
    profile["last_emotional_state"] = analysis.get("emotional_state", "neutral")
    profile["last_updated"] = datetime.now().isoformat()

def get_socratic_ai_response(message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """苏格拉底式AI导师 - 通过对话评估并个性化指导"""
    
    user_id = context.get("user_id", "unknown") if context else "unknown"
    
    # 获取或初始化学习者档案
    profile = get_or_create_learner_profile(user_id)
    
    # 获取对话历史
    history = get_conversation_history(user_id)
    
    # 分析当前消息
    analysis = analyze_learner_response(message, profile, history)
    
    # 更新学习者档案
    update_learner_profile(user_id, analysis)
    
    # 生成苏格拉底式响应
    response = generate_socratic_response(message, profile, analysis, history)
    
    # 保存对话历史
    save_conversation_turn(user_id, message, response["content"], analysis)
    
    return {
        "content": response["content"],
        "message_id": str(uuid4()),
        "provider": "北冥智学苏格拉底导师",
        "tokens_used": len(response["content"]),
        "response_time": 2.0,
        "metadata": {
            "teaching_method": "socratic_dialogue",
            "learner_level": profile.get("current_level", "评估中"),
            "subject_focus": analysis.get("subject", "通用"),
            "question_type": response.get("question_type", "引导性问题"),
            "zpd_targeting": response.get("zpd_level", "适中"),
            "assessment_confidence": analysis.get("confidence", 0.5)
        }
    }

def get_or_create_learner_profile(user_id: str) -> Dict[str, Any]:
    """获取或创建学习者档案"""
    if user_id not in learner_profiles:
        learner_profiles[user_id] = {
            "user_id": user_id,
            "subjects": {},  # 各学科的评估水平
            "learning_style": "未知",
            "strengths": [],
            "difficulties": [],
            "interaction_count": 0,
            "assessment_history": [],
            "current_level": "评估中",
            "zone_of_proximal_development": {},
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }
    return learner_profiles[user_id]

def get_conversation_history(user_id: str) -> List[Dict[str, Any]]:
    """获取对话历史"""
    if user_id not in conversation_history:
        conversation_history[user_id] = []
    return conversation_history[user_id][-10:]  # 只保留最近10轮对话

def analyze_learner_response(message: str, profile: Dict[str, Any], history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """分析学习者回应，评估理解水平和学习状态"""
    
    # 检测学科领域
    subject = detect_subject_advanced(message)
    
    # 分析回应类型
    response_type = classify_learner_response(message)
    
    # 评估理解深度
    understanding_level = assess_understanding_level(message, subject, history)
    
    # 检测困难点
    difficulties = identify_difficulties(message, subject)
    
    # 评估认知负荷
    cognitive_load = assess_cognitive_load(message, history)
    
    # 计算信心度
    confidence = calculate_assessment_confidence(message, history)
    
    return {
        "subject": subject,
        "response_type": response_type,
        "understanding_level": understanding_level,
        "difficulties": difficulties,
        "cognitive_load": cognitive_load,
        "confidence": confidence,
        "timestamp": datetime.now().isoformat()
    }

def update_learner_profile(user_id: str, analysis: Dict[str, Any]):
    """更新学习者档案"""
    profile = learner_profiles[user_id]
    subject = analysis["subject"]
    
    # 更新学科水平
    if subject not in profile["subjects"]:
        profile["subjects"][subject] = {
            "level": analysis["understanding_level"],
            "confidence": analysis["confidence"],
            "interaction_count": 1,
            "difficulties": analysis["difficulties"],
            "last_assessment": datetime.now().isoformat()
        }
    else:
        # 使用加权平均更新水平评估
        current = profile["subjects"][subject]
        new_weight = 0.3  # 新信息权重
        current["level"] = (current["level"] * (1 - new_weight) + 
                          analysis["understanding_level"] * new_weight)
        current["confidence"] = max(current["confidence"], analysis["confidence"])
        current["interaction_count"] += 1
        current["difficulties"].extend(analysis["difficulties"])
        current["difficulties"] = list(set(current["difficulties"]))  # 去重
        current["last_assessment"] = datetime.now().isoformat()
    
    # 更新全局信息
    profile["interaction_count"] += 1
    profile["last_updated"] = datetime.now().isoformat()
    profile["assessment_history"].append(analysis)
    
    # 计算当前整体水平
    if profile["subjects"]:
        levels = [s["level"] for s in profile["subjects"].values()]
        profile["current_level"] = sum(levels) / len(levels)

def generate_socratic_response(message: str, profile: Dict[str, Any], analysis: Dict[str, Any], history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """生成苏格拉底式对话响应（带context记忆）"""
    
    subject = analysis["subject"]
    understanding_level = analysis["understanding_level"]
    response_type = analysis["response_type"]
    
    # 构建对话context
    conversation_context = build_conversation_context(history, subject)
    
    # 确定最近发展区水平
    zpd_level = calculate_zpd_level(understanding_level)
    
    # 选择苏格拉底式策略（传递context）
    if response_type == "初次询问":
        return handle_initial_inquiry(message, subject, profile, conversation_context)
    elif response_type == "正确回答":
        return handle_correct_response(message, subject, understanding_level, zpd_level, conversation_context)
    elif response_type == "部分正确":
        return handle_partial_response(message, subject, understanding_level, analysis["difficulties"], conversation_context)
    elif response_type == "错误回答":
        return handle_incorrect_response(message, subject, understanding_level, analysis["difficulties"], conversation_context)
    elif response_type == "困惑表达":
        return handle_confusion(message, subject, understanding_level, history, conversation_context)
    elif response_type == "请求帮助":
        return handle_help_request(message, subject, understanding_level, conversation_context)
    else:
        return handle_general_inquiry(message, subject, understanding_level, zpd_level, conversation_context)

# Context构建函数

def build_conversation_context(history: List[Dict[str, Any]], current_subject: str) -> Dict[str, Any]:
    """构建对话上下文，提供连贯性记忆"""
    
    if not history:
        return {"topics_discussed": [], "concepts_learned": [], "recent_progress": "初次对话"}
    
    # 提取最近3轮对话的关键信息
    recent_history = history[-3:]
    
    topics_discussed = []
    concepts_learned = []
    student_responses = []
    
    for turn in recent_history:
        # 提取学科和概念
        analysis = turn.get("analysis", {})
        subject = analysis.get("subject", "通用")
        if subject != "通用" and subject not in topics_discussed:
            topics_discussed.append(subject)
        
        # 提取学生的回答内容    
        user_msg = turn.get("user_message", "")
        if user_msg and len(user_msg) > 5:
            student_responses.append(user_msg)
        
        # 提取理解程度
        level = analysis.get("understanding_level", 0)
        if level > 0.6:  # 理解较好的概念
            ai_response = turn.get("ai_response", "")
            if "函数" in ai_response or "方程" in ai_response:
                concepts_learned.append("数学基础概念")
    
    # 判断学习进展
    if len(recent_history) >= 2:
        first_level = recent_history[0].get("analysis", {}).get("understanding_level", 0.5)
        last_level = recent_history[-1].get("analysis", {}).get("understanding_level", 0.5) 
        if last_level > first_level + 0.1:
            recent_progress = "进步明显"
        elif last_level < first_level - 0.1:
            recent_progress = "需要更多练习"
        else:
            recent_progress = "稳定发展"
    else:
        recent_progress = "初期评估"
    
    return {
        "topics_discussed": topics_discussed[:2],  # 最多保留2个主题
        "concepts_learned": concepts_learned[:3],  # 最多保留3个概念
        "recent_progress": recent_progress,
        "student_last_responses": student_responses[-2:],  # 最近2次学生回答
        "conversation_turns": len(history)
    }

# 苏格拉底式对话策略实现

def handle_initial_inquiry(message: str, subject: str, profile: Dict[str, Any], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理初次询问 - 基于对话历史的引导性问题"""
    
    # 检查是否有对话历史
    if conversation_context and conversation_context.get("conversation_turns", 0) > 0:
        # 继续之前的话题
        if "函数" in str(conversation_context.get("topics_discussed", [])):
            content = "刚才我们谈到了函数，现在想深入了解什么？"
            question_type = "延续话题"
        elif conversation_context.get("recent_progress") == "进步明显":
            content = "看到你理解得不错！我们继续挑战一下？"
            question_type = "进阶引导"  
        else:
            content = "基于我们之前的讨论，你还有什么疑问？"
            question_type = "话题延续"
    else:
        # 全新对话
        if subject == "数学":
            if "函数" in message or "方程" in message:
                content = "你对变量这个概念熟悉吗？"
                question_type = "基础概念评估"
            elif "圆周率" in message or "π" in message or "pi" in message:
                content = "你知道什么是圆吗？"
                question_type = "基础概念引导"
            elif "圆" in message or "周长" in message:
                content = "生活中有哪些圆形的东西？"
                question_type = "概念联想"
            else:
                content = "数学中什么让你感到最好奇？"
                question_type = "兴趣探索"
        elif subject == "物理":
            content = "你觉得是什么让球会滚动？"
            question_type = "直觉探索"
        else:
            content = f"你之前接触过{subject}吗？"
            question_type = "背景了解"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": "初始评估"
    }

def handle_correct_response(message: str, subject: str, understanding_level: float, zpd_level: str, conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理正确回答 - 基于对话历史的深入探索"""
    
    # 根据对话历史调整回应
    if conversation_context and conversation_context.get("recent_progress") == "进步明显":
        content = "太好了！你的理解越来越深入。接下来想挑战什么？"
        question_type = "鼓励进阶"
    elif understanding_level > 0.8:
        # 高水平学习者，挑战更高层次思维
        content = "很棒！现在能举个生活中的应用例子吗？"
        question_type = "概念应用拓展"
    elif understanding_level > 0.6:
        # 中等水平，加深理解
        content = "回答正确！如果我把条件改一下，你觉得会怎样？"
        question_type = "条件变化思考"
    else:
        # 初级水平，巩固基础
        content = "对的！你能用自己的话再说一遍吗？"
        question_type = "概念巩固"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": zpd_level
    }

def handle_partial_response(message: str, subject: str, understanding_level: float, difficulties: List[str], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理部分正确的回答 - 简洁引导完善理解"""
    
    content = "你的思路对了一半！还缺少什么？"
    
    return {
        "content": content,
        "question_type": "引导完善",
        "zpd_level": "概念发展"
    }

def handle_incorrect_response(message: str, subject: str, understanding_level: float, difficulties: List[str], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理错误回答 - 简洁引导重新思考"""
    
    content = "换个角度想想，从最简单的情况开始呢？"
    
    return {
        "content": content,
        "question_type": "引导重思",
        "zpd_level": "基础回归"
    }

def extract_current_concept_from_history(history: List[Dict[str, Any]]) -> str:
    """从对话历史中提取当前讨论的概念"""
    if not history:
        return None
    
    recent_messages = " ".join([turn.get("user_message", "") for turn in history[-3:]])
    
    # 数学概念
    math_concepts = {
        "函数": "函数",
        "方程": "方程",
        "二次": "二次函数",
        "导数": "导数",
        "积分": "积分",
        "极限": "极限"
    }
    
    for keyword, concept in math_concepts.items():
        if keyword in recent_messages:
            return concept
    
    # 物理概念
    physics_concepts = {
        "力": "力的概念",
        "能量": "能量",
        "动量": "动量",
        "波": "波的性质"
    }
    
    for keyword, concept in physics_concepts.items():
        if keyword in recent_messages:
            return concept
    
    return None

def handle_confusion(message: str, subject: str, understanding_level: float, history: List[Dict[str, Any]], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理困惑表达 - 简洁直接的解释和支持"""
    
    # 根据对话历史确定当前讨论的概念
    current_concept = extract_current_concept_from_history(history) or "这个概念"
    
    # 如果当前消息没有明确学科信息，从历史中推断学科上下文
    historical_subject = subject
    if subject == "通用" and history:
        for turn in history[-3:]:
            turn_analysis = turn.get("analysis", {})
            if turn_analysis.get("subject") and turn_analysis.get("subject") != "通用":
                historical_subject = turn_analysis.get("subject")
                break
    
    # 根据学科提供简洁解释
    if historical_subject == "数学":
        if "二次" in str(history) or "函数" in str(history):
            explanation = "二次函数就像扔球的轨迹 - 是一条弧线。公式是 y = ax² + bx + c。"
        elif "方程" in str(history):
            explanation = "方程就像数学谜题，要找到让等号两边相等的数字。"
        else:
            explanation = f"{current_concept}可以通过生活例子来理解。"
    elif historical_subject == "物理":
        explanation = f"让我用生活中的例子来解释{current_concept}。"
    else:
        explanation = f"让我简单解释一下{current_concept}。"
    
    content = f"没关系！{explanation} 你觉得哪部分还不清楚？"
    
    return {
        "content": content,
        "question_type": "解释支持",
        "zpd_level": "基础解释"
    }

def handle_help_request(message: str, subject: str, understanding_level: float, conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理帮助请求 - 提供适度提示而非直接答案"""
    
    content = f"我很乐意帮助你！但我想用一种对你学习更有帮助的方式。\n\n与其直接告诉你答案，不如我给你一个小提示：\n\n你可以先想想...[相关提示]。然后告诉我你的想法，我们一起来完善。"
    
    return {
        "content": content,
        "question_type": "引导提示",
        "zpd_level": "支架式支持"
    }

def handle_general_inquiry(message: str, subject: str, understanding_level: float, zpd_level: str, conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理一般性询问 - 基于理解水平提供适当回应"""
    
    if understanding_level > 0.7:
        content = f"基于我们之前的对话，我觉得你可以尝试思考一个更深入的问题：\n\n{generate_advanced_question(subject, message)}"
        question_type = "概念深化"
    elif understanding_level > 0.4:
        content = f"让我们在你现有理解的基础上，探索一个新的角度：\n\n{generate_medium_question(subject, message)}"
        question_type = "角度拓展"
    else:
        content = f"我想确保我们在同一个理解水平上。\n\n{generate_basic_question(subject, message)}"
        question_type = "基础确认"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": zpd_level
    }

def generate_advanced_question(subject: str, message: str) -> str:
    """生成高级问题"""
    concept = extract_concept_from_message(message)
    
    if subject == "数学":
        if "函数" in message:
            return "非常好！现在我想挑战你思考：如果我们把二次函数扩展到三维空间，它会变成什么？你能想象一下它的形状吗？"
        elif "方程" in message:
            return "你理解得不错！那么，如果这个方程有复数解，在实际应用中意味着什么呢？"
        else:
            return f"你对{concept}的理解很深入！现在考虑一个挑战性问题：如何将{concept}与微积分联系起来？"
    elif subject == "物理":
        return f"很好！在微观世界中，{concept}这个原理还适用吗？量子力学是如何改变我们对它的理解的？"
    else:
        return f"优秀！你能将{concept}这个概念与其他学科的知识联系起来吗？比如历史、艺术或生物学？"

def generate_medium_question(subject: str, message: str) -> str:
    """生成中等难度问题"""
    concept = extract_concept_from_message(message)
    
    if subject == "数学":
        if "函数" in message:
            return "很好！那么二次函数在现实生活中有什么应用呢？比如抛物线运动、建筑设计等，你能想到具体例子吗？"
        elif "方程" in message:
            return "不错！现在如果我改变方程中的一个系数，整个解的性质会如何变化？"
        else:
            return f"理解得不错！{concept}在解决实际问题时有什么用处？你能举个生活中的例子吗？"
    elif subject == "物理":
        if "力" in message or "运动" in message:
            return "很好！如果我们改变物体的质量或者力的大小，运动会如何变化？"
        else:
            return f"不错！如果改变{concept}相关的一个条件，结果会如何变化？"
    else:
        return f"很好！你觉得{concept}这个概念的核心特点是什么？它为什么重要？"

def generate_basic_question(subject: str, message: str) -> str:
    """生成基础问题 - 简化版"""
    concept = extract_concept_from_message(message)
    
    if subject == "数学":
        if "函数" in message:
            return "什么是函数？"
        elif "方程" in message:
            return "你知道什么是等式吗？"
        else:
            return f"你了解{concept}吗？"
    elif subject == "物理":
        if "力" in message:
            return "生活中哪里用到了力？"
        elif "运动" in message:
            return "什么让物体动起来？"
        else:
            return f"生活中见过{concept}吗？"
    else:
        return f"能简单解释一下{concept}吗？"

def extract_concept_from_message(message: str) -> str:
    """从消息中提取核心概念"""
    # 简单的关键词提取，实际应用中可以用更复杂的NLP
    keywords = ["函数", "方程", "变量", "导数", "积分", "力", "能量", "速度", "加速度"]
    for keyword in keywords:
        if keyword in message:
            return keyword
    return "这个概念"


def handle_partial_response(message: str, subject: str, level: float, difficulties: List[str]) -> Dict[str, Any]:
    """处理部分正确回答 - 引导发现问题"""
    
    content = "你的想法有一部分是对的！👍\n\n让我们仔细看看你刚才说的话。你提到了[重复学习者的正确部分]，这很好。\n\n但是，你觉得这里是否还缺少了什么？试着再想想..."
    
    if difficulties:
        content += f"\n\n提示：可能和{difficulties[0]}有关。"
    
    return {
        "content": content,
        "question_type": "引导式纠错",
        "zpd_level": "支架式引导"
    }

def handle_incorrect_response(message: str, subject: str, level: float, difficulties: List[str]) -> Dict[str, Any]:
    """处理错误回答 - 苏格拉底式反驳"""
    
    content = "我听懂你的想法了。让我们用一个小实验来检验一下。\n\n如果按照你刚才说的逻辑，那么[构造反例或边界情况]会发生什么？\n\n你觉得这个结果合理吗？"
    
    return {
        "content": content,
        "question_type": "苏格拉底式反驳",
        "zpd_level": "认知冲突引导"
    }


def handle_help_request(message: str, subject: str, level: float) -> Dict[str, Any]:
    """处理求助请求 - 提供支架支持"""
    
    content = "当然可以帮你！但我想用一种特别的方法。\n\n我不会直接告诉你答案，而是给你一些提示，让你自己发现。这样你会理解得更深刻。\n\n第一个提示是：[提供关键性但不直接的提示]"
    
    return {
        "content": content,
        "question_type": "支架式支持",
        "zpd_level": "渐进式引导"
    }


# 辅助分析函数

def detect_subject_advanced(message: str) -> str:
    """高级学科检测"""
    # 这里使用更复杂的算法，包括上下文分析
    subjects = {
        "数学": ["函数", "方程", "几何", "代数", "微积分", "概率", "统计", "数列", "三角", "向量"],
        "物理": ["力", "运动", "能量", "电", "磁", "光", "波", "热", "原子", "重力", "速度", "加速度"],
        "英语": ["grammar", "词汇", "阅读", "写作", "听力", "口语", "语法", "单词", "sentence", "paragraph"],
        "化学": ["元素", "分子", "原子", "反应", "化合物", "有机", "无机", "pH", "酸", "碱", "离子"],
        "生物": ["细胞", "基因", "遗传", "进化", "生态", "器官", "系统", "蛋白质", "DNA", "RNA"],
    }
    
    for subject, keywords in subjects.items():
        if any(keyword in message for keyword in keywords):
            return subject
    return "通用"

def classify_learner_response(message: str) -> str:
    """分类学习者回应类型"""
    message_lower = message.lower()
    
    # 检测"不知道"类型的回应
    if any(phrase in message_lower for phrase in ["不知道", "不清楚", "没有头绪", "不了解", "不会", "i don't know", "no idea"]):
        return "困惑表达"
    elif any(word in message for word in ["什么是", "是什么", "怎么", "为什么", "如何"]):
        return "初次询问"
    elif any(word in message for word in ["对吗", "正确吗", "这样理解"]):
        return "寻求确认"
    elif any(word in message for word in ["不懂", "不明白", "困惑", "confused"]):
        return "困惑表达"
    elif any(word in message for word in ["帮助", "help", "教教我"]):
        return "请求帮助"
    elif len(message) > 50 and any(word in message for word in ["因为", "所以", "认为", "觉得"]):
        return "详细回答"
    else:
        return "一般回应"

def assess_understanding_level(message: str, subject: str, history: List[Dict[str, Any]]) -> float:
    """评估理解水平 (0-1)"""
    level = 0.5  # 基础分数
    
    # 基于回答长度
    if len(message) > 100:
        level += 0.1
    elif len(message) < 20:
        level -= 0.1
        
    # 基于专业词汇使用
    if subject == "数学":
        math_terms = ["函数", "变量", "方程", "解", "定义域", "值域", "导数", "积分"]
        term_count = sum(1 for term in math_terms if term in message)
        level += min(term_count * 0.05, 0.2)
    
    # 基于逻辑表达
    logic_words = ["因为", "所以", "但是", "然而", "首先", "其次", "总结"]
    logic_count = sum(1 for word in logic_words if word in message)
    level += min(logic_count * 0.03, 0.15)
    
    # 基于历史表现
    if len(history) > 3:
        recent_levels = [h.get("analysis", {}).get("understanding_level", 0.5) for h in history[-3:]]
        historical_avg = sum(recent_levels) / len(recent_levels)
        level = level * 0.7 + historical_avg * 0.3  # 加权平均
    
    return min(max(level, 0.1), 0.9)  # 限制在0.1-0.9之间

def identify_difficulties(message: str, subject: str) -> List[str]:
    """识别学习困难点"""
    difficulties = []
    
    # 基于关键词识别
    if "不懂" in message or "不明白" in message:
        difficulties.append("基础概念理解")
    
    if "计算" in message and any(word in message for word in ["错", "不对", "算不出"]):
        difficulties.append("计算能力")
        
    if "记不住" in message or "忘记" in message:
        difficulties.append("记忆保持")
        
    return difficulties

def assess_cognitive_load(message: str, history: List[Dict[str, Any]]) -> str:
    """评估认知负荷"""
    if any(word in message for word in ["太难", "复杂", "confused", "overwhelmed"]):
        return "高负荷"
    elif any(word in message for word in ["简单", "容易", "明白了", "理解了"]):
        return "低负荷"
    else:
        return "适中负荷"

def calculate_assessment_confidence(message: str, history: List[Dict[str, Any]]) -> float:
    """计算评估信心度"""
    confidence = 0.5
    
    # 基于消息长度和详细程度
    if len(message) > 50:
        confidence += 0.2
    if len(message) > 100:
        confidence += 0.1
        
    # 基于历史一致性
    if len(history) >= 3:
        confidence += 0.2
        
    return min(confidence, 0.9)

def calculate_zpd_level(current_level: float) -> str:
    """计算最近发展区水平"""
    target_level = current_level + 0.1  # 略高于当前水平
    
    if target_level < 0.3:
        return "基础巩固"
    elif target_level < 0.6:
        return "概念发展"
    elif target_level < 0.8:
        return "能力提升"
    else:
        return "创新拓展"

def extract_concept_from_message(message: str) -> str:
    """从消息中提取主要概念"""
    # 简化实现，实际可以使用NLP技术
    concepts = ["函数", "方程", "几何", "代数", "物理", "化学", "生物"]
    for concept in concepts:
        if concept in message:
            return concept
    return "这个概念"

def save_conversation_turn(user_id: str, user_message: str, ai_response: str, analysis: Dict[str, Any]):
    """保存对话轮次"""
    if user_id not in conversation_history:
        conversation_history[user_id] = []
    
    conversation_history[user_id].append({
        "user_message": user_message,
        "ai_response": ai_response,
        "analysis": analysis,
        "timestamp": datetime.now().isoformat()
    })

def analyze_question_type(message: str) -> str:
    """分析问题类型"""
    if any(word in message for word in ["是什么", "什么是", "概念", "定义", "原理"]):
        return "concept_explanation"
    elif any(word in message for word in ["怎么做", "如何解", "求解", "计算", "解答"]):
        return "problem_solving"
    elif any(word in message for word in ["怎么学", "学习方法", "学习建议", "学习计划"]):
        return "study_guidance"
    elif any(word in message for word in ["练习", "题目", "习题", "做题"]):
        return "practice_request"
    elif any(word in message for word in ["你好", "hello", "hi", "早上好", "下午好"]):
        return "greeting"
    else:
        return "interactive"

def detect_subject(message: str) -> str:
    """检测学科领域"""
    subjects = {
        "数学": ["数学", "函数", "方程", "几何", "代数", "微积分", "概率", "统计"],
        "物理": ["物理", "力学", "电磁", "光学", "热学", "声学", "运动", "能量"],
        "英语": ["英语", "English", "语法", "词汇", "阅读", "写作", "听力", "口语"],
        "化学": ["化学", "元素", "分子", "原子", "反应", "化合物", "有机", "无机"],
        "生物": ["生物", "细胞", "基因", "遗传", "进化", "生态", "器官", "系统"],
        "历史": ["历史", "朝代", "事件", "人物", "年代", "文化", "政治", "社会"],
        "语文": ["语文", "文学", "古诗", "作文", "阅读理解", "字词", "句子", "段落"]
    }
    
    for subject, keywords in subjects.items():
        if any(keyword in message for keyword in keywords):
            return subject
    return "通用"

def generate_concept_explanation(message: str, subject: str, level: str) -> str:
    """生成概念解释"""
    explanations = {
        "数学": {
            "简单": "让我用简单的方式来解释这个数学概念。我们从基础开始，用日常生活中的例子来理解。",
            "中等": "这是一个重要的数学概念，让我详细为您解释其定义、性质和应用场景。",
            "困难": "这是一个较为抽象的数学概念，我将从理论基础出发，结合实际应用来深入分析。"
        },
        "物理": {
            "简单": "物理现象就在我们身边！让我用生活中常见的例子来解释这个概念。",
            "中等": "这个物理概念涉及一些重要的原理，我会通过实验和公式来帮您理解。",
            "困难": "这是物理学中的核心概念，需要我们从基本原理出发，运用数学工具来深入理解。"
        }
    }
    
    base_response = explanations.get(subject, explanations["数学"]).get(level, explanations["数学"]["中等"])
    return f"{base_response}\n\n关于您问的「{message}」，我建议我们采用以下步骤来学习：\n\n1. 首先理解基本定义和核心要点\n2. 通过具体例子加深理解\n3. 练习相关题目巩固知识\n\n您希望从哪个方面开始深入了解呢？"

def generate_problem_solution(message: str, subject: str, level: str) -> str:
    """生成问题解答"""
    return f"很好的问题！这是一个{subject}的{level}水平问题。让我为您提供解题思路：\n\n📝 **解题步骤：**\n\n1. **理解题意**：首先我们需要识别问题的关键信息\n2. **选择方法**：根据问题类型选择合适的解题方法\n3. **逐步求解**：按照步骤逐一解决\n4. **检验答案**：确保答案的合理性\n\n您可以先尝试按照这个思路来解决，如果遇到困难，我会具体指导每一步。请告诉我您在哪一步遇到了困难？"

def generate_study_guidance(message: str, subject: str, level: str) -> str:
    """生成学习指导"""
    guidance = {
        "数学": "数学学习需要循序渐进，建议：\n• 每天练习基础运算\n• 理解概念后再做题\n• 建立错题集，定期复习",
        "物理": "物理学习重在理解：\n• 多观察生活中的物理现象\n• 理解公式的物理意义\n• 通过实验验证理论",
        "英语": "英语学习要四技并进：\n• 每日词汇积累\n• 多听多读培养语感\n• 勇于开口练习表达",
    }
    
    subject_guidance = guidance.get(subject, "建议制定个性化学习计划，循序渐进地提升能力")
    
    return f"关于{subject}学习，根据您的{level}水平，我建议：\n\n{subject_guidance}\n\n🎯 **个性化学习计划：**\n- 每周学习3-4次，每次45分钟\n- 理论学习与实践练习相结合\n- 定期自我测试和复习\n\n您希望我为您制定更详细的学习计划吗？"

def generate_practice_problems(message: str, subject: str, level: str) -> str:
    """生成练习题目"""
    return f"很好！练习是学习{subject}的重要环节。根据您的{level}水平，我为您准备了以下练习：\n\n📚 **练习建议：**\n\n**基础练习：**\n- 先做基础题型，确保概念理解正确\n- 每天10-15题，保持手感\n\n**进阶练习：**\n- 综合应用题，锻炼思维能力\n- 限时练习，提高解题速度\n\n**复习巩固：**\n- 错题重做，避免重复错误\n- 定期测试，检验学习效果\n\n您想从哪种类型的练习开始？我可以为您提供具体的题目。"

def generate_greeting_response(subject: str) -> str:
    """生成问候响应"""
    greetings = [
        f"您好！我是北冥智学的AI学习导师，很高兴为您服务！✨",
        f"欢迎来到智能学习助手！我在这里随时准备帮助您学习成长 🌟", 
        f"您好！我是您的专属AI导师，让我们一起开启学习之旅吧！📚"
    ]
    
    import random
    greeting = random.choice(greetings)
    
    return f"{greeting}\n\n🎓 **我的能力：**\n• 个性化概念讲解\n• 逐步解题指导\n• 学习方法建议\n• 练习题目推荐\n\n📖 **擅长学科：**\n数学、物理、英语、化学、生物等各个学科\n\n请告诉我您想学习什么内容，我会根据您的水平提供最合适的帮助！"

def generate_interactive_response(message: str, subject: str, level: str) -> str:
    """生成互动响应"""
    return f"我理解您关于「{message}」的问题。作为AI学习导师，让我为您提供专业的指导：\n\n🤔 **问题分析：**\n这个问题涉及{subject}领域，适合{level}水平的学习者。\n\n💡 **学习建议：**\n1. 我们可以从基础概念开始理解\n2. 通过实例和练习加深印象\n3. 逐步提升到更高层次的应用\n\n🎯 **下一步行动：**\n您希望我为您详细解释概念，提供练习题目，还是制定学习计划？\n\n请告诉我您的具体需求，我会提供最适合您的个性化指导！"

# 根路径 - 欢迎页面
@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>北冥智学 - 演示服务器</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            .header { text-align: center; color: #2c3e50; }
            .status { color: #27ae60; font-weight: bold; }
            .api-link { display: inline-block; margin: 10px; padding: 10px 20px; background: #3498db; color: white; text-decoration: none; border-radius: 5px; }
            .feature { margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🚀 北冥智学演示服务器</h1>
            <h2>AI驱动的K12个性化学习平台</h2>
            <p class="status">✅ 服务器运行正常</p>
        </div>
        
        <div class="feature">
            <h3>📖 API文档</h3>
            <a href="/docs" class="api-link">Swagger UI</a>
            <a href="/redoc" class="api-link">ReDoc</a>
        </div>
        
        <div class="feature">
            <h3>🔍 快速测试</h3>
            <a href="/health" class="api-link">健康检查</a>
            <a href="/api/v1/system/info" class="api-link">系统信息</a>
            <a href="/api/v1/stats" class="api-link">运行统计</a>
        </div>
        
        <div class="feature">
            <h3>🤖 核心功能</h3>
            <ul>
                <li>AI对话式学习助手</li>
                <li>个性化课程推荐</li>
                <li>学习进度跟踪</li>
                <li>教师班级管理</li>
                <li>多角色用户系统</li>
            </ul>
        </div>
        
        <div class="feature">
            <h3>🎯 演示模式</h3>
            <p>当前为演示模式，无需数据库连接，所有功能可立即测试。</p>
            <p>支持的AI提供商：通义千问、DeepSeek</p>
        </div>
    </body>
    </html>
    """

# Favicon - 简单返回204 No Content
@app.get("/favicon.ico")
@app.head("/favicon.ico")
async def favicon():
    return Response(status_code=204)

# 健康检查
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "北冥智学演示服务器",
        "version": "1.0.0-demo",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "AI对话演示",
            "推荐系统演示", 
            "用户管理演示",
            "教师功能演示"
        ]
    }

# 用户注册演示
@app.post("/api/v1/auth/register")
async def register_demo(user_data: Dict[str, Any]):
    user_id = str(uuid4())
    profile_data = user_data.get("profile", {})
    
    user = {
        "id": user_id,
        "username": user_data.get("username", "demo_user"),
        "email": user_data.get("email", "demo@beiming.ai"),
        "role": user_data.get("role", "student"),
        "profile": {
            "first_name": profile_data.get("first_name", "演示"),
            "last_name": profile_data.get("last_name", "用户"),
            "avatar_url": None,  # 演示模式下没有头像
            "date_of_birth": profile_data.get("date_of_birth"),
            "grade_level": profile_data.get("grade_level"),
            "school_id": profile_data.get("school_id"),
            "language_preference": profile_data.get("language_preference", "zh")
        },
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    demo_users[user_id] = user
    
    # 返回与登录相同的格式，包含token和用户信息
    return {
        "access_token": f"demo_token_{uuid4()}",
        "token_type": "bearer",
        "user": user
    }

# 用户登录演示
@app.post("/api/v1/auth/login")
async def login_demo(credentials: Dict[str, str]):
    email = credentials.get("email", "")
    
    # 根据邮箱确定用户角色和信息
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
                "date_of_birth": "2005-06-15",
                "grade_level": "高二",
                "school_id": "demo-school-001",
                "language_preference": "zh"
            }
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
                "date_of_birth": "1985-03-22",
                "grade_level": None,
                "school_id": "demo-school-001",
                "language_preference": "zh"
            }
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
                "date_of_birth": "1978-11-10",
                "grade_level": None,
                "school_id": None,
                "language_preference": "zh"
            }
        }
    }
    
    user_info = demo_users.get(email, demo_users["student@bmi.demo"])  # 默认学生
    user_info["created_at"] = datetime.now().isoformat()
    user_info["updated_at"] = datetime.now().isoformat()
    
    # 生成令牌并存储会话
    token = f"demo_token_{uuid4()}"
    active_sessions[token] = user_info
    
    return {
        "access_token": token,
        "token_type": "bearer", 
        "user": user_info
    }

# 用户登出演示
@app.post("/api/v1/auth/logout")
async def logout_demo(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    return {"message": "Successfully logged out"}

# 获取用户信息演示
@app.get("/api/v1/auth/me")
async def get_user_me_demo(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 从授权头中提取令牌
    if authorization.startswith("Bearer "):
        token = authorization[7:]
    else:
        token = authorization
    
    # 从会话中获取用户信息
    user_info = active_sessions.get(token)
    if not user_info:
        raise HTTPException(status_code=401, detail="无效的令牌")
    
    return user_info

# 刷新令牌演示
@app.post("/api/v1/auth/refresh")
async def refresh_token_demo(refresh_data: Dict[str, str]):
    return {
        "access_token": f"new_demo_token_{uuid4()}",
        "refresh_token": f"new_refresh_token_{uuid4()}"
    }

# 修改密码演示
@app.post("/api/v1/auth/change-password")
async def change_password_demo(password_data: Dict[str, str], authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    return {"message": "Password changed successfully"}

# 忘记密码演示
@app.post("/api/v1/auth/forgot-password") 
async def forgot_password_demo(email_data: Dict[str, str]):
    return {"message": "Password reset email sent"}

# 重置密码演示
@app.post("/api/v1/auth/reset-password")
async def reset_password_demo(reset_data: Dict[str, str]):
    return {"message": "Password reset successfully"}

# 更新用户资料演示
@app.put("/api/v1/auth/profile")
async def update_profile_demo(profile_data: Dict[str, Any], authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    return {
        "id": "demo_user_123",
        "username": "demo_user", 
        "email": "demo@beiming.ai",
        "real_name": profile_data.get("real_name", "演示用户"),
        "profile": {
            "first_name": profile_data.get("first_name", "演示"),
            "last_name": profile_data.get("last_name", "用户"),
            "avatar": profile_data.get("avatar", "/avatars/demo.png")
        }
    }

# 获取学习者档案API
@app.get("/api/v1/agents/profile")
async def get_learner_profile(authorization: str = Header(None)):
    """获取学习者的个性化档案和学习轨迹"""
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token)
    if not user_info:
        raise HTTPException(status_code=401, detail="无效的令牌")
    
    user_id = user_info.get("id", "unknown")
    profile = learner_profiles.get(user_id, {})
    history = conversation_history.get(user_id, [])
    
    return {
        "user_id": user_id,
        "profile": profile,
        "recent_conversations": history[-5:],  # 最近5次对话
        "total_interactions": len(history),
        "assessment_summary": {
            "current_level": profile.get("current_level", "评估中"),
            "subjects_assessed": list(profile.get("subjects", {}).keys()),
            "learning_style": profile.get("learning_style", "未知"),
            "main_strengths": profile.get("strengths", [])[:3],
            "areas_for_improvement": profile.get("difficulties", [])[:3]
        }
    }

# 学习进展可视化API
@app.get("/api/v1/learning/progress/{user_id}")
async def get_learning_progress(user_id: str, authorization: str = Header(None)):
    """获取学习进展可视化数据"""
    
    # 简单的认证检查
    if not authorization or "Bearer" not in authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    if user_id not in learner_profiles:
        return {"error": "学习档案不存在", "progress_data": None}
    
    profile = learner_profiles[user_id]
    
    # 生成学习进展数据
    progress_data = generate_learning_progress_visualization(user_id, profile)
    
    return {
        "user_id": user_id,
        "progress_data": progress_data,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/learning/knowledge-map/{user_id}")
async def get_knowledge_map(user_id: str, authorization: str = Header(None)):
    """获取知识图谱数据"""
    
    # 简单的认证检查
    if not authorization or "Bearer" not in authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    if user_id not in learner_profiles:
        return {"error": "学习档案不存在", "knowledge_map": None}
    
    profile = learner_profiles[user_id]
    knowledge_map = generate_knowledge_map(user_id, profile)
    
    return {
        "user_id": user_id,
        "knowledge_map": knowledge_map,
        "timestamp": datetime.now().isoformat()
    }

def generate_learning_progress_visualization(user_id: str, profile: Dict[str, Any]) -> Dict[str, Any]:
    """生成学习进展可视化数据"""
    
    # 学科掌握度雷达图数据
    subjects_radar = []
    for subject, data in profile["subjects"].items():
        subjects_radar.append({
            "subject": subject,
            "level": data["level"],
            "max_level": 1.0,
            "sessions_count": data.get("sessions_count", 0)
        })
    
    # 学习进度时间线
    timeline_data = []
    history = conversation_history.get(user_id, [])
    
    # 按日期分组对话数据
    from collections import defaultdict
    daily_progress = defaultdict(list)
    
    for conversation in history[-20:]:  # 最近20次对话
        date_str = conversation["timestamp"][:10]  # YYYY-MM-DD
        daily_progress[date_str].append({
            "subject": conversation.get("subject", "通用"),
            "understanding_level": conversation.get("understanding_level", 0.5),
            "question_type": conversation.get("question_type", "一般询问")
        })
    
    # 生成时间线数据
    for date, conversations in daily_progress.items():
        avg_level = sum(c["understanding_level"] for c in conversations) / len(conversations)
        timeline_data.append({
            "date": date,
            "average_level": avg_level,
            "session_count": len(conversations),
            "main_subjects": list(set(c["subject"] for c in conversations))
        })
    
    timeline_data.sort(key=lambda x: x["date"])
    
    # 技能树数据
    skill_tree = generate_skill_tree_data(profile)
    
    # 学习统计
    stats = {
        "total_conversations": len(history),
        "current_level": profile["current_level"],
        "improvement_rate": calculate_improvement_rate(history),
        "strong_subjects": profile["strengths"][:3],
        "areas_for_improvement": profile["learning_difficulties"][:3],
        "learning_streak": calculate_learning_streak(daily_progress),
        "favorite_topics": get_favorite_topics(history)
    }
    
    return {
        "subjects_radar": subjects_radar,
        "timeline": timeline_data,
        "skill_tree": skill_tree,
        "statistics": stats
    }

def generate_skill_tree_data(profile: Dict[str, Any]) -> Dict[str, Any]:
    """生成技能树数据"""
    
    # 数学技能树示例
    math_skills = {
        "name": "数学",
        "level": profile["subjects"].get("数学", {}).get("level", 0),
        "children": [
            {
                "name": "基础概念",
                "level": 0.8,
                "unlocked": True,
                "skills": ["变量", "常数", "表达式", "等式"]
            },
            {
                "name": "函数",
                "level": profile["subjects"].get("数学", {}).get("level", 0),
                "unlocked": profile["subjects"].get("数学", {}).get("level", 0) > 0.3,
                "skills": ["一次函数", "二次函数", "反比例函数"]
            },
            {
                "name": "几何",
                "level": 0.4,
                "unlocked": profile["subjects"].get("数学", {}).get("level", 0) > 0.5,
                "skills": ["点线面", "三角形", "四边形", "圆"]
            },
            {
                "name": "微积分",
                "level": 0.1,
                "unlocked": profile["subjects"].get("数学", {}).get("level", 0) > 0.8,
                "skills": ["导数", "积分", "极限"]
            }
        ]
    }
    
    return {
        "subjects": [math_skills],  # 可扩展更多学科
        "overall_progress": profile["current_level"]
    }

def generate_knowledge_map(user_id: str, profile: Dict[str, Any]) -> Dict[str, Any]:
    """生成知识图谱数据"""
    
    # 构建知识节点
    nodes = []
    edges = []
    
    # 核心概念节点
    concepts = [
        {"id": "variable", "name": "变量", "level": 0.8, "category": "基础"},
        {"id": "function", "name": "函数", "level": profile["subjects"].get("数学", {}).get("level", 0), "category": "核心"},
        {"id": "quadratic", "name": "二次函数", "level": 0.6, "category": "应用"},
        {"id": "parabola", "name": "抛物线", "level": 0.5, "category": "图像"},
        {"id": "vertex", "name": "顶点", "level": 0.4, "category": "性质"},
        {"id": "axis", "name": "对称轴", "level": 0.3, "category": "性质"}
    ]
    
    for concept in concepts:
        nodes.append({
            "id": concept["id"],
            "name": concept["name"],
            "value": concept["level"] * 100,
            "category": concept["category"],
            "symbolSize": 20 + concept["level"] * 30,
            "itemStyle": {
                "color": get_level_color(concept["level"])
            }
        })
    
    # 知识关联边
    relationships = [
        ("variable", "function", "基础关系"),
        ("function", "quadratic", "特例关系"),
        ("quadratic", "parabola", "图像关系"),
        ("quadratic", "vertex", "性质关系"),
        ("quadratic", "axis", "性质关系"),
        ("parabola", "vertex", "几何关系"),
        ("parabola", "axis", "几何关系")
    ]
    
    for source, target, relation in relationships:
        edges.append({
            "source": source,
            "target": target,
            "name": relation,
            "lineStyle": {
                "width": 2,
                "color": "#4299e1"
            }
        })
    
    return {
        "nodes": nodes,
        "edges": edges,
        "categories": ["基础", "核心", "应用", "图像", "性质"]
    }

def get_level_color(level: float) -> str:
    """根据掌握程度返回颜色"""
    if level >= 0.8:
        return "#48bb78"  # 绿色 - 精通
    elif level >= 0.6:
        return "#4299e1"  # 蓝色 - 良好
    elif level >= 0.4:
        return "#ed8936"  # 橙色 - 一般
    else:
        return "#e53e3e"  # 红色 - 需要提升

def calculate_improvement_rate(history: List[Dict[str, Any]]) -> float:
    """计算学习改进速度"""
    if len(history) < 2:
        return 0.0
    
    recent = history[-5:] if len(history) >= 5 else history
    if len(recent) < 2:
        return 0.0
    
    first_avg = sum(h.get("understanding_level", 0.5) for h in recent[:2]) / 2
    last_avg = sum(h.get("understanding_level", 0.5) for h in recent[-2:]) / 2
    
    return last_avg - first_avg

def calculate_learning_streak(daily_progress: Dict[str, List]) -> int:
    """计算连续学习天数"""
    if not daily_progress:
        return 0
    
    dates = sorted(daily_progress.keys(), reverse=True)
    streak = 0
    
    from datetime import datetime, timedelta
    current_date = datetime.now().date()
    
    for date_str in dates:
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            days_diff = (current_date - date_obj).days
            
            if days_diff == streak:
                streak += 1
            else:
                break
        except:
            break
    
    return streak

def get_favorite_topics(history: List[Dict[str, Any]]) -> List[str]:
    """获取最喜欢的学习主题"""
    from collections import Counter
    topics = [h.get("subject", "通用") for h in history]
    return [topic for topic, count in Counter(topics).most_common(3)]

# AI对话演示
@app.post("/api/v1/agents/chat", response_model=ChatResponse)
async def chat_demo(chat_request: ChatRequest):
    """优化的混合AI聊天API - 简洁回复，保持上下文"""
    
    # 准备上下文信息
    context = {
        "user_id": "demo_user",
        "user_level": "中等"
    }
    
    # 优先使用混合智能AI（带优化的提示词规范）
    if HYBRID_AI_AVAILABLE and hybrid_tutor:
        ai_response = await get_optimized_hybrid_ai_response(chat_request.message, context)
    else:
        ai_response = get_socratic_ai_response(chat_request.message, context)
    
    # 保存对话历史
    message_id = ai_response["message_id"]
    demo_messages[message_id] = {
        "message": chat_request.message,
        "response": ai_response["content"],
        "timestamp": datetime.now().isoformat()
    }
    
    return ChatResponse(**ai_response)

async def get_optimized_hybrid_ai_response(message: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """优化的混合AI响应 - 简洁、单一意图、保持上下文"""
    
    user_id = context.get("user_id", "demo_user")
    
    # 获取对话历史以保持上下文
    history = get_conversation_history(user_id)
    
    # 构建优化的提示词
    optimized_prompt = f"""你是北冥导师，一位专业的K12教育AI导师。

重要规范：
1. 回复必须简洁，不超过2-3句话
2. 每次只聚焦一个教学意图  
3. 绝不重复建议用户"画图"或类似的活动
4. 基于对话历史提供连贯的指导
5. 使用苏格拉底式教学法，通过问题引导思考

对话历史:
{format_conversation_history(history)}

当前问题: {message}

请基于历史对话，给出简洁、有针对性的回复。"""

    try:
        if hybrid_tutor:
            response = await hybrid_tutor.get_response(
                message=optimized_prompt,
                context=context
            )
            
            # 确保回复简洁
            content = response.get("content", "让我们一起探索这个问题！")
            if len(content) > 150:  # 如果回复太长，截取主要部分
                sentences = content.split('。')
                content = '。'.join(sentences[:2]) + '。'
            
            return {
                "content": content,
                "message_id": response.get("message_id", str(uuid4())),
                "provider": "北冥智学优化导师",
                "tokens_used": response.get("tokens_used", 50),
                "response_time": response.get("response_time", 1.0),
                "metadata": {
                    "teaching_method": "optimized_hybrid_ai",
                    "context_aware": True,
                    "concise_mode": True
                }
            }
    except Exception as e:
        logger.error(f"优化混合AI响应失败: {e}")
    
    # 备用苏格拉底式响应
    return get_socratic_ai_response(message, context)

def format_conversation_history(history: List[Dict[str, Any]]) -> str:
    """格式化对话历史以提供上下文"""
    if not history:
        return "初次对话"
    
    recent_history = history[-3:]  # 只使用最近3轮对话
    formatted = []
    
    for turn in recent_history:
        user_msg = turn.get("user_message", "")
        ai_msg = turn.get("ai_response", "")
        if user_msg and ai_msg:
            formatted.append(f"学生: {user_msg[:50]}...")
            formatted.append(f"导师: {ai_msg[:50]}...")
    
    return "\n".join(formatted) if formatted else "初次对话"

@app.post("/api/v1/agents/hybrid-chat", response_model=ChatResponse)
async def hybrid_chat_demo(chat_request: ChatRequest, authorization: str = Header(None)):
    """混合智能AI导师专用端点（基于Khanmigo等最佳实践）"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    if not HYBRID_AI_AVAILABLE or not hybrid_tutor:
        raise HTTPException(status_code=503, detail="混合智能AI导师服务不可用")
    
    # 获取用户信息用于个性化
    token = authorization.replace("Bearer ", "")
    user_info = active_sessions.get(token, {})
    user_level = user_info.get("profile", {}).get("grade_level", "中等")
    
    # 准备上下文信息
    context = {
        "subject": chat_request.message,  # 从消息中推断学科
        "user_level": user_level,
        "user_id": user_info.get("id", f"demo_user_{token[:8]}")
    }
    
    try:
        # 使用混合智能AI导师
        ai_response = await get_hybrid_ai_response(chat_request.message, context)
        
        # 保存对话历史
        message_id = ai_response["message_id"]
        demo_messages[message_id] = {
            "message": chat_request.message,
            "response": ai_response["content"],
            "method": "hybrid_ai",
            "metadata": ai_response.get("metadata", {}),
            "timestamp": datetime.now().isoformat()
        }
        
        return ChatResponse(**ai_response)
        
    except Exception as e:
        print(f"混合AI导师端点错误: {e}")
        raise HTTPException(status_code=500, detail=f"AI导师响应生成失败: {str(e)}")

@app.get("/api/v1/agents/capabilities")
async def get_ai_capabilities():
    """获取AI导师能力信息"""
    return {
        "hybrid_ai_available": HYBRID_AI_AVAILABLE,
        "features": {
            "socratic_dialogue": True,
            "emotion_detection": HYBRID_AI_AVAILABLE,
            "personalized_learning": True,
            "knowledge_base_enhanced": HYBRID_AI_AVAILABLE,
            "multi_modal_support": False,
            "real_time_adaptation": HYBRID_AI_AVAILABLE
        },
        "supported_subjects": ["数学", "物理", "化学", "生物", "英语", "语文"],
        "learning_styles": ["visual", "auditory", "kinesthetic"],
        "emotional_states": ["confident", "confused", "frustrated", "neutral", "seeking_help"],
        "current_provider": hybrid_tutor.llm_provider.name if hybrid_tutor else "NONE",
        "available_providers": [provider.name for provider in LLMProvider] if HYBRID_AI_AVAILABLE else []
    }

@app.post("/api/v1/agents/switch-model")
async def switch_ai_model(model_config: Dict[str, str], authorization: str = Header(None)):
    """切换AI大模型提供商"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    if not HYBRID_AI_AVAILABLE:
        raise HTTPException(status_code=503, detail="混合智能AI导师服务不可用")
    
    global hybrid_tutor
    
    provider_name = model_config.get("provider", "MOCK").upper()
    
    try:
        provider = LLMProvider[provider_name]
        hybrid_tutor = HybridAITutor(provider)
        
        return {
            "success": True,
            "message": f"成功切换到 {provider.name} ({provider.value})",
            "current_provider": provider.name,
            "requires_api_key": provider != LLMProvider.MOCK
        }
    except KeyError:
        available = [p.name for p in LLMProvider]
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的模型提供商: {provider_name}。可用选项: {available}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"切换模型失败: {str(e)}")

# 创建AI会话演示
@app.post("/api/v1/agents/sessions")
async def create_session_demo(session_data: Dict[str, Any], authorization: str = Header(None)):
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    session_id = str(uuid4())
    session = {
        "session_id": session_id,
        "title": session_data.get("title", "AI学习会话"),
        "context": session_data.get("context", {}),
        "created_at": datetime.now().isoformat(),
        "user_id": "demo_user"
    }
    demo_sessions[session_id] = session
    
    return session

# 聊天历史演示
@app.get("/api/v1/agents/history")
async def get_chat_history_demo(session_id: str = None, limit: int = 50, authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 模拟聊天历史数据
    history = [
        {
            "id": f"msg_{i}",
            "sender": "student" if i % 2 == 0 else "ai_tutor",
            "content": f"这是第{i+1}条消息内容。" if i % 2 == 0 else f"这是AI的第{i//2+1}个回复。",
            "timestamp": datetime.now().isoformat(),
            "type": "text"
        }
        for i in range(min(limit, 10))
    ]
    
    return history

# 推荐系统演示 - 统一路径
@app.get("/api/v1/recommendations")
async def get_recommendations_demo(type: str = "courses", limit: int = 5, authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    recommendations = [
        {
            "item_id": f"{type}-{i+1}",
            "title": f"推荐{type} {i+1}: {course_name}",
            "type": type,
            "score": round(0.9 - i*0.05, 2),
            "reasons": ["基于您的学习历史", "符合您的兴趣偏好", "难度适中"]
        }
        for i, course_name in enumerate([
            "高中数学进阶", "物理力学基础", "英语语法精讲",
            "化学实验入门", "生物细胞结构"
        ][:limit])
    ]
    
    return recommendations

# 推荐系统演示 - 保持向后兼容
@app.get("/api/v1/recommendations/courses")
async def get_recommendations_demo(limit: int = 10, authorization: str = Header(None)):
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    # 模拟推荐结果
    recommendations = [
        {
            "item_id": f"course-{i+1}",
            "title": f"推荐课程 {i+1}: {course_name}",
            "type": "course",
            "score": round(0.9 - i*0.05, 2),
            "reasons": ["基于您的学习历史", "符合您的兴趣偏好", "难度适中"]
        }
        for i, course_name in enumerate([
            "高中数学进阶", "物理力学基础", "英语语法精讲",
            "化学实验入门", "生物细胞结构", "历史文化常识",
            "地理气候知识", "编程算法入门", "艺术审美培养",
            "体育健康指导"
        ][:limit])
    ]
    
    return recommendations

# 学习进度演示（演示模式无需认证）
@app.get("/api/v1/learning/dashboard")
async def get_dashboard_demo():
    
    return {
        "quick_stats": {
            "total_sessions": 25,
            "average_mastery": 75,
            "learning_streak": 8,
            "active_subjects": 4
        },
        "learning_stats": {
            "total_sessions": 25,
            "total_study_time": 45000,  # 12.5小时
            "average_session_duration": 1800,  # 30分钟
            "completion_rate": 0.82,
            "subjects_studied": ["数学", "物理", "英语", "化学"],
            "ai_interactions": 156
        },
        "recent_sessions": [
            {
                "session_id": f"session-{i}",
                "course_title": f"学习会话 {i}",
                "started_at": datetime.now().isoformat(),
                "duration": 1800 + i*300,
                "completion_rate": 0.8 + i*0.05
            }
            for i in range(1, 6)
        ],
        "active_goals": [
            {
                "goal_id": "goal-1",
                "title": "掌握二次函数",
                "progress": 0.75,
                "target_date": "2025-10-01",
                "subject": "数学"
            },
            {
                "goal_id": "goal-2",
                "title": "提高英语口语",
                "progress": 0.45,
                "target_date": "2025-11-01",
                "subject": "英语"
            }
        ],
        "achievements": [
            {
                "title": "学习达人",
                "description": "连续学习7天",
                "earned_at": datetime.now().isoformat(),
                "icon": "🏆"
            },
            {
                "title": "AI互动专家",
                "description": "与AI对话超过100次",
                "earned_at": datetime.now().isoformat(),
                "icon": "🤖"
            }
        ]
    }

# 教师班级管理演示
@app.get("/api/v1/teacher/classes")
async def get_classes_demo(authorization: str = Header(None)):
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    return [
        {
            "class_id": f"class-{i}",
            "class_name": f"高一{chr(65+i)}班",
            "subject": "数学",
            "student_count": 30 - i*2,
            "created_at": datetime.now().isoformat(),
            "status": "active"
        }
        for i in range(3)
    ]

# 作业管理演示  
@app.get("/api/v1/teacher/assignments")
async def get_assignments_demo(authorization: str = Header(None)):
    
    if not authorization:
        raise HTTPException(status_code=401, detail="需要认证")
    
    return [
        {
            "assignment_id": f"assign-{i}",
            "title": f"数学作业 {i+1}",
            "class_name": "高一A班",
            "due_date": "2025-09-20T23:59:59",
            "total_points": 100,
            "submitted_count": 25 + i,
            "status": "published"
        }
        for i in range(5)
    ]

# 系统信息
@app.get("/api/v1/system/info")
async def system_info():
    return {
        "system_name": "北冥智学",
        "version": "1.0.0-demo",
        "description": "AI驱动的K12个性化学习平台",
        "features": {
            "ai_chat": "AI对话式学习助手",
            "personalization": "个性化推荐系统",
            "progress_tracking": "学习进度跟踪",
            "teacher_tools": "教师管理工具",
            "multi_role": "学生教师多角色支持"
        },
        "ai_providers": ["通义千问", "DeepSeek"],
        "demo_mode": True,
        "database_required": False,
        "startup_time": datetime.now().isoformat()
    }

# 概念提取API（为知识节点网络提供支持）
@app.post("/api/v1/agents/extract-concepts")
async def extract_concepts(request: Dict[str, Any]):
    """从对话中提取知识概念，用于知识节点网络（演示模式无认证）"""
    
    message = request.get("message", "")
    if not message:
        return {"concepts": [], "subject": "通用"}
    
    # 检测学科
    subject = detect_subject_advanced(message)
    
    # 提取概念
    concepts = []
    
    # 数学概念
    math_concepts = {
        "函数": {"type": "concept", "difficulty": 0.6},
        "二次函数": {"type": "concept", "difficulty": 0.7},
        "方程": {"type": "concept", "difficulty": 0.5},
        "变量": {"type": "concept", "difficulty": 0.3},
        "抛物线": {"type": "theorem", "difficulty": 0.8},
        "圆": {"type": "concept", "difficulty": 0.4},
        "圆周率": {"type": "concept", "difficulty": 0.6},
        "π": {"type": "constant", "difficulty": 0.6},
        "pi": {"type": "constant", "difficulty": 0.6},
        "周长": {"type": "skill", "difficulty": 0.5},
        "面积": {"type": "skill", "difficulty": 0.5}
    }
    
    for concept, info in math_concepts.items():
        if concept in message:
            concepts.append({
                "name": concept,
                "subject": "数学", 
                "type": info["type"],
                "masteryLevel": "learning",
                "masteryPercentage": int(info["difficulty"] * 100),
                "confidenceLevel": 3
            })
    
    return {
        "concepts": concepts,
        "subject": subject,
        "message": "概念提取成功"
    }

# 学习进度API（用于进度页面）
@app.get("/api/v1/learning/progress/{user_id}")
async def get_user_learning_progress(user_id: str, authorization: str = Header(None)):
    """获取用户学习进度"""
    
    # 返回示例数据
    return {
        "user_id": user_id,
        "progress_data": {
            "subjects_radar": [
                {"subject": "数学", "level": 0.75, "max_level": 1.0, "sessions_count": 12},
                {"subject": "物理", "level": 0.60, "max_level": 1.0, "sessions_count": 8},
                {"subject": "化学", "level": 0.45, "max_level": 1.0, "sessions_count": 5}
            ],
            "timeline": [
                {"date": "2024-09-10", "average_level": 0.6, "session_count": 3, "main_subjects": ["数学"]},
                {"date": "2024-09-11", "average_level": 0.65, "session_count": 2, "main_subjects": ["物理"]},
                {"date": "2024-09-12", "average_level": 0.7, "session_count": 4, "main_subjects": ["数学", "化学"]}
            ],
            "statistics": {
                "total_conversations": 25,
                "current_level": 0.67,
                "improvement_rate": 0.05,
                "learning_streak": 3,
                "favorite_topics": ["数学", "物理"]
            }
        }
    }

# 知识图谱API
@app.get("/api/v1/learning/knowledge-map/{user_id}")  
async def get_user_knowledge_map(user_id: str, authorization: str = Header(None)):
    """获取用户知识图谱"""
    
    return {
        "user_id": user_id,
        "knowledge_map": {
            "nodes": [
                {"id": "function", "name": "函数", "value": 75, "category": "核心", "symbolSize": 35},
                {"id": "variable", "name": "变量", "value": 80, "category": "基础", "symbolSize": 40},
                {"id": "quadratic", "name": "二次函数", "value": 60, "category": "应用", "symbolSize": 30}
            ],
            "edges": [
                {"source": "variable", "target": "function", "name": "基础关系"},
                {"source": "function", "target": "quadratic", "name": "特例关系"}
            ],
            "categories": ["基础", "核心", "应用"]
        }
    }

# 获取API统计
@app.get("/api/v1/stats")
async def api_stats():
    return {
        "demo_users_created": len(demo_users),
        "demo_sessions_created": len(demo_sessions),
        "demo_messages_sent": len(demo_messages),
        "uptime": "运行中",
        "status": "健康"
    }

# TTS语音合成端点 (内置支持)
@app.post("/api/v1/agents/text-to-speech")
async def text_to_speech_endpoint(request: dict):
    """文本转语音端点 (内置版本)"""
    try:
        text = request.get("text", "")
        voice_id = request.get("voice_id")
        
        if not text:
            raise HTTPException(status_code=400, detail="文本内容不能为空")
        
        # 尝试使用TTS服务
        if TTS_AVAILABLE:
            from services import convert_text_to_speech
            result = await convert_text_to_speech(text, voice_id)
            return result
        else:
            # 返回模拟语音数据
            return {
                "success": False,
                "message": "TTS服务暂时不可用",
                "audio_data": None,
                "voice_id": voice_id or "default",
                "text": text,
                "duration": len(text) * 0.1,
                "provider": "内置模拟TTS"
            }
    
    except Exception as e:
        print(f"TTS错误: {e}")
        raise HTTPException(status_code=500, detail=f"语音合成失败: {e}")

# 语音对话端点
@app.post("/api/v1/agents/chat-with-voice") 
async def chat_with_voice_endpoint(chat_request: dict):
    """带语音回复的对话端点"""
    try:
        message = chat_request.get("message", "")
        session_id = chat_request.get("session_id", "demo_user")
        voice_id = chat_request.get("voice_id")
        
        if not message:
            raise HTTPException(status_code=400, detail="消息内容不能为空")
        
        # 获取AI回复
        context = {"user_id": session_id}
        
        if TUTOR_AVAILABLE:
            if HYBRID_AI_AVAILABLE and hybrid_tutor:
                ai_response = await get_hybrid_ai_response(message, context)
            else:
                ai_response = get_socratic_ai_response(message, context)
        else:
            ai_response = {
                "content": f"关于「{message}」，让我们一起思考一下。您觉得这个问题的关键是什么？",
                "message_id": str(uuid4()),
                "provider": "北冥智学导师",
                "tokens_used": len(message) + 30,
                "response_time": 1.2
            }
        
        # 生成语音
        voice_result = {"success": False}
        if TTS_AVAILABLE:
            try:
                from services import convert_text_to_speech
                voice_result = await convert_text_to_speech(ai_response["content"], voice_id)
            except Exception as voice_error:
                print(f"语音生成错误: {voice_error}")
                voice_result = {"success": False, "error": str(voice_error)}
        
        # 返回组合结果
        return {
            **ai_response,
            "voice": voice_result,
            "voice_enabled": TTS_AVAILABLE
        }
        
    except Exception as e:
        print(f"语音对话错误: {e}")
        raise HTTPException(status_code=500, detail=f"语音对话失败: {e}")


if __name__ == "__main__":
    print("🚀 启动北冥智学演示服务器...")
    print("🌐 访问地址: http://localhost:8001")
    print("📖 API文档: http://localhost:8001/docs")
    print("🔧 演示模式: 不需要数据库连接")
    
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)