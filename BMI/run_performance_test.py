#!/usr/bin/env python3
"""
北冥智学性能测试运行器
Performance Test Runner for Bei Ming Intelligence
"""

import asyncio
import aiohttp
import time
import json
import statistics
from typing import List, Dict, Any
from datetime import datetime

class PerformanceTester:
    def __init__(self, base_url: str = "http://localhost:8008"):
        self.base_url = base_url
        self.results = []
    
    async def test_single_request(self, session: aiohttp.ClientSession, endpoint: str, method: str = "GET", **kwargs):
        """测试单个请求"""
        url = f"{self.base_url}{endpoint}"
        start_time = time.time()
        
        try:
            async with session.request(method, url, **kwargs) as response:
                response_time = time.time() - start_time
                content = await response.text()
                
                return {
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status,
                    "response_time": response_time,
                    "success": response.status < 400,
                    "content_length": len(content)
                }
        except Exception as e:
            return {
                "endpoint": endpoint,
                "method": method,
                "status_code": 0,
                "response_time": time.time() - start_time,
                "success": False,
                "error": str(e)
            }
    
    async def concurrent_test(self, endpoint: str, concurrent_users: int = 10, requests_per_user: int = 5):
        """并发测试"""
        print(f"🔥 并发测试: {endpoint}")
        print(f"   并发用户: {concurrent_users}, 每用户请求: {requests_per_user}")
        
        async def user_simulation(session: aiohttp.ClientSession, user_id: int):
            user_results = []
            for i in range(requests_per_user):
                result = await self.test_single_request(session, endpoint)
                user_results.append(result)
                await asyncio.sleep(0.1)  # 模拟用户思考时间
            return user_results
        
        start_time = time.time()
        
        async with aiohttp.ClientSession() as session:
            tasks = [user_simulation(session, i) for i in range(concurrent_users)]
            user_results_list = await asyncio.gather(*tasks)
        
        # 汇总结果
        all_results = []
        for user_results in user_results_list:
            all_results.extend(user_results)
        
        test_duration = time.time() - start_time
        successful_requests = [r for r in all_results if r["success"]]
        
        if successful_requests:
            response_times = [r["response_time"] for r in successful_requests]
            avg_response_time = statistics.mean(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
            p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 1 else response_times[0]
        else:
            avg_response_time = min_response_time = max_response_time = p95_response_time = 0
        
        report = {
            "endpoint": endpoint,
            "total_requests": len(all_results),
            "successful_requests": len(successful_requests),
            "failed_requests": len(all_results) - len(successful_requests),
            "success_rate": len(successful_requests) / len(all_results) * 100,
            "avg_response_time_ms": avg_response_time * 1000,
            "min_response_time_ms": min_response_time * 1000,
            "max_response_time_ms": max_response_time * 1000,
            "p95_response_time_ms": p95_response_time * 1000,
            "requests_per_second": len(all_results) / test_duration if test_duration > 0 else 0,
            "test_duration": test_duration
        }
        
        self.print_report(report)
        return report
    
    def print_report(self, report: Dict[str, Any]):
        """打印测试报告"""
        print(f"\n📊 {report['endpoint']} 性能报告")
        print("=" * 50)
        print(f"总请求数: {report['total_requests']}")
        print(f"成功请求数: {report['successful_requests']}")
        print(f"失败请求数: {report['failed_requests']}")
        print(f"成功率: {report['success_rate']:.1f}%")
        print(f"平均响应时间: {report['avg_response_time_ms']:.1f}ms")
        print(f"最短响应时间: {report['min_response_time_ms']:.1f}ms")
        print(f"最长响应时间: {report['max_response_time_ms']:.1f}ms")
        print(f"P95响应时间: {report['p95_response_time_ms']:.1f}ms")
        print(f"每秒请求数: {report['requests_per_second']:.1f} RPS")
        print(f"测试耗时: {report['test_duration']:.2f}s")
        
        # 性能评级
        if report['avg_response_time_ms'] < 100:
            grade = "🟢 优秀"
        elif report['avg_response_time_ms'] < 500:
            grade = "🟡 良好"
        else:
            grade = "🔴 需要优化"
        
        print(f"性能评级: {grade}")
    
    async def run_comprehensive_test(self):
        """运行综合性能测试"""
        print("🚀 开始北冥智学性能测试")
        print("=" * 60)
        
        # 测试端点列表
        test_endpoints = [
            {"endpoint": "/", "concurrent": 5, "requests": 10},
            {"endpoint": "/api/v1/health", "concurrent": 8, "requests": 15},
            {"endpoint": "/api/v1/performance/system/status", "concurrent": 5, "requests": 10},
            {"endpoint": "/api/v1/performance/cache/stats", "concurrent": 3, "requests": 8},
            {"endpoint": "/api/v1/users?page=1&size=10", "concurrent": 6, "requests": 12},
            {"endpoint": "/api/v1/performance/benchmark", "concurrent": 2, "requests": 5},
        ]
        
        all_reports = []
        
        # 先测试服务器连接
        print("\n🔌 测试服务器连接...")
        async with aiohttp.ClientSession() as session:
            result = await self.test_single_request(session, "/")
            if not result["success"]:
                print(f"❌ 服务器连接失败: {result.get('error', '未知错误')}")
                return
            print(f"✅ 服务器连接正常，响应时间: {result['response_time']*1000:.1f}ms")
        
        # 运行并发测试
        for test_config in test_endpoints:
            report = await self.concurrent_test(
                endpoint=test_config["endpoint"],
                concurrent_users=test_config["concurrent"],
                requests_per_user=test_config["requests"]
            )
            all_reports.append(report)
            await asyncio.sleep(1)  # 间隔1秒避免过载
        
        # AI对话测试
        print(f"\n🤖 AI对话性能测试")
        ai_payload = {
            "message": "什么是二次方程？",
            "system_prompt": "你是一个专业的数学导师",
            "user_context": {"grade_level": "初二", "subject": "数学"}
        }
        
        async with aiohttp.ClientSession() as session:
            ai_results = []
            for i in range(10):
                result = await self.test_single_request(
                    session, 
                    "/api/v1/agents/chat", 
                    method="POST",
                    json=ai_payload
                )
                ai_results.append(result)
                await asyncio.sleep(0.2)
        
        successful_ai = [r for r in ai_results if r["success"]]
        if successful_ai:
            ai_avg_time = statistics.mean([r["response_time"] for r in successful_ai])
            print(f"✅ AI对话平均响应时间: {ai_avg_time*1000:.1f}ms")
        else:
            print("❌ AI对话测试失败")
        
        # 生成综合报告
        self.generate_summary_report(all_reports)
        
        # 保存详细报告
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "base_url": self.base_url,
            "test_reports": all_reports,
            "ai_test_results": ai_results if 'ai_results' in locals() else []
        }
        
        filename = f"performance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n📄 详细报告已保存: {filename}")
    
    def generate_summary_report(self, reports: List[Dict[str, Any]]):
        """生成汇总报告"""
        print(f"\n📋 综合性能汇总")
        print("=" * 60)
        
        total_requests = sum(r["total_requests"] for r in reports)
        total_successful = sum(r["successful_requests"] for r in reports)
        overall_success_rate = total_successful / total_requests * 100 if total_requests > 0 else 0
        
        avg_response_times = [r["avg_response_time_ms"] for r in reports]
        overall_avg_response = statistics.mean(avg_response_times)
        
        total_rps = sum(r["requests_per_second"] for r in reports)
        
        print(f"总请求数: {total_requests}")
        print(f"总成功数: {total_successful}")
        print(f"整体成功率: {overall_success_rate:.1f}%")
        print(f"平均响应时间: {overall_avg_response:.1f}ms")
        print(f"总QPS: {total_rps:.1f}")
        
        # 性能评级
        if overall_avg_response < 200 and overall_success_rate > 95:
            grade = "🟢 优秀"
        elif overall_avg_response < 500 and overall_success_rate > 90:
            grade = "🟡 良好"
        else:
            grade = "🔴 需要优化"
        
        print(f"整体性能评级: {grade}")
        
        # 性能优化建议
        print(f"\n💡 性能优化建议:")
        if overall_avg_response > 200:
            print("   - 考虑启用缓存预热")
            print("   - 优化数据库查询索引")
        if overall_success_rate < 95:
            print("   - 检查错误日志")
            print("   - 增加连接池大小")
        if total_rps < 50:
            print("   - 考虑启用并发优化")
            print("   - 检查服务器资源使用")


async def main():
    """主函数"""
    tester = PerformanceTester("http://localhost:8008")
    await tester.run_comprehensive_test()


if __name__ == "__main__":
    print("🚀 北冥智学性能测试工具")
    print("🌐 测试服务器: http://localhost:8008")
    print("📊 开始执行综合性能测试...")
    print()
    
    asyncio.run(main())