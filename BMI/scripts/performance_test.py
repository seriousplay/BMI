#!/usr/bin/env python3
"""
北冥智学性能测试脚本
Performance Testing Script for Bei Ming Intelligence
"""

import asyncio
import aiohttp
import time
import statistics
import json
import random
from typing import List, Dict, Any
from datetime import datetime
from dataclasses import dataclass
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class TestResult:
    """测试结果"""
    endpoint: str
    method: str
    response_time: float
    status_code: int
    success: bool
    error_message: str = ""


@dataclass
class PerformanceReport:
    """性能报告"""
    test_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    p95_response_time: float
    requests_per_second: float
    success_rate: float
    duration: float


class PerformanceTester:
    """性能测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results: List[TestResult] = []
        self.auth_token: str = ""
        
    async def setup(self):
        """测试前准备"""
        logger.info("🚀 开始性能测试准备")
        
        # 测试服务器连接
        await self.test_server_connection()
        
        # 获取认证令牌 (可选)
        # await self.authenticate()
        
        logger.info("✅ 性能测试准备完成")
    
    async def test_server_connection(self):
        """测试服务器连接"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/") as response:
                    if response.status == 200:
                        logger.info(f"✅ 服务器连接正常: {self.base_url}")
                    else:
                        logger.error(f"❌ 服务器连接异常: {response.status}")
        except Exception as e:
            logger.error(f"❌ 服务器连接失败: {e}")
            raise
    
    async def authenticate(self):
        """模拟用户认证"""
        login_data = {
            "username": "test_user",
            "password": "test_password"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/v1/auth/login",
                    json=login_data
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        self.auth_token = data["data"]["access_token"]
                        logger.info("✅ 认证成功")
                    else:
                        logger.warning("⚠️  认证失败，将进行匿名测试")
        except Exception as e:
            logger.warning(f"⚠️  认证过程出错: {e}")
    
    async def single_request(
        self, 
        session: aiohttp.ClientSession,
        method: str,
        endpoint: str,
        **kwargs
    ) -> TestResult:
        """执行单个请求"""
        url = f"{self.base_url}{endpoint}"
        headers = kwargs.get('headers', {})
        
        if self.auth_token:
            headers['Authorization'] = f"Bearer {self.auth_token}"
        
        start_time = time.time()
        
        try:
            async with session.request(method, url, headers=headers, **kwargs) as response:
                response_time = time.time() - start_time
                
                return TestResult(
                    endpoint=endpoint,
                    method=method,
                    response_time=response_time,
                    status_code=response.status,
                    success=response.status < 400
                )
                
        except Exception as e:
            response_time = time.time() - start_time
            return TestResult(
                endpoint=endpoint,
                method=method,
                response_time=response_time,
                status_code=0,
                success=False,
                error_message=str(e)
            )
    
    async def stress_test_endpoint(
        self,
        endpoint: str,
        method: str = "GET",
        concurrent_users: int = 10,
        requests_per_user: int = 10,
        **kwargs
    ) -> List[TestResult]:
        """对单个端点进行压力测试"""
        
        logger.info(f"🔥 开始压力测试: {method} {endpoint}")
        logger.info(f"   - 并发用户: {concurrent_users}")
        logger.info(f"   - 每用户请求数: {requests_per_user}")
        
        async def user_simulation(session: aiohttp.ClientSession, user_id: int):
            """模拟单个用户行为"""
            user_results = []
            for i in range(requests_per_user):
                result = await self.single_request(session, method, endpoint, **kwargs)
                user_results.append(result)
                
                # 模拟用户思考时间
                await asyncio.sleep(random.uniform(0.1, 0.5))
            
            return user_results
        
        # 创建连接器，控制并发连接数
        connector = aiohttp.TCPConnector(
            limit=concurrent_users * 2,
            limit_per_host=concurrent_users * 2
        )
        
        start_time = time.time()
        
        async with aiohttp.ClientSession(connector=connector) as session:
            # 创建并发任务
            tasks = [
                user_simulation(session, user_id) 
                for user_id in range(concurrent_users)
            ]
            
            # 等待所有任务完成
            user_results_list = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 整理结果
        all_results = []
        for user_results in user_results_list:
            if isinstance(user_results, list):
                all_results.extend(user_results)
            else:
                logger.error(f"用户任务异常: {user_results}")
        
        test_duration = time.time() - start_time
        
        logger.info(f"✅ 压力测试完成: {len(all_results)} 请求, 耗时 {test_duration:.2f}s")
        
        return all_results
    
    async def test_api_endpoints(self) -> Dict[str, PerformanceReport]:
        """测试主要API端点"""
        
        endpoints_to_test = [
            # 健康检查端点
            {"endpoint": "/api/v1/health", "method": "GET", "concurrent": 5, "requests": 20},
            
            # 认证端点
            {"endpoint": "/", "method": "GET", "concurrent": 10, "requests": 15},
            
            # 用户信息端点 (需要认证)
            # {"endpoint": "/api/v1/auth/me", "method": "GET", "concurrent": 5, "requests": 10},
            
            # Agent端点
            # {"endpoint": "/api/v1/agents/status", "method": "GET", "concurrent": 3, "requests": 5},
        ]
        
        reports = {}
        
        for test_config in endpoints_to_test:
            endpoint = test_config["endpoint"]
            method = test_config["method"]
            concurrent = test_config["concurrent"]
            requests = test_config["requests"]
            
            # 执行压力测试
            results = await self.stress_test_endpoint(
                endpoint=endpoint,
                method=method,
                concurrent_users=concurrent,
                requests_per_user=requests
            )
            
            # 生成报告
            report = self.generate_report(f"{method} {endpoint}", results)
            reports[endpoint] = report
            
            # 短暂休息，避免对服务器造成过大压力
            await asyncio.sleep(1)
        
        return reports
    
    async def test_ai_concurrency(self) -> PerformanceReport:
        """测试AI并发调用性能"""
        logger.info("🤖 开始AI并发调用测试")
        
        # 模拟AI对话请求
        ai_messages = [
            "什么是二次方程？",
            "解释牛顿第一定律",
            "化学元素周期表有什么规律？",
            "如何学好数学？",
            "物理学习方法",
            "化学实验安全注意事项",
            "数学公式推导技巧",
            "如何记忆历史年代？",
            "英语语法重点",
            "地理气候特征"
        ]
        
        async def simulate_ai_request(session: aiohttp.ClientSession, message: str):
            """模拟AI对话请求"""
            payload = {
                "message": message,
                "system_prompt": "你是一个专业的教育助手",
                "user_context": {
                    "grade_level": "初二",
                    "subject": "数学"
                }
            }
            
            return await self.single_request(
                session,
                "POST",
                "/api/v1/agents/chat",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            )
        
        # 并发测试
        connector = aiohttp.TCPConnector(limit=20)
        
        async with aiohttp.ClientSession(connector=connector) as session:
            # 创建并发任务
            tasks = [
                simulate_ai_request(session, random.choice(ai_messages))
                for _ in range(50)  # 50个并发AI请求
            ]
            
            start_time = time.time()
            results = await asyncio.gather(*tasks, return_exceptions=True)
            test_duration = time.time() - start_time
        
        # 过滤异常结果
        valid_results = [r for r in results if isinstance(r, TestResult)]
        
        logger.info(f"✅ AI并发测试完成: {len(valid_results)} 有效结果")
        
        return self.generate_report("AI Concurrency Test", valid_results)
    
    async def test_database_performance(self) -> PerformanceReport:
        """测试数据库查询性能"""
        logger.info("🗄️  开始数据库性能测试")
        
        # 模拟数据库密集型操作
        db_endpoints = [
            # 用户查询
            {"endpoint": "/api/v1/users", "method": "GET", "params": {"page": 1, "size": 20}},
            
            # 学习记录查询
            # {"endpoint": "/api/v1/learning/sessions", "method": "GET", "params": {"user_id": "test"}},
            
            # 推荐查询
            # {"endpoint": "/api/v1/recommendations", "method": "GET", "params": {"limit": 10}},
        ]
        
        all_results = []
        
        for endpoint_config in db_endpoints:
            endpoint = endpoint_config["endpoint"]
            method = endpoint_config["method"]
            params = endpoint_config.get("params", {})
            
            # 并发查询测试
            results = await self.stress_test_endpoint(
                endpoint=endpoint,
                method=method,
                concurrent_users=8,
                requests_per_user=15,
                params=params
            )
            
            all_results.extend(results)
        
        return self.generate_report("Database Performance Test", all_results)
    
    async def test_cache_performance(self) -> Dict[str, Any]:
        """测试缓存性能"""
        logger.info("💾 开始缓存性能测试")
        
        cache_test_endpoint = "/api/v1/cache/stats"  # 假设有这个端点
        
        # 第一次请求 (缓存未命中)
        cold_results = await self.stress_test_endpoint(
            endpoint="/",  # 使用根端点作为替代
            method="GET",
            concurrent_users=1,
            requests_per_user=5
        )
        
        # 短暂等待缓存生效
        await asyncio.sleep(0.5)
        
        # 第二次请求 (缓存命中)
        warm_results = await self.stress_test_endpoint(
            endpoint="/",
            method="GET",
            concurrent_users=1,
            requests_per_user=5
        )
        
        cold_avg = statistics.mean([r.response_time for r in cold_results])
        warm_avg = statistics.mean([r.response_time for r in warm_results])
        
        cache_improvement = (cold_avg - warm_avg) / cold_avg * 100 if cold_avg > 0 else 0
        
        return {
            "cold_cache_avg_time": cold_avg,
            "warm_cache_avg_time": warm_avg,
            "cache_improvement_percentage": cache_improvement,
            "cache_effectiveness": "Good" if cache_improvement > 20 else "Needs Improvement"
        }
    
    def generate_report(self, test_name: str, results: List[TestResult]) -> PerformanceReport:
        """生成性能报告"""
        if not results:
            return PerformanceReport(
                test_name=test_name,
                total_requests=0,
                successful_requests=0,
                failed_requests=0,
                avg_response_time=0,
                min_response_time=0,
                max_response_time=0,
                p95_response_time=0,
                requests_per_second=0,
                success_rate=0,
                duration=0
            )
        
        response_times = [r.response_time for r in results]
        successful_results = [r for r in results if r.success]
        
        total_time = sum(response_times)
        
        return PerformanceReport(
            test_name=test_name,
            total_requests=len(results),
            successful_requests=len(successful_results),
            failed_requests=len(results) - len(successful_results),
            avg_response_time=statistics.mean(response_times),
            min_response_time=min(response_times),
            max_response_time=max(response_times),
            p95_response_time=statistics.quantiles(response_times, n=20)[18] if len(response_times) > 1 else response_times[0],
            requests_per_second=len(results) / total_time if total_time > 0 else 0,
            success_rate=len(successful_results) / len(results) * 100,
            duration=total_time
        )
    
    def print_report(self, report: PerformanceReport):
        """打印性能报告"""
        print(f"\n📊 {report.test_name} 性能报告")
        print("=" * 50)
        print(f"总请求数: {report.total_requests}")
        print(f"成功请求数: {report.successful_requests}")
        print(f"失败请求数: {report.failed_requests}")
        print(f"成功率: {report.success_rate:.1f}%")
        print(f"平均响应时间: {report.avg_response_time*1000:.1f}ms")
        print(f"最短响应时间: {report.min_response_time*1000:.1f}ms")
        print(f"最长响应时间: {report.max_response_time*1000:.1f}ms")
        print(f"P95响应时间: {report.p95_response_time*1000:.1f}ms")
        print(f"每秒请求数: {report.requests_per_second:.1f} RPS")
        print(f"总耗时: {report.duration:.2f}s")
        
        # 性能评级
        if report.avg_response_time < 0.2:
            grade = "🟢 优秀"
        elif report.avg_response_time < 1.0:
            grade = "🟡 良好"
        else:
            grade = "🔴 需要优化"
        
        print(f"性能评级: {grade}")
    
    async def run_full_performance_test(self):
        """运行完整的性能测试"""
        logger.info("🚀 开始北冥智学性能测试")
        start_time = time.time()
        
        # 测试准备
        await self.setup()
        
        # 1. API端点测试
        logger.info("\n📡 开始API端点性能测试")
        api_reports = await self.test_api_endpoints()
        
        for endpoint, report in api_reports.items():
            self.print_report(report)
        
        # 2. 数据库性能测试
        logger.info("\n🗄️  开始数据库性能测试")
        db_report = await self.test_database_performance()
        self.print_report(db_report)
        
        # 3. 缓存性能测试
        logger.info("\n💾 开始缓存性能测试")
        cache_stats = await self.test_cache_performance()
        print(f"\n📊 缓存性能报告")
        print("=" * 50)
        for key, value in cache_stats.items():
            print(f"{key}: {value}")
        
        # 4. AI并发测试 (可选，需要AI服务)
        # logger.info("\n🤖 开始AI并发性能测试")
        # ai_report = await self.test_ai_concurrency()
        # self.print_report(ai_report)
        
        # 总结报告
        total_time = time.time() - start_time
        logger.info(f"\n✅ 性能测试完成，总耗时: {total_time:.2f}s")
        
        # 生成测试报告文件
        await self.save_report_to_file(api_reports, db_report, cache_stats)
    
    async def save_report_to_file(self, api_reports, db_report, cache_stats):
        """保存测试报告到文件"""
        report_data = {
            "test_timestamp": datetime.now().isoformat(),
            "api_reports": {
                endpoint: {
                    "test_name": report.test_name,
                    "total_requests": report.total_requests,
                    "success_rate": report.success_rate,
                    "avg_response_time_ms": report.avg_response_time * 1000,
                    "p95_response_time_ms": report.p95_response_time * 1000,
                    "requests_per_second": report.requests_per_second
                }
                for endpoint, report in api_reports.items()
            },
            "database_report": {
                "test_name": db_report.test_name,
                "total_requests": db_report.total_requests,
                "success_rate": db_report.success_rate,
                "avg_response_time_ms": db_report.avg_response_time * 1000,
                "requests_per_second": db_report.requests_per_second
            },
            "cache_stats": cache_stats
        }
        
        filename = f"performance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"📄 性能测试报告已保存到: {filename}")


async def main():
    """主函数"""
    tester = PerformanceTester()
    await tester.run_full_performance_test()


if __name__ == "__main__":
    asyncio.run(main())