# 北冥智学 MVP 技术架构设计

## 🎯 架构概览

北冥智学采用现代化的微服务架构，基于FastAPI构建高性能的AI驱动教育平台。

### 核心技术栈

#### 后端技术
- **框架**: FastAPI 0.104+ (高性能异步API框架)
- **语言**: Python 3.11+ (类型注解 + 异步支持)
- **数据库**: PostgreSQL 14+ (主库) + Redis 7+ (缓存)
- **ORM**: SQLAlchemy 2.0+ + Alembic (数据库迁移)
- **认证**: JWT + OAuth2 (安全令牌)
- **API**: RESTful API + GraphQL (灵活查询)

#### AI技术栈
- **主LLM**: OpenAI GPT-4 / Anthropic Claude
- **备用LLM**: 百度文心一言 / 阿里通义千问
- **向量数据库**: ChromaDB (知识库检索)
- **知识图谱**: Neo4j (知识关系建模)
- **多模态**: OCR + 语音识别

#### 开发工具链
- **包管理**: uv (推荐) / pip
- **代码质量**: pre-commit + black + isort + flake8
- **类型检查**: mypy
- **测试**: pytest + pytest-asyncio
- **容器**: Docker + Docker Compose

## 🏗️ 系统架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────────────┐
│                    前端展示层                                │
│            Vue.js 3 + TypeScript + Element Plus           │
└─────────────────────────────────────────────────────────────┘
                              │
                            HTTP/API
                              │
┌─────────────────────────────────────────────────────────────┐
│                     API网关层                               │
│            FastAPI + 中间件 + 认证 + 限流                  │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    业务服务层                               │
│   ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│   │ AI导师服务  │ │ 个性化服务  │ │ 学习分析    │          │
│   └─────────────┘ └─────────────┘ └─────────────┘          │
│   ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│   │ 用户服务    │ │ 课程服务    │ │ 进度跟踪    │          │
│   └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    数据访问层                               │
│   ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│   │Repository   │ │ ORM模型     │ │ 缓存管理    │          │
│   │模式         │ │SQLAlchemy   │ │ Redis       │          │
│   └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    数据存储层                               │
│   ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│   │PostgreSQL   │ │ Redis       │ │ ChromaDB    │          │
│   │主数据库     │ │ 缓存/会话   │ │ 向量数据库  │          │
│   └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

### 模块架构

```
app/
├── api/                     # API路由层
│   ├── routes/             # 路由模块
│   │   ├── auth.py         # 认证路由
│   │   ├── users.py        # 用户管理
│   │   ├── courses.py      # 课程管理
│   │   ├── learning.py     # 学习记录
│   │   ├── ai_tutor.py     # AI导师对话
│   │   └── analytics.py    # 数据分析
│   ├── dependencies/       # 依赖注入
│   │   ├── auth.py         # 认证依赖
│   │   ├── database.py     # 数据库依赖
│   │   └── pagination.py   # 分页依赖
│   └── middleware/         # 中间件
│       ├── cors.py         # 跨域处理
│       ├── rate_limiting.py # 限流
│       └── logging.py      # 请求日志
├── core/                   # 核心配置
│   ├── config.py          # 应用配置
│   ├── database.py        # 数据库连接
│   ├── security.py        # 安全配置
│   └── logging.py         # 日志配置
├── models/                # 数据模型
│   ├── user.py           # 用户模型
│   ├── course.py         # 课程模型
│   ├── learning.py       # 学习记录
│   └── ai_session.py     # AI对话会话
├── schemas/              # Pydantic Schema
│   ├── user.py          # 用户Schema
│   ├── course.py        # 课程Schema
│   └── responses.py     # 响应Schema
├── services/             # 业务逻辑层
│   ├── ai_tutor.py      # AI导师服务
│   ├── personalization.py # 个性化服务
│   ├── analytics.py     # 数据分析服务
│   └── notification.py  # 通知服务
├── repositories/         # 数据访问层
│   ├── base.py          # 基础仓库
│   ├── user_repo.py     # 用户仓库
│   └── course_repo.py   # 课程仓库
└── utils/               # 工具函数
    ├── ai_client.py     # AI客户端
    ├── cache.py         # 缓存工具
    └── validators.py    # 验证器
```

## 🔧 核心技术实现

### 1. FastAPI应用架构

```python
# app/main.py - 应用入口
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="北冥智学API",
    description="AI驱动的K12个性化学习平台",
    version="0.1.0"
)

# 中间件配置
app.add_middleware(CORSMiddleware, ...)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(RateLimitingMiddleware)

# 路由注册
app.include_router(auth_router, prefix="/api/v1/auth")
app.include_router(ai_tutor_router, prefix="/api/v1/ai")
```

### 2. 数据库架构

```python
# app/core/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_recycle=300
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
```

