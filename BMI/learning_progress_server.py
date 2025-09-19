#!/usr/bin/env python3
"""
北冥智学 - 学习进展分析服务器
集成数据生成、API服务和可视化功能
"""

import asyncio
import json
import random
import uvicorn
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入混合AI导师
try:
    from hybrid_ai_tutor import HybridAITutor, LLMProvider, TutoringContext
    HYBRID_TUTOR_AVAILABLE = True
    print("✅ 混合AI导师模块导入成功")
except ImportError as e:
    print(f"⚠️ 无法导入混合AI导师: {e}")
    HYBRID_TUTOR_AVAILABLE = False

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="学习进展分析服务", description="北冥智学学习进展分析系统")

# 聊天相关的Pydantic模型
class ChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    content: str
    message_id: str
    provider: str = "hybrid-ai-tutor"
    tokens_used: Optional[int] = None
    response_time: Optional[float] = None

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化混合AI导师
hybrid_tutor = None
if HYBRID_TUTOR_AVAILABLE:
    try:
        # 优先使用QWEN (千问)，如果失败则使用DEEPSEEK
        import os
        if os.getenv("QWEN_API_KEY"):
            hybrid_tutor = HybridAITutor(LLMProvider.QWEN)
            logger.info("✅ 混合AI导师初始化成功 (使用千问API)")
        elif os.getenv("DEEPSEEK_API_KEY"):
            hybrid_tutor = HybridAITutor(LLMProvider.DEEPSEEK)
            logger.info("✅ 混合AI导师初始化成功 (使用DeepSeek API)")
        else:
            logger.error("❌ 混合AI导师初始化失败: 未设置API密钥 (QWEN_API_KEY 或 DEEPSEEK_API_KEY)")
            hybrid_tutor = None
    except Exception as e:
        logger.error(f"❌ 混合AI导师初始化失败: {e}")
        hybrid_tutor = None

