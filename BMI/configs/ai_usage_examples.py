
# AI服务使用示例
from app.services.ai_service import AIService

async def example_usage():
    """AI服务使用示例"""
    
    # 创建AI服务实例
    ai_service = AIService(db_session)
    
    # 创建AI对话会话
    session = await ai_service.create_session(
        user_id="user-123",
        title="数学学习辅导",
        context={
            "subject": "数学",
            "grade_level": "高一",
            "topic": "二次函数"
        }
    )
    
    # 进行AI对话
    response = await ai_service.chat(
        session_id=session["session_id"],
        message="请帮我解释二次函数的图像特征",
        user_id="user-123"
    )
    
    print(f"AI回复: {response['content']}")
    print(f"使用的提供商: {response['provider']}")
    print(f"消耗的token: {response['tokens_used']}")
    
    # 系统会自动处理：
    # 1. 提供商选择（优先使用通义千问）
    # 2. 故障转移（如果主要提供商失败，自动切换到DeepSeek）
    # 3. 上下文管理（保持对话历史）
    # 4. 错误重试（自动重试失败的请求）
