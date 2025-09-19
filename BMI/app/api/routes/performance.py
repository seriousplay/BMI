"""
性能监控路由
Performance Monitoring Routes
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any

from app.api.dependencies.database import get_db_session
from app.api.dependencies.auth import get_current_active_user
from app.schemas.base import APIResponse
from app.models import User
from app.services.ai_manager import ai_manager
from app.services.cache_warmer import cache_warmer
from cache_manager import cache_manager

router = APIRouter()


@router.get(
    "/system/status",
    response_model=APIResponse[Dict[str, Any]],
    summary="获取系统状态",
    description="获取系统整体运行状态和性能指标"
)
async def get_system_status(
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[Dict[str, Any]]:
    """获取系统状态"""
    
    # AI服务状态
    ai_health = await ai_manager.health_check_all()
    ai_metrics = ai_manager.get_metrics_summary()
    
    # 缓存状态
    cache_stats = cache_manager.get_stats()
    warmup_stats = cache_warmer.get_warmup_stats()
    
    # 数据库连接池状态
    db_pool_info = {
        "size": session.bind.pool.size(),
        "checked_in": session.bind.pool.checkedin(),
        "checked_out": session.bind.pool.checkedout(),
        "overflow": session.bind.pool.overflow(),
        "invalid": session.bind.pool.invalid()
    }
    
    system_status = {
        "timestamp": cache_warmer.warmup_stats.get("last_warmup_time"),
        "ai_services": {
            "available_providers": list(ai_health.keys()),
            "healthy_providers": [name for name, status in ai_health.items() if status],
            "unhealthy_providers": [name for name, status in ai_health.items() if not status],
            "metrics": ai_metrics
        },
        "cache_system": {
            "stats": cache_stats,
            "warmup_stats": warmup_stats
        },
        "database": {
            "pool_info": db_pool_info,
            "status": "healthy"
        },
        "overall_health": "healthy" if all(ai_health.values()) else "degraded"
    }
    
    return APIResponse(
        success=True,
        message="系统状态获取成功",
        data=system_status
    )


@router.get(
    "/ai/metrics",
    response_model=APIResponse[Dict[str, Any]],
    summary="获取AI服务指标",
    description="获取AI服务的详细性能指标"
)
async def get_ai_metrics() -> APIResponse[Dict[str, Any]]:
    """获取AI服务指标"""
    
    metrics = ai_manager.get_metrics_summary()
    health_status = await ai_manager.health_check_all()
    
    ai_metrics = {
        "provider_metrics": metrics,
        "health_status": health_status,
        "load_balancer_weights": ai_manager.load_balancer_weights,
        "concurrent_limit": ai_manager.max_concurrent_requests,
        "total_providers": len(ai_manager.providers)
    }
    
    return APIResponse(
        success=True,
        message="AI服务指标获取成功",
        data=ai_metrics
    )


@router.get(
    "/cache/stats",
    response_model=APIResponse[Dict[str, Any]],
    summary="获取缓存统计",
    description="获取缓存系统的统计信息和性能指标"
)
async def get_cache_stats() -> APIResponse[Dict[str, Any]]:
    """获取缓存统计"""
    
    cache_stats = cache_manager.get_stats()
    warmup_stats = cache_warmer.get_warmup_stats()
    
    cache_info = {
        "cache_manager_stats": cache_stats,
        "warmup_stats": warmup_stats,
        "cache_strategy": cache_manager.strategy.value,
        "memory_cache_size": cache_manager.memory_cache.max_size
    }
    
    return APIResponse(
        success=True,
        message="缓存统计获取成功",
        data=cache_info
    )


@router.post(
    "/cache/warm",
    response_model=APIResponse[Dict[str, Any]],
    summary="手动预热缓存",
    description="手动触发用户缓存预热"
)
async def manual_cache_warm(
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[Dict[str, Any]]:
    """手动预热缓存"""
    
    try:
        # 构建用户上下文
        user_context = {
            "grade_level": getattr(current_user, "grade_level", None),
            "subjects": getattr(current_user, "subjects", []),
            "recent_ai_topics": [],
            "active_courses": []
        }
        
        # 执行预热
        warmup_result = await cache_warmer.warm_user_cache_on_login(
            str(current_user.id), 
            user_context
        )
        
        return APIResponse(
            success=True,
            message="缓存预热完成",
            data=warmup_result
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"缓存预热失败: {str(e)}"
        )


@router.post(
    "/cache/clear",
    response_model=APIResponse[Dict[str, Any]],
    summary="清理缓存",
    description="清理用户相关缓存"
)
async def clear_user_cache(
    current_user: User = Depends(get_current_active_user)
) -> APIResponse[Dict[str, Any]]:
    """清理用户缓存"""
    
    try:
        # 清理用户相关的缓存标签
        user_tags = [f"user:{current_user.id}"]
        deleted_count = cache_manager.invalidate_by_tags(user_tags)
        
        return APIResponse(
            success=True,
            message="用户缓存清理完成",
            data={
                "user_id": str(current_user.id),
                "deleted_entries": deleted_count
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"缓存清理失败: {str(e)}"
        )


@router.get(
    "/performance/test",
    response_model=APIResponse[Dict[str, Any]],
    summary="性能测试",
    description="运行简单的性能基准测试"
)
async def performance_benchmark() -> APIResponse[Dict[str, Any]]:
    """性能基准测试"""
    
    import time
    import asyncio
    
    results = {}
    
    # 1. 缓存性能测试
    start_time = time.time()
    for i in range(1000):
        cache_manager.set(f"test_key_{i}", f"test_value_{i}", ttl=60)
    cache_write_time = time.time() - start_time
    
    start_time = time.time()
    for i in range(1000):
        cache_manager.get(f"test_key_{i}")
    cache_read_time = time.time() - start_time
    
    # 清理测试数据
    for i in range(1000):
        cache_manager.delete(f"test_key_{i}")
    
    results["cache_performance"] = {
        "write_1000_entries_ms": cache_write_time * 1000,
        "read_1000_entries_ms": cache_read_time * 1000,
        "write_ops_per_second": 1000 / cache_write_time if cache_write_time > 0 else 0,
        "read_ops_per_second": 1000 / cache_read_time if cache_read_time > 0 else 0
    }
    
    # 2. AI服务延迟测试
    try:
        start_time = time.time()
        health_results = await ai_manager.health_check_all()
        ai_health_time = time.time() - start_time
        
        results["ai_performance"] = {
            "health_check_time_ms": ai_health_time * 1000,
            "available_providers": len([h for h in health_results.values() if h]),
            "total_providers": len(health_results)
        }
    except Exception as e:
        results["ai_performance"] = {
            "error": str(e)
        }
    
    return APIResponse(
        success=True,
        message="性能基准测试完成",
        data=results
    )


@router.get(
    "/db/pool-status",
    response_model=APIResponse[Dict[str, Any]],
    summary="数据库连接池状态",
    description="获取数据库连接池的详细状态信息"
)
async def get_db_pool_status(
    session: AsyncSession = Depends(get_db_session)
) -> APIResponse[Dict[str, Any]]:
    """获取数据库连接池状态"""
    
    pool = session.bind.pool
    
    pool_status = {
        "pool_size": pool.size(),
        "checked_in_connections": pool.checkedin(),
        "checked_out_connections": pool.checkedout(),
        "overflow_connections": pool.overflow(),
        "invalid_connections": pool.invalid(),
        "total_connections": pool.checkedin() + pool.checkedout(),
        "utilization_rate": (pool.checkedout() / pool.size() * 100) if pool.size() > 0 else 0,
        "pool_health": "healthy" if pool.checkedout() < pool.size() * 0.8 else "high_utilization"
    }
    
    return APIResponse(
        success=True,
        message="数据库连接池状态获取成功",
        data=pool_status
    )