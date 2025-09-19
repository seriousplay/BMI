"""
分析追踪中间件
Analytics Tracking Middleware
"""

import time
import asyncio
import logging
from typing import Callable, Dict, Any
from datetime import datetime
from uuid import UUID

from fastapi import Request, Response, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.services.analytics_service import BehaviorAnalyticsService
from app.models.analytics import EventType
from app.api.dependencies.auth import get_current_user_from_token
from app.core.database import get_db_session

logger = logging.getLogger(__name__)


class AnalyticsTrackingMiddleware(BaseHTTPMiddleware):
    """分析追踪中间件"""
    
    def __init__(
        self,
        app,
        excluded_paths: list[str] = None,
        track_anonymous: bool = False,
        sample_rate: float = 1.0
    ):
        super().__init__(app)
        self.excluded_paths = excluded_paths or [
            "/docs",
            "/redoc",
            "/openapi.json",
            "/favicon.ico",
            "/health",
            "/metrics"
        ]
        self.track_anonymous = track_anonymous
        self.sample_rate = sample_rate
        
        # 需要特殊处理的API端点
        self.api_endpoints = {
            "/auth/login": "login",
            "/auth/logout": "logout", 
            "/auth/register": "register",
            "/courses": "course_access",
            "/assignments": "assignment_access",
            "/quizzes": "quiz_access"
        }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """处理请求并记录分析数据"""
        
        # 检查是否需要跳过追踪
        if await self._should_skip_tracking(request):
            return await call_next(request)
        
        # 采样率控制
        import random
        if random.random() > self.sample_rate:
            return await call_next(request)
        
        start_time = time.time()
        
        # 获取用户信息
        user = await self._get_current_user(request)
        
        if not user and not self.track_anonymous:
            return await call_next(request)
        
        # 处理请求
        response = None
        error = None
        
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(f"请求处理出错: {str(e)}")
            error = e
            # 返回错误响应
            response = JSONResponse(
                status_code=500,
                content={"detail": "内部服务器错误"}
            )
        
        # 计算响应时间
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # 转换为毫秒
        
        # 异步记录分析数据
        if user:
            asyncio.create_task(
                self._track_request(
                    request=request,
                    response=response,
                    user_id=user.id,
                    response_time=response_time,
                    error=error
                )
            )
        
        return response

    async def _should_skip_tracking(self, request: Request) -> bool:
        """判断是否应该跳过追踪"""
        
        # 检查排除路径
        path = request.url.path
        for excluded_path in self.excluded_paths:
            if path.startswith(excluded_path):
                return True
        
        # 检查是否为静态资源
        static_extensions = ['.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.woff', '.woff2']
        if any(path.endswith(ext) for ext in static_extensions):
            return True
        
        # 检查是否为OPTIONS请求
        if request.method == "OPTIONS":
            return True
        
        return False

    async def _get_current_user(self, request: Request):
        """获取当前用户"""
        try:
            # 从Authorization头获取token
            authorization = request.headers.get("Authorization")
            if not authorization or not authorization.startswith("Bearer "):
                return None
            
            token = authorization.split(" ")[1]
            
            # 使用依赖注入获取用户信息
            user = await get_current_user_from_token(token)
            return user
            
        except Exception as e:
            logger.debug(f"获取用户信息失败: {str(e)}")
            return None

    async def _track_request(
        self,
        request: Request,
        response: Response,
        user_id: UUID,
        response_time: float,
        error: Exception = None
    ):
        """追踪请求"""
        try:
            async with get_db_session() as db:
                service = BehaviorAnalyticsService(db)
                
                # 确定事件类型
                event_type = await self._determine_event_type(request, response, error)
                
                # 构建事件属性
                properties = {
                    "response_time": response_time,
                    "status_code": response.status_code if response else 500,
                    "request_method": request.method,
                    "content_length": response.headers.get("content-length") if response else None
                }
                
                if error:
                    properties["error_type"] = type(error).__name__
                    properties["error_message"] = str(error)
                
                # 构建请求信息
                request_info = {
                    "user_agent": request.headers.get("user-agent"),
                    "ip_address": request.client.host if request.client else None,
                    "page_url": str(request.url),
                    "referrer": request.headers.get("referer"),
                    "api_endpoint": request.url.path,
                    "http_method": request.method
                }
                
                # 记录事件
                await service.track_event(
                    user_id=user_id,
                    event_type=event_type,
                    event_name=await self._generate_event_name(request),
                    properties=properties,
                    request_info=request_info
                )
                
        except Exception as e:
            logger.error(f"追踪请求出错: {str(e)}")

    async def _determine_event_type(
        self,
        request: Request,
        response: Response,
        error: Exception = None
    ) -> EventType:
        """确定事件类型"""
        
        if error:
            return EventType.ERROR
        
        # 基于HTTP方法确定
        if request.method == "GET":
            if "/api/" in request.url.path:
                return EventType.API_CALL
            else:
                return EventType.PAGE_VIEW
        
        # 基于路径确定
        path = request.url.path
        
        if "/login" in path:
            return EventType.LOGIN
        elif "/logout" in path:
            return EventType.LOGOUT
        elif "/courses" in path or "/lessons" in path:
            return EventType.CONTENT_ACCESS
        elif "/assignments" in path:
            if request.method == "POST":
                return EventType.ASSIGNMENT_SUBMIT
            else:
                return EventType.ASSIGNMENT_START
        elif "/quizzes" in path:
            return EventType.QUIZ_ATTEMPT
        elif "/search" in path:
            return EventType.SEARCH_QUERY
        else:
            return EventType.API_CALL

    async def _generate_event_name(self, request: Request) -> str:
        """生成事件名称"""
        
        method = request.method
        path = request.url.path
        
        # 特殊端点的命名
        for endpoint, name in self.api_endpoints.items():
            if endpoint in path:
                return f"{method}_{name}"
        
        # 一般性命名规则
        if "/api/" in path:
            # API调用
            path_parts = [p for p in path.split("/") if p and p != "api"]
            if path_parts:
                resource = path_parts[0]
                if len(path_parts) > 1 and path_parts[1].replace("-", "").replace("_", "").isalnum():
                    action = path_parts[1]
                    return f"{method}_{resource}_{action}"
                else:
                    return f"{method}_{resource}"
        
        # 页面访问
        if path == "/" or path == "/home":
            return "首页访问"
        elif "/courses" in path:
            return "课程页面访问"
        elif "/profile" in path:
            return "个人资料页面访问"
        elif "/dashboard" in path:
            return "仪表板访问"
        
        # 默认命名
        return f"{method}_{path.replace('/', '_').strip('_')}"


