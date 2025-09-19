"""
个性化推荐服务
Personalized Recommendation Service
"""

import math
from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.recommendation_repository import (
    UserPreferenceRepository, UserLearningProfileRepository,
    RecommendationItemRepository, UserSimilarityRepository,
    ItemSimilarityRepository, RecommendationModelRepository
)
from app.repositories.user_repository import UserRepository
# from app.repositories.course_repository import CourseRepository  # TODO: 实现课程仓库
# from app.repositories.learning_repository import LearningSessionRepository, ProgressRecordRepository  # TODO: 实现学习仓库
from app.models.recommendation import RecommendationType, RecommendationReason
from app.models.course import Subject, DifficultyLevel
from app.models.user import GradeLevel


class RecommendationService:
    """推荐服务类"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_preference_repo = UserPreferenceRepository(session)
        self.learning_profile_repo = UserLearningProfileRepository(session)
        self.recommendation_repo = RecommendationItemRepository(session)
        self.user_similarity_repo = UserSimilarityRepository(session)
        self.item_similarity_repo = ItemSimilarityRepository(session)
        self.model_repo = RecommendationModelRepository(session)
        self.user_repo = UserRepository(session)
        # self.course_repo = CourseRepository(session)  # TODO: 实现课程仓库
        # self.learning_session_repo = LearningSessionRepository(session)  # TODO: 实现学习仓库
        # self.progress_repo = ProgressRecordRepository(session)  # TODO: 实现进度仓库
    
    async def generate_recommendations(
        self,
        user_id: UUID,
        recommendation_types: Optional[List[RecommendationType]] = None,
        max_recommendations: int = 20
    ) -> List[Dict[str, Any]]:
        """为用户生成推荐"""
        
        # 获取用户信息
        user = await self.user_repo.get(user_id)
        if not user:
            return []
        
        # 获取用户偏好和学习画像
        user_preference = await self.user_preference_repo.get_by_user_id(user_id)
        learning_profile = await self.learning_profile_repo.get_by_user_id(user_id)
        
        # 如果没有指定推荐类型，使用默认类型
        if not recommendation_types:
            recommendation_types = [
                RecommendationType.COURSE,
                RecommendationType.CONTENT,
                RecommendationType.EXERCISE,
                RecommendationType.LEARNING_PATH
            ]
        
        all_recommendations = []
        
        # 为每种推荐类型生成推荐
        for rec_type in recommendation_types:
            recommendations = await self._generate_recommendations_by_type(
                user_id=user_id,
                user=user,
                user_preference=user_preference,
                learning_profile=learning_profile,
                recommendation_type=rec_type,
                max_count=max_recommendations // len(recommendation_types)
            )
            all_recommendations.extend(recommendations)
        
        # 按分数排序并限制数量
        all_recommendations.sort(key=lambda x: x["score"], reverse=True)
        final_recommendations = all_recommendations[:max_recommendations]
        
        # 保存推荐到数据库
        await self._save_recommendations(user_id, final_recommendations)
        
        return final_recommendations
    
    async def _generate_recommendations_by_type(
        self,
        user_id: UUID,
        user: Any,
        user_preference: Optional[Any],
        learning_profile: Optional[Any],
        recommendation_type: RecommendationType,
        max_count: int
    ) -> List[Dict[str, Any]]:
        """根据类型生成推荐"""
        
        if recommendation_type == RecommendationType.COURSE:
            return await self._generate_course_recommendations(
                user_id, user, user_preference, learning_profile, max_count
            )
        elif recommendation_type == RecommendationType.CONTENT:
            return await self._generate_content_recommendations(
                user_id, user, user_preference, learning_profile, max_count
            )
        elif recommendation_type == RecommendationType.EXERCISE:
            return await self._generate_exercise_recommendations(
                user_id, user, user_preference, learning_profile, max_count
            )
        elif recommendation_type == RecommendationType.LEARNING_PATH:
            return await self._generate_learning_path_recommendations(
                user_id, user, user_preference, learning_profile, max_count
            )
        
        return []
    
    async def _generate_course_recommendations(
        self,
        user_id: UUID,
        user: Any,
        user_preference: Optional[Any],
        learning_profile: Optional[Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        """生成课程推荐"""
        
        recommendations = []
        
        # 基于协同过滤的推荐
        collaborative_recs = await self._collaborative_filtering_courses(user_id, max_count // 2)
        recommendations.extend(collaborative_recs)
        
        # 基于内容的推荐
        content_based_recs = await self._content_based_course_recommendations(
            user, user_preference, learning_profile, max_count // 2
        )
        recommendations.extend(content_based_recs)
        
        # 基于知识图谱的推荐
        knowledge_based_recs = await self._knowledge_based_course_recommendations(
            user_id, learning_profile, max_count // 3
        )
        recommendations.extend(knowledge_based_recs)
        
        return recommendations
    
    async def _collaborative_filtering_courses(
        self,
        user_id: UUID,
        max_count: int
    ) -> List[Dict[str, Any]]:
        """协同过滤课程推荐"""
        
        recommendations = []
        
        # 获取相似用户
        similar_users = await self.user_similarity_repo.get_similar_users(
            user_id, min_similarity=0.6, limit=10
        )
        
        if not similar_users:
            return recommendations
        
        # 收集相似用户喜欢的课程
        similar_user_ids = []
        for similarity in similar_users:
            other_user_id = similarity.user_b_id if similarity.user_a_id == user_id else similarity.user_a_id
            similar_user_ids.append(other_user_id)
        
        # 获取相似用户的高分课程
        for other_user_id in similar_user_ids[:5]:  # 限制数量避免过多查询
            user_courses = await self._get_user_high_rated_courses(other_user_id)
            
            for course_data in user_courses:
                # 检查当前用户是否已经学过这门课程
                user_learning = await self._check_user_course_enrollment(user_id, course_data["course_id"])
                
                if not user_learning:
                    recommendations.append({
                        "recommendation_type": RecommendationType.COURSE.value,
                        "item_id": course_data["course_id"],
                        "item_type": "course",
                        "title": course_data["title"],
                        "description": f"与你学习模式相似的同学都在学习这门课程",
                        "score": course_data["score"] * 0.8,  # 协同过滤权重
                        "reason": RecommendationReason.SIMILAR_USERS.value,
                        "reason_detail": "基于相似用户的学习偏好推荐",
                        "algorithm": "collaborative_filtering",
                        "recommendation_metadata": {
                            "similar_users_count": len(similar_users),
                            "avg_similarity": sum(s.similarity_score for s in similar_users) / len(similar_users)
                        }
                    })
        
        return recommendations[:max_count]
    
    async def _content_based_course_recommendations(
        self,
        user: Any,
        user_preference: Optional[Any],
        learning_profile: Optional[Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        """基于内容的课程推荐"""
        
        recommendations = []
        
        # 确定用户偏好的学科
        preferred_subjects = []
        if user_preference and user_preference.preferred_subjects:
            preferred_subjects = user_preference.preferred_subjects
        else:
            # 基于用户的学习历史推断偏好学科
            preferred_subjects = await self._infer_user_subject_preferences(user.id)
        
        # 确定合适的难度级别
        target_difficulty = self._determine_target_difficulty(user, learning_profile)
        
        # 搜索匹配的课程
        for subject in preferred_subjects[:3]:  # 限制学科数量
            subject_courses = await self._find_courses_by_criteria(
                subject=subject,
                difficulty=target_difficulty,
                grade_level=user.grade_level,
                exclude_user_id=user.id
            )
            
            for course in subject_courses:
                recommendations.append({
                    "recommendation_type": RecommendationType.COURSE.value,
                    "item_id": course["id"],
                    "item_type": "course",
                    "title": course["title"],
                    "description": f"基于你对{subject}学科的兴趣推荐",
                    "score": course["relevance_score"],
                    "reason": RecommendationReason.INTEREST_BASED.value,
                    "reason_detail": f"你在{subject}学科表现优秀，推荐相关进阶课程",
                    "algorithm": "content_based",
                    "recommendation_metadata": {
                        "subject": subject,
                        "difficulty": target_difficulty,
                        "match_score": course["relevance_score"]
                    }
                })
        
        return recommendations[:max_count]
    
    async def _knowledge_based_course_recommendations(
        self,
        user_id: UUID,
        learning_profile: Optional[Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        """基于知识图谱的课程推荐"""
        
        recommendations = []
        
        if not learning_profile or not learning_profile.weak_areas:
            return recommendations
        
        # 分析薄弱知识点
        weak_areas = learning_profile.weak_areas
        
        for area, weakness_data in weak_areas.items():
            if weakness_data.get("score", 1.0) < 0.6:  # 掌握度低于60%
                # 查找针对该知识点的课程
                target_courses = await self._find_courses_for_knowledge_point(area)
                
                for course in target_courses:
                    recommendations.append({
                        "recommendation_type": RecommendationType.COURSE.value,
                        "item_id": course["id"],
                        "item_type": "course",
                        "title": course["title"],
                        "description": f"帮助你巩固{area}知识点",
                        "score": (1.0 - weakness_data["score"]) * 100,  # 薄弱程度越高，推荐分数越高
                        "reason": RecommendationReason.KNOWLEDGE_GAP.value,
                        "reason_detail": f"检测到你在{area}方面需要加强",
                        "algorithm": "knowledge_based",
                        "recommendation_metadata": {
                            "knowledge_point": area,
                            "current_mastery": weakness_data["score"],
                            "improvement_potential": 1.0 - weakness_data["score"]
                        }
                    })
        
        return recommendations[:max_count]
    
    async def _generate_content_recommendations(
        self,
        user_id: UUID,
        user: Any,
        user_preference: Optional[Any],
        learning_profile: Optional[Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        """生成内容推荐"""
        
        # 实现内容推荐逻辑（练习题、视频、文档等）
        # 这里简化实现，实际项目中需要更复杂的逻辑
        return []
    
    async def _generate_exercise_recommendations(
        self,
        user_id: UUID,
        user: Any,
        user_preference: Optional[Any],
        learning_profile: Optional[Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        """生成练习推荐"""
        
        # 实现练习推荐逻辑
        # 基于用户的错题记录、掌握情况等
        return []
    
    async def _generate_learning_path_recommendations(
        self,
        user_id: UUID,
        user: Any,
        user_preference: Optional[Any],
        learning_profile: Optional[Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        """生成学习路径推荐"""
        
        # 实现学习路径推荐逻辑
        # 基于课程体系、知识依赖关系等
        return []
    
    async def _save_recommendations(
        self,
        user_id: UUID,
        recommendations: List[Dict[str, Any]]
    ) -> None:
        """保存推荐到数据库"""
        
        for rec in recommendations:
            rec_data = {
                "user_id": user_id,
                "recommendation_type": rec["recommendation_type"],
                "item_id": rec["item_id"],
                "item_type": rec["item_type"],
                "title": rec["title"],
                "description": rec["description"],
                "score": rec["score"],
                "reason": rec["reason"],
                "reason_detail": rec["reason_detail"],
                "algorithm": rec["algorithm"],
                "recommendation_metadata": rec["recommendation_metadata"],
                "expires_at": datetime.utcnow() + timedelta(days=7)  # 推荐7天后过期
            }
            
            await self.recommendation_repo.create(rec_data)
    
    # 辅助方法
    
    async def _get_user_high_rated_courses(self, user_id: UUID) -> List[Dict[str, Any]]:
        """获取用户高评分课程"""
        # 简化实现，实际需要查询学习记录和评分
        return []
    
    async def _check_user_course_enrollment(self, user_id: UUID, course_id: UUID) -> bool:
        """检查用户是否已注册课程"""
        # 简化实现，实际需要查询注册记录
        return False
    
    async def _infer_user_subject_preferences(self, user_id: UUID) -> List[str]:
        """推断用户学科偏好"""
        # 基于学习历史和成绩推断
        return ["数学", "物理"]  # 简化返回
    
    def _determine_target_difficulty(self, user: Any, learning_profile: Optional[Any]) -> str:
        """确定目标难度"""
        if learning_profile and learning_profile.ability_scores:
            avg_score = sum(learning_profile.ability_scores.values()) / len(learning_profile.ability_scores)
            if avg_score >= 0.8:
                return DifficultyLevel.ADVANCED.value
            elif avg_score >= 0.6:
                return DifficultyLevel.INTERMEDIATE.value
            else:
                return DifficultyLevel.ELEMENTARY.value
        
        # 基于年级的默认难度
        if user.grade_level and "高" in user.grade_level.value:
            return DifficultyLevel.ADVANCED.value
        elif user.grade_level and "初" in user.grade_level.value:
            return DifficultyLevel.INTERMEDIATE.value
        else:
            return DifficultyLevel.ELEMENTARY.value
    
    async def _find_courses_by_criteria(
        self,
        subject: str,
        difficulty: str,
        grade_level: Optional[Any],
        exclude_user_id: UUID
    ) -> List[Dict[str, Any]]:
        """根据条件查找课程"""
        # 简化实现，实际需要复杂的课程查询逻辑
        return [
            {
                "id": "dummy-course-id",
                "title": f"{subject}进阶课程",
                "relevance_score": 85.0
            }
        ]
    
    async def _find_courses_for_knowledge_point(self, knowledge_point: str) -> List[Dict[str, Any]]:
        """查找针对知识点的课程"""
        # 简化实现
        return [
            {
                "id": "dummy-knowledge-course-id", 
                "title": f"{knowledge_point}专项训练"
            }
        ]


class UserProfileAnalyzer:
    """用户画像分析器"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.learning_profile_repo = UserLearningProfileRepository(session)
        self.progress_repo = ProgressRecordRepository(session)
        self.learning_session_repo = LearningSessionRepository(session)
    
    async def analyze_user_profile(self, user_id: UUID) -> Dict[str, Any]:
        """分析用户学习画像"""
        
        # 获取用户学习记录
        learning_sessions = await self._get_user_learning_sessions(user_id)
        progress_records = await self._get_user_progress_records(user_id)
        
        # 分析学习能力
        ability_scores = self._analyze_ability_scores(progress_records)
        
        # 分析学习行为模式
        behavior_patterns = self._analyze_behavior_patterns(learning_sessions)
        
        # 分析学习效果
        learning_effectiveness = self._analyze_learning_effectiveness(learning_sessions, progress_records)
        
        # 分析知识掌握情况
        knowledge_mastery_map = self._analyze_knowledge_mastery(progress_records)
        
        # 识别薄弱点和强项
        weak_areas, strong_areas = self._identify_strengths_weaknesses(ability_scores, knowledge_mastery_map)
        
        # 分析学习风格
        learning_style_analysis = self._analyze_learning_style(behavior_patterns, learning_sessions)
        
        analysis_result = {
            "ability_scores": ability_scores,
            "behavior_patterns": behavior_patterns,
            "learning_effectiveness": learning_effectiveness,
            "knowledge_mastery_map": knowledge_mastery_map,
            "weak_areas": weak_areas,
            "strong_areas": strong_areas,
            "learning_style_analysis": learning_style_analysis
        }
        
        # 保存分析结果
        await self.learning_profile_repo.update_profile_analysis(user_id, analysis_result)
        
        return analysis_result
    
    async def _get_user_learning_sessions(self, user_id: UUID) -> List[Any]:
        """获取用户学习会话"""
        # 简化实现
        return []
    
    async def _get_user_progress_records(self, user_id: UUID) -> List[Any]:
        """获取用户进度记录"""
        # 简化实现
        return []
    
    def _analyze_ability_scores(self, progress_records: List[Any]) -> Dict[str, float]:
        """分析能力评分"""
        # 简化实现
        return {
            "数学": 0.85,
            "物理": 0.78,
            "化学": 0.72
        }
    
    def _analyze_behavior_patterns(self, learning_sessions: List[Any]) -> Dict[str, Any]:
        """分析学习行为模式"""
        # 简化实现
        return {
            "preferred_study_time": ["19:00-21:00"],
            "avg_session_duration": 45,
            "study_frequency": "daily",
            "break_patterns": {"short_break": 5, "long_break": 15}
        }
    
    def _analyze_learning_effectiveness(self, learning_sessions: List[Any], progress_records: List[Any]) -> Dict[str, Any]:
        """分析学习效果"""
        # 简化实现
        return {
            "retention_rate": 0.82,
            "improvement_rate": 0.15,
            "efficiency_score": 0.78
        }
    
    def _analyze_knowledge_mastery(self, progress_records: List[Any]) -> Dict[str, float]:
        """分析知识掌握情况"""
        # 简化实现
        return {
            "代数": 0.85,
            "几何": 0.72,
            "函数": 0.90,
            "概率": 0.65
        }
    
    def _identify_strengths_weaknesses(
        self, 
        ability_scores: Dict[str, float], 
        knowledge_mastery: Dict[str, float]
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """识别强项和薄弱点"""
        
        weak_areas = {}
        strong_areas = {}
        
        # 分析学科能力
        for subject, score in ability_scores.items():
            if score < 0.6:
                weak_areas[subject] = {"score": score, "type": "subject_ability"}
            elif score > 0.8:
                strong_areas[subject] = {"score": score, "type": "subject_ability"}
        
        # 分析知识点掌握
        for knowledge, score in knowledge_mastery.items():
            if score < 0.6:
                weak_areas[knowledge] = {"score": score, "type": "knowledge_point"}
            elif score > 0.8:
                strong_areas[knowledge] = {"score": score, "type": "knowledge_point"}
        
        return weak_areas, strong_areas
    
    def _analyze_learning_style(self, behavior_patterns: Dict[str, Any], learning_sessions: List[Any]) -> Dict[str, Any]:
        """分析学习风格"""
        # 简化实现
        return {
            "primary_style": "visual",
            "secondary_style": "kinesthetic", 
            "style_weights": {
                "visual": 0.4,
                "auditory": 0.2,
                "kinesthetic": 0.3,
                "reading": 0.1
            },
            "recommended_methods": ["图形化学习", "实践操作", "思维导图"]
        }


class SimilarityCalculator:
    """相似度计算器"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_similarity_repo = UserSimilarityRepository(session)
        self.item_similarity_repo = ItemSimilarityRepository(session)
        self.learning_profile_repo = UserLearningProfileRepository(session)
    
    async def calculate_user_similarities(self, user_id: UUID) -> None:
        """计算用户相似度"""
        
        # 获取目标用户的学习画像
        target_profile = await self.learning_profile_repo.get_by_user_id(user_id)
        if not target_profile:
            return
        
        # 获取其他用户的学习画像
        other_profiles = await self.learning_profile_repo.get_profiles_for_similarity(
            exclude_user_id=user_id, limit=100
        )
        
        for other_profile in other_profiles:
            similarity_score = self._calculate_profile_similarity(target_profile, other_profile)
            
            if similarity_score > 0.3:  # 只保存相似度较高的记录
                similarity_dimensions = self._calculate_similarity_dimensions(target_profile, other_profile)
                
                await self.user_similarity_repo.upsert_similarity(
                    user_a_id=user_id,
                    user_b_id=other_profile.user_id,
                    similarity_score=similarity_score,
                    calculation_method="learning_profile_cosine",
                    similarity_dimensions=similarity_dimensions
                )
    
    def _calculate_profile_similarity(self, profile1: Any, profile2: Any) -> float:
        """计算学习画像相似度"""
        
        # 使用余弦相似度计算
        dimensions = []
        
        # 能力评分维度
        if profile1.ability_scores and profile2.ability_scores:
            ability_sim = self._cosine_similarity(profile1.ability_scores, profile2.ability_scores)
            dimensions.append(("ability", ability_sim, 0.4))
        
        # 知识掌握维度
        if profile1.knowledge_mastery_map and profile2.knowledge_mastery_map:
            knowledge_sim = self._cosine_similarity(profile1.knowledge_mastery_map, profile2.knowledge_mastery_map)
            dimensions.append(("knowledge", knowledge_sim, 0.3))
        
        # 学习风格维度
        if (profile1.learning_style_analysis and profile2.learning_style_analysis and
            "style_weights" in profile1.learning_style_analysis and
            "style_weights" in profile2.learning_style_analysis):
            style_sim = self._cosine_similarity(
                profile1.learning_style_analysis["style_weights"],
                profile2.learning_style_analysis["style_weights"]
            )
            dimensions.append(("style", style_sim, 0.3))
        
        # 加权平均
        if not dimensions:
            return 0.0
        
        total_weight = sum(weight for _, _, weight in dimensions)
        weighted_sum = sum(sim * weight for _, sim, weight in dimensions)
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _cosine_similarity(self, dict1: Dict[str, float], dict2: Dict[str, float]) -> float:
        """计算两个字典的余弦相似度"""
        
        # 获取共同键
        common_keys = set(dict1.keys()) & set(dict2.keys())
        if not common_keys:
            return 0.0
        
        # 计算向量
        vec1 = [dict1.get(key, 0.0) for key in common_keys]
        vec2 = [dict2.get(key, 0.0) for key in common_keys]
        
        # 计算余弦相似度
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _calculate_similarity_dimensions(self, profile1: Any, profile2: Any) -> Dict[str, float]:
        """计算各维度相似度详情"""
        
        dimensions = {}
        
        if profile1.ability_scores and profile2.ability_scores:
            dimensions["ability_similarity"] = self._cosine_similarity(
                profile1.ability_scores, profile2.ability_scores
            )
        
        if profile1.knowledge_mastery_map and profile2.knowledge_mastery_map:
            dimensions["knowledge_similarity"] = self._cosine_similarity(
                profile1.knowledge_mastery_map, profile2.knowledge_mastery_map
            )
        
        if (profile1.learning_style_analysis and profile2.learning_style_analysis and
            "style_weights" in profile1.learning_style_analysis and
            "style_weights" in profile2.learning_style_analysis):
            dimensions["style_similarity"] = self._cosine_similarity(
                profile1.learning_style_analysis["style_weights"],
                profile2.learning_style_analysis["style_weights"]
            )
        
        return dimensions