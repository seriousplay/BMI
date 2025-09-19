"""
北冥智学数据模型包
Data Models Package for Bei Ming Intelligence
"""

# 导入基础模型
from app.models.base import Base, BaseModel, TimestampMixin, UUIDMixin, SoftDeleteMixin, AuditMixin

# 导入用户相关模型
from app.models.user import (
    User, UserProfile, UserSession,
    UserRole, UserStatus, GradeLevel
)

# 导入课程相关模型
from app.models.course import (
    Course, Lesson, ContentItem, KnowledgePoint,
    Subject, DifficultyLevel, CourseStatus, ContentType
)

# 导入学习相关模型
from app.models.learning import (
    LearningSession, ProgressRecord, Assessment, LearningGoal,
    SessionStatus, PerformanceLevel
)

# 导入AI相关模型
from app.models.ai_session import (
    AISession, AIMessage, AIPersonality, AIModelConfig,
    AIProvider, SessionType, MessageRole
)

# 导入推荐相关模型
from app.models.recommendation import (
    UserPreference, UserLearningProfile, RecommendationItem,
    RecommendationModel, UserSimilarity, ItemSimilarity,
    RecommendationType, RecommendationReason
)

# 导入教师相关模型
from app.models.teacher import (
    Class, ClassStudent, Assignment, AssignmentSubmission,
    TeacherProfile, TeacherNotification,
    ClassStatus, AssignmentType, AssignmentStatus, SubmissionStatus
)

# 导出所有模型类
__all__ = [
    # 基础模型
    "Base", "BaseModel", "TimestampMixin", "UUIDMixin", "SoftDeleteMixin", "AuditMixin",
    
    # 用户模型
    "User", "UserProfile", "UserSession",
    "UserRole", "UserStatus", "GradeLevel",
    
    # 课程模型
    "Course", "Lesson", "ContentItem", "KnowledgePoint",
    "Subject", "DifficultyLevel", "CourseStatus", "ContentType",
    
    # 学习模型
    "LearningSession", "ProgressRecord", "Assessment", "LearningGoal",
    "SessionStatus", "PerformanceLevel",
    
    # AI模型
    "AISession", "AIMessage", "AIPersonality", "AIModelConfig",
    "AIProvider", "SessionType", "MessageRole",
    
    # 推荐模型
    "UserPreference", "UserLearningProfile", "RecommendationItem",
    "RecommendationModel", "UserSimilarity", "ItemSimilarity",
    "RecommendationType", "RecommendationReason",
    
    # 教师模型
    "Class", "ClassStudent", "Assignment", "AssignmentSubmission",
    "TeacherProfile", "TeacherNotification",
    "ClassStatus", "AssignmentType", "AssignmentStatus", "SubmissionStatus"
]

