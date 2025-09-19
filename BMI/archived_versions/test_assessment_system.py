#!/usr/bin/env python3
"""
测试知识掌握度评估系统
Test Knowledge Mastery Assessment System
"""

import asyncio
import json
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_assessment_system():
    """测试评估系统的完整流程"""
    
    print("🧪 测试北冥智学知识掌握度评估系统")
    print("=" * 50)
    
    # 创建AI导师实例
    tutor = HybridAITutor(LLMProvider.MOCK)
    
    # 创建学习上下文
    context = TutoringContext(
        user_id="test_student_001",
        subject="数学",
        current_topic="二次函数",
        learning_level=0.6,
        emotional_state="neutral",
        session_history=[],
        knowledge_gaps=["二次函数顶点", "开口方向"],
        preferred_learning_style="visual"
    )
    
    # 场景1: 学生初始提问
    print("\n📚 场景1: 学生初始提问")
    print("-" * 30)
    student_question_1 = "什么是二次函数？"
    print(f"👨‍🎓 学生: {student_question_1}")
    
    response_1 = await tutor.generate_response(student_question_1, context)
    print(f"🤖 导师: {response_1['content'][:100]}...")
    
    # 更新会话历史
    context.session_history.append({
        "user": student_question_1,
        "assistant": response_1['content'],
        "timestamp": "2024-01-01T10:00:00"
    })
    
    # 场景2: 学生回答基础概念
    print("\n📚 场景2: 学生展示理解")
    print("-" * 30)
    student_answer_1 = "二次函数就是形如y=ax²+bx+c的函数，其中a不等于0，图像是抛物线"
    print(f"👨‍🎓 学生: {student_answer_1}")
    
    context.emotional_state = "confident"  # 学生表现出信心
    response_2 = await tutor.generate_response(student_answer_1, context)
    print(f"🤖 导师: {response_2['content'][:100]}...")
    
    # 更新会话历史
    context.session_history.append({
        "user": student_answer_1,
        "assistant": response_2['content'],
        "timestamp": "2024-01-01T10:02:00"
    })
    
    # 场景3: 更多对话后，系统应该开始评估
    print("\n📚 场景3: 触发评估机制")
    print("-" * 30)
    
    # 添加更多历史记录来触发评估
    for i in range(3):
        context.session_history.append({
            "user": f"问题{i+1}",
            "assistant": f"回答{i+1}",
            "timestamp": f"2024-01-01T10:0{i+3}:00"
        })
    
    student_question_2 = "二次函数的开口方向怎么判断？"
    print(f"👨‍🎓 学生: {student_question_2}")
    
    response_3 = await tutor.generate_response(student_question_2, context)
    print(f"🤖 导师: {response_3['content'][:150]}...")
    
    # 场景4: 学生困惑时的评估
    print("\n📚 场景4: 学生困惑时的评估")
    print("-" * 30)
    
    context.emotional_state = "confused"
    student_confused = "我不太明白这个开口方向的问题"
    print(f"👨‍🎓 学生: {student_confused}")
    
    response_4 = await tutor.generate_response(student_confused, context)
    print(f"🤖 导师: {response_4['content'][:150]}...")
    
    print(f"\n✅ 评估系统测试完成!")
    print(f"📊 总对话轮次: {len(context.session_history)}")
    print(f"🎯 当前情感状态: {context.emotional_state}")
    print(f"📈 学习水平: {context.learning_level}")

if __name__ == "__main__":
    asyncio.run(test_assessment_system())