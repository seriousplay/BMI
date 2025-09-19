# 北冥智学 - 学习相关API路由

from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException
import random
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/learning", tags=["learning"])

# 模拟学习数据
demo_learning_data = {}


def get_level_color(level: float) -> str:
    """根据掌握水平返回对应颜色"""
    if level < 0.3:
        return "#FF6B6B"  # 红色 - 需要加强
    elif level < 0.6: 
        return "#FFD93D"  # 黄色 - 基本掌握
    elif level < 0.8:
        return "#6BCF7F"  # 绿色 - 良好掌握
    else:
        return "#4D96FF"  # 蓝色 - 优秀掌握


def calculate_learning_streak(daily_progress: Dict[str, List]) -> int:
    """计算连续学习天数"""
    today = datetime.now()
    streak = 0
    
    for i in range(30):  # 检查过去30天
        date_key = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        if date_key in daily_progress and daily_progress[date_key]:
            streak += 1
        else:
            break
    
    return streak


def get_favorite_topics(history: List[Dict[str, Any]]) -> List[str]:
    """从历史记录中提取最喜欢的话题"""
    topic_counts = {}
    
    for record in history:
        if "concepts" in record:
            for concept in record.get("concepts", []):
                topic_counts[concept] = topic_counts.get(concept, 0) + 1
    
    # 按出现频率排序，返回前5个
    sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
    return [topic[0] for topic in sorted_topics[:5]]


@router.get("/progress/{user_id}")
async def get_learning_progress(user_id: str):
    """获取学习进度信息"""
    
    # 模拟学习进度数据
    progress_data = {
        "user_id": user_id,
        "overall_level": round(random.uniform(0.6, 0.9), 2),
        "subjects": {
            "数学": {
                "level": round(random.uniform(0.5, 0.85), 2),
                "color": get_level_color(0.75),
                "recent_activities": [
                    {"date": "2024-01-01", "topic": "二次函数", "score": 0.8},
                    {"date": "2024-01-02", "topic": "圆周率", "score": 0.9}
                ],
                "strengths": ["代数运算", "函数概念"],
                "weaknesses": ["几何证明", "应用题"]
            },
            "物理": {
                "level": round(random.uniform(0.4, 0.8), 2),
                "color": get_level_color(0.65),
                "recent_activities": [
                    {"date": "2024-01-01", "topic": "牛顿定律", "score": 0.7}
                ],
                "strengths": ["力学基础"],
                "weaknesses": ["电磁学", "光学"]
            },
            "化学": {
                "level": round(random.uniform(0.3, 0.75), 2),
                "color": get_level_color(0.55),
                "recent_activities": [],
                "strengths": ["化学反应"],
                "weaknesses": ["有机化学", "化学计算"]
            }
        },
        "learning_streak": 5,
        "total_study_time": 1200,  # 分钟
        "achievements": [
            {"name": "数学探索家", "icon": "🔍", "unlocked_at": "2024-01-01"},
            {"name": "连续学习者", "icon": "📚", "unlocked_at": "2024-01-02"}
        ],
        "daily_progress": {
            "2024-01-01": [{"subject": "数学", "time": 45, "score": 0.8}],
            "2024-01-02": [{"subject": "数学", "time": 30, "score": 0.9}, {"subject": "物理", "time": 25, "score": 0.7}]
        },
        "knowledge_gaps": ["几何证明", "电磁感应", "有机反应机制"],
        "recommended_next_topics": ["三角函数", "电路分析", "化学平衡"],
        "learning_velocity": 0.85,  # 学习速度指标
        "last_updated": datetime.now().isoformat()
    }
    
    return progress_data


@router.get("/knowledge-map/{user_id}")
async def get_knowledge_map(user_id: str):
    """获取知识图谱数据"""
    
    # 模拟知识图谱节点和连接
    knowledge_map = {
        "user_id": user_id,
        "nodes": [
            {
                "id": "math_function",
                "label": "函数",
                "subject": "数学", 
                "mastery_level": 0.85,
                "color": get_level_color(0.85),
                "size": 30,
                "type": "concept",
                "prerequisites": [],
                "dependents": ["math_quadratic", "math_linear"],
                "last_studied": "2024-01-02T10:00:00",
                "study_count": 15
            },
            {
                "id": "math_quadratic",
                "label": "二次函数",
                "subject": "数学",
                "mastery_level": 0.75,
                "color": get_level_color(0.75),
                "size": 25,
                "type": "concept",
                "prerequisites": ["math_function"],
                "dependents": ["math_parabola"],
                "last_studied": "2024-01-01T14:30:00",
                "study_count": 8
            },
            {
                "id": "math_parabola",
                "label": "抛物线",
                "subject": "数学",
                "mastery_level": 0.65,
                "color": get_level_color(0.65),
                "size": 20,
                "type": "application",
                "prerequisites": ["math_quadratic"],
                "dependents": [],
                "last_studied": "2024-01-01T15:00:00",
                "study_count": 3
            },
            {
                "id": "math_circle",
                "label": "圆",
                "subject": "数学",
                "mastery_level": 0.9,
                "color": get_level_color(0.9),
                "size": 35,
                "type": "concept",
                "prerequisites": [],
                "dependents": ["math_pi"],
                "last_studied": "2024-01-02T11:00:00", 
                "study_count": 20
            },
            {
                "id": "math_pi",
                "label": "圆周率",
                "subject": "数学",
                "mastery_level": 0.95,
                "color": get_level_color(0.95),
                "size": 40,
                "type": "constant",
                "prerequisites": ["math_circle"],
                "dependents": [],
                "last_studied": "2024-01-02T11:15:00",
                "study_count": 12
            },
            {
                "id": "physics_motion",
                "label": "运动",
                "subject": "物理",
                "mastery_level": 0.7,
                "color": get_level_color(0.7),
                "size": 25,
                "type": "concept",
                "prerequisites": [],
                "dependents": ["physics_force"],
                "last_studied": "2024-01-01T16:00:00",
                "study_count": 5
            },
            {
                "id": "physics_force",
                "label": "力",
                "subject": "物理",
                "mastery_level": 0.6,
                "color": get_level_color(0.6),
                "size": 20,
                "type": "concept", 
                "prerequisites": ["physics_motion"],
                "dependents": [],
                "last_studied": "2024-01-01T16:30:00",
                "study_count": 3
            }
        ],
        "edges": [
            {"source": "math_function", "target": "math_quadratic", "type": "prerequisite", "strength": 0.8},
            {"source": "math_quadratic", "target": "math_parabola", "type": "prerequisite", "strength": 0.9},
            {"source": "math_circle", "target": "math_pi", "type": "prerequisite", "strength": 0.95},
            {"source": "physics_motion", "target": "physics_force", "type": "prerequisite", "strength": 0.7}
        ],
        "stats": {
            "total_nodes": 7,
            "mastered_nodes": 2,  # mastery_level >= 0.8
            "learning_nodes": 3,  # 0.6 <= mastery_level < 0.8  
            "weak_nodes": 2,      # mastery_level < 0.6
            "subjects_count": {"数学": 5, "物理": 2},
            "average_mastery": 0.77
        },
        "recommended_next": [
            {"node_id": "math_linear", "label": "一次函数", "reason": "基于函数概念的扩展"},
            {"node_id": "physics_energy", "label": "能量", "reason": "与力学概念相关"}
        ],
        "last_updated": datetime.now().isoformat()
    }
    
    return knowledge_map


