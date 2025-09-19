"""
个性化推荐数据模式
Personalized Recommendation Schemas for API request/response validation
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
from uuid import UUID
from pydantic import BaseModel, Field

from app.models.recommendation import RecommendationType, RecommendationReason


class UserPreferenceCreate(BaseModel):
    """创建用户偏好请求"""
    preferred_subjects: Optional[List[str]] = Field(default=[], description="偏好学科列表")
    preferred_difficulty: Optional[str] = Field(None, description="偏好难度")
    preferred_study_time: Optional[Dict[str, Any]] = Field(default={}, description="偏好学习时间段")
    learning_style_weights: Optional[Dict[str, Any]] = Field(default={}, description="学习方式权重")
    content_type_preferences: Optional[Dict[str, Any]] = Field(default={}, description="内容类型偏好")
    learning_goals: Optional[Dict[str, Any]] = Field(default={}, description="学习目标")
    
    class Config:
        json_schema_extra = {
            "example": {
                "preferred_subjects": ["数学", "物理"],
                "preferred_difficulty": "中等",
                "preferred_study_time": {
                    "morning": True,
                    "afternoon": False,
                    "evening": True
                },
                "learning_style_weights": {
                    "visual": 0.7,
                    "auditory": 0.3,
                    "kinesthetic": 0.5
                },
                "content_type_preferences": {
                    "video": 0.8,
                    "text": 0.6,
                    "interactive": 0.9
                },
                "learning_goals": {
                    "target_score": 85,
                    "focus_areas": ["函数", "几何"]
                }
            }
        }


class UserPreferenceUpdate(BaseModel):
    """更新用户偏好请求"""
    preferred_subjects: Optional[List[str]] = Field(None, description="偏好学科列表")
    preferred_difficulty: Optional[str] = Field(None, description="偏好难度")
    preferred_study_time: Optional[Dict[str, Any]] = Field(None, description="偏好学习时间段")
    learning_style_weights: Optional[Dict[str, Any]] = Field(None, description="学习方式权重")
    content_type_preferences: Optional[Dict[str, Any]] = Field(None, description="内容类型偏好")
    learning_goals: Optional[Dict[str, Any]] = Field(None, description="学习目标")


class UserPreferenceResponse(BaseModel):
    """用户偏好响应"""
    id: UUID = Field(..., description="偏好ID")
    user_id: UUID = Field(..., description="用户ID")
    preferred_subjects: List[str] = Field(..., description="偏好学科列表")
    preferred_difficulty: Optional[str] = Field(None, description="偏好难度")
    preferred_study_time: Dict[str, Any] = Field(..., description="偏好学习时间段")
    learning_style_weights: Dict[str, Any] = Field(..., description="学习方式权重")
    content_type_preferences: Dict[str, Any] = Field(..., description="内容类型偏好")
    learning_goals: Dict[str, Any] = Field(..., description="学习目标")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


class UserLearningProfileResponse(BaseModel):
    """用户学习画像响应"""
    id: UUID = Field(..., description="画像ID")
    user_id: UUID = Field(..., description="用户ID")
    ability_scores: Dict[str, Any] = Field(..., description="各学科能力评分")
    behavior_patterns: Dict[str, Any] = Field(..., description="学习行为模式")
    progress_statistics: Dict[str, Any] = Field(..., description="学习进度统计")
    knowledge_mastery_map: Dict[str, Any] = Field(..., description="知识点掌握情况")
    learning_effectiveness: Dict[str, Any] = Field(..., description="学习效果分析")
    weak_areas: Dict[str, Any] = Field(..., description="薄弱知识点")
    strong_areas: Dict[str, Any] = Field(..., description="优势知识点")
    learning_style_analysis: Dict[str, Any] = Field(..., description="学习风格分析结果")
    last_analyzed_at: Optional[datetime] = Field(None, description="最后分析时间")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


class RecommendationItemResponse(BaseModel):
    """推荐项目响应"""
    id: UUID = Field(..., description="推荐ID")
    user_id: UUID = Field(..., description="用户ID")
    recommendation_type: RecommendationType = Field(..., description="推荐类型")
    item_id: UUID = Field(..., description="推荐项目ID")
    item_type: str = Field(..., description="推荐项目类型")
    title: str = Field(..., description="推荐标题")
    description: Optional[str] = Field(None, description="推荐描述")
    score: float = Field(..., description="推荐分数")
    reason: RecommendationReason = Field(..., description="推荐原因")
    reason_detail: Optional[str] = Field(None, description="推荐原因详细说明")
    algorithm: str = Field(..., description="使用的推荐算法")
    recommendation_metadata: Dict[str, Any] = Field(..., description="推荐相关元数据")
    is_viewed: bool = Field(..., description="是否已查看")
    is_accepted: bool = Field(..., description="是否已采纳")
    viewed_at: Optional[datetime] = Field(None, description="查看时间")
    accepted_at: Optional[datetime] = Field(None, description="采纳时间")
    user_rating: Optional[int] = Field(None, description="用户评分(1-5)")
    user_feedback: Optional[str] = Field(None, description="用户反馈")
    expires_at: Optional[datetime] = Field(None, description="推荐过期时间")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class RecommendationRequest(BaseModel):
    """获取推荐请求"""
    recommendation_type: Optional[RecommendationType] = Field(None, description="推荐类型")
    include_viewed: bool = Field(True, description="是否包含已查看的推荐")
    limit: int = Field(10, ge=1, le=50, description="推荐数量限制")
    
    class Config:
        json_schema_extra = {
            "example": {
                "recommendation_type": "course",
                "include_viewed": False,
                "limit": 10
            }
        }


class GenerateRecommendationRequest(BaseModel):
    """生成推荐请求"""
    recommendation_type: RecommendationType = Field(..., description="推荐类型")
    algorithm: Optional[str] = Field("hybrid", description="推荐算法")
    limit: int = Field(10, ge=1, le=20, description="生成推荐数量")
    context: Optional[Dict[str, Any]] = Field(default={}, description="推荐上下文")
    
    class Config:
        json_schema_extra = {
            "example": {
                "recommendation_type": "course",
                "algorithm": "collaborative_filtering",
                "limit": 5,
                "context": {
                    "subject": "数学",
                    "grade_level": "高一"
                }
            }
        }


class RecommendationFeedbackRequest(BaseModel):
    """推荐反馈请求"""
    rating: int = Field(..., ge=1, le=5, description="用户评分(1-5)")
    feedback: Optional[str] = Field(None, description="用户反馈")
    
    class Config:
        json_schema_extra = {
            "example": {
                "rating": 5,
                "feedback": "这个推荐很有帮助，内容很适合我的学习需求"
            }
        }


class RecommendationStatsResponse(BaseModel):
    """推荐统计响应"""
    total_recommendations: int = Field(..., description="总推荐数")
    viewed_count: int = Field(..., description="查看数量")
    accepted_count: int = Field(..., description="采纳数量")
    view_rate: float = Field(..., description="查看率")
    acceptance_rate: float = Field(..., description="采纳率")
    avg_rating: float = Field(..., description="平均评分")
    type_distribution: Dict[str, int] = Field(..., description="类型分布")
    period_days: int = Field(..., description="统计周期(天)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_recommendations": 50,
                "viewed_count": 35,
                "accepted_count": 20,
                "view_rate": 0.7,
                "acceptance_rate": 0.4,
                "avg_rating": 4.2,
                "type_distribution": {
                    "course": 20,
                    "content": 15,
                    "exercise": 10,
                    "knowledge": 5
                },
                "period_days": 30
            }
        }


class SimilarUsersResponse(BaseModel):
    """相似用户响应"""
    user_id: UUID = Field(..., description="相似用户ID")
    similarity_score: float = Field(..., description="相似度分数")
    similarity_dimensions: Dict[str, Any] = Field(..., description="各维度相似度详情")
    calculation_method: str = Field(..., description="计算方法")
    calculated_at: datetime = Field(..., description="计算时间")
    
    class Config:
        from_attributes = True


class SimilarItemsResponse(BaseModel):
    """相似项目响应"""
    item_id: UUID = Field(..., description="相似项目ID")
    item_type: str = Field(..., description="项目类型")
    similarity_score: float = Field(..., description="相似度分数")
    similarity_details: Dict[str, Any] = Field(..., description="相似度计算详情")
    calculation_method: str = Field(..., description="计算方法")
    calculated_at: datetime = Field(..., description="计算时间")
    
    class Config:
        from_attributes = True