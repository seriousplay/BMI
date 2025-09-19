"""
Supabase服务层
Supabase Service Layer for BMI Project
"""

import os
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import uuid

from supabase_config import get_supabase_client, get_supabase_admin_client
from supabase import Client


class SupabaseService:
    """Supabase数据库服务类"""
    
    def __init__(self):
        self.client = get_supabase_client()
        self.admin_client = get_supabase_admin_client()
    
    # 用户管理
    async def create_user_profile(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建用户档案"""
        try:
            # 首先创建用户认证记录
            auth_response = self.client.auth.sign_up({
                "email": user_data["email"],
                "password": user_data["password"]
            })
            
            if auth_response.user:
                # 创建用户档案
                profile_data = {
                    "user_id": auth_response.user.id,
                    "full_name": user_data["full_name"],
                    "phone": user_data.get("phone"),
                    "school_id": user_data.get("school_id")
                }
                
                profile_response = self.client.table('profiles').insert(profile_data).execute()
                
                return {
                    "success": True,
                    "user_id": auth_response.user.id,
                    "profile": profile_response.data[0] if profile_response.data else None
                }
            else:
                return {"success": False, "error": "Failed to create user"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """获取用户档案"""
        try:
            response = self.client.table('profiles').select('*').eq('user_id', user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"获取用户档案失败: {e}")
            return None
    
    # 学校管理
    async def get_schools(self) -> List[Dict[str, Any]]:
        """获取所有学校"""
        try:
            response = self.client.table('schools').select('*').execute()
            return response.data or []
        except Exception as e:
            print(f"获取学校列表失败: {e}")
            return []
    
    async def create_school(self, school_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建学校"""
        try:
            response = self.admin_client.table('schools').insert(school_data).execute()
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # 班级管理
    async def create_class(self, class_data: Dict[str, Any], teacher_id: str) -> Dict[str, Any]:
        """创建班级"""
        try:
            # 生成班级邀请码
            classroom_code = await self._generate_classroom_code()
            
            class_info = {
                **class_data,
                "teacher_id": teacher_id,
                "classroom_code": classroom_code
            }
            
            response = self.client.table('classes').insert(class_info).execute()
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_teacher_classes(self, teacher_id: str) -> List[Dict[str, Any]]:
        """获取教师的所有班级"""
        try:
            response = self.client.table('classes').select('*').eq('teacher_id', teacher_id).eq('is_active', True).execute()
            return response.data or []
        except Exception as e:
            print(f"获取教师班级失败: {e}")
            return []
    
    async def get_student_classes(self, student_id: str) -> List[Dict[str, Any]]:
        """获取学生加入的所有班级"""
        try:
            # 通过班级成员关系表获取学生的班级
            response = self.client.table('class_members').select(
                'classes(*)'
            ).eq('student_id', student_id).eq('is_active', True).execute()
            
            return [member['classes'] for member in response.data] if response.data else []
        except Exception as e:
            print(f"获取学生班级失败: {e}")
            return []
    
    async def join_class(self, student_id: str, classroom_code: str) -> Dict[str, Any]:
        """学生加入班级"""
        try:
            # 根据邀请码查找班级
            class_response = self.client.table('classes').select('*').eq('classroom_code', classroom_code).execute()
            
            if not class_response.data:
                return {"success": False, "error": "班级邀请码不存在"}
            
            class_info = class_response.data[0]
            
            # 检查是否已经加入
            existing = self.client.table('class_members').select('*').eq(
                'class_id', class_info['id']
            ).eq('student_id', student_id).execute()
            
            if existing.data:
                return {"success": False, "error": "已经加入该班级"}
            
            # 添加成员关系
            member_data = {
                "class_id": class_info['id'],
                "student_id": student_id
            }
            
            response = self.client.table('class_members').insert(member_data).execute()
            
            # 更新班级人数
            new_count = class_info['student_count'] + 1
            self.client.table('classes').update({
                'student_count': new_count
            }).eq('id', class_info['id']).execute()
            
            return {"success": True, "class": class_info}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # 课程管理
    async def create_course(self, course_data: Dict[str, Any], teacher_id: str) -> Dict[str, Any]:
        """创建课程"""
        try:
            course_info = {
                **course_data,
                "teacher_id": teacher_id
            }
            
            response = self.client.table('courses').insert(course_info).execute()
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_courses(self, teacher_id: Optional[str] = None, subject: Optional[str] = None, grade: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取课程列表"""
        try:
            query = self.client.table('courses').select('*')
            
            if teacher_id:
                query = query.eq('teacher_id', teacher_id)
            if subject:
                query = query.eq('subject', subject)
            if grade:
                query = query.eq('grade', grade)
            
            response = query.execute()
            return response.data or []
        except Exception as e:
            print(f"获取课程列表失败: {e}")
            return []
    
    # 作业管理
    async def create_assignment(self, assignment_data: Dict[str, Any], teacher_id: str) -> Dict[str, Any]:
        """创建作业"""
        try:
            assignment_info = {
                **assignment_data,
                "teacher_id": teacher_id
            }
            
            response = self.client.table('assignments').insert(assignment_info).execute()
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_class_assignments(self, class_id: str) -> List[Dict[str, Any]]:
        """获取班级作业列表"""
        try:
            response = self.client.table('assignments').select('*').eq('class_id', class_id).execute()
            return response.data or []
        except Exception as e:
            print(f"获取班级作业失败: {e}")
            return []
    
    async def submit_assignment(self, submission_data: Dict[str, Any], student_id: str) -> Dict[str, Any]:
        """提交作业"""
        try:
            submission_info = {
                **submission_data,
                "student_id": student_id
            }
            
            response = self.client.table('submissions').insert(submission_info).execute()
            
            # 更新作业提交统计
            assignment_id = submission_data['assignment_id']
            assignment = self.client.table('assignments').select('submitted_count').eq('id', assignment_id).execute()
            
            if assignment.data:
                new_count = assignment.data[0]['submitted_count'] + 1
                self.client.table('assignments').update({
                    'submitted_count': new_count
                }).eq('id', assignment_id).execute()
            
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # 学习进度管理
    async def update_learning_progress(self, student_id: str, class_id: str, subject: str, progress_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新学习进度"""
        try:
            # 检查是否已存在进度记录
            existing = self.client.table('learning_progress').select('*').eq(
                'student_id', student_id
            ).eq('class_id', class_id).eq('subject', subject).execute()
            
            progress_info = {
                **progress_data,
                "student_id": student_id,
                "class_id": class_id,
                "subject": subject,
                "last_activity_at": datetime.now(timezone.utc).isoformat()
            }
            
            if existing.data:
                # 更新现有记录
                response = self.client.table('learning_progress').update(progress_info).eq(
                    'student_id', student_id
                ).eq('class_id', class_id).eq('subject', subject).execute()
            else:
                # 创建新记录
                response = self.client.table('learning_progress').insert(progress_info).execute()
            
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_student_progress(self, student_id: str) -> List[Dict[str, Any]]:
        """获取学生学习进度"""
        try:
            response = self.client.table('learning_progress').select(
                '*, classes(name, subject), courses(title)'
            ).eq('student_id', student_id).execute()
            return response.data or []
        except Exception as e:
            print(f"获取学生进度失败: {e}")
            return []
    
    # 数据分析
    async def save_analytics_data(self, entity_type: str, entity_id: str, metric_type: str, metric_data: Dict[str, Any]) -> Dict[str, Any]:
        """保存分析数据"""
        try:
            analytics_info = {
                "entity_type": entity_type,
                "entity_id": entity_id,
                "metric_type": metric_type,
                "metric_data": metric_data
            }
            
            response = self.admin_client.table('analytics').insert(analytics_info).execute()
            return {"success": True, "data": response.data[0] if response.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_analytics_data(self, entity_type: str, entity_id: str, metric_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取分析数据"""
        try:
            query = self.client.table('analytics').select('*').eq('entity_type', entity_type).eq('entity_id', entity_id)
            
            if metric_type:
                query = query.eq('metric_type', metric_type)
            
            response = query.execute()
            return response.data or []
        except Exception as e:
            print(f"获取分析数据失败: {e}")
            return []
    
    # 工具方法
    async def _generate_classroom_code(self) -> str:
        """生成唯一的班级邀请码"""
        import hashlib
        import random
        
        while True:
            # 生成6位随机码
            code = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=6))
            
            # 检查是否重复
            existing = self.client.table('classes').select('id').eq('classroom_code', code).execute()
            if not existing.data:
                return code
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            # 简单查询测试连接
            response = self.client.table('schools').select('id').limit(1).execute()
            return {
                "status": "healthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "tables_accessible": True
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "error": str(e),
                "tables_accessible": False
            }


# 创建全局实例
supabase_service = SupabaseService()