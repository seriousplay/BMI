"""
教师管理数据模式
Teacher Management Schemas for API request/response validation
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import UUID
from pydantic import BaseModel, Field, field_validator

from app.models.teacher import ClassStatus, AssignmentType, AssignmentStatus, SubmissionStatus


class ClassCreate(BaseModel):
    """创建班级请求"""
    name: str = Field(..., min_length=1, max_length=100, description="班级名称")
    subject: str = Field(..., max_length=50, description="学科")
    grade_level: str = Field(..., max_length=20, description="年级")
    description: Optional[str] = Field(None, description="班级描述")
    max_students: int = Field(50, ge=1, le=200, description="最大学生数")
    class_code: Optional[str] = Field(None, max_length=20, description="班级代码")
    settings: Optional[Dict[str, Any]] = Field(default={}, description="班级设置")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "高一数学A班",
                "subject": "数学",
                "grade_level": "高一",
                "description": "重点班级，注重基础培养",
                "max_students": 40,
                "settings": {"allow_late_join": True, "require_approval": False}
            }
        }


class ClassUpdate(BaseModel):
    """更新班级请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="班级名称")
    description: Optional[str] = Field(None, description="班级描述")
    max_students: Optional[int] = Field(None, ge=1, le=200, description="最大学生数")
    status: Optional[ClassStatus] = Field(None, description="班级状态")
    settings: Optional[Dict[str, Any]] = Field(None, description="班级设置")


class ClassResponse(BaseModel):
    """班级响应"""
    id: UUID = Field(..., description="班级ID")
    name: str = Field(..., description="班级名称")
    class_code: str = Field(..., description="班级代码")
    subject: str = Field(..., description="学科")
    grade_level: str = Field(..., description="年级")
    description: Optional[str] = Field(None, description="班级描述")
    teacher_id: UUID = Field(..., description="教师ID")
    max_students: int = Field(..., description="最大学生数")
    status: ClassStatus = Field(..., description="班级状态")
    created_at: datetime = Field(..., description="创建时间")
    statistics: Optional[Dict[str, Any]] = Field(None, description="统计信息")
    
    class Config:
        from_attributes = True


class JoinClassRequest(BaseModel):
    """加入班级请求"""
    class_code: str = Field(..., min_length=1, max_length=20, description="班级代码")
    
    class Config:
        json_schema_extra = {
            "example": {
                "class_code": "ABC12345"
            }
        }


class ClassStudentResponse(BaseModel):
    """班级学生响应"""
    student_id: UUID = Field(..., description="学生ID")
    username: str = Field(..., description="用户名")
    real_name: Optional[str] = Field(None, description="真实姓名")
    role: str = Field(..., description="角色")
    joined_at: datetime = Field(..., description="加入时间")
    notes: Optional[str] = Field(None, description="备注")
    is_active: bool = Field(..., description="是否活跃")
    
    class Config:
        from_attributes = True


class AssignmentCreate(BaseModel):
    """创建作业请求"""
    title: str = Field(..., min_length=1, max_length=200, description="作业标题")
    assignment_type: AssignmentType = Field(..., description="作业类型")
    description: Optional[str] = Field(None, description="作业描述")
    due_date: Optional[datetime] = Field(None, description="截止时间")
    total_points: int = Field(100, ge=1, le=1000, description="总分")
    content: Optional[Dict[str, Any]] = Field(default={}, description="作业内容")
    instructions: Optional[str] = Field(None, description="作业说明")
    allow_late_submission: bool = Field(True, description="是否允许逾期提交")
    late_penalty_percent: int = Field(10, ge=0, le=100, description="逾期扣分比例")
    auto_publish: bool = Field(False, description="是否自动发布")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "第一章函数练习",
                "assignment_type": "homework",
                "description": "完成教材第一章所有练习题",
                "due_date": "2024-02-01T23:59:59Z",
                "total_points": 100,
                "content": {"questions": ["1", "2", "3"], "resources": []},
                "instructions": "请按时完成，注意解题步骤",
                "auto_publish": True
            }
        }


