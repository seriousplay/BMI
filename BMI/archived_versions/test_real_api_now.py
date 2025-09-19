#!/usr/bin/env python3
"""
即时测试真实API调用
"""

import asyncio
import sys
import os
from dotenv import load_dotenv

# 先加载环境变量
load_dotenv()

# 确认环境变量
print(f"QWEN_API_KEY: {'已配置' if os.getenv('QWEN_API_KEY') else '未配置'}")
print(f"DEEPSEEK_API_KEY: {'已配置' if os.getenv('DEEPSEEK_API_KEY') else '未配置'}")

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_real_conversation():
    """测试真实对话"""
    
    print("\n🚀 真实LLM对话测试")
    print("=" * 40)
    
    # 使用千问
    tutor = HybridAITutor(LLMProvider.QWEN)
    
    context = TutoringContext(
        user_id="real_test",
        subject="数学",
        current_topic="二次函数",
        learning_level=0.3,
        emotional_state="confused",
        session_history=[],
        knowledge_gaps=["基础理解"],
        preferred_learning_style="visual"
    )
    
    test_message = "什么是二次函数？我不太理解"
    
    print(f"💬 学生问: {test_message}")
    print("🤖 千问大模型回答:")
    
    try:
        response = await tutor.generate_response(test_message, context)
        print(f"内容: {response['content']}")
        print(f"生成方式: {response['metadata']['generation_method']}")
        print(f"情感分析: {response['metadata']['analysis']['emotional_state']}")
        
        # 再测试一轮对话
        print("\n" + "-" * 40)
        context.session_history.append({
            "user_message": test_message,
            "ai_response": response['content']
        })
        
        second_message = "我听懂了一点，能不能再简单解释一下？"
        print(f"💬 学生继续问: {second_message}")
        print("🤖 千问大模型回答:")
        
        response2 = await tutor.generate_response(second_message, context)
        print(f"内容: {response2['content']}")
        print(f"生成方式: {response2['metadata']['generation_method']}")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_real_conversation())