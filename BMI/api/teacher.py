# 北冥智学 - 教师相关API路由

from typing import Dict, Any, List
from fastapi import APIRouter
import random
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/teacher", tags=["teacher"])

# 模拟教师数据存储
demo_classes = {}


@router.get("/classes")
async def get_teacher_classes():
    """获取教师管理的班级列表"""
    
    classes = [
        {
            "class_id": "class_001",
            "name": "初二(3)班",
            "subject": "数学",
            "grade": "初二",
            "student_count": 45,
            "average_progress": 0.72,
            "created_at": "2023-09-01T08:00:00",
            "status": "active",
            "description": "重点班级，学生基础较好",
            "schedule": {
                "monday": ["08:00-08:45", "14:30-15:15"],
                "wednesday": ["09:50-10:35", "15:25-16:10"], 
                "friday": ["10:45-11:30"]
            },
            "recent_activities": [
                {
                    "date": "2024-01-02",
                    "activity": "二次函数单元测试",
                    "participation": 42,
                    "average_score": 0.83
                },
                {
                    "date": "2024-01-01", 
                    "activity": "圆周率专题讲解",
                    "participation": 45,
                    "average_score": 0.91
                }
            ]
        },
        {
            "class_id": "class_002",
            "name": "初二(5)班",
            "subject": "数学",
            "grade": "初二",
            "student_count": 48,
            "average_progress": 0.68,
            "created_at": "2023-09-01T08:00:00",
            "status": "active",
            "description": "普通班级，需要更多关注",
            "schedule": {
                "tuesday": ["08:00-08:45", "16:20-17:05"],
                "thursday": ["09:50-10:35"],
                "friday": ["14:30-15:15", "15:25-16:10"]
            },
            "recent_activities": [
                {
                    "date": "2024-01-01",
                    "activity": "函数概念复习",
                    "participation": 46,
                    "average_score": 0.75
                }
            ]
        },
        {
            "class_id": "class_003",
            "name": "初三(1)班",
            "subject": "数学",
            "grade": "初三",
            "student_count": 42,
            "average_progress": 0.85,
            "created_at": "2023-09-01T08:00:00",
            "status": "active",
            "description": "毕业班，冲刺阶段",
            "schedule": {
                "monday": ["15:25-16:10", "16:20-17:05"],
                "wednesday": ["08:00-08:45", "08:55-09:40"],
                "friday": ["09:50-10:35", "10:45-11:30"]
            },
            "recent_activities": [
                {
                    "date": "2024-01-02",
                    "activity": "中考模拟练习",
                    "participation": 42,
                    "average_score": 0.79
                }
            ]
        }
    ]
    
    # 计算汇总统计
    total_students = sum(cls["student_count"] for cls in classes)
    overall_progress = sum(cls["average_progress"] * cls["student_count"] for cls in classes) / total_students
    
    return {
        "teacher_info": {
            "name": "演示教师",
            "subject": "数学",
            "experience_years": 8,
            "total_classes": len(classes),
            "total_students": total_students
        },
        "summary": {
            "total_classes": len(classes),
            "total_students": total_students,
            "overall_progress": round(overall_progress, 2),
            "active_classes": len([cls for cls in classes if cls["status"] == "active"])
        },
        "classes": classes
    }