class PerformanceTrackingMiddleware(BaseHTTPMiddleware):
    """性能追踪中间件"""
    
    def __init__(
        self,
        app,
        slow_request_threshold: float = 1000.0,  # 毫秒
        enable_detailed_tracking: bool = True
    ):
        super().__init__(app)
        self.slow_request_threshold = slow_request_threshold
        self.enable_detailed_tracking = enable_detailed_tracking
        self.request_metrics = {}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """追踪性能指标"""
        
        start_time = time.time()
        
        # 记录请求开始
        request_id = id(request)
        self.request_metrics[request_id] = {
            "start_time": start_time,
            "path": request.url.path,
            "method": request.method
        }
        
        # 处理请求
        response = await call_next(request)
        
        # 计算性能指标
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        # 记录性能数据
        if self.enable_detailed_tracking:
            await self._record_performance_metrics(
                request=request,
                response=response,
                response_time=response_time
            )
        
        # 检查慢请求
        if response_time > self.slow_request_threshold:
            logger.warning(
                f"慢请求检测: {request.method} {request.url.path} "
                f"耗时 {response_time:.2f}ms"
            )
        
        # 清理请求指标
        self.request_metrics.pop(request_id, None)
        
        # 添加性能头
        response.headers["X-Response-Time"] = f"{response_time:.2f}ms"
        
        return response

    async def _record_performance_metrics(
        self,
        request: Request,
        response: Response,
        response_time: float
    ):
        """记录性能指标"""
        try:
            # 获取用户信息
            user = await self._get_current_user(request)
            if not user:
                return
            
            async with get_db_session() as db:
                service = BehaviorAnalyticsService(db)
                
                # 记录性能事件
                properties = {
                    "response_time": response_time,
                    "status_code": response.status_code,
                    "content_length": response.headers.get("content-length"),
                    "memory_usage": await self._get_memory_usage(),
                    "cpu_usage": await self._get_cpu_usage()
                }
                
                request_info = {
                    "user_agent": request.headers.get("user-agent"),
                    "ip_address": request.client.host if request.client else None,
                    "api_endpoint": request.url.path,
                    "http_method": request.method
                }
                
                await service.track_event(
                    user_id=user.id,
                    event_type=EventType.PERFORMANCE_METRIC,
                    event_name=f"性能指标_{request.method}_{request.url.path}",
                    properties=properties,
                    request_info=request_info
                )
                
        except Exception as e:
            logger.error(f"记录性能指标出错: {str(e)}")

    async def _get_current_user(self, request: Request):
        """获取当前用户（简化版）"""
        try:
            authorization = request.headers.get("Authorization")
            if not authorization or not authorization.startswith("Bearer "):
                return None
            
            token = authorization.split(" ")[1]
            return await get_current_user_from_token(token)
            
        except Exception:
            return None

    async def _get_memory_usage(self) -> float:
        """获取内存使用量"""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024  # MB
        except ImportError:
            return 0.0
        except Exception:
            return 0.0

    async def _get_cpu_usage(self) -> float:
        """获取CPU使用率"""
        try:
            import psutil
            return psutil.cpu_percent(interval=None)
        except ImportError:
            return 0.0
        except Exception:
            return 0.0


