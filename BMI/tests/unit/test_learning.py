"""
学习进度跟踪系统单元测试
Learning Progress Tracking System Unit Tests
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from uuid import uuid4

from app.services.learning_service import LearningProgressService
from app.repositories.learning_repository import LearningSessionRepository, ProgressRepository, LearningGoalRepository
from app.models.learning import SessionStatus, PerformanceLevel
from app.models.user import User


@pytest.mark.asyncio
class TestLearningProgressService:
    """学习进度服务测试"""
    
    async def test_start_learning_session(self, async_session: AsyncSession, test_user):
        """测试开始学习会话"""
        from app.models.course import Course, Subject, DifficultyLevel
        
        # 创建课程
        course = Course(
            title="测试课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE,
            description="测试课程描述"
        )
        async_session.add(course)
        await async_session.commit()
        await async_session.refresh(course)
        
        service = LearningProgressService(async_session)
        
        session = await service.start_learning_session(
            user_id=test_user.id,
            course_id=course.id,
            session_name="数学练习"
        )
        
        assert session["user_id"] == str(test_user.id)
        assert session["course_id"] == str(course.id)
        assert session["session_name"] == "数学练习"
        assert session["status"] == SessionStatus.ACTIVE
        assert "session_id" in session
    
    async def test_record_learning_progress(self, async_session: AsyncSession, test_user):
        """测试记录学习进度"""
        from app.models.course import Course, Lesson, ContentItem, Subject, DifficultyLevel, ContentType
        from app.models.learning import LearningSession
        
        # 创建课程和内容
        course = Course(
            title="数学课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE
        )
        async_session.add(course)
        await async_session.flush()
        
        lesson = Lesson(
            course_id=course.id,
            title="第一课",
            sequence_order=1
        )
        async_session.add(lesson)
        await async_session.flush()
        
        content = ContentItem(
            lesson_id=lesson.id,
            title="练习题1",
            content_type=ContentType.EXERCISE,
            sequence_order=1
        )
        async_session.add(content)
        await async_session.flush()
        
        # 创建学习会话
        session = LearningSession(
            user_id=test_user.id,
            course_id=course.id,
            lesson_id=lesson.id,
            session_name="测试会话",
            status=SessionStatus.ACTIVE
        )
        async_session.add(session)
        await async_session.commit()
        await async_session.refresh(session)
        
        service = LearningProgressService(async_session)
        
        # 记录进度
        progress = await service.record_learning_progress(
            session_id=session.id,
            content_item_id=content.id,
            completion_rate=0.8,
            time_spent=300,  # 5分钟
            performance_data={
                "correct_answers": 8,
                "total_questions": 10,
                "difficulty": "medium"
            }
        )
        
        assert progress["completion_rate"] == 0.8
        assert progress["time_spent"] == 300
        assert progress["performance_data"]["correct_answers"] == 8
        assert progress["session_id"] == str(session.id)
    
    async def test_end_learning_session(self, async_session: AsyncSession, test_user):
        """测试结束学习会话"""
        from app.models.course import Course, Subject, DifficultyLevel
        from app.models.learning import LearningSession
        
        # 创建课程和会话
        course = Course(
            title="测试课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE
        )
        async_session.add(course)
        await async_session.flush()
        
        session = LearningSession(
            user_id=test_user.id,
            course_id=course.id,
            session_name="测试会话",
            status=SessionStatus.ACTIVE,
            started_at=datetime.utcnow() - timedelta(minutes=30)
        )
        async_session.add(session)
        await async_session.commit()
        await async_session.refresh(session)
        
        service = LearningProgressService(async_session)
        
        # 结束会话
        ended_session = await service.end_learning_session(
            session_id=session.id,
            user_id=test_user.id,
            summary_notes="完成了基础练习"
        )
        
        assert ended_session["status"] == SessionStatus.COMPLETED
        assert ended_session["summary_notes"] == "完成了基础练习"
        assert ended_session["ended_at"] is not None
        assert ended_session["total_duration"] > 0
    
    async def test_get_user_dashboard(self, async_session: AsyncSession, test_user):
        """测试获取用户学习仪表板"""
        from app.models.course import Course, Subject, DifficultyLevel
        from app.models.learning import LearningSession
        
        # 创建一些学习数据
        course = Course(
            title="数学课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE
        )
        async_session.add(course)
        await async_session.flush()
        
        # 创建几个学习会话
        for i in range(3):
            session = LearningSession(
                user_id=test_user.id,
                course_id=course.id,
                session_name=f"会话{i+1}",
                status=SessionStatus.COMPLETED,
                started_at=datetime.utcnow() - timedelta(days=i),
                ended_at=datetime.utcnow() - timedelta(days=i, hours=-1),
                total_duration=3600  # 1小时
            )
            async_session.add(session)
        
        await async_session.commit()
        
        service = LearningProgressService(async_session)
        
        # 获取仪表板
        dashboard = await service.get_user_dashboard(test_user.id)
        
        assert "learning_stats" in dashboard
        assert "recent_sessions" in dashboard
        assert "active_goals" in dashboard
        assert "achievements" in dashboard
        assert dashboard["learning_stats"]["total_sessions"] >= 3
        assert dashboard["learning_stats"]["total_study_time"] >= 10800  # 3小时
    
    async def test_get_learning_analytics(self, async_session: AsyncSession, test_user):
        """测试获取学习分析"""
        service = LearningProgressService(async_session)
        
        analytics = await service.get_learning_analytics(test_user.id, days=30)
        
        assert "daily_study_time" in analytics
        assert "subject_distribution" in analytics
        assert "performance_trends" in analytics
        assert "completion_rates" in analytics
        assert isinstance(analytics["daily_study_time"], list)
    
    async def test_create_learning_goal(self, async_session: AsyncSession, test_user):
        """测试创建学习目标"""
        from app.models.course import Course, Subject, DifficultyLevel
        
        course = Course(
            title="数学课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE
        )
        async_session.add(course)
        await async_session.commit()
        await async_session.refresh(course)
        
        service = LearningProgressService(async_session)
        
        goal = await service.create_learning_goal(
            user_id=test_user.id,
            title="掌握线性代数",
            description="完成线性代数课程，达到85%以上的正确率",
            target_value=85.0,
            target_date=datetime.utcnow() + timedelta(days=30),
            course_id=course.id,
            goal_metadata={
                "subject": "数学",
                "difficulty": "intermediate"
            }
        )
        
        assert goal["title"] == "掌握线性代数"
        assert goal["target_value"] == 85.0
        assert goal["user_id"] == str(test_user.id)
        assert goal["course_id"] == str(course.id)
    
    async def test_get_user_goals(self, async_session: AsyncSession, test_user):
        """测试获取用户目标"""
        service = LearningProgressService(async_session)
        
        # 创建目标
        await service.create_learning_goal(
            user_id=test_user.id,
            title="测试目标",
            description="测试目标描述",
            target_value=100.0,
            target_date=datetime.utcnow() + timedelta(days=7)
        )
        
        goals = await service.get_user_goals(test_user.id)
        
        assert len(goals) >= 1
        assert any(goal["title"] == "测试目标" for goal in goals)


@pytest.mark.asyncio
class TestLearningSessionRepository:
    """学习会话仓库测试"""
    
    async def test_start_session(self, async_session: AsyncSession, test_user):
        """测试开始会话"""
        from app.models.course import Course, Subject, DifficultyLevel
        
        course = Course(
            title="测试课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.BEGINNER
        )
        async_session.add(course)
        await async_session.commit()
        await async_session.refresh(course)
        
        repo = LearningSessionRepository(async_session)
        
        session = await repo.start_session(
            user_id=test_user.id,
            course_id=course.id,
            session_name="测试会话"
        )
        
        assert session.user_id == test_user.id
        assert session.course_id == course.id
        assert session.session_name == "测试会话"
        assert session.status == SessionStatus.ACTIVE
        assert session.started_at is not None
    
    async def test_get_active_session(self, async_session: AsyncSession, test_user):
        """测试获取活跃会话"""
        from app.models.course import Course, Subject, DifficultyLevel
        from app.models.learning import LearningSession
        
        course = Course(
            title="测试课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.BEGINNER
        )
        async_session.add(course)
        await async_session.flush()
        
        # 创建活跃会话
        session = LearningSession(
            user_id=test_user.id,
            course_id=course.id,
            session_name="活跃会话",
            status=SessionStatus.ACTIVE
        )
        async_session.add(session)
        await async_session.commit()
        
        repo = LearningSessionRepository(async_session)
        
        active_session = await repo.get_active_session(test_user.id)
        
        assert active_session is not None
        assert active_session.session_name == "活跃会话"
        assert active_session.status == SessionStatus.ACTIVE
    
    async def test_get_learning_stats(self, async_session: AsyncSession, test_user):
        """测试获取学习统计"""
        from app.models.course import Course, Subject, DifficultyLevel
        from app.models.learning import LearningSession
        
        course = Course(
            title="测试课程",
            subject=Subject.MATH,
            difficulty_level=DifficultyLevel.INTERMEDIATE
        )
        async_session.add(course)
        await async_session.flush()
        
        # 创建一些完成的会话
        for i in range(5):
            session = LearningSession(
                user_id=test_user.id,
                course_id=course.id,
                session_name=f"会话{i+1}",
                status=SessionStatus.COMPLETED,
                started_at=datetime.utcnow() - timedelta(days=i),
                ended_at=datetime.utcnow() - timedelta(days=i, hours=-2),
                total_duration=7200  # 2小时
            )
            async_session.add(session)
        
        await async_session.commit()
        
        repo = LearningSessionRepository(async_session)
        
        stats = await repo.get_learning_stats(test_user.id, days=30)
        
        assert stats["total_sessions"] >= 5
        assert stats["total_study_time"] >= 36000  # 10小时
        assert stats["average_session_duration"] > 0
        assert len(stats["daily_sessions"]) <= 30


@pytest.mark.asyncio
class TestProgressRepository:
    """进度仓库测试"""
    
    async def test_record_progress(self, async_session: AsyncSession, test_user):
        """测试记录进度"""
        from app.models.course import Course, Lesson, ContentItem, Subject, DifficultyLevel, ContentType
        from app.models.learning import LearningSession
        
        # 创建测试数据
        course = Course(title="数学", subject=Subject.MATH, difficulty_level=DifficultyLevel.INTERMEDIATE)
        async_session.add(course)
        await async_session.flush()
        
        lesson = Lesson(course_id=course.id, title="第一课", sequence_order=1)
        async_session.add(lesson)
        await async_session.flush()
        
        content = ContentItem(lesson_id=lesson.id, title="练习1", content_type=ContentType.EXERCISE, sequence_order=1)
        async_session.add(content)
        await async_session.flush()
        
        session = LearningSession(user_id=test_user.id, course_id=course.id, lesson_id=lesson.id, status=SessionStatus.ACTIVE)
        async_session.add(session)
        await async_session.commit()
        await async_session.refresh(session)
        
        repo = ProgressRepository(async_session)
        
        progress = await repo.record_progress(
            session_id=session.id,
            content_item_id=content.id,
            completion_rate=0.75,
            time_spent=600,
            performance_data={"score": 75, "attempts": 2}
        )
        
        assert progress.session_id == session.id
        assert progress.content_item_id == content.id
        assert progress.completion_rate == 0.75
        assert progress.time_spent == 600
        assert progress.performance_data["score"] == 75
    
    async def test_get_session_progress(self, async_session: AsyncSession, test_user):
        """测试获取会话进度"""
        from app.models.course import Course, Lesson, ContentItem, Subject, DifficultyLevel, ContentType
        from app.models.learning import LearningSession, ProgressRecord
        
        # 创建测试数据
        course = Course(title="数学", subject=Subject.MATH, difficulty_level=DifficultyLevel.INTERMEDIATE)
        async_session.add(course)
        await async_session.flush()
        
        lesson = Lesson(course_id=course.id, title="第一课", sequence_order=1)
        async_session.add(lesson)
        await async_session.flush()
        
        content = ContentItem(lesson_id=lesson.id, title="练习1", content_type=ContentType.EXERCISE, sequence_order=1)
        async_session.add(content)
        await async_session.flush()
        
        session = LearningSession(user_id=test_user.id, course_id=course.id, lesson_id=lesson.id, status=SessionStatus.ACTIVE)
        async_session.add(session)
        await async_session.flush()
        
        # 创建进度记录
        progress = ProgressRecord(
            user_id=test_user.id,
            session_id=session.id,
            content_item_id=content.id,
            completion_rate=0.8,
            time_spent=300
        )
        async_session.add(progress)
        await async_session.commit()
        
        repo = ProgressRepository(async_session)
        
        progress_list = await repo.get_session_progress(session.id)
        
        assert len(progress_list) == 1
        assert progress_list[0].completion_rate == 0.8
        assert progress_list[0].session_id == session.id


class TestLearningAPI:
    """学习API测试"""
    
    @patch('app.services.learning_service.LearningProgressService.start_learning_session')
    def test_start_session_api(self, mock_start, client, auth_headers):
        """测试开始学习会话API"""
        mock_start.return_value = {
            "session_id": "session-123",
            "user_id": "user-123",
            "course_id": "course-123",
            "session_name": "数学练习",
            "status": "active",
            "started_at": "2024-01-01T00:00:00Z"
        }
        
        session_data = {
            "course_id": "course-123",
            "lesson_id": "lesson-123",
            "session_name": "数学练习"
        }
        
        response = client.post(
            "/api/v1/learning/sessions",
            json=session_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["session_name"] == "数学练习"
        assert data["status"] == "active"
    
    @patch('app.services.learning_service.LearningProgressService.record_learning_progress')
    def test_record_progress_api(self, mock_record, client, auth_headers):
        """测试记录学习进度API"""
        mock_record.return_value = {
            "progress_id": "progress-123",
            "session_id": "session-123",
            "content_item_id": "content-123",
            "completion_rate": 0.85,
            "time_spent": 450,
            "created_at": "2024-01-01T00:00:00Z"
        }
        
        progress_data = {
            "session_id": "session-123",
            "content_item_id": "content-123",
            "completion_rate": 0.85,
            "time_spent": 450,
            "performance_data": {
                "correct_answers": 17,
                "total_questions": 20
            }
        }
        
        response = client.post(
            "/api/v1/learning/progress",
            json=progress_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["completion_rate"] == 0.85
        assert data["time_spent"] == 450
    
    @patch('app.services.learning_service.LearningProgressService.get_user_dashboard')
    def test_get_dashboard_api(self, mock_dashboard, client, auth_headers):
        """测试获取学习仪表板API"""
        mock_dashboard.return_value = {
            "learning_stats": {
                "total_sessions": 25,
                "total_study_time": 90000,
                "average_session_duration": 3600,
                "completion_rate": 0.78
            },
            "recent_sessions": [
                {
                    "session_id": "session-1",
                    "course_title": "高等数学",
                    "started_at": "2024-01-01T00:00:00Z",
                    "duration": 3600
                }
            ],
            "active_goals": [
                {
                    "goal_id": "goal-1",
                    "title": "完成线性代数",
                    "progress": 0.65,
                    "target_date": "2024-02-01T00:00:00Z"
                }
            ],
            "achievements": []
        }
        
        response = client.get("/api/v1/learning/dashboard", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["learning_stats"]["total_sessions"] == 25
        assert len(data["recent_sessions"]) == 1
        assert len(data["active_goals"]) == 1
    
    @patch('app.services.learning_service.LearningProgressService.create_learning_goal')
    def test_create_goal_api(self, mock_create, client, auth_headers):
        """测试创建学习目标API"""
        mock_create.return_value = {
            "goal_id": "goal-123",
            "user_id": "user-123",
            "title": "掌握微积分",
            "description": "完成微积分课程并达到85%正确率",
            "target_value": 85.0,
            "current_progress": 0.0,
            "target_date": "2024-03-01T00:00:00Z",
            "created_at": "2024-01-01T00:00:00Z"
        }
        
        goal_data = {
            "title": "掌握微积分",
            "description": "完成微积分课程并达到85%正确率",
            "target_value": 85.0,
            "target_date": "2024-03-01T00:00:00Z",
            "course_id": "course-123"
        }
        
        response = client.post(
            "/api/v1/learning/goals",
            json=goal_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "掌握微积分"
        assert data["target_value"] == 85.0
    
    def test_learning_api_unauthorized(self, client):
        """测试未授权访问学习API"""
        response = client.get("/api/v1/learning/dashboard")
        assert response.status_code == 401
        
        response = client.post("/api/v1/learning/sessions", json={})
        assert response.status_code == 401