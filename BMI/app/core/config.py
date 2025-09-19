"""
北冥智学配置管理
Application Configuration Management
"""

import secrets
from typing import Any, Dict, List, Optional, Union

from pydantic import AnyHttpUrl, HttpUrl, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""
    
    # 基本配置
    PROJECT_NAME: str = "北冥智学"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    
    # 环境配置
    DEBUG: bool = False
    TESTING: bool = False
    ENVIRONMENT: str = "development"
    
    # 服务器配置
    SERVER_HOST: AnyHttpUrl = "http://localhost"
    SERVER_PORT: int = 8000
    
    # 数据库配置
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "beiming_dev"
    POSTGRES_PORT: str = "5432"
    DATABASE_URL: Optional[str] = None
    
    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], info) -> str:
        """组装数据库连接URL"""
        if isinstance(v, str):
            return v
        values = info.data if hasattr(info, 'data') else {}
        return (
            f"postgresql+asyncpg://"
            f"{values.get('POSTGRES_USER', 'postgres')}:"
            f"{values.get('POSTGRES_PASSWORD', 'password')}@"
            f"{values.get('POSTGRES_SERVER', 'localhost')}:"
            f"{values.get('POSTGRES_PORT', '5432')}/"
            f"{values.get('POSTGRES_DB', 'beiming_dev')}"
        )
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_PASSWORD: Optional[str] = None
    
    # 缓存配置
    CACHE_TTL: int = 3600  # 1小时
    CACHE_PREFIX: str = "beiming:"
    
    # JWT配置
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8天
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30  # 30天
    ALGORITHM: str = "HS256"
    
    # CORS配置
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod 
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        """组装CORS origins"""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # AI模型配置 - 优先使用国内模型
    # 通义千问 (阿里云)
    QWEN_API_KEY: Optional[str] = None
    QWEN_MODEL: str = "qwen-turbo"
    QWEN_ENDPOINT: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    QWEN_BASE_URL: str = "https://dashscope.aliyuncs.com/api/v1"
    
    # DeepSeek
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_ENDPOINT: str = "https://api.deepseek.com/v1/chat/completions"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    
    # 国外备用模型
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    ANTHROPIC_MODEL: str = "claude-3-haiku-20240307"
    
    # 百度文心一言
    BAIDU_API_KEY: Optional[str] = None
    BAIDU_SECRET_KEY: Optional[str] = None
    BAIDU_MODEL: str = "ernie-3.5-8k"
    
    # 智谱AI
    ZHIPU_API_KEY: Optional[str] = None
    ZHIPU_MODEL: str = "glm-4"
    
    # 默认AI提供商优先级 (数字越小优先级越高)
    AI_PROVIDER_PRIORITY: Dict[str, int] = {
        "qwen": 1,      # 通义千问
        "deepseek": 2,  # DeepSeek
        "zhipu": 3,     # 智谱AI
        "baidu": 4,     # 百度文心一言
        "openai": 5,    # OpenAI
        "anthropic": 6  # Anthropic
    }
    
    # 向量数据库配置
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    CHROMA_COLLECTION: str = "beiming_knowledge"
    
    # 文件存储配置
    UPLOAD_PATH: str = "uploads/"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".pdf", ".docx", ".txt"]
    
    # MinIO/S3配置
    MINIO_ENDPOINT: Optional[str] = None
    MINIO_ACCESS_KEY: Optional[str] = None
    MINIO_SECRET_KEY: Optional[str] = None
    MINIO_BUCKET: str = "beiming"
    MINIO_SECURE: bool = False
    
    # 邮件配置
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = None
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = None
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = "logs/app.log"
    LOG_MAX_SIZE: int = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT: int = 5
    
    # 安全配置
    ALLOWED_HOSTS: List[str] = ["*"]
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # 秒
    
    # Celery配置
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # 监控配置
    SENTRY_DSN: Optional[HttpUrl] = None
    JAEGER_ENDPOINT: Optional[str] = None
    
    # 业务配置
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Agent配置
    AGENT_TEMPERATURE: float = 0.1
    AGENT_MAX_TOKENS: int = 2000
    AGENT_TIMEOUT: int = 30  # 秒
    
    # 教育相关配置
    SUPPORTED_GRADES: List[str] = [
        "小一", "小二", "小三", "小四", "小五", "小六",
        "初一", "初二", "初三", 
        "高一", "高二", "高三"
    ]
    
    SUPPORTED_SUBJECTS: List[str] = [
        "语文", "数学", "英语", "物理", "化学", "生物",
        "历史", "地理", "政治", "科学", "信息技术"
    ]
    
    # 个性化学习配置
    MIN_LEARNING_SESSIONS: int = 5  # 最少学习次数才能生成个性化推荐
    LEARNING_STYLE_WEIGHTS: Dict[str, float] = {
        "visual": 0.3,
        "auditory": 0.3,
        "kinesthetic": 0.3,
        "reading": 0.1
    }
    
    # 第三方服务配置 (允许额外字段)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_ANON_KEY: Optional[str] = None
    SUPABASE_SERVICE_KEY: Optional[str] = None
    API_BASE_URL: Optional[str] = None
    API_TIMEOUT: Optional[str] = None
    ELEVENLABS_API_KEY: Optional[str] = None
    XUNFEI_APP_ID: Optional[str] = None
    XUNFEI_API_KEY: Optional[str] = None
    XUNFEI_API_SECRET: Optional[str] = None
    
    class Config:
        case_sensitive = True
        env_file = ".env"
        env_file_encoding = "utf-8"


class DevelopmentSettings(Settings):
    """开发环境配置"""
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "DEBUG"
    DATABASE_URL: str = "sqlite+aiosqlite:///./beiming_test.db"


class TestingSettings(Settings):
    """测试环境配置"""
    TESTING: bool = True
    ENVIRONMENT: str = "testing"
    DATABASE_URL: str = "sqlite+aiosqlite:///:memory:"
    REDIS_URL: str = "redis://localhost:6379/1"


class ProductionSettings(Settings):
    """生产环境配置"""
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    LOG_LEVEL: str = "INFO"


def get_settings() -> Settings:
    """获取配置实例"""
    import os
    
    env = os.getenv("ENVIRONMENT", "development")
    
    if env == "development":
        return DevelopmentSettings()
    elif env == "testing":
        return TestingSettings()
    elif env == "production":
        return ProductionSettings()
    else:
        return Settings()


# 全局配置实例
settings = get_settings()