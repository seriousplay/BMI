"""
简化版个性化推荐服务
Simplified Personalized Recommendation Service
"""

import uuid
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.recommendation_repository import (
    UserPreferenceRepository, UserLearningProfileRepository,
    RecommendationItemRepository, UserSimilarityRepository,
    ItemSimilarityRepository
)
from app.repositories.user_repository import UserRepository
from app.models.recommendation import RecommendationType, RecommendationReason


class RecommendationService:
    """简化版推荐服务"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_preference_repo = UserPreferenceRepository(session)
        self.learning_profile_repo = UserLearningProfileRepository(session)
        self.recommendation_repo = RecommendationItemRepository(session)
        self.user_similarity_repo = UserSimilarityRepository(session)
        self.item_similarity_repo = ItemSimilarityRepository(session)
        self.user_repo = UserRepository(session)
    
    async def generate_recommendations(
        self,
        user_id: UUID,
        recommendation_type: RecommendationType,
        algorithm: str = "hybrid",
        limit: int = 10,
        context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """为用户生成推荐"""
        
        # 获取用户信息
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(f"用户 {user_id} 不存在")
        
        # 获取用户偏好和学习画像
        preferences = await self.user_preference_repo.get_by_user_id(user_id)
        profile = await self.learning_profile_repo.get_by_user_id(user_id)
        
        # 生成示例推荐数据（在实际课程和内容数据实现之前）
        recommendations = await self._generate_mock_recommendations(
            user, preferences, profile, recommendation_type, limit, context
        )
        
        # 保存推荐到数据库
        saved_recommendations = []
        for rec_data in recommendations:
            rec_item = await self.recommendation_repo.create({
                "user_id": user_id,
                "recommendation_type": recommendation_type.value,
                "item_id": rec_data["item_id"],
                "item_type": rec_data["item_type"],
                "title": rec_data["title"],
                "description": rec_data["description"],
                "score": rec_data["score"],
                "reason": rec_data["reason"].value,
                "reason_detail": rec_data["reason_detail"],
                "algorithm": algorithm,
                "recommendation_metadata": rec_data.get("metadata", {}),
                "expires_at": datetime.utcnow() + timedelta(days=7)
            })
            saved_recommendations.append(rec_item)
        
        return saved_recommendations
    
    async def _generate_mock_recommendations(
        self,
        user,
        preferences,
        profile,
        recommendation_type: RecommendationType,
        limit: int,
        context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """生成模拟推荐数据"""
        
        recommendations = []
        
        if recommendation_type == RecommendationType.COURSE:
            # 模拟课程推荐
            subjects = ["数学", "物理", "化学", "英语", "语文"]
            for i in range(min(limit, len(subjects))):
                recommendations.append({
                    "item_id": uuid.uuid4(),
                    "item_type": "course",
                    "title": f"{subjects[i]}基础课程",
                    "description": f"适合{user.grade_level or '中学'}学生的{subjects[i]}课程",
                    "score": 0.9 - i * 0.1,
                    "reason": RecommendationReason.CURRICULUM_NEXT,
                    "reason_detail": f"基于您的年级和学习进度推荐的{subjects[i]}课程",
                    "metadata": {
                        "subject": subjects[i],
                        "difficulty": "基础",
                        "duration": "30小时"
                    }
                })
        
        elif recommendation_type == RecommendationType.CONTENT:
            # 模拟内容推荐
            contents = ["视频讲解", "互动练习", "知识点总结", "学习笔记", "专项训练"]
            for i in range(min(limit, len(contents))):
                recommendations.append({
                    "item_id": uuid.uuid4(),
                    "item_type": "content",
                    "title": f"数学{contents[i]}",
                    "description": f"高质量的数学学习{contents[i]}",
                    "score": 0.85 - i * 0.05,
                    "reason": RecommendationReason.LEARNING_PATTERN,
                    "reason_detail": f"根据您的学习习惯推荐的{contents[i]}",
                    "metadata": {
                        "content_type": contents[i],
                        "duration": "15分钟",
                        "interactive": True
                    }
                })
        
        elif recommendation_type == RecommendationType.EXERCISE:
            # 模拟练习推荐
            exercises = ["基础练习", "进阶题目", "综合应用", "模拟考试", "错题回顾"]
            for i in range(min(limit, len(exercises))):
                recommendations.append({
                    "item_id": uuid.uuid4(),
                    "item_type": "exercise",
                    "title": f"数学{exercises[i]}",
                    "description": f"针对性的{exercises[i]}练习",
                    "score": 0.8 - i * 0.05,
                    "reason": RecommendationReason.PERFORMANCE_BOOST,
                    "reason_detail": f"帮助提升薄弱环节的{exercises[i]}",
                    "metadata": {
                        "exercise_type": exercises[i],
                        "question_count": 20,
                        "estimated_time": "30分钟"
                    }
                })
        
        return recommendations
    
    async def analyze_user_profile(self, user_id: UUID) -> None:
        """分析用户学习画像"""
        
        # 模拟学习画像分析
        profile_data = {
            "ability_scores": {
                "数学": 75,
                "物理": 68,
                "化学": 72,
                "英语": 80,
                "语文": 85
            },
            "behavior_patterns": {
                "study_frequency": "每日",
                "peak_hours": ["19:00-21:00"],
                "preferred_duration": 45,
                "learning_style": "视觉型"
            },
            "progress_statistics": {
                "completed_courses": 5,
                "study_hours": 120,
                "exercise_completed": 450,
                "average_score": 76.5
            },
            "knowledge_mastery_map": {
                "代数": 0.8,
                "几何": 0.7,
                "函数": 0.6,
                "概率": 0.5
            },
            "learning_effectiveness": {
                "retention_rate": 0.75,
                "completion_rate": 0.85,
                "accuracy_rate": 0.72
            },
            "weak_areas": {
                "函数应用": "需要加强",
                "立体几何": "待提升",
                "概率统计": "基础薄弱"
            },
            "strong_areas": {
                "基础代数": "掌握良好",
                "平面几何": "理解深入",
                "数列": "应用熟练"
            },
            "learning_style_analysis": {
                "visual": 0.7,
                "auditory": 0.3,
                "kinesthetic": 0.5,
                "reading": 0.6
            }
        }
        
        await self.learning_profile_repo.update_profile_analysis(user_id, profile_data)
    
    async def calculate_user_similarities(self) -> None:
        """计算用户相似度"""
        
        # 获取需要计算相似度的用户画像
        profiles = await self.learning_profile_repo.get_profiles_for_similarity(limit=100)
        
        # 简化版相似度计算（基于能力评分）
        for i, profile_a in enumerate(profiles):
            for profile_b in profiles[i+1:]:
                similarity = await self._calculate_profile_similarity(profile_a, profile_b)
                
                if similarity > 0.5:  # 只保存相似度较高的记录
                    await self.user_similarity_repo.upsert_similarity(
                        user_a_id=profile_a.user_id,
                        user_b_id=profile_b.user_id,
                        similarity_score=similarity,
                        calculation_method="cosine_similarity",
                        similarity_dimensions={
                            "ability_similarity": similarity,
                            "behavior_similarity": 0.0,  # 暂未实现
                            "preference_similarity": 0.0   # 暂未实现
                        }
                    )
    
    async def _calculate_profile_similarity(self, profile_a, profile_b) -> float:
        """计算两个用户画像的相似度"""
        
        if not profile_a.ability_scores or not profile_b.ability_scores:
            return 0.0
        
        # 提取共同学科的能力分数
        common_subjects = set(profile_a.ability_scores.keys()) & set(profile_b.ability_scores.keys())
        
        if not common_subjects:
            return 0.0
        
        # 计算余弦相似度
        vector_a = [profile_a.ability_scores[subject] for subject in common_subjects]
        vector_b = [profile_b.ability_scores[subject] for subject in common_subjects]
        
        # 计算向量的点积和模长
        dot_product = sum(a * b for a, b in zip(vector_a, vector_b))
        magnitude_a = sum(a * a for a in vector_a) ** 0.5
        magnitude_b = sum(b * b for b in vector_b) ** 0.5
        
        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0
        
        return dot_product / (magnitude_a * magnitude_b)