"""
北冥智学 学习者分析模块

负责分析学习者的学习状态、理解水平、情感状态等功能
"""

from datetime import datetime
from typing import Dict, List, Any
from .conversation import get_or_create_learner_profile
from .utils import calculate_assessment_confidence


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


def update_learner_profile_from_hybrid(user_id: str, analysis: Dict[str, Any]):
    """从混合智能分析更新学习者档案"""
    profile = get_or_create_learner_profile(user_id)
    
    # 更新学习风格
    if "learning_style" in analysis:
        profile["learning_style"] = analysis["learning_style"]
    
    # 更新优势和困难点
    if "strengths" in analysis:
        profile["strengths"] = list(set(profile["strengths"] + analysis["strengths"]))
    
    if "learning_difficulties" in analysis:
        profile["difficulties"] = list(set(profile["difficulties"] + analysis["learning_difficulties"]))
    
    # 更新情感状态历史
    if "emotional_state" in analysis:
        if "emotional_history" not in profile:
            profile["emotional_history"] = []
        profile["emotional_history"].append({
            "state": analysis["emotional_state"],
            "timestamp": datetime.now().isoformat()
        })
        # 只保留最近10次情感状态
        profile["emotional_history"] = profile["emotional_history"][-10:]
    
    # 更新概念理解
    if "concept_understanding" in analysis:
        if "concept_map" not in profile:
            profile["concept_map"] = {}
        profile["concept_map"].update(analysis["concept_understanding"])
    
    profile["last_updated"] = datetime.now().isoformat()
    profile["interaction_count"] += 1