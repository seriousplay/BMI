"""
北冥智学API路由
API routes for Bei Ming Intelligence
"""

from fastapi import APIRouter

from app.api.routes import health, auth, users, agents, recommendations, learning, teacher, performance

# 创建主路由器
api_router = APIRouter()

# 包含各个模块的路由
api_router.include_router(health.router, prefix="/health", tags=["健康检查"])
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
api_router.include_router(agents.router, prefix="/agents", tags=["AI智能体"])
api_router.include_router(performance.router, prefix="/performance", tags=["性能监控"])
api_router.include_router(recommendations.router)
api_router.include_router(learning.router)
api_router.include_router(teacher.router)

# 待实现的路由模块
# api_router.include_router(courses.router, prefix="/courses", tags=["课程管理"])