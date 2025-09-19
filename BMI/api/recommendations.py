# 北冥智学 - 推荐系统API路由

from typing import Dict, Any, List
from fastapi import APIRouter
import random

router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])

# 模拟推荐数据存储
demo_recommendations = {}


@router.get("/")
async def get_personal_recommendations():
    """获取个性化推荐"""
    
    recommendations = [
        {
            "item_id": "course_001",
            "title": "高中数学函数专题强化",
            "type": "course",
            "score": 0.92,
            "reasons": [
                "基于您在函数概念上的学习进展",
                "符合您的当前学习水平",
                "其他同学反馈效果良好"
            ],
            "category": "数学",
            "difficulty": "中等",
            "duration": "4周",
            "preview_url": "/preview/course_001"
        },
        {
            "item_id": "exercise_002", 
            "title": "二次函数综合练习题",
            "type": "exercise",
            "score": 0.88,
            "reasons": [
                "针对您的薄弱环节定制",
                "巩固已学知识点"
            ],
            "category": "数学",
            "difficulty": "中等",
            "question_count": 20,
            "estimated_time": "45分钟"
        },
        {
            "item_id": "video_003",
            "title": "圆周率的历史与应用",
            "type": "video", 
            "score": 0.85,
            "reasons": [
                "扩展您对圆周率的理解",
                "符合您的兴趣偏好"
            ],
            "category": "数学",
            "difficulty": "易",
            "duration": "15分钟",
            "thumbnail": "/thumbnails/video_003.jpg"
        },
        {
            "item_id": "article_004",
            "title": "物理中的数学：函数的实际应用",
            "type": "article",
            "score": 0.82,
            "reasons": [
                "跨学科学习有助于深入理解",
                "结合您在数学和物理方面的学习"
            ],
            "category": "跨学科",
            "difficulty": "中等偏上",
            "read_time": "10分钟"
        },
        {
            "item_id": "tutor_005",
            "title": "一对一数学辅导",
            "type": "tutoring",
            "score": 0.79,
            "reasons": [
                "个性化指导效果更佳",
                "可以针对性解决您的疑问"
            ],
            "category": "数学",
            "price": "¥50/小时",
            "tutor_rating": 4.8
        }
    ]
    
    return {
        "user_id": "demo_student",
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
        "generated_at": "2024-01-01T12:00:00",
        "refresh_interval": 3600  # 1小时后刷新
    }


@router.get("/courses")
async def get_course_recommendations():
    """获取课程推荐"""
    
    courses = [
        {
            "course_id": "math_advanced_001",
            "title": "高等数学预备课程", 
            "instructor": "张教授",
            "rating": 4.7,
            "students_count": 1200,
            "description": "为即将学习高等数学的学生准备的基础强化课程",
            "tags": ["数学", "预备课程", "基础巩固"],
            "difficulty_level": "中等",
            "estimated_duration": "6周",
            "price": 299,
            "discount_price": 199,
            "thumbnail": "/thumbnails/course_math_001.jpg",
            "match_reasons": [
                "基于您的数学学习进度",
                "适合您的当前水平", 
                "高评分推荐课程"
            ]
        },
        {
            "course_id": "physics_mechanics_002",
            "title": "经典力学入门",
            "instructor": "李博士",
            "rating": 4.5,
            "students_count": 800,
            "description": "从牛顿定律开始，全面讲解经典力学原理",
            "tags": ["物理", "力学", "入门"],
            "difficulty_level": "易到中等",
            "estimated_duration": "4周",
            "price": 199,
            "discount_price": None,
            "thumbnail": "/thumbnails/course_physics_002.jpg",
            "match_reasons": [
                "补强您的物理基础",
                "与您的学习计划匹配"
            ]
        },
        {
            "course_id": "study_methods_003",
            "title": "高效学习方法论",
            "instructor": "王老师",
            "rating": 4.9,
            "students_count": 2500,
            "description": "科学的学习方法，提升学习效率",
            "tags": ["学习方法", "效率提升", "通用技能"],
            "difficulty_level": "通用",
            "estimated_duration": "2周",
            "price": 99,
            "discount_price": 69,
            "thumbnail": "/thumbnails/course_methods_003.jpg",
            "match_reasons": [
                "帮助提升整体学习效果",
                "其他用户高度推荐"
            ]
        }
    ]
    
    return {
        "category": "courses",
        "total_courses": len(courses),
        "courses": courses,
        "filters": {
            "subjects": ["数学", "物理", "化学", "生物", "通用技能"],
            "difficulty_levels": ["易", "中等", "困难"],
            "durations": ["1-2周", "3-4周", "5-8周", "长期"]
        }
    }


def get_stats():
    """获取推荐系统统计信息"""
    return {
        "total_users": 50000,
        "total_recommendations_generated": 125000,
        "average_click_through_rate": 0.15,
        "average_completion_rate": 0.78,
        "top_recommended_categories": [
            {"category": "数学", "percentage": 35},
            {"category": "物理", "percentage": 25},
            {"category": "化学", "percentage": 20},
            {"category": "学习方法", "percentage": 20}
        ],
        "recommendation_accuracy": 0.85
    }