class LearningProgressGenerator:
    """学习进展数据生成器"""
    
    def __init__(self):
        self.subjects = ["数学", "物理", "化学", "英语", "历史", "编程", "艺术"]
        self.math_topics = ["代数基础", "几何学", "微积分", "统计学", "三角函数"]
        self.physics_topics = ["力学", "电磁学", "热力学", "光学", "量子物理"]
        self.programming_topics = ["Python基础", "算法", "数据结构", "机器学习", "Web开发"]
        
    def generate_progress_data(self, user_id: str) -> Dict[str, Any]:
        """生成学习进展数据"""
        
        # 生成基础统计
        base_level = random.uniform(0.6, 0.9)
        stats = {
            "current_level": base_level,
            "total_conversations": random.randint(30, 80),
            "improvement_rate": random.uniform(-0.05, 0.25),
            "learning_streak": random.randint(1, 15),
            "strong_subjects": random.sample(self.subjects[:4], 2),
            "areas_for_improvement": random.sample(self.subjects[2:6], 2),
            "favorite_topics": random.sample(self.math_topics + self.physics_topics, 3)
        }
        
        # 生成雷达图数据
        subjects_radar = []
        for subject in self.subjects:
            level = base_level + random.uniform(-0.2, 0.2)
            level = max(0.3, min(0.95, level))  # 限制在合理范围内
            subjects_radar.append({
                "subject": subject,
                "level": round(level, 2)
            })
        
        # 生成时间线数据（最近6个月）
        timeline = []
        start_date = datetime.now() - timedelta(days=180)
        for i in range(6):
            date = start_date + timedelta(days=30*i)
            avg_level = base_level - 0.3 + (i * 0.05) + random.uniform(-0.05, 0.05)
            avg_level = max(0.3, min(0.95, avg_level))
            
            timeline.append({
                "date": date.strftime("%Y-%m"),
                "average_level": round(avg_level, 2),
                "session_count": random.randint(5, 30)
            })
        
        return {
            "progress_data": {
                "statistics": stats,
                "subjects_radar": subjects_radar,
                "timeline": timeline,
                "skill_tree": self.generate_skill_tree()
            }
        }
    
    def generate_skill_tree(self) -> Dict[str, Any]:
        """生成技能树数据"""
        
        math_skills = {
            "name": "数学",
            "children": [
                {
                    "name": "基础代数",
                    "level": random.uniform(0.8, 1.0),
                    "unlocked": True,
                    "skills": ["线性方程", "二次方程", "不等式", "函数"]
                },
                {
                    "name": "几何学",
                    "level": random.uniform(0.6, 0.9),
                    "unlocked": True,
                    "skills": ["平面几何", "立体几何", "三角学"]
                },
                {
                    "name": "微积分",
                    "level": random.uniform(0.4, 0.8),
                    "unlocked": random.choice([True, False]),
                    "skills": ["极限", "导数", "积分", "级数"]
                },
                {
                    "name": "高等数学",
                    "level": random.uniform(0.1, 0.4),
                    "unlocked": False,
                    "skills": ["线性代数", "概率论", "数理统计"]
                }
            ]
        }
        
        programming_skills = {
            "name": "编程",
            "children": [
                {
                    "name": "Python基础",
                    "level": random.uniform(0.8, 1.0),
                    "unlocked": True,
                    "skills": ["语法基础", "数据类型", "控制结构", "函数"]
                },
                {
                    "name": "算法与数据结构",
                    "level": random.uniform(0.5, 0.8),
                    "unlocked": True,
                    "skills": ["排序算法", "搜索算法", "数组", "链表"]
                },
                {
                    "name": "机器学习",
                    "level": random.uniform(0.2, 0.6),
                    "unlocked": random.choice([True, False]),
                    "skills": ["监督学习", "神经网络", "TensorFlow"]
                },
                {
                    "name": "深度学习",
                    "level": random.uniform(0.05, 0.3),
                    "unlocked": False,
                    "skills": ["CNN", "RNN", "强化学习"]
                }
            ]
        }
        
        return {
            "subjects": [math_skills, programming_skills]
        }
    
    def generate_knowledge_map(self, user_id: str) -> Dict[str, Any]:
        """生成知识图谱数据"""
        
        # 定义节点
        nodes = [
            {
                "id": "math-algebra",
                "name": "代数基础",
                "category": "数学",
                "value": random.randint(75, 95),
                "symbolSize": random.randint(30, 50),
                "itemStyle": {"color": "#48bb78"}
            },
            {
                "id": "math-geometry", 
                "name": "几何学",
                "category": "数学",
                "value": random.randint(65, 85),
                "symbolSize": random.randint(25, 40),
                "itemStyle": {"color": "#4299e1"}
            },
            {
                "id": "math-calculus",
                "name": "微积分", 
                "category": "数学",
                "value": random.randint(80, 98),
                "symbolSize": random.randint(35, 55),
                "itemStyle": {"color": "#48bb78"}
            },
            {
                "id": "physics-mechanics",
                "name": "力学",
                "category": "物理", 
                "value": random.randint(60, 80),
                "symbolSize": random.randint(25, 35),
                "itemStyle": {"color": "#4299e1"}
            },
            {
                "id": "physics-electro",
                "name": "电磁学",
                "category": "物理",
                "value": random.randint(50, 75),
                "symbolSize": random.randint(20, 32),
                "itemStyle": {"color": "#ed8936"}
            },
            {
                "id": "cs-python",
                "name": "Python",
                "category": "编程",
                "value": random.randint(85, 99),
                "symbolSize": random.randint(40, 60),
                "itemStyle": {"color": "#9f7aea"}
            },
            {
                "id": "cs-algorithms",
                "name": "算法",
                "category": "编程",
                "value": random.randint(70, 90),
                "symbolSize": random.randint(30, 45),
                "itemStyle": {"color": "#9f7aea"}
            },
            {
                "id": "english-grammar",
                "name": "语法",
                "category": "英语",
                "value": random.randint(45, 70),
                "symbolSize": random.randint(18, 28),
                "itemStyle": {"color": "#ed8936"}
            },
            {
                "id": "english-writing", 
                "name": "写作",
                "category": "英语",
                "value": random.randint(30, 55),
                "symbolSize": random.randint(15, 25),
                "itemStyle": {"color": "#e53e3e"}
            }
        ]
        
        # 定义连接关系
        edges = [
            {"source": "math-algebra", "target": "math-calculus"},
            {"source": "math-geometry", "target": "physics-mechanics"},
            {"source": "math-calculus", "target": "physics-electro"},
            {"source": "math-algebra", "target": "cs-algorithms"},
            {"source": "cs-python", "target": "cs-algorithms"},
            {"source": "english-grammar", "target": "english-writing"}
        ]
        
        return {
            "knowledge_map": {
                "nodes": nodes,
                "edges": edges,
                "categories": ["数学", "物理", "编程", "英语"]
            }
        }