# 模型信息字典
MODEL_INFO = {
    "users": {
        "model": User,
        "description": "用户基础信息表",
        "relations": ["user_profiles", "learning_sessions", "ai_sessions", "progress_records"]
    },
    "user_profiles": {
        "model": UserProfile,
        "description": "用户详细档案表",
        "relations": ["users"]
    },
    "user_sessions": {
        "model": UserSession,
        "description": "用户会话表",
        "relations": ["users"]
    },
    "courses": {
        "model": Course,
        "description": "课程信息表",
        "relations": ["lessons", "learning_sessions", "assessments"]
    },
    "lessons": {
        "model": Lesson,
        "description": "课时信息表",
        "relations": ["courses", "content_items", "learning_sessions"]
    },
    "content_items": {
        "model": ContentItem,
        "description": "内容项表",
        "relations": ["lessons", "progress_records"]
    },
    "knowledge_points": {
        "model": KnowledgePoint,
        "description": "知识点表",
        "relations": ["progress_records"]
    },
    "learning_sessions": {
        "model": LearningSession,
        "description": "学习会话表",
        "relations": ["users", "courses", "lessons", "progress_records"]
    },
    "progress_records": {
        "model": ProgressRecord,
        "description": "学习进度记录表",
        "relations": ["users", "learning_sessions", "content_items", "knowledge_points"]
    },
    "assessments": {
        "model": Assessment,
        "description": "评估测试表",
        "relations": ["users", "courses", "lessons"]
    },
    "learning_goals": {
        "model": LearningGoal,
        "description": "学习目标表",
        "relations": ["users"]
    },
    "ai_sessions": {
        "model": AISession,
        "description": "AI对话会话表",
        "relations": ["users", "ai_messages"]
    },
    "ai_messages": {
        "model": AIMessage,
        "description": "AI消息表",
        "relations": ["ai_sessions"]
    },
    "ai_personalities": {
        "model": AIPersonality,
        "description": "AI人格配置表",
        "relations": []
    },
    "ai_model_configs": {
        "model": AIModelConfig,
        "description": "AI模型配置表",
        "relations": []
    },
    "user_preferences": {
        "model": UserPreference,
        "description": "用户偏好表",
        "relations": ["users"]
    },
    "user_learning_profiles": {
        "model": UserLearningProfile,
        "description": "用户学习画像表",
        "relations": ["users"]
    },
    "recommendation_items": {
        "model": RecommendationItem,
        "description": "推荐项目表",
        "relations": ["users"]
    },
    "recommendation_models": {
        "model": RecommendationModel,
        "description": "推荐模型配置表",
        "relations": []
    },
    "user_similarities": {
        "model": UserSimilarity,
        "description": "用户相似度表",
        "relations": ["users"]
    },
    "item_similarities": {
        "model": ItemSimilarity,
        "description": "项目相似度表",
        "relations": []
    },
    "classes": {
        "model": Class,
        "description": "班级表",
        "relations": ["users", "class_students", "assignments"]
    },
    "class_students": {
        "model": ClassStudent,
        "description": "班级学生关联表",
        "relations": ["classes", "users"]
    },
    "assignments": {
        "model": Assignment,
        "description": "作业表",
        "relations": ["classes", "users", "courses", "lessons", "assignment_submissions"]
    },
    "assignment_submissions": {
        "model": AssignmentSubmission,
        "description": "作业提交表",
        "relations": ["assignments", "users"]
    },
    "teacher_profiles": {
        "model": TeacherProfile,
        "description": "教师档案表",
        "relations": ["users"]
    },
    "teacher_notifications": {
        "model": TeacherNotification,
        "description": "教师通知表",
        "relations": ["users"]
    }
}


def get_model_by_name(model_name: str):
    """根据模型名称获取模型类"""
    model_info = MODEL_INFO.get(model_name)
    if model_info:
        return model_info["model"]
    return None


def list_all_models():
    """列出所有模型"""
    return [
        {
            "name": name,
            "model": info["model"].__name__,
            "description": info["description"],
            "table_name": info["model"].__tablename__,
            "relations": info["relations"]
        }
        for name, info in MODEL_INFO.items()
    ]


def get_model_dependencies():
    """获取模型依赖关系"""
    return {
        # 核心依赖 (无外键依赖)
        "core": ["users", "courses", "knowledge_points", "ai_personalities", "ai_model_configs", "recommendation_models", "item_similarities"],
        
        # 二级依赖 (依赖核心表)
        "secondary": ["user_profiles", "user_sessions", "lessons", "user_preferences", "user_learning_profiles", "user_similarities", "teacher_profiles", "teacher_notifications", "classes"],
        
        # 三级依赖 (依赖二级表)
        "tertiary": ["content_items", "learning_sessions", "ai_sessions", "recommendation_items", "class_students", "assignments"],
        
        # 四级依赖 (依赖三级表)
        "quaternary": ["progress_records", "ai_messages", "assessments", "learning_goals", "assignment_submissions"]
    }