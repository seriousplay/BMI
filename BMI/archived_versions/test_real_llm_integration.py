#!/usr/bin/env python3
"""
北冥智学 - 真实LLM API集成测试脚本
Real LLM API Integration Test Script for Bei Ming Intelligence

测试千问和DeepSeek大模型的实际API调用和混合智能系统集成
"""

import asyncio
import os
import sys
from typing import Dict, Any, List
import json
from datetime import datetime
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider
from demo_server import get_socratic_ai_response

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LLMTester:
    """LLM API测试器"""
    
    def __init__(self):
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "tests": {},
            "summary": {}
        }
    
    async def test_single_llm_provider(self, provider: LLMProvider, test_message: str) -> Dict[str, Any]:
        """测试单个LLM提供商"""
        logger.info(f"🧪 测试 {provider.value} 模型...")
        
        try:
            # 创建混合智能导师实例
            tutor = HybridAITutor(provider)
            
            # 创建测试上下文
            context = TutoringContext(
                user_id=f"test_user_{provider.value}",
                subject="数学",
                current_topic="二次函数",
                learning_level=0.5,
                emotional_state="curious",
                session_history=[],
                knowledge_gaps=["抛物线理解"],
                preferred_learning_style="visual"
            )
            
            # 生成响应
            start_time = datetime.now()
            response = await tutor.generate_response(test_message, context)
            end_time = datetime.now()
            
            # 计算响应时间
            response_time = (end_time - start_time).total_seconds()
            
            test_result = {
                "provider": provider.value,
                "status": "success",
                "response_time": response_time,
                "response": response,
                "test_message": test_message,
                "context": {
                    "subject": context.subject,
                    "topic": context.current_topic,
                    "level": context.learning_level,
                    "emotional_state": context.emotional_state
                }
            }
            
            logger.info(f"✅ {provider.value} 测试成功 - 响应时间: {response_time:.2f}s")
            logger.info(f"📝 响应内容: {response['content'][:100]}...")
            
            return test_result
            
        except Exception as e:
            logger.error(f"❌ {provider.value} 测试失败: {str(e)}")
            return {
                "provider": provider.value,
                "status": "failed",
                "error": str(e),
                "test_message": test_message
            }
    
    async def test_all_providers(self, test_scenarios: List[Dict[str, str]]) -> Dict[str, Any]:
        """测试所有LLM提供商"""
        logger.info("🚀 开始全面测试所有LLM提供商...")
        
        providers_to_test = [
            LLMProvider.QWEN,
            LLMProvider.DEEPSEEK,
            LLMProvider.MOCK  # 作为对照组
        ]
        
        for scenario in test_scenarios:
            scenario_name = scenario["name"]
            test_message = scenario["message"]
            
            logger.info(f"\n📋 测试场景: {scenario_name}")
            logger.info(f"💬 测试消息: '{test_message}'")
            
            scenario_results = []
            
            for provider in providers_to_test:
                result = await self.test_single_llm_provider(provider, test_message)
                scenario_results.append(result)
                
                # 添加延迟避免API限流
                await asyncio.sleep(1)
            
            self.results["tests"][scenario_name] = scenario_results
        
        return self.results
    
    def compare_responses(self) -> Dict[str, Any]:
        """比较不同模型的响应质量"""
        logger.info("📊 分析和比较模型响应...")
        
        comparison = {
            "response_times": {},
            "success_rates": {},
            "content_analysis": {},
            "recommendations": []
        }
        
        for scenario_name, results in self.results["tests"].items():
            for result in results:
                provider = result["provider"]
                
                if result["status"] == "success":
                    # 响应时间统计
                    if provider not in comparison["response_times"]:
                        comparison["response_times"][provider] = []
                    comparison["response_times"][provider].append(result["response_time"])
                    
                    # 成功率统计
                    if provider not in comparison["success_rates"]:
                        comparison["success_rates"][provider] = {"success": 0, "total": 0}
                    comparison["success_rates"][provider]["success"] += 1
                    comparison["success_rates"][provider]["total"] += 1
                    
                    # 内容质量分析
                    response_content = result["response"]["content"]
                    content_length = len(response_content)
                    
                    if provider not in comparison["content_analysis"]:
                        comparison["content_analysis"][provider] = {
                            "avg_length": 0,
                            "responses": [],
                            "generation_methods": []
                        }
                    
                    comparison["content_analysis"][provider]["responses"].append({
                        "length": content_length,
                        "scenario": scenario_name,
                        "content_preview": response_content[:200] + "..." if len(response_content) > 200 else response_content
                    })
                    
                    # 记录生成方式
                    if "metadata" in result["response"] and "generation_method" in result["response"]["metadata"]:
                        comparison["content_analysis"][provider]["generation_methods"].append(
                            result["response"]["metadata"]["generation_method"]
                        )
                else:
                    # 失败统计
                    if provider not in comparison["success_rates"]:
                        comparison["success_rates"][provider] = {"success": 0, "total": 0}
                    comparison["success_rates"][provider]["total"] += 1
        
        # 计算平均响应时间
        for provider, times in comparison["response_times"].items():
            if times:
                comparison["response_times"][provider] = {
                    "average": sum(times) / len(times),
                    "min": min(times),
                    "max": max(times),
                    "count": len(times)
                }
        
        # 计算成功率
        for provider, stats in comparison["success_rates"].items():
            if stats["total"] > 0:
                stats["rate"] = stats["success"] / stats["total"]
        
        # 生成建议
        if comparison["response_times"]:
            fastest_provider = min(comparison["response_times"].keys(), 
                                 key=lambda p: comparison["response_times"][p]["average"])
            comparison["recommendations"].append(f"响应速度最快: {fastest_provider}")
        
        if comparison["success_rates"]:
            most_reliable = max(comparison["success_rates"].keys(),
                              key=lambda p: comparison["success_rates"][p].get("rate", 0))
            comparison["recommendations"].append(f"最可靠的模型: {most_reliable}")
        
        return comparison
    
    def generate_report(self) -> str:
        """生成测试报告"""
        comparison = self.compare_responses()
        
        report = f"""
🎯 北冥智学 LLM API 集成测试报告
{'='*60}
测试时间: {self.results['timestamp']}
测试场景数量: {len(self.results['tests'])}

📊 模型性能对比:
{'-'*30}
"""
        
        # 响应时间报告
        if comparison["response_times"]:
            report += "⏱️  平均响应时间:\n"
            for provider, stats in comparison["response_times"].items():
                report += f"   {provider}: {stats['average']:.3f}s (最快: {stats['min']:.3f}s, 最慢: {stats['max']:.3f}s)\n"
            report += "\n"
        
        # 成功率报告
        if comparison["success_rates"]:
            report += "✅ API调用成功率:\n"
            for provider, stats in comparison["success_rates"].items():
                rate = stats.get("rate", 0)
                report += f"   {provider}: {rate*100:.1f}% ({stats['success']}/{stats['total']})\n"
            report += "\n"
        
        # 内容质量报告
        if comparison["content_analysis"]:
            report += "📝 响应内容分析:\n"
            for provider, analysis in comparison["content_analysis"].items():
                if analysis["responses"]:
                    avg_length = sum(r["length"] for r in analysis["responses"]) / len(analysis["responses"])
                    report += f"   {provider}: 平均长度 {avg_length:.0f} 字符\n"
                    
                    # 生成方式统计
                    if analysis["generation_methods"]:
                        methods = set(analysis["generation_methods"])
                        report += f"      生成方式: {', '.join(methods)}\n"
            report += "\n"
        
        # 建议
        if comparison["recommendations"]:
            report += "💡 建议:\n"
            for rec in comparison["recommendations"]:
                report += f"   • {rec}\n"
            report += "\n"
        
        # 详细测试结果
        report += "📋 详细测试结果:\n"
        report += "-" * 30 + "\n"
        
        for scenario_name, results in self.results["tests"].items():
            report += f"\n🧪 场景: {scenario_name}\n"
            for result in results:
                provider = result["provider"]
                if result["status"] == "success":
                    content_preview = result["response"]["content"][:150]
                    if len(result["response"]["content"]) > 150:
                        content_preview += "..."
                    
                    report += f"   ✅ {provider}: {content_preview}\n"
                    if "metadata" in result["response"]:
                        metadata = result["response"]["metadata"]
                        if "generation_method" in metadata:
                            report += f"      生成方式: {metadata['generation_method']}\n"
                        if "analysis" in metadata and "emotional_state" in metadata["analysis"]:
                            report += f"      情感状态: {metadata['analysis']['emotional_state']}\n"
                else:
                    report += f"   ❌ {provider}: 失败 - {result['error']}\n"
        
        return report
    
    def save_results(self, filename: str = "llm_test_results.json"):
        """保存测试结果"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        logger.info(f"📁 测试结果已保存到: {filename}")

async def main():
    """主测试函数"""
    print("🚀 北冥智学 - 真实LLM API集成测试")
    print("=" * 50)
    
    # 检查环境变量
    required_env_vars = ["QWEN_API_KEY", "DEEPSEEK_API_KEY"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.error(f"❌ 缺少环境变量: {', '.join(missing_vars)}")
        logger.info("请确保在 .env 文件中配置了所需的API密钥")
        return
    
    logger.info("✅ 环境变量检查通过")
    
    # 定义测试场景
    test_scenarios = [
        {
            "name": "困惑学生场景",
            "message": "什么是二次函数？我不太理解"
        },
        {
            "name": "自信学生挑战",
            "message": "二次函数我已经懂了，能给我些更难的问题吗？"
        },
        {
            "name": "具体问题求解",
            "message": "怎么求解方程 x² - 4x + 3 = 0？"
        },
        {
            "name": "概念深化",
            "message": "二次函数的顶点公式是怎么推导出来的？"
        },
        {
            "name": "实际应用",
            "message": "二次函数在现实生活中有什么应用？"
        }
    ]
    
    # 创建测试器并运行测试
    tester = LLMTester()
    
    logger.info(f"🎯 开始测试 {len(test_scenarios)} 个场景...")
    await tester.test_all_providers(test_scenarios)
    
    # 生成和显示报告
    report = tester.generate_report()
    print(report)
    
    # 保存结果
    tester.save_results()
    
    # 额外测试：对比传统苏格拉底式 vs 混合智能
    print("\n🔄 传统系统 vs 混合智能对比测试")
    print("-" * 50)
    
    test_message = "什么是二次函数？我不太理解"
    
    # 传统系统响应
    logger.info("📚 测试传统苏格拉底式系统...")
    traditional_response = get_socratic_ai_response(test_message, {"user_id": "comparison_test"})
    print(f"传统系统: {traditional_response['content']}")
    
    # 混合智能系统响应 (使用QWEN)
    logger.info("🚀 测试混合智能系统...")
    try:
        hybrid_tutor = HybridAITutor(LLMProvider.QWEN)
        context = TutoringContext(
            user_id="comparison_test",
            subject="数学",
            current_topic="二次函数", 
            learning_level=0.3,
            emotional_state="confused",
            session_history=[],
            knowledge_gaps=["基础概念"],
            preferred_learning_style="visual"
        )
        
        hybrid_response = await hybrid_tutor.generate_response(test_message, context)
        print(f"混合智能: {hybrid_response['content']}")
        print(f"生成方式: {hybrid_response['metadata']['generation_method']}")
        print(f"情感分析: {hybrid_response['metadata']['analysis']['emotional_state']}")
        
    except Exception as e:
        logger.error(f"❌ 混合智能测试失败: {e}")
    
    print("\n🎉 测试完成！")
    print("详细结果已保存到 llm_test_results.json")

if __name__ == "__main__":
    asyncio.run(main())