class ErrorTrackingMiddleware(BaseHTTPMiddleware):
    """错误追踪中间件"""
    
    def __init__(self, app, track_4xx_errors: bool = True):
        super().__init__(app)
        self.track_4xx_errors = track_4xx_errors

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """追踪错误"""
        
        try:
            response = await call_next(request)
            
            # 检查是否需要记录错误
            if self._should_track_error(response):
                await self._track_error(request, response)
            
            return response
            
        except Exception as e:
            logger.error(f"请求处理异常: {str(e)}")
            
            # 记录异常
            await self._track_exception(request, e)
            
            # 返回错误响应
            return JSONResponse(
                status_code=500,
                content={
                    "detail": "内部服务器错误",
                    "error_id": str(time.time())
                }
            )

    def _should_track_error(self, response: Response) -> bool:
        """判断是否应该追踪错误"""
        if response.status_code >= 500:
            return True
        
        if self.track_4xx_errors and 400 <= response.status_code < 500:
            return True
        
        return False

    async def _track_error(self, request: Request, response: Response):
        """追踪HTTP错误"""
        try:
            user = await self._get_current_user(request)
            if not user:
                return
            
            async with get_db_session() as db:
                service = BehaviorAnalyticsService(db)
                
                properties = {
                    "status_code": response.status_code,
                    "error_type": "http_error",
                    "request_path": request.url.path,
                    "request_method": request.method
                }
                
                request_info = {
                    "user_agent": request.headers.get("user-agent"),
                    "ip_address": request.client.host if request.client else None,
                    "api_endpoint": request.url.path,
                    "http_method": request.method
                }
                
                await service.track_event(
                    user_id=user.id,
                    event_type=EventType.ERROR,
                    event_name=f"HTTP错误_{response.status_code}",
                    properties=properties,
                    request_info=request_info
                )
                
        except Exception as e:
            logger.error(f"追踪HTTP错误失败: {str(e)}")

    async def _track_exception(self, request: Request, exception: Exception):
        """追踪异常"""
        try:
            user = await self._get_current_user(request)
            if not user:
                return
            
            async with get_db_session() as db:
                service = BehaviorAnalyticsService(db)
                
                properties = {
                    "exception_type": type(exception).__name__,
                    "exception_message": str(exception),
                    "request_path": request.url.path,
                    "request_method": request.method
                }
                
                request_info = {
                    "user_agent": request.headers.get("user-agent"),
                    "ip_address": request.client.host if request.client else None,
                    "api_endpoint": request.url.path,
                    "http_method": request.method
                }
                
                await service.track_event(
                    user_id=user.id,
                    event_type=EventType.ERROR,
                    event_name=f"异常_{type(exception).__name__}",
                    properties=properties,
                    request_info=request_info
                )
                
        except Exception as e:
            logger.error(f"追踪异常失败: {str(e)}")

    async def _get_current_user(self, request: Request):
        """获取当前用户"""
        try:
            authorization = request.headers.get("Authorization")
            if not authorization or not authorization.startswith("Bearer "):
                return None
            
            token = authorization.split(" ")[1]
            return await get_current_user_from_token(token)
            
        except Exception:
            return None