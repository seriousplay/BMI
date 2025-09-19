"""
北冥智学 对话管理模块

负责管理学习者档案、对话历史和相关的数据持久化功能
"""

from datetime import datetime
from typing import Dict, List, Any
from .utils import learner_profiles, conversation_history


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