# Pydantic模型定义
class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str

class AuthResponse(BaseModel):
    token: str
    user: Dict[str, Any]

# 初始化数据生成器
generator = LearningProgressGenerator()

@app.get("/")
async def root():
    return {
        "service": "北冥智学 - 学习进展分析系统",
        "version": "1.0.0",
        "status": "运行中",
        "endpoints": {
            "认证登录": "/auth/login",
            "用户注册": "/auth/register",
            "学习进展": "/learning/progress/{user_id}",
            "知识图谱": "/learning/knowledge-map/{user_id}",
            "测试页面": "/demo"
        }
    }

# 认证相关API
@app.post("/auth/login")
async def login(request: LoginRequest):
    """用户登录接口"""
    try:
        logger.info(f"🔐 用户登录请求: {request.username}")
        
        # 统一的演示账号验证
        demo_accounts = {
            "student@bmi.demo": {
                "password": "demo123",
                "user_data": {
                    "id": "demo_student_001",
                    "username": "student@bmi.demo",
                    "email": "student@bmi.demo",
                    "role": "student",
                    "profile": {
                        "first_name": "Alex",
                        "last_name": "Wang",
                        "avatar_url": "https://ui-avatars.com/api/?name=Alex+Wang&background=4299e1&color=ffffff",
                        "date_of_birth": "2008-05-15",
                        "grade_level": 8,
                        "school_id": "demo_school_001",
                        "language_preference": "zh"
                    },
                    "created_at": "2024-01-01T08:00:00",
                    "updated_at": "2024-01-01T08:00:00"
                }
            },
            "teacher@bmi.demo": {
                "password": "demo123",
                "user_data": {
                    "id": "demo_teacher_001",
                    "username": "teacher@bmi.demo",
                    "email": "teacher@bmi.demo",
                    "role": "teacher",
                    "profile": {
                        "first_name": "李",
                        "last_name": "老师",
                        "avatar_url": "https://ui-avatars.com/api/?name=Li+Teacher&background=10b981&color=ffffff",
                        "date_of_birth": "1985-08-20",
                        "grade_level": None,
                        "school_id": "demo_school_001",
                        "language_preference": "zh",
                        "subject": "数学",
                        "department": "理科组",
                        "experience_years": 8
                    },
                    "created_at": "2024-01-01T08:00:00",
                    "updated_at": "2024-01-01T08:00:00"
                }
            }
        }
        
        # 验证登录凭据
        if request.username in demo_accounts:
            account = demo_accounts[request.username]
            if request.password == account["password"]:
                # 生成固定的demo token
                token = "demo_token_bmi_2024"
                
                logger.info(f"✅ 演示用户 {request.username} 登录成功")
                
                return {
                    "access_token": token,
                    "token_type": "bearer",
                    "user": account["user_data"],
                    "expires_in": 86400,  # 24小时
                    "message": "登录成功"
                }
            else:
                logger.warning(f"❌ 用户 {request.username} 密码错误")
                raise HTTPException(status_code=401, detail="密码错误")
        else:
            logger.warning(f"❌ 用户 {request.username} 不存在")
            raise HTTPException(status_code=401, detail="用户不存在，请使用演示账号: student@bmi.demo")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 登录失败: {e}")
        raise HTTPException(status_code=500, detail=f"登录失败: {e}")

