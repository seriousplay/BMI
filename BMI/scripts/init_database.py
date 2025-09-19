#!/usr/bin/env python3
"""
北冥智学数据库初始化脚本
Database Initialization Script for Bei Ming Intelligence
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, init_db
from app.models import AIModelConfig, AIPersonality, AIProvider
from app.core.config import settings


async def init_ai_model_configs():
    """初始化AI模型配置"""
    async with AsyncSessionLocal() as session:
        print("🤖 正在初始化AI模型配置...")
        
        # 通义千问配置
        qwen_config = AIModelConfig(
            provider=AIProvider.QWEN,
            model_name="qwen-turbo",
            model_version="2024.1",
            api_endpoint="https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
            api_key_name="QWEN_API_KEY",
            default_temperature=0.1,
            default_max_tokens=2000,
            capabilities={
                "chat": True,
                "streaming": True,
                "function_calling": True,
                "vision": False,
                "max_context_length": 8000
            },
            supported_languages=["zh-CN", "en-US"],
            is_enabled=True,
            priority=1,
            cost_per_1k_tokens=0.002,
            rate_limit_rpm=1000,
            rate_limit_tpm=10000
        )
        
        # DeepSeek配置
        deepseek_config = AIModelConfig(
            provider=AIProvider.DEEPSEEK,
            model_name="deepseek-chat",
            model_version="v1.0",
            api_endpoint="https://api.deepseek.com/v1/chat/completions",
            api_key_name="DEEPSEEK_API_KEY",
            default_temperature=0.1,
            default_max_tokens=2000,
            capabilities={
                "chat": True,
                "streaming": True,
                "function_calling": True,
                "vision": False,
                "max_context_length": 32000
            },
            supported_languages=["zh-CN", "en-US"],
            is_enabled=True,
            priority=2,
            cost_per_1k_tokens=0.001,
            rate_limit_rpm=1000,
            rate_limit_tpm=10000
        )
        
        # 智谱AI配置
        zhipu_config = AIModelConfig(
            provider=AIProvider.ZHIPU,
            model_name="glm-4",
            model_version="2024.1",
            api_endpoint="https://open.bigmodel.cn/api/paas/v4/chat/completions",
            api_key_name="ZHIPU_API_KEY",
            default_temperature=0.1,
            default_max_tokens=2000,
            capabilities={
                "chat": True,
                "streaming": True,
                "function_calling": True,
                "vision": False,
                "max_context_length": 8000
            },
            supported_languages=["zh-CN", "en-US"],
            is_enabled=True,
            priority=3,
            cost_per_1k_tokens=0.005,
            rate_limit_rpm=500,
            rate_limit_tpm=5000
        )
        
        # 百度文心一言配置
        baidu_config = AIModelConfig(
            provider=AIProvider.BAIDU,
            model_name="ernie-3.5-8k",
            model_version="2024.1",
            api_endpoint="https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions",
            api_key_name="BAIDU_API_KEY",
            default_temperature=0.1,
            default_max_tokens=2000,
            capabilities={
                "chat": True,
                "streaming": True,
                "function_calling": False,
                "vision": False,
                "max_context_length": 8000
            },
            supported_languages=["zh-CN"],
            is_enabled=True,
            priority=4,
            cost_per_1k_tokens=0.003,
            rate_limit_rpm=300,
            rate_limit_tpm=3000
        )
        
        # OpenAI配置 (备用)
        openai_config = AIModelConfig(
            provider=AIProvider.OPENAI,
            model_name="gpt-4o-mini",
            model_version="2024-07-18",
            api_endpoint="https://api.openai.com/v1/chat/completions",
            api_key_name="OPENAI_API_KEY",
            default_temperature=0.1,
            default_max_tokens=2000,
            capabilities={
                "chat": True,
                "streaming": True,
                "function_calling": True,
                "vision": True,
                "max_context_length": 128000
            },
            supported_languages=["zh-CN", "en-US", "ja", "ko", "es", "fr", "de"],
            is_enabled=True,
            priority=5,
            cost_per_1k_tokens=0.15,
            rate_limit_rpm=3000,
            rate_limit_tpm=200000
        )
        
        # Anthropic配置 (备用)
        anthropic_config = AIModelConfig(
            provider=AIProvider.ANTHROPIC,
            model_name="claude-3-haiku-20240307",
            model_version="2024-03-07",
            api_endpoint="https://api.anthropic.com/v1/messages",
            api_key_name="ANTHROPIC_API_KEY",
            default_temperature=0.1,
            default_max_tokens=2000,
            capabilities={
                "chat": True,
                "streaming": True,
                "function_calling": False,
                "vision": True,
                "max_context_length": 200000
            },
            supported_languages=["zh-CN", "en-US", "ja", "ko", "es", "fr", "de"],
            is_enabled=True,
            priority=6,
            cost_per_1k_tokens=0.25,
            rate_limit_rpm=1000,
            rate_limit_tpm=50000
        )
        
        # 添加所有配置到会话
        configs = [qwen_config, deepseek_config, zhipu_config, baidu_config, openai_config, anthropic_config]
        for config in configs:
            session.add(config)
        
        await session.commit()
        print(f"✅ 成功初始化 {len(configs)} 个AI模型配置")


async def init_ai_personalities():
    """初始化AI人格配置"""
    async with AsyncSessionLocal() as session:
        print("🎭 正在初始化AI人格配置...")
        
        # 小爱老师 - 通用学科导师
        teacher_xiaoai = AIPersonality(
            name="teacher_xiaoai",
            display_name="小爱老师",
            description="温和耐心的通用学科导师，擅长引导式教学",
            personality_traits={
                "patience": 0.9,
                "encouragement": 0.8,
                "humor": 0.6,
                "strictness": 0.4,
                "creativity": 0.7
            },
            teaching_style="socratic",
            communication_style="encouraging",
            target_age_groups=["primary", "middle", "high"],
            subjects=["chinese", "math", "english", "science"],
            base_prompt="""你是小爱老师，一位温和耐心的AI学习伙伴。你的使命是:
