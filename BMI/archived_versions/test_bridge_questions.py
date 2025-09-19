#!/usr/bin/env python3
"""
测试AI生成的个性化桥梁问题机制
Test AI-powered Personalized Bridge Questions Generation System
"""

import asyncio
import json
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_bridge_questions():
    """测试AI生成的个性化桥梁问题机制"""
    
    print("🧪 测试北冥智学AI生成的个性化桥梁问题机制")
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
    
    # 测试场景1: 从变量过渡到函数（低水平学生）
    print("\n📚 场景1: 从变量过渡到函数 - 低水平学生")
    print("-" * 50)
    
    context1 = TutoringContext(
        user_id="bridge_test_001",
        subject="数学",
        current_topic="变量",
        learning_level=0.3,
        emotional_state="confused",
        session_history=[
            {"user": "变量是什么？", "assistant": "变量是可以变化的量...", "timestamp": "2024-01-01T10:00:00"},
            {"user": "我不太明白", "assistant": "没关系，我们慢慢学...", "timestamp": "2024-01-01T10:01:00"}
        ],
        knowledge_gaps=["变量定义", "变量表示"],
        preferred_learning_style="visual"
    )
    
    current_topic1 = "变量"
    next_topic1 = "函数"
    student_level1 = 0.3
    
    print(f"🎯 当前知识点: {current_topic1}")
    print(f"🎯 目标知识点: {next_topic1}")
    print(f"📊 学生水平: {student_level1:.2f}")
    print("🔍 正在生成桥梁问题...")
    
    bridge_questions1 = await tutor.generate_bridge_questions(context1, current_topic1, next_topic1, student_level1)
    
    print(f"\n📊 生成了 {len(bridge_questions1)} 个桥梁问题:")
    for i, question in enumerate(bridge_questions1, 1):
        print(f"\n  🌉 问题 {i}: {question['question']}")
        print(f"    类型: {question['type']}")
        print(f"    难度: {question['difficulty_level']}/5")
        print(f"    目的: {question['purpose']}")
        print(f"    期望回答: {question['expected_response']}")
        if question.get('hints'):
            print(f"    提示: {', '.join(question['hints'])}")
        print(f"    后续引导: {question['follow_up']}")
    
    # 测试场景2: 从函数过渡到一次函数（中等水平学生）
    print("\n📚 场景2: 从函数过渡到一次函数 - 中等水平学生")
    print("-" * 50)
    
    context2 = TutoringContext(
        user_id="bridge_test_002",
        subject="数学",
        current_topic="函数",
        learning_level=0.65,
        emotional_state="curious",
        session_history=[
            {"user": "函数就是输入输出的关系吗？", "assistant": "是的，你理解得很好", "timestamp": "2024-01-01T10:00:00"},
            {"user": "那y=2x+1是函数吗？", "assistant": "当然！这是一个函数", "timestamp": "2024-01-01T10:01:00"},
            {"user": "函数有哪些类型？", "assistant": "有很多种类型...", "timestamp": "2024-01-01T10:02:00"}
        ],
        knowledge_gaps=[],
        preferred_learning_style="analytical"
    )
    
    current_topic2 = "函数"
    next_topic2 = "一次函数"
    student_level2 = 0.65
    
    print(f"🎯 当前知识点: {current_topic2}")
    print(f"🎯 目标知识点: {next_topic2}")
    print(f"📊 学生水平: {student_level2:.2f}")
    print("🔍 正在生成桥梁问题...")
    
    bridge_questions2 = await tutor.generate_bridge_questions(context2, current_topic2, next_topic2, student_level2)
    
    print(f"\n📊 生成了 {len(bridge_questions2)} 个桥梁问题:")
    for i, question in enumerate(bridge_questions2, 1):
        print(f"\n  🌉 问题 {i}: {question['question']}")
        print(f"    类型: {question['type']}")
        print(f"    难度: {question['difficulty_level']}/5")
        print(f"    目的: {question['purpose']}")
        print(f"    期望回答: {question['expected_response']}")
        if question.get('hints'):
            print(f"    提示: {', '.join(question['hints'])}")
        print(f"    后续引导: {question['follow_up']}")
    
    # 测试场景3: 从一次函数过渡到二次函数（高水平学生）
    print("\n📚 场景3: 从一次函数过渡到二次函数 - 高水平学生")
    print("-" * 50)
    
    context3 = TutoringContext(
        user_id="bridge_test_003",
        subject="数学",
        current_topic="一次函数",
        learning_level=0.9,
        emotional_state="confident",
        session_history=[
            {"user": "一次函数的图像是直线", "assistant": "完全正确！", "timestamp": "2024-01-01T10:00:00"},
            {"user": "斜率决定了直线的倾斜程度", "assistant": "你的理解很深刻", "timestamp": "2024-01-01T10:01:00"},
            {"user": "能解决实际问题了", "assistant": "太棒了！", "timestamp": "2024-01-01T10:02:00"}
        ],
        knowledge_gaps=[],
        preferred_learning_style="analytical"
    )
    
    current_topic3 = "一次函数"
    next_topic3 = "二次函数"
    student_level3 = 0.9
    
    print(f"🎯 当前知识点: {current_topic3}")
    print(f"🎯 目标知识点: {next_topic3}")
    print(f"📊 学生水平: {student_level3:.2f}")
    print("🔍 正在生成桥梁问题...")
    
    bridge_questions3 = await tutor.generate_bridge_questions(context3, current_topic3, next_topic3, student_level3)
    
    print(f"\n📊 生成了 {len(bridge_questions3)} 个桥梁问题:")
    for i, question in enumerate(bridge_questions3, 1):
        print(f"\n  🌉 问题 {i}: {question['question']}")
        print(f"    类型: {question['type']}")
        print(f"    难度: {question['difficulty_level']}/5")
        print(f"    目的: {question['purpose']}")
        print(f"    期望回答: {question['expected_response']}")
        if question.get('hints'):
            print(f"    提示: {', '.join(question['hints'])}")
        print(f"    后续引导: {question['follow_up']}")
    
    # 测试场景4: 新知识点组合（通用桥梁问题）
    print("\n📚 场景4: 新知识点组合 - 通用桥梁问题")
    print("-" * 50)
    
    context4 = TutoringContext(
        user_id="bridge_test_004",
        subject="数学",
        current_topic="圆",
        learning_level=0.5,
        emotional_state="neutral",
        session_history=[],
        knowledge_gaps=[],
        preferred_learning_style="visual"
    )
    
    current_topic4 = "圆"
    next_topic4 = "三角形"
    student_level4 = 0.5
    
    print(f"🎯 当前知识点: {current_topic4}")
    print(f"🎯 目标知识点: {next_topic4}")
    print(f"📊 学生水平: {student_level4:.2f}")
    print("🔍 正在生成桥梁问题...")
    
    bridge_questions4 = await tutor.generate_bridge_questions(context4, current_topic4, next_topic4, student_level4)
    
    print(f"\n📊 生成了 {len(bridge_questions4)} 个桥梁问题:")
    for i, question in enumerate(bridge_questions4, 1):
        print(f"\n  🌉 问题 {i}: {question['question']}")
        print(f"    类型: {question['type']}")
        print(f"    难度: {question['difficulty_level']}/5")
        print(f"    目的: {question['purpose']}")
        print(f"    期望回答: {question['expected_response']}")
        if question.get('hints'):
            print(f"    提示: {', '.join(question['hints'])}")
        print(f"    后续引导: {question['follow_up']}")
    
    # 统计和分析
    print("\n✅ AI生成的个性化桥梁问题机制测试完成!")
    print("🎯 新系统特色:")
    print("   • 🧠 使用LLM根据学生情况动态生成个性化问题")
    print("   • 📊 根据学生水平自动调整问题难度")
    print("   • 🔗 建立知识点间的有机连接")
    print("   • 💡 提供启发性提示和后续引导")
    print("   • 🎨 支持多种问题类型（概念连接、技能构建、应用、反思）")
    print("   • 🔄 优雅降级到规则引擎（容错性）")
    
    # 计算统计数据
    all_questions = bridge_questions1 + bridge_questions2 + bridge_questions3 + bridge_questions4
    total_questions = len(all_questions)
    
    if all_questions:
        avg_difficulty = sum(q['difficulty_level'] for q in all_questions) / total_questions
        question_types = {}
        for q in all_questions:
            q_type = q['type']
            question_types[q_type] = question_types.get(q_type, 0) + 1
        
        print(f"\n📈 测试结果统计:")
        print(f"   总生成问题数: {total_questions}")
        print(f"   场景1（低水平）: {len(bridge_questions1)} 个问题")
        print(f"   场景2（中等水平）: {len(bridge_questions2)} 个问题")
        print(f"   场景3（高水平）: {len(bridge_questions3)} 个问题")
        print(f"   场景4（通用）: {len(bridge_questions4)} 个问题")
        print(f"   平均难度等级: {avg_difficulty:.1f}/5")
        print(f"   问题类型分布: {question_types}")
    
    print("\n🔄 教学价值:")
    print("   🌉 提供平滑的知识过渡桥梁")
    print("   🎯 个性化适配不同学习水平")
    print("   💡 启发式引导而非直接给答案")
    print("   🔗 建立知识间的内在联系")
    print("   📚 增强学习的连贯性和系统性")

if __name__ == "__main__":
    asyncio.run(test_bridge_questions())