@app.post("/auth/register")
async def register(request: RegisterRequest):
    """用户注册接口"""
    try:
        logger.info(f"📝 用户注册请求: {request.email}")
        
        # 模拟注册流程
        if request.email and request.password and request.name:
            # 生成模拟token
            token = f"mock_token_{random.randint(100000, 999999)}"
            
            # 生成用户信息
            user_data = {
                "id": f"user_{random.randint(1000, 9999)}",
                "email": request.email,
                "name": request.name,
                "avatar": "https://ui-avatars.com/api/?name=" + request.name,
                "role": "student",
                "grade": "初中二年级",
                "school": "北冥智学演示学校",
                "created_at": datetime.now().isoformat()
            }
            
            logger.info(f"✅ 用户 {request.email} 注册成功")
            
            return {
                "token": token,
                "user": user_data,
                "expires_in": 86400,  # 24小时
                "message": "注册成功"
            }
        else:
            raise HTTPException(status_code=400, detail="邮箱、密码和姓名都不能为空")
            
    except Exception as e:
        logger.error(f"❌ 注册失败: {e}")
        raise HTTPException(status_code=500, detail=f"注册失败: {e}")

@app.get("/auth/me")
async def get_current_user():
    """获取当前用户信息"""
    # 统一的演示用户信息
    return {
        "id": "demo_student_001",
        "username": "student@bmi.demo",
        "email": "student@bmi.demo",
        "role": "student",
        "profile": {
            "first_name": "Alex",
            "last_name": "Wang",
            "avatar_url": "https://ui-avatars.com/api/?name=Alex+Wang&background=4299e1&color=ffffff",
            "date_of_birth": "2008-05-15",
            "grade_level": 8,
            "school_id": "demo_school_001",
            "language_preference": "zh"
        },
        "created_at": "2024-01-01T08:00:00",
        "updated_at": "2024-01-01T08:00:00"
    }

@app.get("/learning/progress/{user_id}")
async def get_learning_progress(user_id: str):
    """获取学习进展数据"""
    try:
        logger.info(f"📊 获取用户 {user_id} 的学习进展数据")
        progress_data = generator.generate_progress_data(user_id)
        return progress_data
    except Exception as e:
        logger.error(f"❌ 获取学习进展失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取学习进展失败: {e}")

@app.get("/learning/knowledge-map/{user_id}")
async def get_knowledge_map(user_id: str):
    """获取知识图谱数据"""
    try:
        logger.info(f"🕸️ 获取用户 {user_id} 的知识图谱数据")
        knowledge_data = generator.generate_knowledge_map(user_id)
        return knowledge_data
    except Exception as e:
        logger.error(f"❌ 获取知识图谱失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取知识图谱失败: {e}")

@app.post("/api/v1/agents/chat")
async def chat_with_ai(request: ChatRequest) -> ChatResponse:
    """AI聊天接口 - 使用混合AI导师"""
    try:
        if not hybrid_tutor:
            # 如果混合AI导师不可用，返回错误
            raise HTTPException(
                status_code=503, 
                detail="AI导师服务暂时不可用，请检查API配置"
            )
        
        # 构建导师上下文
        tutoring_context = TutoringContext(
            user_id=request.session_id or "anonymous",
            subject=request.context.get('subject', '数学') if request.context else '数学',
            current_topic=request.context.get('topic', '基础概念') if request.context else '基础概念',
            learning_level=0.6,  # 默认中等水平
            emotional_state="neutral",
            session_history=[],  # 可以从存储中加载历史
            knowledge_gaps=[],
            preferred_learning_style="visual"
        )
        
        # 调用混合AI导师
        tutor_response = await hybrid_tutor.generate_response(request.message, tutoring_context)
        
        return ChatResponse(
            content=tutor_response.get('content', '抱歉，我现在无法回答您的问题。'),
            message_id=f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            provider="hybrid-ai-tutor",
            tokens_used=len(request.message.split()),
            response_time=0.5
        )
        
    except Exception as e:
        logger.error(f"❌ AI聊天失败: {e}")
        raise HTTPException(status_code=500, detail=f"AI聊天失败: {e}")

