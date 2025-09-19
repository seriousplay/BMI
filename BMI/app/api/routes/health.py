"""
健康检查路由
Health Check Routes
"""

from datetime import datetime
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.database import get_db_session, check_database_health
from app.schemas.base import HealthCheckResponse, APIResponse
from app.core.config import settings

router = APIRouter()


@router.get(
    "",
    response_model=APIResponse[HealthCheckResponse],
    summary="系统健康检查",
    description="检查系统各组件的健康状态"
)
async def health_check(
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[HealthCheckResponse]:
    """系统健康检查"""
    
    services_status = {}
    overall_status = "healthy"
    
    # 检查数据库连接
    try:
        await check_database_health(session)
        services_status["database"] = "healthy"
    except Exception as e:
        services_status["database"] = f"unhealthy: {str(e)}"
        overall_status = "unhealthy"
    
    # 检查Redis连接（如果配置了）
    try:
        import redis.asyncio as redis
        redis_client = redis.from_url(settings.REDIS_URL)
        await redis_client.ping()
        services_status["redis"] = "healthy"
        await redis_client.close()
    except Exception as e:
        services_status["redis"] = f"unhealthy: {str(e)}"
        if overall_status != "unhealthy":
            overall_status = "degraded"
    
    # 检查AI服务配置
    ai_services = []
    if settings.QWEN_API_KEY:
        ai_services.append("qwen")
    if settings.DEEPSEEK_API_KEY:
        ai_services.append("deepseek")
    if settings.OPENAI_API_KEY:
        ai_services.append("openai")
    if settings.ANTHROPIC_API_KEY:
        ai_services.append("anthropic")
    
    services_status["ai_services"] = f"configured: {', '.join(ai_services) if ai_services else 'none'}"
    
    health_data = HealthCheckResponse(
        status=overall_status,
        version=settings.VERSION,
        services=services_status
    )
    
    return APIResponse(
        success=overall_status != "unhealthy",
        message=f"系统状态: {overall_status}",
        data=health_data
    )


@router.get(
    "/ping",
    summary="简单存活检查",
    description="简单的服务存活检查"
)
async def ping():
    """简单存活检查"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "beiming-intelligence"
    }


@router.get(
    "/version",
    summary="版本信息",
    description="获取系统版本信息"
)
async def version_info():
    """获取版本信息"""
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG
    }


@router.get(
    "/metrics",
    summary="系统指标",
    description="获取系统运行指标（简化版）"
)
async def system_metrics():
    """获取系统指标"""
    import psutil
    import os
    
    # 获取系统资源使用情况
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # 获取进程信息
    process = psutil.Process(os.getpid())
    process_memory = process.memory_info()
    
    return {
        "system": {
            "cpu_percent": cpu_percent,
            "memory_total": memory.total,
            "memory_available": memory.available,
            "memory_percent": memory.percent,
            "disk_total": disk.total,
            "disk_free": disk.free,
            "disk_percent": disk.percent
        },
        "process": {
            "pid": os.getpid(),
            "memory_rss": process_memory.rss,
            "memory_vms": process_memory.vms,
            "cpu_percent": process.cpu_percent(),
            "create_time": process.create_time()
        },
        "timestamp": datetime.utcnow().isoformat()
    }