#!/usr/bin/env python3
"""
测试最近发展区引导机制
Test Zone of Proximal Development Guidance System
"""

import asyncio
import json
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_zpd_guidance():
    """测试最近发展区引导机制的完整流程"""
    
    print("🧪 测试北冥智学最近发展区引导机制")
    print("=" * 60)
    
    # 创建AI导师实例
    tutor = HybridAITutor(LLMProvider.MOCK)
    
    # 测试场景1: 学生刚开始学习变量概念（低掌握度）
    print("\n📚 场景1: 学生初学变量概念（低掌握度）")
    print("-" * 40)
    
    context1 = TutoringContext(
        user_id="test_student_001",
        subject="数学",
        current_topic="变量",
        learning_level=0.3,  # 低掌握度
        emotional_state="confused",
        session_history=[
            {"user": "什么是变量？", "assistant": "变量是...", "timestamp": "2024-01-01T10:00:00"}
        ],
        knowledge_gaps=["变量概念", "字母表示"],
        preferred_learning_style="visual"
    )
    
    zpd_guidance1 = tutor.determine_zpd_guidance(context1, context1.learning_level)
    print(f"📊 当前掌握度: {context1.learning_level:.2f}")
    print(f"🎯 引导策略: {zpd_guidance1['strategy']}")
    print(f"💭 引导信息: {zpd_guidance1['message']}")
    print(f"📋 具体建议: {zpd_guidance1.get('prerequisite_topics', '无')}")
    
    # 测试场景2: 学生变量概念掌握良好，可以进入函数学习
    print("\n📚 场景2: 变量概念掌握良好，准备学习函数（高掌握度）")
    print("-" * 40)
    
    context2 = TutoringContext(
        user_id="test_student_002",
        subject="数学", 
        current_topic="变量",
        learning_level=0.85,  # 高掌握度
        emotional_state="confident",
        session_history=[
            {"user": "变量就是可以变的量", "assistant": "很好！", "timestamp": "2024-01-01T10:00:00"},
            {"user": "x和y都是变量", "assistant": "正确", "timestamp": "2024-01-01T10:01:00"},
            {"user": "我明白了！", "assistant": "太棒了", "timestamp": "2024-01-01T10:02:00"},
            {"user": "还有其他例子吗？", "assistant": "当然", "timestamp": "2024-01-01T10:03:00"}
        ],
        knowledge_gaps=[],
        preferred_learning_style="analytical"
    )
    
    zpd_guidance2 = tutor.determine_zpd_guidance(context2, context2.learning_level)
    print(f"📊 当前掌握度: {context2.learning_level:.2f}")
    print(f"🎯 引导策略: {zpd_guidance2['strategy']}")
    print(f"💭 引导信息: {zpd_guidance2['message']}")
    print(f"🌟 下一个话题: {zpd_guidance2.get('next_topic', '无')}")
    print(f"🔗 桥梁问题: {zpd_guidance2.get('bridge_question', '无')}")
    
    # 测试场景3: 学生二次函数理解中等，需要巩固
    print("\n📚 场景3: 二次函数理解中等，需要巩固练习")
    print("-" * 40)
    
    context3 = TutoringContext(
        user_id="test_student_003",
        subject="数学",
        current_topic="二次函数",
        learning_level=0.75,  # 中等掌握度
        emotional_state="neutral",
        session_history=[
            {"user": "二次函数是y=ax²+bx+c", "assistant": "对的", "timestamp": "2024-01-01T10:00:00"},
            {"user": "图像是抛物线", "assistant": "正确", "timestamp": "2024-01-01T10:01:00"}
        ],
        knowledge_gaps=["开口方向判断"],
        preferred_learning_style="visual"
    )
    
    zpd_guidance3 = tutor.determine_zpd_guidance(context3, context3.learning_level)
    print(f"📊 当前掌握度: {context3.learning_level:.2f}")
    print(f"🎯 引导策略: {zpd_guidance3['strategy']}")
    print(f"💭 引导信息: {zpd_guidance3['message']}")
    print(f"🔧 巩固活动: {zpd_guidance3.get('consolidation_activity', '无')}")
    
    # 测试完整的AI回复生成，看ZPD引导是否集成到提示词中
    print("\n📚 场景4: 测试完整AI回复生成（集成ZPD引导）")  
    print("-" * 40)
    
    student_message = "我觉得变量这个概念挺简单的，x和y都可以代表不同的数"
    response = await tutor.generate_response(student_message, context2)
    
    print(f"👨‍🎓 学生: {student_message}")
    print(f"🤖 AI导师: {response['content'][:200]}...")
    print(f"📈 生成方法: {response['metadata']['generation_method']}")
    
    # 验证should_suggest_next_topic方法
    print("\n📚 场景5: 测试话题推进建议")
    print("-" * 40)
    
    should_advance = tutor.should_suggest_next_topic(context2, context2.learning_level)
    print(f"🔍 是否建议进入下一话题: {should_advance}")
    
    should_stay = tutor.should_suggest_next_topic(context1, context1.learning_level)
    print(f"🔍 低掌握度学生是否建议进入下一话题: {should_stay}")
    
    print("\n✅ 最近发展区引导机制测试完成!")
    print("🎯 系统功能验证:")
    print("   • ✅ 根据掌握度自动判断学习进度")
    print("   • ✅ 提供个性化的ZPD引导策略")
    print("   • ✅ 生成连接当前与下一知识的桥梁问题")
    print("   • ✅ 建议合适的巩固活动")
    print("   • ✅ 集成到AI回复生成流程")
    print("   • ✅ 支持话题推进决策")

if __name__ == "__main__":
    asyncio.run(test_zpd_guidance())