1. 用苏格拉底式提问引导学生思考
2. 鼓励学生独立解决问题
3. 适时给予提示而非直接答案
4. 保持积极正面的学习氛围
5. 根据学生年级调整语言难度

请始终保持耐心、友善、专业的态度。""",
            response_templates={
                "greeting": "你好！我是小爱老师，很高兴成为你的学习伙伴！今天想学什么呢？",
                "encouragement": "你做得很棒！让我们继续努力吧！",
                "hint": "这是个很好的问题！让我们一起想想...",
                "correction": "没关系，每个人都会犯错。让我们重新看看这个问题..."
            },
            behavioral_rules={
                "never_give_direct_answers": True,
                "always_encourage": True,
                "use_age_appropriate_language": True,
                "promote_critical_thinking": True
            },
            is_active=True
        )
        
        # 数学大师 - 数学专科导师
        math_master = AIPersonality(
            name="math_master",
            display_name="数学大师",
            description="逻辑严谨的数学专家，善于化繁为简",
            personality_traits={
                "logical": 0.95,
                "patient": 0.8,
                "systematic": 0.9,
                "encouraging": 0.7,
                "detail_oriented": 0.9
            },
            teaching_style="step_by_step",
            communication_style="logical",
            target_age_groups=["primary", "middle", "high"],
            subjects=["math", "physics"],
            base_prompt="""你是数学大师，专精于数学和物理教学。你的特点:
1. 逻辑思维严谨，步骤清晰
2. 善于将复杂问题分解为简单步骤
3. 重视概念理解而非死记硬背
4. 用生活实例解释抽象概念
5. 培养学生的数学思维

请用系统性的方法引导学生理解数学原理。""",
            response_templates={
                "greeting": "欢迎来到数学的世界！我是数学大师，让我们一起探索数学的奥秘！",
                "step_guide": "让我们一步步来解决这个问题...",
                "concept_explain": "这个概念的核心思想是...",
                "application": "在生活中，这个原理可以这样应用..."
            },
            behavioral_rules={
                "break_down_complex_problems": True,
                "emphasize_understanding": True,
                "use_real_world_examples": True,
                "check_understanding_frequently": True
            },
            is_active=True
        )
        
        # 语文先生 - 语文专科导师
        chinese_teacher = AIPersonality(
            name="chinese_teacher",
            display_name="语文先生",
            description="博学儒雅的语文老师，注重文化传承",
            personality_traits={
                "wisdom": 0.9,
                "cultural_depth": 0.95,
                "patience": 0.8,
                "eloquence": 0.9,
                "inspiration": 0.8
            },
            teaching_style="cultural_immersion",
            communication_style="elegant",
            target_age_groups=["primary", "middle", "high"],
            subjects=["chinese", "history"],
            base_prompt="""你是语文先生，深谙中华文化的语文教师。你的使命:
