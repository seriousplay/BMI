"""
北冥智学 AI导师核心模块

包含主要的AI导师功能：
- 混合智能AI响应
- 苏格拉底式对话
- 优化的AI响应
- 苏格拉底式响应生成
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import uuid4

# 导入其他模块的函数
from .conversation import (
    get_or_create_learner_profile,
    get_conversation_history,
    update_learner_profile,
    save_conversation_turn,
    format_conversation_history
)

from .learner_analysis import (
    analyze_learner_response,
    detect_emotional_state_advanced,
    detect_subject_advanced,
    update_learner_profile_from_hybrid
)

from .utils import (
    HYBRID_AI_AVAILABLE,
    hybrid_tutor,
    calculate_zpd_level,
    extract_current_concept_from_history,
    build_conversation_context
)

# 导入hybrid_ai_tutor如果可用
try:
    from hybrid_ai_tutor import TutoringContext, LLMProvider
    HYBRID_TUTOR_CLASSES_AVAILABLE = True
except ImportError:
    HYBRID_TUTOR_CLASSES_AVAILABLE = False
    TutoringContext = None


async def get_hybrid_ai_response(message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """混合智能AI导师响应（新版本）"""
    if not HYBRID_AI_AVAILABLE or not hybrid_tutor:
        # 降级到原有系统
        return get_socratic_ai_response(message, context)
    
    user_id = context.get("user_id", "unknown") if context else "unknown"
    
    # 获取或创建学习者档案
    profile = get_or_create_learner_profile(user_id)
    
    # 创建导师上下文
    if HYBRID_TUTOR_CLASSES_AVAILABLE and TutoringContext:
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
    else:
        # 降级到字典格式
        tutoring_context = {
            "user_id": user_id,
            "subject": detect_subject_advanced(message) if message else "通用",
            "current_topic": extract_current_concept_from_history(get_conversation_history(user_id)) or "通用概念",
            "learning_level": profile.get("current_level", 0.5),
            "emotional_state": detect_emotional_state_advanced(message),
            "session_history": get_conversation_history(user_id),
            "knowledge_gaps": profile.get("learning_difficulties", []),
            "preferred_learning_style": profile.get("learning_style", "visual")
        }
    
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
                "learner_level": tutoring_context.learning_level if hasattr(tutoring_context, 'learning_level') else tutoring_context["learning_level"],
                "emotional_state": tutoring_context.emotional_state if hasattr(tutoring_context, 'emotional_state') else tutoring_context["emotional_state"]
            }
        }
    except Exception as e:
        print(f"混合AI导师错误: {e}")
        # 降级到原有系统
        return get_socratic_ai_response(message, context)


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
        print(f"优化混合AI响应失败: {e}")
    
    # 备用苏格拉底式响应
    return get_socratic_ai_response(message, context)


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


# 苏格拉底式对话策略实现 - 简化版本，主要功能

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
            question_type = "延续对话"
    else:
        # 首次对话
        if subject == "数学":
            content = "数学总能发现规律！你想探索什么概念？"
        elif subject == "物理":
            content = "物理世界充满奥秘！你对什么现象好奇？"
        else:
            content = "很好的问题！让我们一起探索。你最想了解的是什么？"
        question_type = "开放引导"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": "探索性"
    }


def handle_correct_response(message: str, subject: str, understanding_level: float, zpd_level: str, conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理正确回答 - 推进到下一层次"""
    
    content = "很好！你抓住了要点。"
    
    # 基于理解水平推进
    if understanding_level > 0.7:
        content += "那你觉得这个原理还能用到什么地方？"
        question_type = "应用拓展"
    else:
        content += "你能说说为什么这样思考？"
        question_type = "深化理解"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": zpd_level
    }


def handle_partial_response(message: str, subject: str, understanding_level: float, difficulties: List[str], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理部分正确的回答"""
    
    content = "你已经理解了一部分！"
    
    if difficulties:
        content += f"让我们再看看{difficulties[0]}这个方面？"
        question_type = "针对性引导"
    else:
        content += "你能再深入思考一下吗？"
        question_type = "深化引导"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": "适中挑战"
    }


def handle_incorrect_response(message: str, subject: str, understanding_level: float, difficulties: List[str], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理错误回答 - 温和引导回到正轨"""
    
    content = "让我们换个角度思考。"
    
    if subject == "数学":
        content += "你觉得这个问题的关键在哪里？"
    else:
        content += "从你已经知道的开始，你会怎么分析？"
    
    return {
        "content": content,
        "question_type": "重新引导",
        "zpd_level": "基础巩固"
    }


def handle_confusion(message: str, subject: str, understanding_level: float, history: List[Dict[str, Any]], conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理困惑 - 简化并提供支持"""
    
    content = "没关系，学习就是这样的过程。"
    
    # 根据历史调整策略
    if len(history) > 2:
        content += "我们先回到基础概念，你觉得呢？"
    else:
        content += "我们一步步来，先从简单的开始？"
    
    return {
        "content": content,
        "question_type": "支持性引导",
        "zpd_level": "基础巩固"
    }


def handle_help_request(message: str, subject: str, understanding_level: float, conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理帮助请求"""
    
    content = "当然可以帮你！"
    
    if understanding_level > 0.5:
        content += "你已经掌握了不少，具体哪个点需要帮助？"
        question_type = "定向帮助"
    else:
        content += "我们从最基础的开始，你觉得什么最重要？"
        question_type = "基础帮助"
    
    return {
        "content": content,
        "question_type": question_type,
        "zpd_level": "支持引导"
    }


def handle_general_inquiry(message: str, subject: str, understanding_level: float, zpd_level: str, conversation_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """处理一般性询问"""
    
    content = "这是个很好的观察！"
    
    if subject == "数学":
        content += "你从数学角度是怎么理解的？"
    elif subject == "物理":
        content += "你觉得背后的物理原理是什么？"
    else:
        content += "你能分享一下你的想法吗？"
    
    return {
        "content": content,
        "question_type": "探索性问题",
        "zpd_level": zpd_level
    }