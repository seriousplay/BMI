"""
学习记录数据模式
Learning Record Schemas for API request/response validation
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import UUID
from pydantic import BaseModel, Field, field_validator

from app.models.learning import SessionStatus, PerformanceLevel


class LearningSessionCreate(BaseModel):
    """创建学习会话请求"""
    course_id: UUID = Field(..., description="课程ID")
    lesson_id: Optional[UUID] = Field(None, description="课时ID")
    session_name: Optional[str] = Field(None, max_length=200, description="会话名称")
    
    class Config:
        json_schema_extra = {
            "example": {
                "course_id": "123e4567-e89b-12d3-a456-426614174000",
                "lesson_id": "123e4567-e89b-12d3-a456-426614174001",
                "session_name": "第一章 函数基础"
            }
        }


class LearningSessionUpdate(BaseModel):
    """更新学习会话请求"""
    progress_percentage: Optional[float] = Field(None, ge=0, le=100, description="进度百分比")
    current_position: Optional[Dict[str, Any]] = Field(None, description="当前位置")
    completed_items: Optional[List[str]] = Field(None, description="已完成项目")
    interaction_data: Optional[Dict[str, Any]] = Field(None, description="交互数据")
    notes: Optional[str] = Field(None, description="学习笔记")
    
    class Config:
        json_schema_extra = {
            "example": {
                "progress_percentage": 75.5,
                "current_position": {"chapter": 1, "section": 3, "page": 15},
                "completed_items": ["intro_video", "exercise_1", "exercise_2"],
                "interaction_data": {"clicks": 25, "time_on_page": 180},
                "notes": "需要重点复习二次函数的图像变换"
            }
        }


class LearningSessionResponse(BaseModel):
    """学习会话响应"""
    id: UUID = Field(..., description="会话ID")
    user_id: UUID = Field(..., description="用户ID")
    course_id: UUID = Field(..., description="课程ID")
    lesson_id: Optional[UUID] = Field(None, description="课时ID")
    session_name: Optional[str] = Field(None, description="会话名称")
    status: SessionStatus = Field(..., description="会话状态")
    start_time: str = Field(..., description="开始时间")
    end_time: Optional[str] = Field(None, description="结束时间")
    duration_seconds: int = Field(..., description="学习时长(秒)")
    progress_percentage: float = Field(..., description="进度百分比")
    performance_score: Optional[float] = Field(None, description="表现分数")
    performance_level: Optional[PerformanceLevel] = Field(None, description="表现水平")
    notes: Optional[str] = Field(None, description="学习笔记")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class ProgressRecordCreate(BaseModel):
    """创建进度记录请求"""
    action_type: str = Field(..., max_length=50, description="行为类型")
    progress_value: float = Field(..., description="进度值")
    learning_session_id: Optional[UUID] = Field(None, description="学习会话ID")
    content_item_id: Optional[UUID] = Field(None, description="内容项ID")
    knowledge_point_id: Optional[UUID] = Field(None, description="知识点ID")
    score: Optional[float] = Field(None, description="得分")
    accuracy_rate: Optional[float] = Field(None, ge=0, le=1, description="正确率")
    time_spent_seconds: Optional[int] = Field(None, ge=0, description="花费时间(秒)")
    context_data: Optional[Dict[str, Any]] = Field(default={}, description="上下文数据")
    
    class Config:
        json_schema_extra = {
            "example": {
                "action_type": "exercise_completed",
                "progress_value": 100.0,
                "learning_session_id": "123e4567-e89b-12d3-a456-426614174000",
                "content_item_id": "123e4567-e89b-12d3-a456-426614174001",
                "score": 85.5,
                "accuracy_rate": 0.85,
                "time_spent_seconds": 300,
                "context_data": {"difficulty": "medium", "hints_used": 2}
            }
        }


class ProgressRecordResponse(BaseModel):
    """进度记录响应"""
    id: UUID = Field(..., description="记录ID")
    user_id: UUID = Field(..., description="用户ID")
    action_type: str = Field(..., description="行为类型")
    progress_value: float = Field(..., description="进度值")
    completion_status: bool = Field(..., description="是否完成")
    score: Optional[float] = Field(None, description="得分")
    accuracy_rate: Optional[float] = Field(None, description="正确率")
    time_spent_seconds: Optional[int] = Field(None, description="花费时间(秒)")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class AssessmentCreate(BaseModel):
    """创建评估请求"""
    title: str = Field(..., max_length=200, description="评估标题")
    assessment_type: str = Field(..., max_length=50, description="评估类型")
    total_questions: int = Field(..., gt=0, description="总题数")
    course_id: Optional[UUID] = Field(None, description="课程ID")
    lesson_id: Optional[UUID] = Field(None, description="课时ID")
    time_limit_seconds: Optional[int] = Field(None, gt=0, description="时间限制(秒)")
    passing_score: Optional[float] = Field(None, ge=0, le=100, description="及格分数")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "第一章测验",
                "assessment_type": "quiz",
                "total_questions": 10,
                "course_id": "123e4567-e89b-12d3-a456-426614174000",
                "time_limit_seconds": 1800,
                "passing_score": 70.0
            }
        }


class AssessmentSubmit(BaseModel):
    """提交评估请求"""
    answers_data: Dict[str, Any] = Field(..., description="答案数据")
    score: float = Field(..., ge=0, description="得分")
    percentage_score: float = Field(..., ge=0, le=100, description="百分比得分")
    
    class Config:
        json_schema_extra = {
            "example": {
                "answers_data": {
                    "question_1": {"answer": "A", "correct": True, "time_spent": 30},
                    "question_2": {"answer": "C", "correct": False, "time_spent": 45}
                },
                "score": 85.0,
                "percentage_score": 85.0
            }
        }


class AssessmentResponse(BaseModel):
    """评估响应"""
    id: UUID = Field(..., description="评估ID")
    user_id: UUID = Field(..., description="用户ID")
    title: str = Field(..., description="评估标题")
    assessment_type: str = Field(..., description="评估类型")
    total_questions: int = Field(..., description="总题数")
    start_time: Optional[str] = Field(None, description="开始时间")
    end_time: Optional[str] = Field(None, description="结束时间")
    score: Optional[float] = Field(None, description="得分")
    percentage_score: Optional[float] = Field(None, description="百分比得分")
    is_passed: Optional[bool] = Field(None, description="是否通过")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class LearningGoalCreate(BaseModel):
    """创建学习目标请求"""
    title: str = Field(..., max_length=200, description="目标标题")
    description: Optional[str] = Field(None, description="目标描述")
    goal_type: str = Field(..., max_length=50, description="目标类型")
    target_value: float = Field(..., gt=0, description="目标值")
    unit: Optional[str] = Field(None, max_length=20, description="单位")
    target_date: str = Field(..., description="目标日期(YYYY-MM-DD)")
    configuration: Optional[Dict[str, Any]] = Field(default={}, description="目标配置")
    
    @field_validator('target_date')
    @classmethod
    def validate_target_date(cls, v):
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError('日期格式必须为YYYY-MM-DD')
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "完成数学课程",
                "description": "完成高中数学必修1的所有章节学习",
                "goal_type": "course_completion",
                "target_value": 10.0,
                "unit": "章节",
                "target_date": "2024-03-31",
                "configuration": {"auto_update": True, "reminder": True}
            }
        }


class LearningGoalUpdate(BaseModel):
    """更新学习目标请求"""
    current_value: float = Field(..., ge=0, description="当前值")
    
    class Config:
        json_schema_extra = {
            "example": {
                "current_value": 6.5
            }
        }


class LearningGoalResponse(BaseModel):
    """学习目标响应"""
    id: UUID = Field(..., description="目标ID")
    user_id: UUID = Field(..., description="用户ID")
    title: str = Field(..., description="目标标题")
    description: Optional[str] = Field(None, description="目标描述")
    goal_type: str = Field(..., description="目标类型")
    target_value: float = Field(..., description="目标值")
    current_value: float = Field(..., description="当前值")
    unit: Optional[str] = Field(None, description="单位")
    start_date: str = Field(..., description="开始日期")
    target_date: str = Field(..., description="目标日期")
    is_achieved: bool = Field(..., description="是否已达成")
    achieved_date: Optional[str] = Field(None, description="达成日期")
    progress_percentage: float = Field(..., description="进度百分比")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True
        
    def __init__(self, **data):
        super().__init__(**data)
        if not hasattr(self, 'progress_percentage'):
            self.progress_percentage = (self.current_value / self.target_value * 100) if self.target_value > 0 else 0


class SessionEndRequest(BaseModel):
    """结束学习会话请求"""
    performance_score: Optional[float] = Field(None, ge=0, le=100, description="表现分数")
    notes: Optional[str] = Field(None, description="学习笔记")
    final_analytics: Optional[Dict[str, Any]] = Field(None, description="最终分析数据")
    
    class Config:
        json_schema_extra = {
            "example": {
                "performance_score": 87.5,
                "notes": "本次学习掌握了二次函数的基本概念",
                "final_analytics": {
                    "total_interactions": 45,
                    "focus_time_percentage": 0.85,
                    "difficulty_areas": ["函数图像", "解析式"]
                }
            }
        }


class LearningDashboardResponse(BaseModel):
    """学习仪表板响应"""
    statistics: Dict[str, Any] = Field(..., description="统计数据")
    active_session: Optional[Dict[str, Any]] = Field(None, description="活跃会话")
    active_goals: List[Dict[str, Any]] = Field(..., description="活跃目标")
    recent_sessions: List[Dict[str, Any]] = Field(..., description="最近会话")
    recent_assessments: List[Dict[str, Any]] = Field(..., description="最近评估")
    study_streak: int = Field(..., description="学习连续天数")
    achievements: List[Dict[str, Any]] = Field(..., description="成就")
    
    class Config:
        json_schema_extra = {
            "example": {
                "statistics": {
                    "total_sessions": 25,
                    "completed_sessions": 22,
                    "completion_rate": 0.88,
                    "total_study_hours": 45.5,
                    "average_score": 82.3
                },
                "active_session": {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "status": "in_progress",
                    "progress_percentage": 65.0
                },
                "active_goals": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174001",
                        "title": "完成数学课程",
                        "progress": 70.0,
                        "days_left": 15
                    }
                ],
                "study_streak": 7,
                "achievements": [
                    {
                        "type": "consistency",
                        "title": "坚持不懈",
                        "badge": "🔥"
                    }
                ]
            }
        }


class LearningAnalyticsResponse(BaseModel):
    """学习分析响应"""
    overview: Dict[str, Any] = Field(..., description="概览统计")
    daily_progress: Dict[str, Any] = Field(..., description="每日进度")
    study_patterns: Dict[str, Any] = Field(..., description="学习习惯")
    performance_trend: Dict[str, Any] = Field(..., description="表现趋势")
    knowledge_mastery: Dict[str, Any] = Field(..., description="知识掌握情况")
    insights: List[str] = Field(..., description="学习洞察")
    
    class Config:
        json_schema_extra = {
            "example": {
                "overview": {
                    "total_sessions": 30,
                    "total_study_hours": 50.0,
                    "average_score": 85.2
                },
                "daily_progress": {
                    "2024-01-15": {"sessions": 2, "total_hours": 1.5, "average_score": 88.0}
                },
                "study_patterns": {
                    "most_active_hour": 19,
                    "average_session_duration": 1800
                },
                "performance_trend": {
                    "trend": "improving",
                    "improvement": 5.2
                },
                "insights": [
                    "学习表现持续改善，继续保持良好的学习状态",
                    "您习惯晚间学习，注意保证充足的睡眠"
                ]
            }
        }