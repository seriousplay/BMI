"""
教师管理系统单元测试
Teacher Management System Unit Tests
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from uuid import uuid4

from app.services.teacher_service import TeacherManagementService
from app.repositories.teacher_repository import ClassRepository, AssignmentRepository
from app.models.teacher import ClassStatus, AssignmentType, AssignmentStatus, SubmissionStatus
from app.models.user import User


@pytest.mark.asyncio
class TestTeacherManagementService:
    """教师管理服务测试"""
    
    async def test_create_class(self, async_session: AsyncSession, test_teacher):
        """测试创建班级"""
        service = TeacherManagementService(async_session)
        
        class_data = {
            "class_name": "高一数学A班",
            "subject": "数学",
            "grade": "高一",
            "description": "重点班级",
            "max_students": 30
        }
        
        created_class = await service.create_class(
            teacher_id=test_teacher.id,
            **class_data
        )
        
        assert created_class["class_name"] == "高一数学A班"
        assert created_class["subject"] == "数学"
        assert created_class["teacher_id"] == str(test_teacher.id)
        assert created_class["max_students"] == 30
        assert created_class["status"] == ClassStatus.ACTIVE
        assert "class_id" in created_class
    
    async def test_get_teacher_classes(self, async_session: AsyncSession, test_teacher):
        """测试获取教师班级列表"""
        service = TeacherManagementService(async_session)
        
        # 创建几个班级
        await service.create_class(test_teacher.id, "数学A班", "数学", "高一")
        await service.create_class(test_teacher.id, "数学B班", "数学", "高一")
        
        classes = await service.get_teacher_classes(test_teacher.id)
        
        assert len(classes) >= 2
        assert any(cls["class_name"] == "数学A班" for cls in classes)
        assert any(cls["class_name"] == "数学B班" for cls in classes)
        
        for cls in classes:
            assert cls["teacher_id"] == str(test_teacher.id)
    
    async def test_add_student_to_class(self, async_session: AsyncSession, test_teacher, test_user):
        """测试添加学生到班级"""
        service = TeacherManagementService(async_session)
        
        # 创建班级
        created_class = await service.create_class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一"
        )
        
        # 添加学生
        enrollment = await service.add_student_to_class(
            class_id=created_class["class_id"],
            student_id=test_user.id,
            teacher_id=test_teacher.id
        )
        
        assert enrollment["class_id"] == created_class["class_id"]
        assert enrollment["student_id"] == str(test_user.id)
        assert enrollment["joined_at"] is not None
    
    async def test_get_class_students(self, async_session: AsyncSession, test_teacher, test_user):
        """测试获取班级学生列表"""
        from app.models.user import User
        from app.core.security import get_password_hash
        
        # 创建另一个学生
        student2 = User(
            username="student2",
            email="student2@example.com",
            hashed_password=get_password_hash("password"),
            real_name="学生二",
            role="student"
        )
        async_session.add(student2)
        await async_session.commit()
        await async_session.refresh(student2)
        
        service = TeacherManagementService(async_session)
        
        # 创建班级
        created_class = await service.create_class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一"
        )
        
        # 添加学生
        await service.add_student_to_class(created_class["class_id"], test_user.id, test_teacher.id)
        await service.add_student_to_class(created_class["class_id"], student2.id, test_teacher.id)
        
        # 获取学生列表
        students = await service.get_class_students(created_class["class_id"])
        
        assert len(students) == 2
        student_names = [s["real_name"] for s in students]
        assert "测试用户" in student_names
        assert "学生二" in student_names
    
    async def test_create_assignment(self, async_session: AsyncSession, test_teacher):
        """测试创建作业"""
        from app.models.course import Course, Lesson, Subject, DifficultyLevel
        from app.models.teacher import Class
        
        # 创建课程和课时
        course = Course(
            title="高一数学",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE
        )
        async_session.add(course)
        await async_session.flush()
        
        lesson = Lesson(
            course_id=course.id,
            title="函数基础",
            sequence_order=1
        )
        async_session.add(lesson)
        await async_session.flush()
        
        # 创建班级
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一",
            status=ClassStatus.ACTIVE
        )
        async_session.add(class_obj)
        await async_session.commit()
        await async_session.refresh(class_obj)
        
        service = TeacherManagementService(async_session)
        
        assignment = await service.create_assignment(
            teacher_id=test_teacher.id,
            class_id=class_obj.id,
            title="函数练习题",
            description="完成教材第3章练习题",
            assignment_type=AssignmentType.HOMEWORK,
            course_id=course.id,
            lesson_id=lesson.id,
            due_date=datetime.utcnow() + timedelta(days=7),
            total_points=100,
            instructions="请认真完成每一道题目"
        )
        
        assert assignment["title"] == "函数练习题"
        assert assignment["assignment_type"] == AssignmentType.HOMEWORK
        assert assignment["total_points"] == 100
        assert assignment["teacher_id"] == str(test_teacher.id)
        assert assignment["class_id"] == str(class_obj.id)
        assert "assignment_id" in assignment
    
    async def test_get_class_assignments(self, async_session: AsyncSession, test_teacher):
        """测试获取班级作业列表"""
        from app.models.teacher import Class
        
        # 创建班级
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一",
            status=ClassStatus.ACTIVE
        )
        async_session.add(class_obj)
        await async_session.commit()
        await async_session.refresh(class_obj)
        
        service = TeacherManagementService(async_session)
        
        # 创建作业
        await service.create_assignment(
            teacher_id=test_teacher.id,
            class_id=class_obj.id,
            title="作业1",
            description="第一次作业",
            assignment_type=AssignmentType.HOMEWORK,
            due_date=datetime.utcnow() + timedelta(days=3),
            total_points=50
        )
        
        await service.create_assignment(
            teacher_id=test_teacher.id,
            class_id=class_obj.id,
            title="作业2",
            description="第二次作业",
            assignment_type=AssignmentType.QUIZ,
            due_date=datetime.utcnow() + timedelta(days=5),
            total_points=80
        )
        
        assignments = await service.get_class_assignments(class_obj.id)
        
        assert len(assignments) >= 2
        titles = [a["title"] for a in assignments]
        assert "作业1" in titles
        assert "作业2" in titles
    
    async def test_submit_assignment(self, async_session: AsyncSession, test_teacher, test_user):
        """测试提交作业"""
        from app.models.teacher import Class, Assignment
        
        # 创建班级和作业
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一",
            status=ClassStatus.ACTIVE
        )
        async_session.add(class_obj)
        await async_session.flush()
        
        assignment = Assignment(
            teacher_id=test_teacher.id,
            class_id=class_obj.id,
            title="测试作业",
            description="测试作业描述",
            assignment_type=AssignmentType.HOMEWORK,
            due_date=datetime.utcnow() + timedelta(days=7),
            total_points=100,
            status=AssignmentStatus.PUBLISHED
        )
        async_session.add(assignment)
        await async_session.commit()
        await async_session.refresh(assignment)
        
        service = TeacherManagementService(async_session)
        
        submission = await service.submit_assignment(
            assignment_id=assignment.id,
            student_id=test_user.id,
            submission_content="这是我的作业答案",
            submission_files=["answer1.pdf", "answer2.txt"]
        )
        
        assert submission["assignment_id"] == str(assignment.id)
        assert submission["student_id"] == str(test_user.id)
        assert submission["submission_content"] == "这是我的作业答案"
        assert submission["submission_files"] == ["answer1.pdf", "answer2.txt"]
        assert submission["status"] == SubmissionStatus.SUBMITTED
    
    async def test_grade_submission(self, async_session: AsyncSession, test_teacher, test_user):
        """测试评分作业"""
        from app.models.teacher import Class, Assignment, AssignmentSubmission
        
        # 创建测试数据
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一",
            status=ClassStatus.ACTIVE
        )
        async_session.add(class_obj)
        await async_session.flush()
        
        assignment = Assignment(
            teacher_id=test_teacher.id,
            class_id=class_obj.id,
            title="测试作业",
            assignment_type=AssignmentType.HOMEWORK,
            due_date=datetime.utcnow() + timedelta(days=7),
            total_points=100,
            status=AssignmentStatus.PUBLISHED
        )
        async_session.add(assignment)
        await async_session.flush()
        
        submission = AssignmentSubmission(
            assignment_id=assignment.id,
            student_id=test_user.id,
            submission_content="学生答案",
            status=SubmissionStatus.SUBMITTED
        )
        async_session.add(submission)
        await async_session.commit()
        await async_session.refresh(submission)
        
        service = TeacherManagementService(async_session)
        
        graded = await service.grade_submission(
            submission_id=submission.id,
            teacher_id=test_teacher.id,
            points_earned=85,
            feedback="做得很好，但还有改进空间"
        )
        
        assert graded["points_earned"] == 85
        assert graded["feedback"] == "做得很好，但还有改进空间"
        assert graded["status"] == SubmissionStatus.GRADED
        assert graded["graded_at"] is not None
    
    async def test_get_assignment_submissions(self, async_session: AsyncSession, test_teacher, test_user):
        """测试获取作业提交列表"""
        from app.models.teacher import Class, Assignment, AssignmentSubmission
        from app.models.user import User
        from app.core.security import get_password_hash
        
        # 创建另一个学生
        student2 = User(
            username="student2",
            email="student2@example.com",
            hashed_password=get_password_hash("password"),
            real_name="学生二",
            role="student"
        )
        async_session.add(student2)
        await async_session.flush()
        
        # 创建班级和作业
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一",
            status=ClassStatus.ACTIVE
        )
        async_session.add(class_obj)
        await async_session.flush()
        
        assignment = Assignment(
            teacher_id=test_teacher.id,
            class_id=class_obj.id,
            title="测试作业",
            assignment_type=AssignmentType.HOMEWORK,
            total_points=100,
            status=AssignmentStatus.PUBLISHED
        )
        async_session.add(assignment)
        await async_session.flush()
        
        # 创建提交
        submission1 = AssignmentSubmission(
            assignment_id=assignment.id,
            student_id=test_user.id,
            submission_content="答案1",
            status=SubmissionStatus.SUBMITTED
        )
        submission2 = AssignmentSubmission(
            assignment_id=assignment.id,
            student_id=student2.id,
            submission_content="答案2",
            status=SubmissionStatus.SUBMITTED
        )
        async_session.add_all([submission1, submission2])
        await async_session.commit()
        
        service = TeacherManagementService(async_session)
        
        submissions = await service.get_assignment_submissions(assignment.id)
        
        assert len(submissions) == 2
        contents = [s["submission_content"] for s in submissions]
        assert "答案1" in contents
        assert "答案2" in contents
    
    async def test_get_class_statistics(self, async_session: AsyncSession, test_teacher):
        """测试获取班级统计"""
        from app.models.teacher import Class
        
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一",
            status=ClassStatus.ACTIVE
        )
        async_session.add(class_obj)
        await async_session.commit()
        await async_session.refresh(class_obj)
        
        service = TeacherManagementService(async_session)
        
        stats = await service.get_class_statistics(class_obj.id)
        
        assert "total_students" in stats
        assert "active_assignments" in stats
        assert "completed_assignments" in stats
        assert "average_grade" in stats
        assert "submission_rate" in stats
        assert isinstance(stats["total_students"], int)


@pytest.mark.asyncio
class TestClassRepository:
    """班级仓库测试"""
    
    async def test_create_class(self, async_session: AsyncSession, test_teacher):
        """测试创建班级"""
        repo = ClassRepository(async_session)
        
        class_data = {
            "teacher_id": test_teacher.id,
            "class_name": "高一物理班",
            "subject": "物理",
            "grade": "高一",
            "description": "重点物理班",
            "max_students": 25,
            "status": ClassStatus.ACTIVE
        }
        
        created_class = await repo.create(class_data)
        
        assert created_class.teacher_id == test_teacher.id
        assert created_class.class_name == "高一物理班"
        assert created_class.subject == "物理"
        assert created_class.max_students == 25
        assert created_class.status == ClassStatus.ACTIVE
    
    async def test_get_teacher_classes(self, async_session: AsyncSession, test_teacher):
        """测试获取教师班级"""
        repo = ClassRepository(async_session)
        
        # 创建班级
        class_data = {
            "teacher_id": test_teacher.id,
            "class_name": "测试班级",
            "subject": "数学",
            "grade": "高一"
        }
        await repo.create(class_data)
        
        classes = await repo.get_by_teacher_id(test_teacher.id)
        
        assert len(classes) >= 1
        assert classes[0].teacher_id == test_teacher.id
        assert classes[0].class_name == "测试班级"


@pytest.mark.asyncio
class TestAssignmentRepository:
    """作业仓库测试"""
    
    async def test_create_assignment(self, async_session: AsyncSession, test_teacher):
        """测试创建作业"""
        from app.models.teacher import Class
        
        # 创建班级
        class_obj = Class(
            teacher_id=test_teacher.id,
            class_name="测试班级",
            subject="数学",
            grade="高一"
        )
        async_session.add(class_obj)
        await async_session.commit()
        await async_session.refresh(class_obj)
        
        repo = AssignmentRepository(async_session)
        
        assignment_data = {
            "teacher_id": test_teacher.id,
            "class_id": class_obj.id,
            "title": "期中测试",
            "description": "期中数学测试",
            "assignment_type": AssignmentType.EXAM,
            "due_date": datetime.utcnow() + timedelta(days=14),
            "total_points": 150,
            "status": AssignmentStatus.DRAFT
        }
        
        assignment = await repo.create(assignment_data)
        
        assert assignment.teacher_id == test_teacher.id
        assert assignment.class_id == class_obj.id
        assert assignment.title == "期中测试"
        assert assignment.assignment_type == AssignmentType.EXAM
        assert assignment.total_points == 150


class TestTeacherAPI:
    """教师API测试"""
    
    @patch('app.services.teacher_service.TeacherManagementService.create_class')
    def test_create_class_api(self, mock_create, client, teacher_auth_headers):
        """测试创建班级API"""
        mock_create.return_value = {
            "class_id": "class-123",
            "teacher_id": "teacher-123",
            "class_name": "高一数学精英班",
            "subject": "数学",
            "grade": "高一",
            "max_students": 30,
            "status": "active",
            "created_at": "2024-01-01T00:00:00Z"
        }
        
        class_data = {
            "class_name": "高一数学精英班",
            "subject": "数学",
            "grade": "高一",
            "description": "数学精英班",
            "max_students": 30
        }
        
        response = client.post(
            "/api/v1/teacher/classes",
            json=class_data,
            headers=teacher_auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["class_name"] == "高一数学精英班"
        assert data["max_students"] == 30
    
    @patch('app.services.teacher_service.TeacherManagementService.get_teacher_classes')
    def test_get_classes_api(self, mock_get_classes, client, teacher_auth_headers):
        """测试获取班级列表API"""
        mock_get_classes.return_value = [
            {
                "class_id": "class-1",
                "class_name": "高一数学A班",
                "subject": "数学",
                "grade": "高一",
                "student_count": 25
            },
            {
                "class_id": "class-2",
                "class_name": "高一数学B班",
                "subject": "数学", 
                "grade": "高一",
                "student_count": 28
            }
        ]
        
        response = client.get("/api/v1/teacher/classes", headers=teacher_auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["class_name"] == "高一数学A班"
    
    @patch('app.services.teacher_service.TeacherManagementService.create_assignment')
    def test_create_assignment_api(self, mock_create, client, teacher_auth_headers):
        """测试创建作业API"""
        mock_create.return_value = {
            "assignment_id": "assign-123",
            "class_id": "class-123",
            "title": "二次函数练习",
            "description": "完成二次函数相关练习题",
            "assignment_type": "homework",
            "due_date": "2024-01-15T23:59:59Z",
            "total_points": 100,
            "status": "published"
        }
        
        assignment_data = {
            "class_id": "class-123",
            "title": "二次函数练习",
            "description": "完成二次函数相关练习题",
            "assignment_type": "homework",
            "due_date": "2024-01-15T23:59:59Z",
            "total_points": 100
        }
        
        response = client.post(
            "/api/v1/teacher/assignments",
            json=assignment_data,
            headers=teacher_auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "二次函数练习"
        assert data["total_points"] == 100
    
    @patch('app.services.teacher_service.TeacherManagementService.grade_submission')
    def test_grade_submission_api(self, mock_grade, client, teacher_auth_headers):
        """测试评分作业API"""
        mock_grade.return_value = {
            "submission_id": "sub-123",
            "assignment_id": "assign-123",
            "student_id": "student-123",
            "points_earned": 88,
            "feedback": "解题思路正确，计算细心",
            "status": "graded",
            "graded_at": "2024-01-10T10:00:00Z"
        }
        
        grade_data = {
            "points_earned": 88,
            "feedback": "解题思路正确，计算细心"
        }
        
        response = client.put(
            "/api/v1/teacher/submissions/sub-123/grade",
            json=grade_data,
            headers=teacher_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["points_earned"] == 88
        assert data["status"] == "graded"
    
    def test_teacher_api_unauthorized(self, client):
        """测试未授权访问教师API"""
        response = client.get("/api/v1/teacher/classes")
        assert response.status_code == 401
        
        response = client.post("/api/v1/teacher/classes", json={})
        assert response.status_code == 401