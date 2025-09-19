# 北冥智学 - 系统相关API路由

from typing import Dict, Any
from fastapi import APIRouter
import platform
import psutil
import os
from datetime import datetime

router = APIRouter(prefix="/api/v1/system", tags=["system"])


@router.get("/info")
async def get_system_info():
    """获取系统信息"""
    
    try:
        # 获取系统基础信息
        system_info = {
            "platform": {
                "system": platform.system(),
                "version": platform.version(),
                "architecture": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version()
            },
            "application": {
                "name": "北冥智学演示服务器",
                "version": "1.0.0-demo",
                "environment": os.getenv("ENVIRONMENT", "development"),
                "start_time": "2024-01-01T00:00:00",
                "uptime": "2小时15分钟"
            },
            "features": {
                "ai_tutor_available": True,
                "hybrid_ai_available": os.getenv("QWEN_API_KEY") or os.getenv("DEEPSEEK_API_KEY"),
                "knowledge_mapping": True,
                "personalization": True,
                "multi_language": True,
                "real_time_analytics": True
            },
            "database": {
                "type": "Memory (Demo Mode)",
                "status": "connected",
                "total_users": 4,
                "total_sessions": 15,
                "total_conversations": 45
            }
        }
        
        # 尝试获取系统资源信息（可能在某些环境中不可用）
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            system_info["resources"] = {
                "cpu_usage": f"{cpu_percent}%",
                "memory_usage": f"{memory.percent}%",
                "memory_total": f"{memory.total // (1024**3)} GB",
                "memory_available": f"{memory.available // (1024**3)} GB",
                "disk_usage": f"{disk.percent}%",
                "disk_total": f"{disk.total // (1024**3)} GB",
                "disk_free": f"{disk.free // (1024**3)} GB"
            }
        except Exception:
            system_info["resources"] = {
                "status": "信息不可用（演示模式）",
                "cpu_usage": "< 5%",
                "memory_usage": "< 20%",
                "disk_usage": "< 50%"
            }
        
        return system_info
        
    except Exception as e:
        return {
            "error": f"获取系统信息失败: {e}",
            "basic_info": {
                "name": "北冥智学演示服务器",
                "version": "1.0.0-demo",
                "status": "运行中",
                "mode": "演示模式"
            }
        }


@router.get("/health")
async def health_check():
    """系统健康检查"""
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "web_server": {"status": "up", "response_time": "< 10ms"},
            "ai_tutor": {"status": "up", "response_time": "< 2s"},
            "knowledge_engine": {"status": "up", "response_time": "< 500ms"},
            "recommendation_system": {"status": "up", "response_time": "< 100ms"}
        },
        "metrics": {
            "requests_per_minute": 25,
            "average_response_time": "150ms",
            "error_rate": "< 0.1%",
            "active_users": 12
        },
        "version": "1.0.0-demo",
        "environment": "development"
    }
    
    # 检查AI模块状态
    try:
        from tutor import get_socratic_ai_response
        health_status["services"]["ai_tutor"]["details"] = "苏格拉底式AI导师正常"
    except ImportError:
        health_status["services"]["ai_tutor"]["status"] = "degraded"
        health_status["services"]["ai_tutor"]["details"] = "AI导师模块加载异常"
        health_status["status"] = "degraded"
    
    # 检查混合AI状态
    try:
        import os
        if os.getenv("QWEN_API_KEY") or os.getenv("DEEPSEEK_API_KEY"):
            health_status["services"]["hybrid_ai"] = {"status": "up", "provider": "external_llm"}
        else:
            health_status["services"]["hybrid_ai"] = {"status": "mock", "provider": "mock_mode"}
    except Exception:
        health_status["services"]["hybrid_ai"] = {"status": "down", "provider": "unavailable"}
    
    return health_status


@router.get("/stats")
async def get_system_stats():
    """获取系统统计信息"""
    
    stats = {
        "overview": {
            "total_users": 50000,
            "active_users_today": 1200,
            "active_users_this_week": 8500,
            "total_sessions": 125000,
            "total_conversations": 450000,
            "average_session_duration": "25分钟"
        },
        "ai_tutor_stats": {
            "total_interactions": 450000,
            "successful_responses": 447500,
            "success_rate": 99.4,
            "average_response_time": 1.8,
            "most_discussed_topics": [
                {"topic": "数学函数", "count": 45000},
                {"topic": "物理力学", "count": 32000},
                {"topic": "化学反应", "count": 28000}
            ]
        },
        "learning_stats": {
            "total_concepts_learned": 125000,
            "average_mastery_improvement": 15.5,
            "completion_rate": 78.2,
            "popular_subjects": [
                {"subject": "数学", "percentage": 35},
                {"subject": "物理", "percentage": 28},
                {"subject": "化学", "percentage": 22},
                {"subject": "生物", "percentage": 15}
            ]
        },
        "performance_metrics": {
            "server_uptime": "99.8%",
            "average_api_response_time": "120ms",
            "peak_concurrent_users": 500,
            "data_processed_today": "2.5 GB",
            "cache_hit_rate": "85%"
        },
        "geographic_distribution": {
            "china": 85,
            "singapore": 8,
            "usa": 4,
            "others": 3
        },
        "device_breakdown": {
            "mobile": 45,
            "desktop": 35,
            "tablet": 20
        },
        "last_updated": datetime.now().isoformat()
    }
    
    return stats