class AssignmentUpdate(BaseModel):
    """更新作业请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="作业标题")
    description: Optional[str] = Field(None, description="作业描述")
    due_date: Optional[datetime] = Field(None, description="截止时间")
    total_points: Optional[int] = Field(None, ge=1, le=1000, description="总分")
    content: Optional[Dict[str, Any]] = Field(None, description="作业内容")
    instructions: Optional[str] = Field(None, description="作业说明")
    status: Optional[AssignmentStatus] = Field(None, description="作业状态")


class AssignmentResponse(BaseModel):
    """作业响应"""
    id: UUID = Field(..., description="作业ID")
    title: str = Field(..., description="作业标题")
    description: Optional[str] = Field(None, description="作业描述")
    assignment_type: AssignmentType = Field(..., description="作业类型")
    class_id: UUID = Field(..., description="班级ID")
    teacher_id: UUID = Field(..., description="教师ID")
    due_date: Optional[datetime] = Field(None, description="截止时间")
    total_points: int = Field(..., description="总分")
    status: AssignmentStatus = Field(..., description="作业状态")
    published_at: Optional[datetime] = Field(None, description="发布时间")
    submission_count: int = Field(..., description="提交数量")
    graded_count: int = Field(..., description="已评分数量")
    created_at: datetime = Field(..., description="创建时间")
    is_overdue: Optional[bool] = Field(None, description="是否过期")
    
    class Config:
        from_attributes = True
        
    def __init__(self, **data):
        super().__init__(**data)
        # 计算是否过期
        if self.due_date and not hasattr(self, 'is_overdue'):
            self.is_overdue = datetime.utcnow() > self.due_date


class SubmissionCreate(BaseModel):
    """创建作业提交请求"""
    content: Optional[Dict[str, Any]] = Field(default={}, description="提交内容")
    attachments: Optional[Dict[str, Any]] = Field(default={}, description="附件信息")
    submission_text: Optional[str] = Field(None, description="提交文本")
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": {"answers": {"q1": "答案1", "q2": "答案2"}},
                "attachments": {"files": ["file1.pdf", "file2.jpg"]},
                "submission_text": "这是我的作业答案解释..."
            }
        }


class SubmissionGradeRequest(BaseModel):
    """作业评分请求"""
    score: int = Field(..., ge=0, description="得分")
    feedback: Optional[str] = Field(None, description="反馈")
    grading_details: Optional[Dict[str, Any]] = Field(default={}, description="评分详情")
    
    @field_validator('score')
    @classmethod
    def validate_score(cls, v):
        if v < 0:
            raise ValueError('分数不能为负数')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "score": 85,
                "feedback": "整体完成良好，注意第三题的解题步骤",
                "grading_details": {
                    "question_scores": {"q1": 20, "q2": 30, "q3": 35},
                    "bonus_points": 0,
                    "deductions": []
                }
            }
        }


class SubmissionResponse(BaseModel):
    """作业提交响应"""
    id: UUID = Field(..., description="提交ID")
    assignment_id: UUID = Field(..., description="作业ID")
    student_id: UUID = Field(..., description="学生ID")
    student_name: Optional[str] = Field(None, description="学生姓名")
    submitted_at: datetime = Field(..., description="提交时间")
    is_late: bool = Field(..., description="是否逾期")
    status: SubmissionStatus = Field(..., description="提交状态")
    score: Optional[int] = Field(None, description="得分")
    grade_percentage: Optional[int] = Field(None, description="成绩百分比")
    feedback: Optional[str] = Field(None, description="教师反馈")
    attempt_number: int = Field(..., description="尝试次数")
    graded_at: Optional[datetime] = Field(None, description="评分时间")
    
    class Config:
        from_attributes = True


class TeacherProfileCreate(BaseModel):
    """创建教师档案请求"""
    employee_id: Optional[str] = Field(None, max_length=50, description="工号")
    department: Optional[str] = Field(None, max_length=100, description="部门")
    title: Optional[str] = Field(None, max_length=50, description="职称")
    specializations: Optional[List[str]] = Field(default=[], description="专业领域")
    years_of_experience: Optional[int] = Field(None, ge=0, description="教学年限")
    education_background: Optional[Dict[str, Any]] = Field(default={}, description="教育背景")
    certifications: Optional[Dict[str, Any]] = Field(default={}, description="资格证书")
    office_location: Optional[str] = Field(None, max_length=100, description="办公室位置")
    office_hours: Optional[Dict[str, Any]] = Field(default={}, description="办公时间")
    bio: Optional[str] = Field(None, description="个人简介")
    research_interests: Optional[str] = Field(None, description="研究兴趣")
    
    class Config:
        json_schema_extra = {
            "example": {
                "employee_id": "T001",
                "department": "数学教研组",
                "title": "高级教师",
                "specializations": ["高中数学", "竞赛辅导"],
                "years_of_experience": 10,
                "education_background": {
                    "degree": "硕士",
                    "major": "数学教育",
                    "university": "师范大学"
                },
                "office_location": "教学楼3楼301",
                "office_hours": {"monday": "14:00-16:00", "wednesday": "14:00-16:00"}
            }
        }


class TeacherProfileResponse(BaseModel):
    """教师档案响应"""
    id: UUID = Field(..., description="档案ID")
    user_id: UUID = Field(..., description="用户ID")
    employee_id: Optional[str] = Field(None, description="工号")
    department: Optional[str] = Field(None, description="部门")
    title: Optional[str] = Field(None, description="职称")
    specializations: List[str] = Field(..., description="专业领域")
    years_of_experience: Optional[int] = Field(None, description="教学年限")
    education_background: Dict[str, Any] = Field(..., description="教育背景")
    office_location: Optional[str] = Field(None, description="办公室位置")
    bio: Optional[str] = Field(None, description="个人简介")
    total_classes: int = Field(..., description="总班级数")
    total_students: int = Field(..., description="总学生数")
    average_rating: Optional[int] = Field(None, description="平均评分")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class TeacherNotificationResponse(BaseModel):
    """教师通知响应"""
    id: UUID = Field(..., description="通知ID")
    title: str = Field(..., description="通知标题")
    message: str = Field(..., description="通知内容")
    notification_type: str = Field(..., description="通知类型")
    priority: str = Field(..., description="优先级")
    is_read: bool = Field(..., description="是否已读")
    read_at: Optional[datetime] = Field(None, description="阅读时间")
    related_id: Optional[UUID] = Field(None, description="相关对象ID")
    related_type: Optional[str] = Field(None, description="相关对象类型")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class TeacherDashboardResponse(BaseModel):
    """教师仪表板响应"""
    statistics: Dict[str, Any] = Field(..., description="统计信息")
    recent_assignments: List[Dict[str, Any]] = Field(..., description="最近作业")
    class_overview: List[Dict[str, Any]] = Field(..., description="班级概览")
    
    class Config:
        json_schema_extra = {
            "example": {
                "statistics": {
                    "total_classes": 3,
                    "total_students": 120,
                    "total_assignments": 15,
                    "pending_grading": 8,
                    "unread_notifications": 3
                },
                "recent_assignments": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "title": "第一章练习",
                        "assignment_type": "homework",
                        "status": "published",
                        "due_date": "2024-02-01T23:59:59Z",
                        "submission_count": 35,
                        "graded_count": 20
                    }
                ],
                "class_overview": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174001",
                        "name": "高一数学A班",
                        "subject": "数学",
                        "student_count": 40
                    }
                ]
            }
        }


class AssignmentSubmissionsResponse(BaseModel):
    """作业提交情况响应"""
    assignment: Dict[str, Any] = Field(..., description="作业信息")
    statistics: Dict[str, Any] = Field(..., description="统计信息")
    submissions: List[Dict[str, Any]] = Field(..., description="提交列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "assignment": {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "title": "第一章练习",
                    "due_date": "2024-02-01T23:59:59Z",
                    "total_points": 100
                },
                "statistics": {
                    "total_students": 40,
                    "submitted_count": 35,
                    "graded_count": 20,
                    "late_count": 3,
                    "submission_rate": 0.875,
                    "average_score": 82.5
                },
                "submissions": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174002",
                        "student_id": "123e4567-e89b-12d3-a456-426614174003",
                        "student_name": "张三",
                        "submitted_at": "2024-01-31T20:30:00Z",
                        "is_late": False,
                        "status": "graded",
                        "score": 85,
                        "grade_percentage": 85
                    }
                ]
            }
        }


class BulkGradeRequest(BaseModel):
    """批量评分请求"""
    grades: List[Dict[str, Any]] = Field(..., description="评分列表")
    
    @field_validator('grades')
    @classmethod
    def validate_grades(cls, v):
        for grade in v:
            if 'submission_id' not in grade or 'score' not in grade:
                raise ValueError('每个评分项必须包含submission_id和score')
            if grade['score'] < 0:
                raise ValueError('分数不能为负数')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "grades": [
                    {
                        "submission_id": "123e4567-e89b-12d3-a456-426614174000",
                        "score": 85,
                        "feedback": "完成良好"
                    },
                    {
                        "submission_id": "123e4567-e89b-12d3-a456-426614174001",
                        "score": 90,
                        "feedback": "优秀"
                    }
                ]
            }
        }