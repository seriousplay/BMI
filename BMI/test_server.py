#!/usr/bin/env python3
"""
北冥智学测试服务器
Simple test server for performance testing
"""

import asyncio
import json
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import time
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="北冥智学测试服务器",
    description="Performance Testing Server",
    version="1.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求处理时间中间件
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# 简单的内存缓存
cache_store = {}

# 已删除用户的存储
deleted_users = set()

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用北冥智学测试API",
        "version": "1.0.0",
        "docs": "/docs",
        "timestamp": time.time()
    }

@app.get("/api/v1/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "cache_size": len(cache_store)
    }

@app.get("/api/v1/performance/system/status")
async def get_system_status():
    """获取系统状态"""
    return {
        "success": True,
        "message": "系统状态正常",
        "data": {
            "timestamp": time.time(),
            "cache_stats": {
                "entries": len(cache_store),
                "hit_rate": 0.85
            },
            "ai_services": {
                "available_providers": ["test_provider"],
                "healthy_providers": ["test_provider"]
            },
            "overall_health": "healthy"
        }
    }

@app.get("/api/v1/performance/cache/stats")
async def get_cache_stats():
    """获取缓存统计"""
    return {
        "success": True,
        "message": "缓存统计获取成功",
        "data": {
            "cache_manager_stats": {
                "entries": len(cache_store),
                "hit_rate": 0.85,
                "total_hits": 1000,
                "total_misses": 150
            },
            "warmup_stats": {
                "total_warmed": 50,
                "last_warmup_time": time.time()
            }
        }
    }

@app.post("/api/v1/performance/test")
async def performance_test():
    """性能基准测试"""
    start_time = time.time()
    
    # 模拟缓存操作
    for i in range(100):
        cache_store[f"test_key_{i}"] = f"test_value_{i}"
    
    cache_write_time = time.time() - start_time
    
    start_time = time.time()
    for i in range(100):
        _ = cache_store.get(f"test_key_{i}")
    cache_read_time = time.time() - start_time
    
    # 清理测试数据
    for i in range(100):
        cache_store.pop(f"test_key_{i}", None)
    
    return {
        "success": True,
        "message": "性能基准测试完成",
        "data": {
            "cache_performance": {
                "write_100_entries_ms": cache_write_time * 1000,
                "read_100_entries_ms": cache_read_time * 1000,
                "write_ops_per_second": 100 / cache_write_time if cache_write_time > 0 else 0,
                "read_ops_per_second": 100 / cache_read_time if cache_read_time > 0 else 0
            }
        }
    }

@app.post("/api/v1/agents/chat")
async def ai_chat(request: Request):
    """模拟AI对话"""
    body = await request.json()
    message = body.get("message", "")
    
    # 模拟AI处理时间
    await asyncio.sleep(0.1)
    
    return {
        "success": True,
        "data": {
            "content": f"这是对'{message}'的AI回复",
            "model_name": "test_model",
            "tokens_used": len(message) * 2,
            "response_time": 0.1
        }
    }

@app.get("/api/v1/users")
async def get_users(page: int = 1, size: int = 20):
    """获取用户列表"""
    # 模拟数据库查询延迟
    await asyncio.sleep(0.05)
    
    # 生成所有用户，然后过滤掉已删除的用户
    all_users = [
        {
            "id": f"user_{i}",
            "username": f"user{i}",
            "email": f"user{i}@example.com",
            "grade_level": "初二",
            "created_at": time.time()
        }
        for i in range(1, 1001)  # 生成1000个用户
        if f"user_{i}" not in deleted_users  # 过滤掉已删除的用户
    ]
    
    # 计算分页
    total = len(all_users)
    start_idx = (page - 1) * size
    end_idx = start_idx + size
    users = all_users[start_idx:end_idx]
    
    return {
        "success": True,
        "data": {
            "items": users,
            "total": total,
            "page": page,
            "size": size
        }
    }

@app.delete("/api/v1/users/{user_id}")
async def delete_user(user_id: str):
    """删除用户（模拟）"""
    # 模拟删除操作延迟
    await asyncio.sleep(0.02)
    
    # 简单验证：检查用户ID格式
    if not user_id or user_id == "admin":
        return {
            "success": False,
            "message": "无法删除管理员账户或无效用户ID"
        }
    
    # 将用户ID添加到删除列表中
    deleted_users.add(user_id)
    
    return {
        "success": True,
        "message": "用户删除成功",
        "data": {"user_id": user_id}
    }

@app.get("/api/v1/performance/benchmark")
async def benchmark():
    """简单性能基准测试"""
    results = {}
    
    # CPU密集型任务
    start_time = time.time()
    result = sum(i*i for i in range(10000))
    cpu_time = time.time() - start_time
    
    # 内存操作
    start_time = time.time()
    data = list(range(10000))
    memory_time = time.time() - start_time
    
    # 异步操作
    start_time = time.time()
    await asyncio.sleep(0.01)
    async_time = time.time() - start_time
    
    return {
        "success": True,
        "data": {
            "cpu_benchmark_ms": cpu_time * 1000,
            "memory_benchmark_ms": memory_time * 1000,
            "async_benchmark_ms": async_time * 1000,
            "computed_result": result
        }
    }

if __name__ == "__main__":
    print("🚀 启动北冥智学测试服务器")
    print("📊 支持性能测试API端点")
    print("🌐 访问地址: http://localhost:8008")
    print("📖 API文档: http://localhost:8008/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8008,
        log_level="info"
    )