@router.get("/dashboard")
async def get_learning_dashboard():
    """获取学习仪表盘数据"""
    
    dashboard_data = {
        "user_summary": {
            "name": "演示学生",
            "grade": "初中二年级", 
            "learning_level": "中级",
            "total_study_time": 1200,  # 分钟
            "courses_enrolled": 5,
            "achievements_unlocked": 12
        },
        "quick_stats": {
            "total_sessions": random.randint(15, 25),
            "average_mastery": random.randint(65, 85),
            "learning_streak": random.randint(3, 8),
            "active_subjects": random.randint(3, 6)
        },
        "recent_activities": [
            {
                "id": 1,
                "type": "study",
                "subject": "数学",
                "topic": "二次函数",
                "duration": 45,
                "score": 0.8,
                "timestamp": "2024-01-02T10:30:00",
                "concepts_learned": ["函数图像", "对称轴", "顶点"]
            },
            {
                "id": 2, 
                "type": "practice",
                "subject": "数学",
                "topic": "圆周率",
                "duration": 20,
                "score": 0.95,
                "timestamp": "2024-01-02T11:15:00",
                "concepts_learned": ["π的定义", "圆的周长"]
            },
            {
                "id": 3,
                "type": "review",
                "subject": "物理",
                "topic": "牛顿定律",
                "duration": 30,
                "score": 0.7,
                "timestamp": "2024-01-01T16:00:00",
                "concepts_learned": ["惯性", "加速度"]
            }
        ],
        "progress_trends": {
            "weekly": [
                {"date": "2024-01-01", "mastery": 0.65, "time": 90},
                {"date": "2024-01-02", "mastery": 0.72, "time": 65}, 
                {"date": "2024-01-03", "mastery": 0.78, "time": 120},
                {"date": "2024-01-04", "mastery": 0.75, "time": 45},
                {"date": "2024-01-05", "mastery": 0.82, "time": 85},
                {"date": "2024-01-06", "mastery": 0.79, "time": 70},
                {"date": "2024-01-07", "mastery": 0.85, "time": 95}
            ]
        },
        "subject_breakdown": {
            "数学": {"mastery": 0.82, "time": 480, "sessions": 12},
            "物理": {"mastery": 0.68, "time": 360, "sessions": 8},
            "化学": {"mastery": 0.55, "time": 240, "sessions": 5},
            "生物": {"mastery": 0.73, "time": 120, "sessions": 3}
        },
        "upcoming_goals": [
            {"goal": "掌握三角函数基础", "deadline": "2024-01-15", "progress": 0.3},
            {"goal": "完成物理实验报告", "deadline": "2024-01-10", "progress": 0.8},
            {"goal": "背诵20个化学方程式", "deadline": "2024-01-12", "progress": 0.6}
        ],
        "ai_tutor_stats": {
            "total_conversations": 45,
            "average_response_time": 1.8,
            "satisfaction_score": 4.6,
            "favorite_topics": get_favorite_topics([
                {"concepts": ["函数", "二次函数"]},
                {"concepts": ["圆", "圆周率"]}, 
                {"concepts": ["运动", "力"]}
            ])
        },
        "last_updated": datetime.now().isoformat()
    }
    
    return dashboard_data


@router.get("/progress/{user_id}")
async def get_user_learning_progress_alt(user_id: str):
    """获取用户学习进度（备用接口）"""
    
    # 这是为了保持与原有路由的兼容性
    try:
        return await get_learning_progress(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取学习进度失败: {e}")


@router.get("/knowledge-map/{user_id}")
async def get_user_knowledge_map_alt(user_id: str):
    """获取用户知识图谱（备用接口）"""
    
    # 这是为了保持与原有路由的兼容性
    try:
        return await get_knowledge_map(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取知识图谱失败: {e}")