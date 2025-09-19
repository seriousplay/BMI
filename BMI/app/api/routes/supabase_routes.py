"""
Supabase集成的FastAPI路由
FastAPI Routes for Supabase Integration
"""

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

from app.services.supabase_service import supabase_service

# 创建路由器
router = APIRouter(prefix="/api/supabase", tags=["supabase"])

# 安全认证
security = HTTPBearer()

# Pydantic模型定义
class UserProfileCreate(BaseModel):
    email: str = Field(..., description="用户邮箱")
    password: str = Field(..., min_length=6, description="用户密码")
    full_name: str = Field(..., description="用户全名")
    phone: Optional[str] = Field(None, description="手机号")
    school_id: Optional[str] = Field(None, description="学校ID")

class SchoolCreate(BaseModel):
    name: str = Field(..., description="学校名称")
    address: Optional[str] = Field(None, description="学校地址")
    phone: Optional[str] = Field(None, description="学校电话")
    email: Optional[str] = Field(None, description="学校邮箱")
    school_type: str = Field(..., description="学校类型")

class ClassCreate(BaseModel):
    name: str = Field(..., description="班级名称")
    grade: str = Field(..., description="年级")
    subject: str = Field(..., description="学科")
    school_id: str = Field(..., description="学校ID")
    description: Optional[str] = Field(None, description="班级描述")

class CourseCreate(BaseModel):
    title: str = Field(..., description="课程标题")
    description: Optional[str] = Field(None, description="课程描述")
    subject: str = Field(..., description="学科")
    grade: str = Field(..., description="年级")
    duration: int = Field(45, description="课程时长(分钟)")
    difficulty_level: int = Field(1, ge=1, le=5, description="难度等级")
    content: Optional[Dict[str, Any]] = Field(None, description="课程内容")
    objectives: Optional[Dict[str, Any]] = Field(None, description="学习目标")

class AssignmentCreate(BaseModel):
    title: str = Field(..., description="作业标题")
    description: Optional[str] = Field(None, description="作业描述")
    instructions: Optional[str] = Field(None, description="作业说明")
    class_id: str = Field(..., description="班级ID")
    due_date: datetime = Field(..., description="截止日期")
    total_points: int = Field(100, description="总分")

class SubmissionCreate(BaseModel):
    assignment_id: str = Field(..., description="作业ID")
    content: Optional[str] = Field(None, description="提交内容")
    attachments: Optional[Dict[str, Any]] = Field(None, description="附件信息")

class ProgressUpdate(BaseModel):
    progress_percent: int = Field(..., ge=0, le=100, description="进度百分比")
    current_score: float = Field(..., ge=0, description="当前成绩")
    time_spent: int = Field(..., ge=0, description="学习时间(分钟)")
    engagement_score: int = Field(..., ge=0, le=100, description="参与度评分")

# 工具函数
async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """从JWT token获取用户ID (简化版)"""
    # TODO: 实际项目中需要验证JWT token
    # 这里先返回一个示例用户ID用于测试
    return "user-123-example"

# 健康检查路由
@router.get("/health")
async def health_check():
    """Supabase连接健康检查"""
    result = await supabase_service.health_check()
    if result["status"] == "healthy":
        return result
    else:
        raise HTTPException(status_code=503, detail=result)

# 用户管理路由
@router.post("/users/register", response_model=Dict[str, Any])
async def register_user(user_data: UserProfileCreate):
    """注册新用户"""
    result = await supabase_service.create_user_profile(user_data.dict())
    if result["success"]:
        return {"message": "用户注册成功", "data": result}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/users/profile", response_model=Dict[str, Any])
async def get_user_profile(user_id: str = Depends(get_current_user_id)):
    """获取用户档案"""
    profile = await supabase_service.get_user_profile(user_id)
    if profile:
        return {"data": profile}
    else:
        raise HTTPException(status_code=404, detail="用户档案未找到")

# 学校管理路由
@router.get("/schools", response_model=List[Dict[str, Any]])
async def get_schools():
    """获取所有学校"""
    schools = await supabase_service.get_schools()
    return schools

