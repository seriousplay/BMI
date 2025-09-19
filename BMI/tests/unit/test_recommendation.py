"""
推荐系统单元测试
Recommendation System Unit Tests
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import uuid4

from app.services.recommendation_service_simple import RecommendationService
from app.repositories.recommendation_repository import UserPreferenceRepository, RecommendationRepository
from app.models.recommendation import RecommendationType, RecommendationReason
from app.models.user import User


@pytest.mark.asyncio
class TestRecommendationService:
    """推荐服务测试"""
    
    async def test_create_user_preference(self, async_session: AsyncSession, test_user):
        """测试创建用户偏好"""
        service = RecommendationService(async_session)
        
        preference_data = {
            "preferred_subjects": ["数学", "物理"],
            "preferred_difficulty": "intermediate",
            "learning_style_weights": {"visual": 0.7, "auditory": 0.3}
        }
        
        preference = await service.create_user_preference(
            user_id=test_user.id,
            preference_data=preference_data
        )
        
        assert preference["user_id"] == str(test_user.id)
        assert preference["preferred_subjects"] == ["数学", "物理"]
        assert preference["preferred_difficulty"] == "intermediate"
        assert preference["learning_style_weights"]["visual"] == 0.7
    
    async def test_get_user_preference(self, async_session: AsyncSession, test_user):
        """测试获取用户偏好"""
        service = RecommendationService(async_session)
        
        # 创建偏好
        preference_data = {
            "preferred_subjects": ["化学", "生物"],
            "preferred_difficulty": "advanced"
        }
        
        await service.create_user_preference(test_user.id, preference_data)
        
        # 获取偏好
        preference = await service.get_user_preference(test_user.id)
        
        assert preference is not None
        assert preference["preferred_subjects"] == ["化学", "生物"]
        assert preference["preferred_difficulty"] == "advanced"
    
    async def test_generate_course_recommendations(self, async_session: AsyncSession, test_user):
        """测试生成课程推荐"""
        service = RecommendationService(async_session)
        
        # 创建用户偏好
        preference_data = {
            "preferred_subjects": ["数学"],
            "preferred_difficulty": "intermediate"
        }
        await service.create_user_preference(test_user.id, preference_data)
        
        # 生成推荐
        recommendations = await service.generate_recommendations(
            user_id=test_user.id,
            recommendation_type=RecommendationType.COURSE,
            limit=5
        )
        
        assert len(recommendations) <= 5
        for rec in recommendations:
            assert "item_id" in rec
            assert "title" in rec
            assert "type" in rec
            assert "score" in rec
            assert "reasons" in rec
    
    async def test_generate_learning_path_recommendations(self, async_session: AsyncSession, test_user):
        """测试生成学习路径推荐"""
        service = RecommendationService(async_session)
        
        recommendations = await service.generate_recommendations(
            user_id=test_user.id,
            recommendation_type=RecommendationType.LEARNING_PATH,
            algorithm="content_based",
            limit=3
        )
        
        assert len(recommendations) <= 3
        for rec in recommendations:
            assert rec["type"] == "learning_path"
            assert isinstance(rec["score"], float)
            assert 0 <= rec["score"] <= 1
    
    async def test_record_recommendation_feedback(self, async_session: AsyncSession, test_user):
        """测试记录推荐反馈"""
        service = RecommendationService(async_session)
        
        # 生成推荐
        recommendations = await service.generate_recommendations(
            user_id=test_user.id,
            recommendation_type=RecommendationType.CONTENT,
            limit=1
        )
        
        item_id = recommendations[0]["item_id"]
        
        # 记录反馈
        feedback = await service.record_recommendation_feedback(
            user_id=test_user.id,
            item_id=item_id,
            feedback_type="positive",
            context={"action": "clicked", "time_spent": 120}
        )
        
        assert feedback["user_id"] == str(test_user.id)
        assert feedback["item_id"] == item_id
        assert feedback["feedback_type"] == "positive"
        assert feedback["context"]["action"] == "clicked"
    
    async def test_calculate_user_similarity(self, async_session: AsyncSession, test_user):
        """测试计算用户相似度"""
        from app.models.user import User
        from app.core.security import get_password_hash
        
        # 创建另一个用户
        other_user = User(
            username="otheruser",
            email="other@example.com",
            hashed_password=get_password_hash("password"),
            real_name="其他用户",
            role="student"
        )
        async_session.add(other_user)
        await async_session.commit()
        await async_session.refresh(other_user)
        
        service = RecommendationService(async_session)
        
        # 为两个用户创建偏好
        await service.create_user_preference(test_user.id, {
            "preferred_subjects": ["数学", "物理"],
            "preferred_difficulty": "intermediate"
        })
        
        await service.create_user_preference(other_user.id, {
            "preferred_subjects": ["数学", "化学"],
            "preferred_difficulty": "intermediate"
        })
        
        # 计算相似度
        similarity = await service.calculate_user_similarity(test_user.id, other_user.id)
        
        assert isinstance(similarity, float)
        assert 0 <= similarity <= 1
    
    async def test_get_recommendation_statistics(self, async_session: AsyncSession, test_user):
        """测试获取推荐统计"""
        service = RecommendationService(async_session)
        
        # 生成一些推荐和反馈
        recommendations = await service.generate_recommendations(
            user_id=test_user.id,
            recommendation_type=RecommendationType.COURSE,
            limit=3
        )
        
        # 记录一些反馈
        await service.record_recommendation_feedback(
            user_id=test_user.id,
            item_id=recommendations[0]["item_id"],
            feedback_type="positive"
        )
        
        await service.record_recommendation_feedback(
            user_id=test_user.id,
            item_id=recommendations[1]["item_id"],
            feedback_type="negative"
        )
        
        # 获取统计
        stats = await service.get_recommendation_statistics(test_user.id)
        
        assert "total_recommendations" in stats
        assert "positive_feedback_count" in stats
        assert "negative_feedback_count" in stats
        assert "click_through_rate" in stats
        assert stats["positive_feedback_count"] >= 1
        assert stats["negative_feedback_count"] >= 1


@pytest.mark.asyncio
class TestUserPreferenceRepository:
    """用户偏好仓库测试"""
    
    async def test_create_preference(self, async_session: AsyncSession, test_user):
        """测试创建偏好"""
        repo = UserPreferenceRepository(async_session)
        
        preference_data = {
            "user_id": test_user.id,
            "preferred_subjects": ["英语", "历史"],
            "preferred_difficulty": "beginner",
            "learning_style_weights": {"kinesthetic": 0.8, "visual": 0.2},
            "time_preferences": {"morning": True, "evening": False}
        }
        
        preference = await repo.create(preference_data)
        
        assert preference.user_id == test_user.id
        assert preference.preferred_subjects == ["英语", "历史"]
        assert preference.preferred_difficulty == "beginner"
        assert preference.learning_style_weights["kinesthetic"] == 0.8
    
    async def test_get_by_user_id(self, async_session: AsyncSession, test_user):
        """测试根据用户ID获取偏好"""
        repo = UserPreferenceRepository(async_session)
        
        # 创建偏好
        preference_data = {
            "user_id": test_user.id,
            "preferred_subjects": ["语文"],
            "preferred_difficulty": "advanced"
        }
        await repo.create(preference_data)
        
        # 查询偏好
        preference = await repo.get_by_user_id(test_user.id)
        
        assert preference is not None
        assert preference.user_id == test_user.id
        assert preference.preferred_subjects == ["语文"]
    
    async def test_update_preference(self, async_session: AsyncSession, test_user):
        """测试更新偏好"""
        repo = UserPreferenceRepository(async_session)
        
        # 创建偏好
        preference_data = {
            "user_id": test_user.id,
            "preferred_subjects": ["音乐"]
        }
        preference = await repo.create(preference_data)
        
        # 更新偏好
        update_data = {
            "preferred_subjects": ["音乐", "美术"],
            "preferred_difficulty": "intermediate"
        }
        updated_preference = await repo.update(preference.id, update_data)
        
        assert updated_preference.preferred_subjects == ["音乐", "美术"]
        assert updated_preference.preferred_difficulty == "intermediate"


class TestRecommendationAPI:
    """推荐API测试"""
    
    @patch('app.services.recommendation_service_simple.RecommendationService.get_user_preference')
    def test_get_user_preference_api(self, mock_get_preference, client, auth_headers):
        """测试获取用户偏好API"""
        mock_get_preference.return_value = {
            "user_id": "test-user-id",
            "preferred_subjects": ["数学"],
            "preferred_difficulty": "intermediate"
        }
        
        response = client.get("/api/v1/recommendations/preferences", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["preferred_subjects"] == ["数学"]
        assert data["preferred_difficulty"] == "intermediate"
    
    @patch('app.services.recommendation_service_simple.RecommendationService.create_user_preference')
    def test_create_user_preference_api(self, mock_create_preference, client, auth_headers):
        """测试创建用户偏好API"""
        mock_create_preference.return_value = {
            "id": "pref-123",
            "user_id": "test-user-id",
            "preferred_subjects": ["物理", "化学"],
            "preferred_difficulty": "advanced"
        }
        
        preference_data = {
            "preferred_subjects": ["物理", "化学"],
            "preferred_difficulty": "advanced",
            "learning_style_weights": {"visual": 0.6, "auditory": 0.4}
        }
        
        response = client.post(
            "/api/v1/recommendations/preferences",
            json=preference_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["preferred_subjects"] == ["物理", "化学"]
    
    @patch('app.services.recommendation_service_simple.RecommendationService.generate_recommendations')
    def test_get_recommendations_api(self, mock_generate, client, auth_headers):
        """测试获取推荐API"""
        mock_generate.return_value = [
            {
                "item_id": "course-1",
                "title": "高等数学",
                "type": "course",
                "score": 0.95,
                "reasons": ["用户偏好匹配", "学习历史相关"]
            },
            {
                "item_id": "course-2", 
                "title": "线性代数",
                "type": "course",
                "score": 0.87,
                "reasons": ["难度适合", "知识点关联"]
            }
        ]
        
        response = client.get(
            "/api/v1/recommendations/courses?limit=10&algorithm=hybrid",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["title"] == "高等数学"
        assert data[0]["score"] == 0.95
    
    @patch('app.services.recommendation_service_simple.RecommendationService.record_recommendation_feedback')
    def test_record_feedback_api(self, mock_record, client, auth_headers):
        """测试记录反馈API"""
        mock_record.return_value = {
            "id": "feedback-123",
            "user_id": "test-user-id",
            "item_id": "course-1",
            "feedback_type": "positive",
            "created_at": "2024-01-01T00:00:00Z"
        }
        
        feedback_data = {
            "item_id": "course-1",
            "feedback_type": "positive",
            "context": {"action": "enrolled", "rating": 5}
        }
        
        response = client.post(
            "/api/v1/recommendations/feedback",
            json=feedback_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["feedback_type"] == "positive"
        assert data["item_id"] == "course-1"
    
    def test_get_recommendations_unauthorized(self, client):
        """测试未授权获取推荐"""
        response = client.get("/api/v1/recommendations/courses")
        assert response.status_code == 401
    
    @patch('app.services.recommendation_service_simple.RecommendationService.get_recommendation_statistics')
    def test_get_recommendation_stats_api(self, mock_get_stats, client, auth_headers):
        """测试获取推荐统计API"""
        mock_get_stats.return_value = {
            "total_recommendations": 50,
            "positive_feedback_count": 30,
            "negative_feedback_count": 5,
            "neutral_feedback_count": 15,
            "click_through_rate": 0.6,
            "conversion_rate": 0.4
        }
        
        response = client.get("/api/v1/recommendations/stats", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_recommendations"] == 50
        assert data["click_through_rate"] == 0.6