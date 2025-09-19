#!/usr/bin/env python3
"""
测试LLM驱动的最近发展区引导机制
Test LLM-powered Zone of Proximal Development Guidance System
"""

import asyncio
import json
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_llm_zpd_guidance():
    """测试LLM驱动的ZPD引导机制"""
    
    print("🧪 测试北冥智学LLM驱动的最近发展区引导机制")
    print("=" * 70)
    
    # 创建真实LLM的AI导师实例（如果有API key）
    import os
    if os.getenv("QWEN_API_KEY"):
        tutor = HybridAITutor(LLMProvider.QWEN)
        print("🎯 使用真实LLM: 千问大模型")
    elif os.getenv("DEEPSEEK_API_KEY"):
        tutor = HybridAITutor(LLMProvider.DEEPSEEK)
        print("🎯 使用真实LLM: DeepSeek")
    else:
        tutor = HybridAITutor(LLMProvider.MOCK)
        print("⚠️  没有检测到LLM API密钥，使用模拟模式")
    
    # 测试场景1: 学生在二次函数学习中表现出强掌握度
    print("\n📚 场景1: 学生对二次函数掌握良好，LLM推荐下一步")
    print("-" * 50)
    
    context1 = TutoringContext(
        user_id="llm_test_001",
        subject="数学",
        current_topic="二次函数",
        learning_level=0.85,
        emotional_state="confident",
        session_history=[
            {
                "user": "二次函数的标准形式是y=ax²+bx+c对吗？",
                "assistant": "完全正确！你掌握得很好。那你知道参数a的作用吗？",
                "timestamp": "2024-01-01T10:00:00"
            },
            {
                "user": "a决定开口方向，a>0开口向上，a<0开口向下，而且|a|越大开口越窄",
                "assistant": "太棒了！你对二次函数的理解很深入。",
                "timestamp": "2024-01-01T10:01:00"
            },
            {
                "user": "我还知道顶点坐标是(-b/2a, (4ac-b²)/4a)",
                "assistant": "非常好！你已经掌握了二次函数的核心知识点。",
                "timestamp": "2024-01-01T10:02:00"
            },
            {
                "user": "我想学更多相关的内容",
                "assistant": "很好！我看你对二次函数已经理解得很透彻了。",
                "timestamp": "2024-01-01T10:03:00"
            }
        ],
        knowledge_gaps=[],
        preferred_learning_style="analytical"
    )
    
    zpd_guidance1 = await tutor.determine_zpd_guidance(context1, context1.learning_level)
    
    print(f"📊 当前掌握度: {context1.learning_level:.2f}")
    print(f"🎯 LLM推荐策略: {zpd_guidance1['strategy']}")
    print(f"💭 个性化信息: {zpd_guidance1['message']}")
    print(f"🌟 推荐下一话题: {zpd_guidance1.get('next_topic', '无')}")
    if 'bridge_question' in zpd_guidance1:
        print(f"🔗 桥梁问题: {zpd_guidance1['bridge_question']}")
    if 'reasoning' in zpd_guidance1:
        print(f"📝 推理过程: {zpd_guidance1['reasoning'][:100]}...")
    if 'llm_generated' in zpd_guidance1:
        print(f"🤖 LLM生成: {zpd_guidance1['llm_generated']}")
    
    # 测试场景2: 学生困惑状态，需要巩固基础
    print("\n📚 场景2: 学生对函数概念困惑，LLM分析并建议")
    print("-" * 50)
    
    context2 = TutoringContext(
        user_id="llm_test_002",
        subject="数学",
        current_topic="函数",
        learning_level=0.45,
        emotional_state="confused",
        session_history=[
            {
                "user": "函数是什么？我不太理解",
                "assistant": "函数是输入和输出之间的关系...",
                "timestamp": "2024-01-01T10:00:00"
            },
            {
                "user": "还是不明白，能给个例子吗？",
                "assistant": "比如说，你的身高和年龄就有函数关系...",
                "timestamp": "2024-01-01T10:01:00"
            },
            {
                "user": "这个例子我不太懂，有其他的吗？",
                "assistant": "我们可以看看温度转换的例子...",
                "timestamp": "2024-01-01T10:02:00"
            }
        ],
        knowledge_gaps=["函数定义", "映射关系", "定义域值域"],
        preferred_learning_style="visual"
    )
    
    zpd_guidance2 = await tutor.determine_zpd_guidance(context2, context2.learning_level)
    
    print(f"📊 当前掌握度: {context2.learning_level:.2f}")
    print(f"🎯 LLM推荐策略: {zpd_guidance2['strategy']}")
    print(f"💭 个性化信息: {zpd_guidance2['message']}")
    print(f"📚 知识差距: {context2.knowledge_gaps}")
    if 'consolidation_activity' in zpd_guidance2:
        print(f"🔧 建议活动: {zpd_guidance2.get('consolidation_activity', '无')}")
    if 'reasoning' in zpd_guidance2:
        print(f"📝 推理过程: {zpd_guidance2['reasoning'][:100]}...")
    
    # 测试场景3: 完整的AI回复生成，验证LLM-ZPD集成
    print("\n📚 场景3: 完整AI回复生成（集成LLM-ZPD分析）")
    print("-" * 50)
    
    student_message = "我觉得二次函数的图像变换很有趣，想学更多"
    
    print(f"👨‍🎓 学生: {student_message}")
    print("🤖 AI导师正在分析...")
    
    response = await tutor.generate_response(student_message, context1)
    
    print(f"🤖 AI导师回复: {response['content'][:300]}...")
    print(f"📈 生成方法: {response['metadata']['generation_method']}")
    
    # 测试异步should_suggest_next_topic方法
    print("\n📚 场景4: 测试话题推进建议（异步）")
    print("-" * 50)
    
    should_advance_confident = await tutor.should_suggest_next_topic(context1, context1.learning_level)
    should_advance_confused = await tutor.should_suggest_next_topic(context2, context2.learning_level)
    
    print(f"🔍 高掌握度学生建议进入下一话题: {should_advance_confident}")
    print(f"🔍 困惑学生建议进入下一话题: {should_advance_confused}")
    
    print("\n✅ LLM驱动的ZPD引导机制测试完成!")
    print("🎯 新系统特色:")
    print("   • ✨ 使用真实LLM进行智能分析")
    print("   • 🧠 基于对话历史的深度理解")
    print("   • 🎯 动态推荐最适合的下一个知识节点")
    print("   • 🔗 AI生成的个性化桥梁问题")
    print("   • 📊 考虑学习偏好和情感状态")
    print("   • 🔄 优雅降级到规则引擎（容错性）")
    
    # 比较新旧系统
    print("\n🔄 系统演进对比:")
    print("   📊 旧系统: 预设知识图谱 + 固定阈值判断")
    print("   🤖 新系统: LLM智能分析 + 动态内容生成")

if __name__ == "__main__":
    asyncio.run(test_llm_zpd_guidance())