### 3. AI服务集成

```python
# app/services/ai_tutor.py
class AITutorService:
    def __init__(self):
        self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.anthropic_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
    
    async def generate_response(self, user_message: str, context: dict) -> str:
        # 智能路由到合适的模型
        # 实现对话状态管理
        # 个性化响应生成
        pass
```

## 📊 数据库设计

### 核心表结构

```sql
-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role user_role NOT NULL DEFAULT 'student',
    grade VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 课程表
CREATE TABLE courses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(200) NOT NULL,
    subject VARCHAR(50) NOT NULL,
    grade VARCHAR(10) NOT NULL,
    difficulty_level INTEGER CHECK (difficulty_level BETWEEN 1 AND 5),
    content JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 学习记录表
CREATE TABLE learning_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    course_id UUID REFERENCES courses(id),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    progress_data JSONB,
    performance_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- AI对话会话表
CREATE TABLE ai_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_type VARCHAR(50) NOT NULL,
    conversation_history JSONB NOT NULL,
    context_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🚀 性能优化策略

### 1. 数据库优化
- **连接池**: 使用异步连接池，最大连接数100
- **索引策略**: 为常用查询字段建立复合索引
- **读写分离**: 主从数据库配置
- **分片策略**: 按用户ID进行水平分片

### 2. 缓存策略
```python
# Redis缓存分层
CACHE_LAYERS = {
    "user_session": 3600,      # 用户会话 1小时
    "course_content": 7200,    # 课程内容 2小时
    "ai_responses": 1800,      # AI响应 30分钟
    "analytics": 900           # 分析数据 15分钟
}
```

### 3. API性能目标
- **简单查询**: < 200ms
- **复杂查询**: < 1s
- **AI推理**: < 3s
- **并发能力**: 1000+ QPS

## 🔒 安全架构

### 1. 认证授权
```python
# JWT Token 管理
class SecurityService:
    @staticmethod
    def create_access_token(user_id: str) -> str:
        payload = {
            "sub": user_id,
            "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
            "type": "access"
        }
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
```

### 2. 数据安全
- **敏感数据加密**: 用户密码、个人信息
- **传输加密**: HTTPS + TLS 1.3
- **访问控制**: RBAC权限模型
- **API限流**: 每分钟100次请求

### 3. 隐私保护
- **数据匿名化**: 学习数据去标识化
- **GDPR合规**: 用户数据删除权
- **审计日志**: 完整的操作记录

## 🧪 测试策略

### 1. 测试分层
```python
# 测试配置
pytest_plugins = [
    "pytest_asyncio",
    "pytest_mock",
    "pytest_cov"
]

# 测试覆盖率目标
COVERAGE_TARGET = 90%
```

### 2. 测试类型
- **单元测试**: 业务逻辑测试
- **集成测试**: API端到端测试  
- **性能测试**: 负载和压力测试
- **AI测试**: 模型响应质量测试

## 🚀 部署架构

### 1. 容器化部署
```yaml
# docker-compose.yml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://postgres:password@db:5432/beiming
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: beiming
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
  
  redis:
    image: redis:7-alpine
```

### 2. CI/CD流程
```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: |
          pytest --cov=app --cov-report=xml
      - name: Code quality
        run: |
          black --check .
          isort --check-only .
          flake8 .
          mypy app/
```

## 📈 监控与运维

### 1. 应用监控
- **性能监控**: Prometheus + Grafana
- **日志聚合**: ELK Stack
- **错误追踪**: Sentry
- **健康检查**: /health 端点

### 2. 业务指标
- **用户活跃度**: DAU/MAU
- **学习效果**: 完成率、准确率
- **AI交互**: 对话轮次、满意度
- **系统稳定性**: 可用性、响应时间

## 🔄 扩展计划

### 1. 微服务拆分
- **用户服务**: 认证、用户管理
- **课程服务**: 内容管理、推荐
- **AI服务**: 对话、分析
- **数据服务**: 统计、报表

### 2. 技术演进
- **消息队列**: RabbitMQ / Apache Kafka
- **服务网格**: Istio
- **容器编排**: Kubernetes
- **云原生**: 多云部署

---

## ✅ MVP阶段交付标准

### 功能完整性
- ✅ 用户注册登录
- ✅ AI对话式学习
- ✅ 基础个性化推荐
- ✅ 学习进度跟踪
- ✅ 教师管理功能

### 技术指标
- ✅ API响应时间 < 1s
- ✅ 系统可用性 > 99%
- ✅ 测试覆盖率 > 90%
- ✅ 代码质量通过检查

### 安全合规
- ✅ 用户数据加密
- ✅ API安全认证
- ✅ 隐私保护措施
- ✅ 审计日志完整

这个技术架构设计将为北冥智学MVP版本提供稳定、高性能、可扩展的技术基础。