@router.post("/schools", response_model=Dict[str, Any])
async def create_school(school_data: SchoolCreate):
    """创建学校 (需要管理员权限)"""
    result = await supabase_service.create_school(school_data.dict())
    if result["success"]:
        return {"message": "学校创建成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

# 班级管理路由
@router.post("/classes", response_model=Dict[str, Any])
async def create_class(class_data: ClassCreate, teacher_id: str = Depends(get_current_user_id)):
    """创建班级 (教师)"""
    result = await supabase_service.create_class(class_data.dict(), teacher_id)
    if result["success"]:
        return {"message": "班级创建成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/classes/teacher", response_model=List[Dict[str, Any]])
async def get_teacher_classes(teacher_id: str = Depends(get_current_user_id)):
    """获取教师的班级列表"""
    classes = await supabase_service.get_teacher_classes(teacher_id)
    return classes

@router.get("/classes/student", response_model=List[Dict[str, Any]])
async def get_student_classes(student_id: str = Depends(get_current_user_id)):
    """获取学生加入的班级列表"""
    classes = await supabase_service.get_student_classes(student_id)
    return classes

@router.post("/classes/join", response_model=Dict[str, Any])
async def join_class(classroom_code: str, student_id: str = Depends(get_current_user_id)):
    """学生加入班级"""
    result = await supabase_service.join_class(student_id, classroom_code)
    if result["success"]:
        return {"message": "加入班级成功", "class": result["class"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

# 课程管理路由
@router.post("/courses", response_model=Dict[str, Any])
async def create_course(course_data: CourseCreate, teacher_id: str = Depends(get_current_user_id)):
    """创建课程"""
    result = await supabase_service.create_course(course_data.dict(), teacher_id)
    if result["success"]:
        return {"message": "课程创建成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/courses", response_model=List[Dict[str, Any]])
async def get_courses(
    teacher_id: Optional[str] = None,
    subject: Optional[str] = None,
    grade: Optional[str] = None
):
    """获取课程列表"""
    courses = await supabase_service.get_courses(teacher_id, subject, grade)
    return courses

@router.get("/courses/my", response_model=List[Dict[str, Any]])
async def get_my_courses(teacher_id: str = Depends(get_current_user_id)):
    """获取我的课程"""
    courses = await supabase_service.get_courses(teacher_id=teacher_id)
    return courses

# 作业管理路由
@router.post("/assignments", response_model=Dict[str, Any])
async def create_assignment(assignment_data: AssignmentCreate, teacher_id: str = Depends(get_current_user_id)):
    """创建作业"""
    result = await supabase_service.create_assignment(assignment_data.dict(), teacher_id)
    if result["success"]:
        return {"message": "作业创建成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/assignments/class/{class_id}", response_model=List[Dict[str, Any]])
async def get_class_assignments(class_id: str):
    """获取班级作业列表"""
    assignments = await supabase_service.get_class_assignments(class_id)
    return assignments

@router.post("/assignments/submit", response_model=Dict[str, Any])
async def submit_assignment(submission_data: SubmissionCreate, student_id: str = Depends(get_current_user_id)):
    """提交作业"""
    result = await supabase_service.submit_assignment(submission_data.dict(), student_id)
    if result["success"]:
        return {"message": "作业提交成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

# 学习进度路由
@router.put("/progress/{class_id}/{subject}", response_model=Dict[str, Any])
async def update_learning_progress(
    class_id: str,
    subject: str,
    progress_data: ProgressUpdate,
    student_id: str = Depends(get_current_user_id)
):
    """更新学习进度"""
    result = await supabase_service.update_learning_progress(
        student_id, class_id, subject, progress_data.dict()
    )
    if result["success"]:
        return {"message": "学习进度更新成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/progress/student", response_model=List[Dict[str, Any]])
async def get_student_progress(student_id: str = Depends(get_current_user_id)):
    """获取学生学习进度"""
    progress = await supabase_service.get_student_progress(student_id)
    return progress

# 数据分析路由
@router.post("/analytics", response_model=Dict[str, Any])
async def save_analytics(
    entity_type: str,
    entity_id: str,
    metric_type: str,
    metric_data: Dict[str, Any]
):
    """保存分析数据"""
    result = await supabase_service.save_analytics_data(entity_type, entity_id, metric_type, metric_data)
    if result["success"]:
        return {"message": "分析数据保存成功", "data": result["data"]}
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/analytics/{entity_type}/{entity_id}", response_model=List[Dict[str, Any]])
async def get_analytics(entity_type: str, entity_id: str, metric_type: Optional[str] = None):
    """获取分析数据"""
    analytics = await supabase_service.get_analytics_data(entity_type, entity_id, metric_type)
    return analytics