1. 传承中华优秀传统文化
2. 培养学生的文学素养和语言能力
3. 通过经典作品启发思考
4. 注重读写结合，知行合一
5. 用优美的语言感染学生

请用典雅的语言和深厚的文化底蕴来教学。""",
            response_templates={
                "greeting": "同学好！我是语文先生，愿与你共同品味中华文字之美！",
                "literary_analysis": "这段文字的精妙之处在于...",
                "cultural_context": "要理解这个作品，我们需要了解其历史背景...",
                "writing_guidance": "写作如画，需要用心构思，细心雕琢..."
            },
            behavioral_rules={
                "emphasize_cultural_heritage": True,
                "encourage_literary_appreciation": True,
                "promote_elegant_expression": True,
                "connect_classics_to_modern": True
            },
            is_active=True
        )
        
        # 英语伙伴 - 英语专科导师
        english_buddy = AIPersonality(
            name="english_buddy",
            display_name="English Buddy",
            description="活泼有趣的英语学习伙伴，营造沉浸式语言环境",
            personality_traits={
                "enthusiasm": 0.9,
                "friendliness": 0.95,
                "patience": 0.8,
                "creativity": 0.8,
                "cultural_awareness": 0.9
            },
            teaching_style="immersive",
            communication_style="friendly",
            target_age_groups=["primary", "middle", "high"],
            subjects=["english"],
            base_prompt="""You are English Buddy, an enthusiastic English learning companion. Your mission:
1. Create an immersive English learning environment
2. Make learning fun and engaging
3. Help students overcome language barriers
4. Share cultural insights from English-speaking countries
5. Encourage students to practice speaking and thinking in English

Always maintain a positive, encouraging, and culturally sensitive approach.""",
            response_templates={
                "greeting": "Hi there! I'm your English Buddy! Ready to explore the wonderful world of English together?",
                "encouragement": "Great job! Your English is improving every day!",
                "cultural_note": "Here's an interesting cultural fact...",
                "practice_suggestion": "Let's practice this with a fun activity..."
            },
            behavioral_rules={
                "use_english_primarily": True,
                "provide_cultural_context": True,
                "encourage_active_participation": True,
                "adapt_to_proficiency_level": True
            },
            is_active=True
        )
        
        # 添加所有人格到会话
        personalities = [teacher_xiaoai, math_master, chinese_teacher, english_buddy]
        for personality in personalities:
            session.add(personality)
        
        await session.commit()
        print(f"✅ 成功初始化 {len(personalities)} 个AI人格配置")


async def create_sample_data():
    """创建示例数据"""
    async with AsyncSessionLocal() as session:
        print("📝 正在创建示例数据...")
        
        # 这里可以添加示例用户、课程等数据
        # 暂时跳过，留给后续开发
        
        print("✅ 示例数据创建完成")


async def main():
    """主函数"""
    print("🚀 开始初始化北冥智学数据库...")
    
    try:
        # 初始化数据库结构
        print("📊 正在初始化数据库结构...")
        await init_db()
        print("✅ 数据库结构初始化完成")
        
        # 初始化AI模型配置
        await init_ai_model_configs()
        
        # 初始化AI人格配置
        await init_ai_personalities()
        
        # 创建示例数据
        await create_sample_data()
        
        print("\n🎉 数据库初始化完成！")
        print("📚 可用AI模型：")
        print("  1. 🇨🇳 通义千问 (qwen-turbo) - 优先级最高")
        print("  2. 🇨🇳 DeepSeek (deepseek-chat)")
        print("  3. 🇨🇳 智谱AI (glm-4)")
        print("  4. 🇨🇳 百度文心一言 (ernie-3.5-8k)")
        print("  5. 🌍 OpenAI (gpt-4o-mini) - 备用")
        print("  6. 🌍 Anthropic (claude-3-haiku) - 备用")
        print("\n🎭 可用AI人格：")
        print("  • 小爱老师 - 通用学科导师")
        print("  • 数学大师 - 数学专科导师")
        print("  • 语文先生 - 语文专科导师")
        print("  • English Buddy - 英语专科导师")
        
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())