@app.post("/api/v1/agents/chat-stream")
async def chat_with_ai_stream(request: ChatRequest):
    """AI聊天流式响应接口 - 提高用户感知响应速度"""
    
    async def generate_stream_response():
        try:
            if not hybrid_tutor:
                yield f"data: {json.dumps({'error': 'AI导师服务暂时不可用'})}\n\n"
                return
            
            # 立即发送思考状态，提升用户感知速度
            yield f"data: {json.dumps({'type': 'thinking', 'content': '正在思考您的问题...'})}\n\n"
            await asyncio.sleep(0.1)  # 小延迟让前端有时间处理
            
            # 构建导师上下文（与普通接口相同）
            tutoring_context = TutoringContext(
                user_id=request.session_id or "anonymous",
                subject=request.context.get('subject', '数学') if request.context else '数学',
                current_topic=request.context.get('topic', '基础概念') if request.context else '基础概念',
                learning_level=0.6,
                emotional_state="neutral",
                session_history=[],
                knowledge_gaps=[],
                preferred_learning_style="visual"
            )
            
            # 发送分析状态
            yield f"data: {json.dumps({'type': 'analyzing', 'content': '正在分析您的学习需求...'})}\n\n"
            await asyncio.sleep(0.1)
            
            # 调用混合AI导师（这是耗时操作）
            logger.info(f"🚀 开始流式AI响应，问题: {request.message[:50]}...")
            tutor_response = await hybrid_tutor.generate_response(request.message, tutoring_context)
            
            # 发送完整响应
            final_response = {
                'type': 'response',
                'content': tutor_response.get('content', '抱歉，我现在无法回答您的问题。'),
                'message_id': f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'provider': "hybrid-ai-tutor",
                'tokens_used': len(request.message.split()),
                'response_time': 0.5
            }
            
            yield f"data: {json.dumps(final_response)}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
            
        except Exception as e:
            logger.error(f"❌ 流式AI聊天失败: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': f'AI聊天失败: {e}'})}\n\n"
    
    return StreamingResponse(
        generate_stream_response(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )

@app.post("/api/v1/agents/extract-concepts")
async def extract_concepts(request: dict):
    """提取学习内容中的关键概念"""
    try:
        logger.info(f"🔍 开始提取概念: {(request.get('message', '') or request.get('conversation', ''))[:100]}...")
        
        # 获取用户消息（兼容多种字段名）
        message = request.get('message', '') or request.get('conversation', '')
        if not message:
            raise HTTPException(status_code=400, detail="消息内容不能为空")
        
        # 使用混合AI导师进行概念提取
        global hybrid_tutor
        if hybrid_tutor is None:
            # 使用环境变量中的API密钥
            import os
            deepseek_key = os.getenv('DEEPSEEK_API_KEY')
            qwen_key = os.getenv('QWEN_API_KEY')
            
            if qwen_key:
                hybrid_tutor = HybridAITutor(LLMProvider.QWEN)
                logger.info("✅ 使用千问API进行概念提取")
            elif deepseek_key:
                hybrid_tutor = HybridAITutor(LLMProvider.DEEPSEEK)
                logger.info("✅ 使用DeepSeek API进行概念提取")
            else:
                logger.warning("⚠️ 未找到API密钥，使用规则匹配方式")
                # 规则匹配提取概念
                import re
                concepts = []
                
                # 数学概念关键词
                math_keywords = ['函数', '方程', '不等式', '几何', '代数', '微积分', '概率', '统计', 
                               '三角函数', '对数', '指数', '极限', '导数', '积分', '向量', '矩阵']
                
                # 物理概念关键词
                physics_keywords = ['力学', '热力学', '电磁学', '光学', '声学', '原子', '分子', 
                                  '能量', '功率', '速度', '加速度', '重力', '摩擦力', '电流', '电压']
                
                # 化学概念关键词
                chemistry_keywords = ['元素', '化合物', '反应', '氧化', '还原', '酸碱', 'pH', 
                                    '催化剂', '平衡', '浓度', '摩尔', '离子', '共价键', '离子键']
                
                all_keywords = math_keywords + physics_keywords + chemistry_keywords
                
                for keyword in all_keywords:
                    if keyword in message:
                        concepts.append({
                            'name': keyword,
                            'type': '核心概念',
                            'confidence': 0.8,
                            'description': f'在学习内容中提到了"{keyword}"概念'
                        })
                
                return {
                    'concepts': concepts[:5],  # 最多返回5个概念
                    'provider': 'rule-based',
                    'tokens_used': 0,
                    'response_time': 0.1
                }
        
        # 构建概念提取的prompt
        concept_prompt = f"""
请分析以下学习内容，提取其中的关键学术概念：

用户消息: {message}

请识别并提取：
1. 核心学科概念
2. 重要定理或公式
3. 关键术语
4. 学习要点

返回格式为JSON：
{{
    "concepts": [
        {{
            "name": "概念名称",
            "type": "概念类型（如：数学定理、物理定律、化学反应等）",
            "confidence": 0.9,
            "description": "概念的简要描述"
        }}
    ]
}}

只返回JSON格式，不要其他解释文字。
"""

        # 调用AI导师进行概念提取
        # 构建导师上下文
        tutoring_context = TutoringContext(
            user_id="concept_extraction",
            subject="数学",
            current_topic="概念提取",
            learning_level=0.6,
            emotional_state="neutral",
            session_history=[],
            knowledge_gaps=[],
            preferred_learning_style="visual"
        )
        response = await hybrid_tutor.generate_response(concept_prompt, tutoring_context)
        
        # 尝试解析AI返回的JSON
        import json
        try:
            # 提取JSON部分
            content = response.get('content', '')
            if '```json' in content:
                json_start = content.find('```json') + 7
                json_end = content.find('```', json_start)
                json_content = content[json_start:json_end].strip()
            elif '{' in content and '}' in content:
                # 直接提取JSON部分
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                json_content = content[json_start:json_end]
            else:
                json_content = content
                
            parsed_response = json.loads(json_content)
            concepts = parsed_response.get('concepts', [])
            
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"⚠️ AI返回格式解析失败: {e}，使用规则匹配")
            # 回退到规则匹配
            concepts = []
            import re
            math_keywords = ['函数', '方程', '不等式', '几何', '代数', '微积分', '概率', '统计']
            physics_keywords = ['力学', '热力学', '电磁学', '光学', '速度', '加速度', '重力']
            chemistry_keywords = ['元素', '化合物', '反应', '氧化', '还原', '酸碱', 'pH']
            
            all_keywords = math_keywords + physics_keywords + chemistry_keywords
            
            for keyword in all_keywords:
                if keyword in message:
                    concepts.append({
                        'name': keyword,
                        'type': '核心概念',
                        'confidence': 0.7,
                        'description': f'在学习内容中识别到"{keyword}"概念'
                    })
        
        logger.info(f"✅ 概念提取成功，找到 {len(concepts)} 个概念")
        
        return {
            'concepts': concepts[:8],  # 最多返回8个概念
            'provider': response.get('provider', 'hybrid'),
            'tokens_used': response.get('tokens_used', 0),
            'response_time': response.get('response_time', 1.0)
        }
        
    except Exception as e:
        logger.error(f"❌ 概念提取失败: {e}")
        raise HTTPException(status_code=500, detail=f"概念提取失败: {e}")

@app.post("/api/v1/agents/text-to-speech")
async def text_to_speech(request: dict):
    """讯飞文本转语音服务"""
    try:
        logger.info(f"🔊 开始讯飞TTS: {request.get('text', '')[:50]}...")
        
        # 获取文本内容
        text = request.get('text', '')
        if not text:
            raise HTTPException(status_code=400, detail="文本内容不能为空")
        
        # 检查文本长度
        if len(text) > 1000:
            raise HTTPException(status_code=400, detail="文本长度不能超过1000字符")
        
        # 获取语音参数 - 默认使用讯飞小露音色
        voice_id = request.get('voice_id', 'x4_yezi')  # 讯飞叶子音色
        
        logger.info(f"🔊 TTS请求参数: voice_id={voice_id}")
        
        # 导入讯飞超拟人合成服务
        try:
            from xunfei_tts_service import tts_service
            result = await tts_service.synthesize_text(text, voice_id)
            
            logger.info(f"✅ 讯飞超拟人TTS转换成功: {result.get('provider', 'unknown')}")
            
            return {
                **result,
                'voice_id': voice_id,
                'text_length': len(text)
            }
            
        except ImportError as e:
            logger.error(f"❌ 讯飞超拟人TTS服务导入失败: {e}")
            raise HTTPException(status_code=500, detail="讯飞超拟人TTS服务不可用")
        
    except Exception as e:
        logger.error(f"❌ 讯飞TTS失败: {e}")
        raise HTTPException(status_code=500, detail=f"讯飞TTS失败: {e}")

@app.post("/api/v1/agents/speech-to-text")
async def speech_to_text(audio: UploadFile = File(...)):
    """讯飞语音转文本服务"""
    try:
        logger.info(f"🎤 开始语音转文本，文件: {audio.filename}, 大小: {audio.size} bytes")
        
        # 读取音频数据
        audio_content = await audio.read()
        logger.info(f"🔊 音频数据读取完成，大小: {len(audio_content)} bytes")
        
        # 导入讯飞标准语音听写服务
        try:
            from xunfei_iat_service import iat_service
            
            # 调用讯飞标准语音听写服务
            result = await iat_service.recognize_audio(audio_content, language="cn")
            
            # 详细检查识别结果
            success = result.get('success', False)
            text_result = result.get('text', '').strip()
            provider = result.get('provider', 'unknown')
            
            logger.info(f"✅ 讯飞标准语音听写API调用结果: success={success}, provider={provider}")
            
            if success and text_result:
                logger.info(f"📝 成功识别到文本: '{text_result}'")
                return {
                    **result,
                    "audio_size": len(audio_content),
                    "audio_format": "webm" if audio_content.startswith(b'\x1a\x45\xdf\xa3') else "wav" if audio_content.startswith(b'RIFF') else "unknown",
                    "processing_time": 0.8
                }
            elif success and not text_result:
                logger.warning(f"⚠️ API连接成功但未识别到文本内容")
                logger.info(f"💡 建议：请确保录音时说话清晰，或检查音频格式是否正确")
                return {
                    "success": False,
                    "text": "",
                    "error": "语音识别连接成功，但未检测到有效的语音内容。请说话更清晰一些，或重新录制。",
                    "provider": provider,
                    "audio_size": len(audio_content),
                    "audio_format": "webm" if audio_content.startswith(b'\x1a\x45\xdf\xa3') else "wav" if audio_content.startswith(b'RIFF') else "unknown"
                }
            else:
                logger.error(f"❌ 语音识别失败: {result.get('error', '未知错误')}")
                return result
            
        except ImportError as e:
            logger.error(f"❌ 讯飞多语言识别服务导入失败: {e}")
            raise HTTPException(status_code=500, detail="讯飞多语言识别服务不可用")
        
    except Exception as e:
        logger.error(f"❌ 语音转文本失败: {e}")
        raise HTTPException(status_code=500, detail=f"语音转文本失败: {e}")

@app.get("/demo")
async def demo_page():
    """演示页面"""
    return HTMLResponse(content=f"""
<!DOCTYPE html>
<html>
<head>
    <title>学习进展分析演示</title>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ background: white; padding: 30px; border-radius: 15px; max-width: 800px; margin: 0 auto; }}
        h1 {{ color: #2d3748; text-align: center; }}
        .api-section {{ margin: 20px 0; padding: 20px; border: 1px solid #e2e8f0; border-radius: 10px; }}
        .api-title {{ font-weight: bold; color: #4a5568; }}
        .api-url {{ background: #f7fafc; padding: 10px; border-radius: 5px; font-family: monospace; }}
        button {{ padding: 10px 20px; background: #4299e1; color: white; border: none; border-radius: 5px; cursor: pointer; }}
        button:hover {{ background: #3182ce; }}
        .result {{ background: #f0f0f0; padding: 15px; margin-top: 10px; border-radius: 5px; max-height: 300px; overflow-y: auto; }}
        pre {{ white-space: pre-wrap; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 学习进展分析系统演示</h1>
        
        <div class="api-section">
            <div class="api-title">📊 学习进展API</div>
            <div class="api-url">GET /learning/progress/demo_student</div>
            <button onclick="testProgress()">测试学习进展API</button>
            <div id="progressResult" class="result" style="display: none;"></div>
        </div>
        
        <div class="api-section">
            <div class="api-title">🕸️ 知识图谱API</div>
            <div class="api-url">GET /learning/knowledge-map/demo_student</div>
            <button onclick="testKnowledgeMap()">测试知识图谱API</button>
            <div id="knowledgeResult" class="result" style="display: none;"></div>
        </div>
        
        <div class="api-section">
            <div class="api-title">🔗 前端集成</div>
            <p>将以下环境变量设置到前端项目：</p>
            <div class="api-url">VITE_API_BASE_URL=http://localhost:8010</div>
            <p>然后启动前端项目并访问学习进展页面查看完整可视化效果。</p>
        </div>
    </div>

    <script>
        async function testProgress() {{
            const resultDiv = document.getElementById('progressResult');
            try {{
                const response = await fetch('/learning/progress/demo_student');
                const data = await response.json();
                resultDiv.style.display = 'block';
                resultDiv.innerHTML = '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
            }} catch (error) {{
                resultDiv.style.display = 'block';
                resultDiv.innerHTML = '<pre style="color: red;">错误: ' + error.message + '</pre>';
            }}
        }}
        
        async function testKnowledgeMap() {{
            const resultDiv = document.getElementById('knowledgeResult');
            try {{
                const response = await fetch('/learning/knowledge-map/demo_student');
                const data = await response.json();
                resultDiv.style.display = 'block';
                resultDiv.innerHTML = '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
            }} catch (error) {{
                resultDiv.style.display = 'block';
                resultDiv.innerHTML = '<pre style="color: red;">错误: ' + error.message + '</pre>';
            }}
        }}
    </script>
</body>
</html>
    """)

if __name__ == "__main__":
    logger.info("🚀 启动学习进展分析服务器")
    logger.info("🌐 服务地址: http://localhost:8010")
    logger.info("🧪 演示页面: http://localhost:8010/demo")
    logger.info("📊 API端点:")
    logger.info("   - POST /auth/login (用户登录)")
    logger.info("   - POST /auth/register (用户注册)")
    logger.info("   - GET /auth/me (获取用户信息)")
    logger.info("   - GET /learning/progress/{user_id} (学习进展)")
    logger.info("   - GET /learning/knowledge-map/{user_id} (知识图谱)")
    logger.info("")
    logger.info("🔧 前端集成:")
    logger.info("   设置 VITE_API_BASE_URL=http://localhost:8010")
    logger.info("   然后访问前端项目: http://localhost:5173")
    logger.info("")
    logger.info("✅ 认证功能已启用 - 支持模拟登录和注册")
    
    uvicorn.run(app, host="0.0.0.0", port=8010)