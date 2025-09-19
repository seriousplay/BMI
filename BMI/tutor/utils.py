"""
北冥智学 AI导师工具函数模块

包含共享的工具函数、常量和帮助函数
"""

import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import uuid4

# 全局变量引用（来自demo_server.py）
# 注意：这些将在导入时从主模块获取
learner_profiles = {}
conversation_history = {}

# 尝试导入混合AI导师模块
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
    if os.getenv("QWEN_API_KEY"):
        hybrid_tutor = HybridAITutor(LLMProvider.QWEN)
        print("🎯 混合智能系统启动: 使用千问大模型 (Qwen)")
    elif os.getenv("DEEPSEEK_API_KEY"):
        hybrid_tutor = HybridAITutor(LLMProvider.DEEPSEEK)
        print("🎯 混合智能系统启动: 使用DeepSeek大模型")
    else:
        hybrid_tutor = HybridAITutor(LLMProvider.GPT4)  # 使用GPT4作为默认值
        print("⚠️  混合智能系统启动: 使用GPT4模式 (请确保配置了相应API密钥)")


def calculate_assessment_confidence(message: str, history: List[Dict[str, Any]]) -> float:
    """计算评估信心度"""
    base_confidence = 0.6
    
    # 基于消息长度调整
    if len(message) > 50:
        base_confidence += 0.1
    elif len(message) < 10:
        base_confidence -= 0.1
    
    # 基于历史数据调整
    if len(history) > 3:
        base_confidence += 0.1
    
    # 检测关键词增加信心度
    confidence_keywords = ["理解", "明白", "懂了", "知道", "清楚"]
    if any(keyword in message for keyword in confidence_keywords):
        base_confidence += 0.15
    
    return min(max(base_confidence, 0.2), 0.95)


def calculate_zpd_level(current_level: float) -> str:
    """计算最近发展区水平"""
    if current_level < 0.3:
        return "基础巩固"
    elif current_level < 0.6:
        return "适中挑战"
    elif current_level < 0.8:
        return "进阶探索"
    else:
        return "深度思考"


def extract_current_concept_from_history(history: List[Dict[str, Any]]) -> Optional[str]:
    """从对话历史中提取当前概念"""
    if not history:
        return None
    
    # 检查最近几轮对话中的概念
    recent_turns = history[-3:] if len(history) >= 3 else history
    
    concepts = []
    for turn in recent_turns:
        analysis = turn.get("analysis", {})
        subject = analysis.get("subject", "")
        if subject and subject != "通用":
            concepts.append(subject)
    
    # 返回最常见的概念
    if concepts:
        return max(set(concepts), key=concepts.count)
    
    return None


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


def set_global_storage(profiles: Dict, history: Dict):
    """设置全局存储引用（供主模块调用）"""
    global learner_profiles, conversation_history
    learner_profiles = profiles
    conversation_history = history