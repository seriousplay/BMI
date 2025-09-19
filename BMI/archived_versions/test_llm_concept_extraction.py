#!/usr/bin/env python3
"""
测试LLM驱动的知识概念提取机制
Test LLM-powered Knowledge Concept Extraction System
"""

import asyncio
import json
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_llm_concept_extraction():
    """测试LLM驱动的知识概念提取机制"""
    
    print("🧪 测试北冥智学LLM驱动的知识概念提取机制")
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
    
    # 测试场景1: 函数概念对话
    print("\n📚 场景1: 学生询问函数概念")
    print("-" * 50)
    
    context1 = TutoringContext(
        user_id="concept_test_001",
        subject="数学",
        current_topic="函数",
        learning_level=0.4,
        emotional_state="curious",
        session_history=[],
        knowledge_gaps=["函数概念", "定义域", "值域"],
        preferred_learning_style="analytical"
    )
    
    user_message1 = "什么是函数？我不太明白"
    ai_response1 = "函数是数学中的一个基本概念。简单来说，函数就是一种对应关系，它把一个集合中的每个元素对应到另一个集合中的唯一元素。比如y=2x+1就是一个函数。"
    
    print(f"👨‍🎓 学生: {user_message1}")
    print(f"🤖 AI导师: {ai_response1}")
    print("🔍 正在分析知识概念...")
    
    concepts1 = await tutor.extract_knowledge_concepts(user_message1, ai_response1, context1)
    
    print(f"\n📊 提取到 {len(concepts1)} 个知识概念:")
    for concept in concepts1:
        print(f"  🎯 {concept['name']}")
        print(f"    类型: {concept['type']}")
        print(f"    掌握度: {concept['mastery_level']} ({concept['mastery_percentage']}%)")
        print(f"    难度: {concept['difficulty_level']}/5")
        print(f"    证据: {concept['evidence']}")
        print()
    
    # 测试场景2: 二次函数深入讨论
    print("\n📚 场景2: 学生讨论二次函数性质")
    print("-" * 50)
    
    context2 = TutoringContext(
        user_id="concept_test_002",
        subject="数学",
        current_topic="二次函数",
        learning_level=0.7,
        emotional_state="confident",
        session_history=[
            {"user": "二次函数是什么", "assistant": "二次函数...", "timestamp": "2024-01-01T10:00:00"}
        ],
        knowledge_gaps=[],
        preferred_learning_style="visual"
    )
    
    user_message2 = "我知道二次函数的一般形式是y=ax²+bx+c，其中a≠0。它的图像是开口向上或向下的抛物线，开口方向由a的正负决定"
    ai_response2 = "非常好！你对二次函数的理解很准确。除了开口方向，参数a还影响抛物线的开口大小：|a|越大，开口越窄。你还知道二次函数的顶点坐标公式吗？"
    
    print(f"👨‍🎓 学生: {user_message2}")
    print(f"🤖 AI导师: {ai_response2}")
    print("🔍 正在分析知识概念...")
    
    concepts2 = await tutor.extract_knowledge_concepts(user_message2, ai_response2, context2)
    
    print(f"\n📊 提取到 {len(concepts2)} 个知识概念:")
    for concept in concepts2:
        print(f"  🎯 {concept['name']}")
        print(f"    类型: {concept['type']}")
        print(f"    掌握度: {concept['mastery_level']} ({concept['mastery_percentage']}%)")
        print(f"    难度: {concept['difficulty_level']}/5")
        print(f"    证据: {concept['evidence']}")
        if concept.get('objectives'):
            print(f"    学习目标:")
            for obj in concept['objectives']:
                status = "✅" if obj['completed'] else "⭕"
                print(f"      {status} {obj['text']}")
        print()
    
    # 测试场景3: 几何概念混合讨论
    print("\n📚 场景3: 几何概念混合讨论")
    print("-" * 50)
    
    context3 = TutoringContext(
        user_id="concept_test_003",
        subject="数学",
        current_topic="几何",
        learning_level=0.5,
        emotional_state="confused",
        session_history=[],
        knowledge_gaps=["三角形性质", "圆的性质"],
        preferred_learning_style="visual"
    )
    
    user_message3 = "老师，三角形的内角和是180度，那圆的周长公式是什么？还有面积怎么算？"
    ai_response3 = "你说得对，三角形内角和确实是180度！关于圆，周长公式是C=2πr或C=πd，其中r是半径，d是直径。圆的面积公式是S=πr²。"
    
    print(f"👨‍🎓 学生: {user_message3}")
    print(f"🤖 AI导师: {ai_response3}")
    print("🔍 正在分析知识概念...")
    
    concepts3 = await tutor.extract_knowledge_concepts(user_message3, ai_response3, context3)
    
    print(f"\n📊 提取到 {len(concepts3)} 个知识概念:")
    for concept in concepts3:
        print(f"  🎯 {concept['name']}")
        print(f"    类型: {concept['type']}")
        print(f"    学科: {concept.get('subject', '数学')}")
        print(f"    掌握度: {concept['mastery_level']} ({concept['mastery_percentage']}%)")
        print(f"    难度: {concept['difficulty_level']}/5")
        print(f"    证据: {concept['evidence']}")
        print()
    
    # 性能和准确性统计
    print("\n✅ LLM驱动的知识概念提取机制测试完成!")
    print("🎯 新系统特色:")
    print("   • 🧠 使用真实LLM进行智能语义分析")
    print("   • 📊 根据对话内容动态评估掌握度")
    print("   • 🎨 识别概念类型和难度等级")
    print("   • 🔍 提供基于证据的掌握度判断")
    print("   • 🎯 生成个性化学习目标")
    print("   • 🔄 优雅降级到规则引擎（容错性）")
    
    total_concepts = len(concepts1) + len(concepts2) + len(concepts3)
    print(f"\n📈 测试结果统计:")
    print(f"   总共提取概念数: {total_concepts}")
    print(f"   场景1（基础概念）: {len(concepts1)} 个概念")
    print(f"   场景2（深入理解）: {len(concepts2)} 个概念") 
    print(f"   场景3（混合讨论）: {len(concepts3)} 个概念")
    
    # 验证概念质量
    all_concepts = concepts1 + concepts2 + concepts3
    if all_concepts:
        avg_mastery = sum(c['mastery_percentage'] for c in all_concepts) / len(all_concepts)
        avg_difficulty = sum(c['difficulty_level'] for c in all_concepts) / len(all_concepts)
        print(f"   平均掌握度: {avg_mastery:.1f}%")
        print(f"   平均难度等级: {avg_difficulty:.1f}/5")
    
    print("\n🔄 系统进化:")
    print("   📊 旧版本: 关键词匹配 → 固定概念列表")
    print("   🤖 新版本: LLM语义理解 → 动态概念分析")

if __name__ == "__main__":
    asyncio.run(test_llm_concept_extraction())