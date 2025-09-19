"""
AI管理器 - 高性能并发调用优化
High-Performance AI Manager with Concurrent Call Optimization
"""

import asyncio
import time
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging
from collections import defaultdict
import random

from app.core.config import settings
from app.services.ai_providers.base import BaseAIProvider, AIResponse
from app.services.ai_providers.qwen_provider import QwenProvider
from app.services.ai_providers.deepseek_provider import DeepSeekProvider
from app.services.ai_providers.zhipu_provider import ZhipuProvider
from app.services.ai_providers.baidu_provider import BaiduProvider
from app.services.ai_providers.openai_provider import OpenAIProvider
from app.services.ai_providers.anthropic_provider import AnthropicProvider

logger = logging.getLogger(__name__)


@dataclass
class ProviderMetrics:
    """供应商性能指标"""
    success_count: int = 0
    failure_count: int = 0
    total_response_time: float = 0.0
    last_success_time: Optional[datetime] = None
    last_failure_time: Optional[datetime] = None
    consecutive_failures: int = 0
    is_healthy: bool = True
    
    @property
    def success_rate(self) -> float:
        """成功率"""
        total = self.success_count + self.failure_count
        return self.success_count / total if total > 0 else 0.0
    
    @property
    def avg_response_time(self) -> float:
        """平均响应时间"""
        return self.total_response_time / self.success_count if self.success_count > 0 else float('inf')
    
    def update_success(self, response_time: float):
        """更新成功指标"""
        self.success_count += 1
        self.total_response_time += response_time
        self.last_success_time = datetime.now()
        self.consecutive_failures = 0
        self.is_healthy = True
    
    def update_failure(self):
        """更新失败指标"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        self.consecutive_failures += 1
        
        # 连续失败3次标记为不健康
        if self.consecutive_failures >= 3:
            self.is_healthy = False


@dataclass
class BatchRequest:
    """批量请求"""
    id: str
    message: str
    system_prompt: Optional[str] = None
    chat_history: Optional[List[Dict[str, str]]] = None
    user_context: Optional[Dict[str, Any]] = None
    priority: int = 5  # 1-10, 数字越小优先级越高
    timeout: float = 30.0
    max_retries: int = 2


@dataclass
class BatchResponse:
    """批量响应"""
    request_id: str
    response: Optional[AIResponse] = None
    error: Optional[str] = None
    provider_used: Optional[str] = None
    retry_count: int = 0


class AIProviderManager:
    """AI供应商管理器 - 支持并发调用和智能路由"""
    
    def __init__(self):
        self.providers: Dict[str, BaseAIProvider] = {}
        self.metrics: Dict[str, ProviderMetrics] = {}
        self.priority_map = settings.AI_PROVIDER_PRIORITY
        
        # 并发控制
        self.max_concurrent_requests = 20
        self.semaphore = asyncio.Semaphore(self.max_concurrent_requests)
        
        # 熔断器配置
        self.circuit_breaker_threshold = 5  # 失败阈值
        self.circuit_breaker_timeout = 300  # 5分钟后重试
        
        # 负载均衡
        self.load_balancer_weights: Dict[str, float] = {}
        
        # 初始化供应商
        self._initialize_providers()
    
    def _initialize_providers(self):
        """初始化AI供应商"""
        provider_classes = {
            'qwen': QwenProvider,
            'deepseek': DeepSeekProvider,
            'zhipu': ZhipuProvider,
            'baidu': BaiduProvider,
            'openai': OpenAIProvider,
            'anthropic': AnthropicProvider
        }
        
        for name, provider_class in provider_classes.items():
            try:
                provider = provider_class()
                if provider.is_available():
                    self.providers[name] = provider
                    self.metrics[name] = ProviderMetrics()
                    self.load_balancer_weights[name] = 1.0
                    logger.info(f"✅ AI供应商 {name} 已加载")
                else:
                    logger.warning(f"⚠️  AI供应商 {name} 不可用 (缺少配置)")
            except Exception as e:
                logger.error(f"❌ 初始化AI供应商 {name} 失败: {e}")
    
    async def select_optimal_provider(
        self, 
        exclude_providers: Optional[List[str]] = None,
        require_healthy: bool = True
    ) -> Optional[BaseAIProvider]:
        """选择最优供应商"""
        exclude_providers = exclude_providers or []
        
        # 过滤可用供应商
        available_providers = []
        for name, provider in self.providers.items():
            if name in exclude_providers:
                continue
            
            metrics = self.metrics[name]
            
            # 健康检查
            if require_healthy and not metrics.is_healthy:
                # 检查熔断器是否可以重试
                if (metrics.last_failure_time and 
                    datetime.now() - metrics.last_failure_time < timedelta(seconds=self.circuit_breaker_timeout)):
                    continue
            
            available_providers.append((name, provider, metrics))
        
        if not available_providers:
            return None
        
        # 计算权重分数 (成功率 * 0.6 + 响应时间权重 * 0.3 + 优先级权重 * 0.1)
        scored_providers = []
        for name, provider, metrics in available_providers:
            success_rate_score = metrics.success_rate
            
            # 响应时间权重 (越快越好)
            avg_time = metrics.avg_response_time
            if avg_time == float('inf'):
                time_score = 0.5  # 新供应商给中等分
            else:
                time_score = max(0, 1 - (avg_time / 10))  # 10秒内线性衰减
            
            # 优先级权重
            priority = self.priority_map.get(name, 10)
            priority_score = max(0, 1 - (priority / 10))
            
            # 负载均衡权重
            load_weight = self.load_balancer_weights.get(name, 1.0)
            
            total_score = (
                success_rate_score * 0.6 + 
                time_score * 0.3 + 
                priority_score * 0.1
            ) * load_weight
            
            scored_providers.append((name, provider, total_score))
        
        # 按分数排序，取最高分
        scored_providers.sort(key=lambda x: x[2], reverse=True)
        
        # 前三名中随机选择，避免总是选择同一个供应商
        top_providers = scored_providers[:min(3, len(scored_providers))]
        selected = random.choice(top_providers)
        
        logger.debug(f"🎯 选择AI供应商: {selected[0]} (分数: {selected[2]:.3f})")
        return selected[1]
    
    async def _execute_single_request(
        self, 
        request: BatchRequest,
        provider: BaseAIProvider,
        provider_name: str
    ) -> BatchResponse:
        """执行单个请求"""
        start_time = time.time()
        
        try:
            async with self.semaphore:  # 并发控制
                response = await asyncio.wait_for(
                    provider.chat(
                        message=request.message,
                        system_prompt=request.system_prompt,
                        chat_history=request.chat_history,
                        user_context=request.user_context
                    ),
                    timeout=request.timeout
                )
            
            # 更新成功指标
            response_time = time.time() - start_time
            self.metrics[provider_name].update_success(response_time)
            
            return BatchResponse(
                request_id=request.id,
                response=response,
                provider_used=provider_name
            )
            
        except asyncio.TimeoutError:
            self.metrics[provider_name].update_failure()
            return BatchResponse(
                request_id=request.id,
                error=f"请求超时 ({request.timeout}s)",
                provider_used=provider_name
            )
        except Exception as e:
            self.metrics[provider_name].update_failure()
            return BatchResponse(
                request_id=request.id,
                error=str(e),
                provider_used=provider_name
            )
    
    async def process_single_request(self, request: BatchRequest) -> BatchResponse:
        """处理单个请求（含重试逻辑）"""
        excluded_providers = []
        
        for retry in range(request.max_retries + 1):
            # 选择供应商
            provider = await self.select_optimal_provider(
                exclude_providers=excluded_providers
            )
            
            if not provider:
                return BatchResponse(
                    request_id=request.id,
                    error="无可用的AI供应商"
                )
            
            # 获取供应商名称
            provider_name = None
            for name, p in self.providers.items():
                if p is provider:
                    provider_name = name
                    break
            
            # 执行请求
            response = await self._execute_single_request(request, provider, provider_name)
            
            if response.response:  # 成功
                response.retry_count = retry
                return response
            
            # 失败，排除该供应商
            if provider_name:
                excluded_providers.append(provider_name)
            
            logger.warning(f"🔄 请求 {request.id} 重试 {retry + 1}/{request.max_retries + 1}")
        
        return BatchResponse(
            request_id=request.id,
            error="所有重试均失败",
            retry_count=request.max_retries
        )
    
    async def process_batch_requests(
        self, 
        requests: List[BatchRequest],
        max_concurrent: Optional[int] = None
    ) -> List[BatchResponse]:
        """批量处理请求"""
        if not requests:
            return []
        
        # 按优先级排序
        sorted_requests = sorted(requests, key=lambda x: x.priority)
        
        # 并发控制
        if max_concurrent is None:
            max_concurrent = min(len(requests), self.max_concurrent_requests)
        
        batch_semaphore = asyncio.Semaphore(max_concurrent)
        
        async def bounded_process(req: BatchRequest) -> BatchResponse:
            async with batch_semaphore:
                return await self.process_single_request(req)
        
        # 并发执行
        logger.info(f"🚀 开始批量处理 {len(requests)} 个AI请求 (并发: {max_concurrent})")
        start_time = time.time()
        
        tasks = [bounded_process(req) for req in sorted_requests]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理异常
        final_responses = []
        for i, response in enumerate(responses):
            if isinstance(response, Exception):
                final_responses.append(BatchResponse(
                    request_id=sorted_requests[i].id,
                    error=str(response)
                ))
            else:
                final_responses.append(response)
        
        total_time = time.time() - start_time
        logger.info(f"✅ 批量处理完成: {len(requests)} 请求, 耗时 {total_time:.2f}s")
        
        return final_responses
    
    async def chat(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        chat_history: Optional[List[Dict[str, str]]] = None,
        user_context: Optional[Dict[str, Any]] = None,
        timeout: float = 30.0,
        max_retries: int = 2
    ) -> AIResponse:
        """单次对话（快速接口）"""
        request = BatchRequest(
            id="single_chat",
            message=message,
            system_prompt=system_prompt,
            chat_history=chat_history,
            user_context=user_context,
            timeout=timeout,
            max_retries=max_retries
        )
        
        response = await self.process_single_request(request)
        
        if response.response:
            return response.response
        else:
            raise ValueError(f"AI请求失败: {response.error}")
    
    async def parallel_chat(
        self,
        messages: List[str],
        system_prompt: Optional[str] = None,
        user_context: Optional[Dict[str, Any]] = None,
        max_concurrent: int = 5
    ) -> List[AIResponse]:
        """并行对话"""
        requests = []
        for i, message in enumerate(messages):
            requests.append(BatchRequest(
                id=f"parallel_{i}",
                message=message,
                system_prompt=system_prompt,
                user_context=user_context
            ))
        
        responses = await self.process_batch_requests(requests, max_concurrent)
        
        # 提取结果
        results = []
        for response in responses:
            if response.response:
                results.append(response.response)
            else:
                # 返回错误响应
                results.append(AIResponse(
                    content=f"错误: {response.error}",
                    model_name="error",
                    tokens_used=0,
                    response_time=0.0
                ))
        
        return results
    
    async def health_check_all(self) -> Dict[str, bool]:
        """检查所有供应商健康状态"""
        results = {}
        
        async def check_provider(name: str, provider: BaseAIProvider):
            try:
                is_healthy = await asyncio.wait_for(provider.health_check(), timeout=10.0)
                if is_healthy:
                    self.metrics[name].is_healthy = True
                    self.metrics[name].consecutive_failures = 0
                else:
                    self.metrics[name].update_failure()
                results[name] = is_healthy
            except Exception as e:
                logger.warning(f"健康检查失败 {name}: {e}")
                self.metrics[name].update_failure()
                results[name] = False
        
        tasks = [check_provider(name, provider) for name, provider in self.providers.items()]
        await asyncio.gather(*tasks, return_exceptions=True)
        
        return results
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """获取性能指标摘要"""
        summary = {}
        
        for name, metrics in self.metrics.items():
            summary[name] = {
                "success_rate": f"{metrics.success_rate:.2%}",
                "avg_response_time": f"{metrics.avg_response_time:.2f}s",
                "success_count": metrics.success_count,
                "failure_count": metrics.failure_count,
                "is_healthy": metrics.is_healthy,
                "consecutive_failures": metrics.consecutive_failures
            }
        
        return summary
    
    async def optimize_load_balancing(self):
        """优化负载均衡权重"""
        total_requests = sum(m.success_count + m.failure_count for m in self.metrics.values())
        
        if total_requests < 100:  # 请求太少，不调整
            return
        
        for name, metrics in self.metrics.items():
            if metrics.success_count == 0:
                self.load_balancer_weights[name] = 0.1  # 最低权重
                continue
            
            # 基于成功率和响应时间调整权重
            base_weight = metrics.success_rate
            time_factor = max(0.1, 1 - (metrics.avg_response_time / 20))  # 20秒为基准
            
            self.load_balancer_weights[name] = base_weight * time_factor
        
        logger.info(f"🔧 负载均衡权重已更新: {self.load_balancer_weights}")


# 全局AI管理器实例
ai_manager = AIProviderManager()


# 便捷函数
async def chat(
    message: str,
    system_prompt: Optional[str] = None,
    chat_history: Optional[List[Dict[str, str]]] = None,
    user_context: Optional[Dict[str, Any]] = None
) -> AIResponse:
    """便捷的单次对话函数"""
    return await ai_manager.chat(message, system_prompt, chat_history, user_context)


async def parallel_chat(
    messages: List[str],
    system_prompt: Optional[str] = None,
    user_context: Optional[Dict[str, Any]] = None,
    max_concurrent: int = 5
) -> List[AIResponse]:
    """便捷的并行对话函数"""
    return await ai_manager.parallel_chat(messages, system_prompt, user_context, max_concurrent)


async def batch_chat(requests: List[Dict[str, Any]]) -> List[BatchResponse]:
    """便捷的批量对话函数"""
    batch_requests = []
    for i, req in enumerate(requests):
        batch_requests.append(BatchRequest(
            id=req.get('id', f'batch_{i}'),
            message=req['message'],
            system_prompt=req.get('system_prompt'),
            chat_history=req.get('chat_history'),
            user_context=req.get('user_context'),
            priority=req.get('priority', 5),
            timeout=req.get('timeout', 30.0)
        ))
    
    return await ai_manager.process_batch_requests(batch_requests)


# 定期健康检查任务
async def health_check_task():
    """定期健康检查任务"""
    while True:
        try:
            await ai_manager.health_check_all()
            await ai_manager.optimize_load_balancing()
            await asyncio.sleep(300)  # 5分钟检查一次
        except Exception as e:
            logger.error(f"健康检查任务错误: {e}")
            await asyncio.sleep(60)


# 初始化提示
logger.info("🚀 AI并发管理系统已加载")
logger.info(f"   - 最大并发请求: {ai_manager.max_concurrent_requests}")
logger.info(f"   - 可用供应商: {list(ai_manager.providers.keys())}")
logger.info(f"   - 智能路由: 启用")
logger.info(f"   - 负载均衡: 启用")