@router.get("/assignments")
async def get_teacher_assignments():
    """获取教师布置的作业列表"""
    
    assignments = [
        {
            "assignment_id": "assign_001",
            "title": "二次函数综合练习",
            "subject": "数学",
            "class_ids": ["class_001", "class_003"],
            "type": "homework",
            "difficulty": "中等",
            "estimated_time": "45分钟",
            "due_date": "2024-01-05T23:59:59",
            "created_at": "2024-01-01T10:00:00",
            "status": "published",
            "description": "涵盖二次函数的图像、性质和应用",
            "total_questions": 15,
            "points": 100,
            "submission_stats": {
                "total_students": 87,  # class_001: 45 + class_003: 42
                "submitted": 72,
                "graded": 65,
                "late_submissions": 8,
                "average_score": 0.78,
                "completion_rate": 0.83
            },
            "topics_covered": [
                "二次函数的一般形式",
                "抛物线的开口方向",
                "对称轴和顶点",
                "二次函数的应用"
            ]
        },
        {
            "assignment_id": "assign_002",
            "title": "圆的基本性质测试",
            "subject": "数学",
            "class_ids": ["class_001", "class_002"],
            "type": "quiz",
            "difficulty": "简单",
            "estimated_time": "30分钟",
            "due_date": "2024-01-03T16:00:00",
            "created_at": "2023-12-30T14:00:00",
            "status": "completed",
            "description": "测试学生对圆的基本概念的掌握",
            "total_questions": 10,
            "points": 50,
            "submission_stats": {
                "total_students": 93,  # class_001: 45 + class_002: 48
                "submitted": 91,
                "graded": 91,
                "late_submissions": 2,
                "average_score": 0.85,
                "completion_rate": 0.98
            },
            "topics_covered": [
                "圆的定义",
                "圆的周长和面积",
                "圆周率π的概念"
            ]
        },
        {
            "assignment_id": "assign_003",
            "title": "函数概念强化训练",
            "subject": "数学", 
            "class_ids": ["class_002"],
            "type": "practice",
            "difficulty": "易",
            "estimated_time": "20分钟",
            "due_date": "2024-01-04T20:00:00",
            "created_at": "2024-01-02T09:00:00",
            "status": "published",
            "description": "巩固函数的基本概念",
            "total_questions": 8,
            "points": 40,
            "submission_stats": {
                "total_students": 48,
                "submitted": 35,
                "graded": 28,
                "late_submissions": 3,
                "average_score": 0.71,
                "completion_rate": 0.73
            },
            "topics_covered": [
                "函数的定义",
                "自变量和因变量",
                "函数的表示方法"
            ]
        }
    ]
    
    # 计算汇总统计
    total_assignments = len(assignments)
    published_assignments = len([a for a in assignments if a["status"] == "published"])
    completed_assignments = len([a for a in assignments if a["status"] == "completed"])
    
    # 计算整体提交率和平均分
    all_submissions = [a["submission_stats"] for a in assignments]
    overall_completion_rate = sum(s["completion_rate"] for s in all_submissions) / len(all_submissions)
    overall_average_score = sum(s["average_score"] for s in all_submissions) / len(all_submissions)
    
    return {
        "summary": {
            "total_assignments": total_assignments,
            "published": published_assignments,
            "completed": completed_assignments,
            "draft": 0,
            "overall_completion_rate": round(overall_completion_rate, 2),
            "overall_average_score": round(overall_average_score, 2)
        },
        "assignments": assignments,
        "recent_activity": [
            {
                "type": "assignment_created",
                "assignment_id": "assign_003",
                "title": "函数概念强化训练",
                "timestamp": "2024-01-02T09:00:00"
            },
            {
                "type": "assignment_completed",
                "assignment_id": "assign_002", 
                "title": "圆的基本性质测试",
                "timestamp": "2024-01-03T16:00:00",
                "completion_rate": 0.98
            }
        ]
    }


def generate_student_performance_data():
    """生成学生表现数据"""
    students = []
    
    # 为每个班级生成学生数据
    class_data = [
        {"class_id": "class_001", "class_name": "初二(3)班", "count": 45},
        {"class_id": "class_002", "class_name": "初二(5)班", "count": 48},
        {"class_id": "class_003", "class_name": "初三(1)班", "count": 42}
    ]
    
    student_id = 1
    for class_info in class_data:
        for i in range(class_info["count"]):
            student = {
                "student_id": f"student_{student_id:03d}",
                "name": f"学生{student_id}",
                "class_id": class_info["class_id"],
                "class_name": class_info["class_name"],
                "overall_progress": round(random.uniform(0.5, 0.95), 2),
                "assignment_completion_rate": round(random.uniform(0.7, 1.0), 2),
                "average_score": round(random.uniform(0.6, 0.95), 2),
                "attendance_rate": round(random.uniform(0.85, 1.0), 2),
                "last_activity": (datetime.now() - timedelta(days=random.randint(0, 7))).isoformat(),
                "strengths": random.sample(["代数", "几何", "函数", "应用题", "计算"], 2),
                "weaknesses": random.sample(["证明题", "综合应用", "图形理解", "公式记忆"], 1)
            }
            students.append(student)
            student_id += 1
    
    return students