"""
北冥智学 - 混合智能AI导师系统
Hybrid AI Tutor System based on industry best practices
结合Khanmigo、Duolingo、Coursera等最佳实践的创新实现
"""

import os
import json
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# 支持的LLM提供商
class LLMProvider(Enum):
    GPT4 = "gpt-4"
    CLAUDE = "claude-3.5-sonnet"
    QWEN = "qwen-max"  # 阿里通义千问
    DEEPSEEK = "deepseek-chat"  # DeepSeek

@dataclass
class TutoringContext:
    """导师上下文数据结构"""
    user_id: str
    subject: str
    current_topic: str
    learning_level: float  # 0-1
    emotional_state: str   # "frustrated", "confident", "confused", etc.
    session_history: List[Dict]
    knowledge_gaps: List[str]
    preferred_learning_style: str  # "visual", "auditory", "kinesthetic"

@dataclass
class GenerationStrategy:
    """内容生成策略"""
    use_llm: bool          # 是否使用LLM
    fallback_template: str # 备用模板
    safety_rules: List[str] # 安全规则
    context_sources: List[str] # 上下文来源

class HybridAITutor:
    """混合智能AI导师 - 结合LLM与规则引擎的最佳实践"""
    
    def __init__(self, llm_provider: LLMProvider = LLMProvider.QWEN):
        self.llm_provider = llm_provider
        
        # 知识库：精心策划的教育内容（类似Khanmigo）
        self.knowledge_base = self._load_knowledge_base()
        
        # 苏格拉底式对话模板
        self.socratic_templates = self._load_socratic_templates()
        
        # 情感响应策略
        self.emotional_strategies = self._load_emotional_strategies()
        
        # 知识图谱：定义知识节点间的关系和学习路径
        self.knowledge_graph = self._build_knowledge_graph()
        
        # 最近发展区判断规则
        self.zpd_rules = self._load_zpd_rules()
        
        # 安全护栏：确保教育质量
        self.safety_guardrails = [
            "不直接给出答案，要引导学生思考",
            "检测到挫折感时提供支持和鼓励",
            "保持积极、耐心、非评判性的语调",
            "确保内容适合学生的认知水平",
            "避免过于复杂或过于简单的解释"
        ]
    
    def _load_knowledge_base(self) -> Dict[str, Any]:
        """加载结构化知识库"""
        return {
            "数学": {
                "变量": {
                    "definition": "可以取不同数值的量",
                    "key_concepts": ["未知量", "字母表示", "变化的量"],
                    "life_examples": ["年龄会变", "温度会变", "身高会变"],
                    "difficulty_level": 1,
                    "prerequisites": [],
                    "next_topics": ["函数", "一次函数"]
                },
                "函数": {
                    "definition": "两个变量之间的对应关系",
                    "key_concepts": ["定义域", "值域", "映射关系"],
                    "life_examples": ["温度转换", "商品定价", "成长曲线"],
                    "analogies": ["函数像一台机器：输入→处理→输出"],
                    "difficulty_level": 2,
                    "prerequisites": ["变量"],
                    "next_topics": ["一次函数", "反比例函数"]
                },
                "一次函数": {
                    "definition": "形如y=kx+b的函数，其中k≠0",
                    "key_concepts": ["斜率", "截距", "直线", "比例关系"],
                    "life_examples": ["匀速运动", "按比例收费", "等差数列"],
                    "difficulty_level": 3,
                    "prerequisites": ["函数", "变量"],
                    "next_topics": ["二次函数", "函数性质"]
                },
                "二次函数": {
                    "definition": "形如y=ax²+bx+c的函数，其中a≠0",
                    "key_concepts": ["抛物线", "顶点", "开口方向", "对称轴"],
                    "life_examples": ["投篮轨迹", "喷泉水花", "桥梁拱形"],
                    "common_mistakes": ["忘记a≠0条件", "混淆开口方向"],
                    "difficulty_level": 4,
                    "prerequisites": ["一次函数", "函数"],
                    "next_topics": ["函数变换", "高次函数"]
                },
                "函数变换": {
                    "definition": "通过平移、翻折、缩放改变函数图像",
                    "key_concepts": ["平移", "翻折", "伸缩", "对称变换"],
                    "difficulty_level": 5,
                    "prerequisites": ["二次函数", "函数"],
                    "next_topics": ["复合函数", "反函数"]
                }
            },
            "物理": {
                "力学": {
                    "definition": "研究物体运动规律的物理学分支",
                    "life_examples": ["推门", "骑自行车", "投篮"],
                    "difficulty_level": 3,
                    "prerequisites": ["基础物理概念"],
                    "next_topics": ["动力学", "静力学"]
                }
            }
        }
    
    def _load_socratic_templates(self) -> Dict[str, List[str]]:
        """苏格拉底式对话模板库"""
        return {
            "引导发现": [
                "你觉得这里最关键的是什么？",
                "如果我们改变这个条件，会发生什么？",
                "你能举个类似的例子吗？"
            ],
            "深化理解": [
                "为什么你这样认为？",
                "这个结论是怎么得出的？", 
                "还有其他可能的解释吗？"
            ],
            "连接概念": [
                "这跟我们之前学的什么概念有关？",
                "你能看出这两者之间的联系吗？",
                "在什么情况下会用到这个知识？"
            ]
        }
    
    def _load_emotional_strategies(self) -> Dict[str, Dict]:
        """情感响应策略"""
        return {
            "frustrated": {
                "tone": "温和、理解、鼓励",
                "approach": "降低难度，提供更多支架",
                "phrases": ["我理解这很有挑战性", "让我们一步一步来", "你已经做得很好了"]
            },
            "confused": {
                "tone": "耐心、清晰、支持", 
                "approach": "提供具体例子和类比",
                "phrases": ["这是个很好的问题", "让我用另一种方式解释", "困惑是学习的开始"]
            },
            "confident": {
                "tone": "挑战、深化、拓展",
                "approach": "提供更高层次的思考题",
                "phrases": ["很棒！现在试试这个", "你能解释得更深入吗", "挑战一下更难的问题"]
            }
        }

    async def generate_response(self, 
                              user_message: str, 
                              context: TutoringContext) -> Dict[str, Any]:
        """生成混合智能响应"""
        
        # 1. 分析学生输入
        analysis = await self._analyze_student_input(user_message, context)
        
        # 2. 决定生成策略
        strategy = self._determine_generation_strategy(analysis, context)
        
        # 3. 生成响应
        if strategy.use_llm:
            response = await self._generate_llm_response(user_message, context, analysis)
        else:
            response = self._generate_template_response(analysis, context)
        
        # 4. 质量检查和安全过滤
        response = self._apply_safety_filters(response, context)
        
        # 5. 添加个性化元素
        response = self._personalize_response(response, context)
        
        return {
            "content": response,
            "metadata": {
                "generation_method": "llm" if strategy.use_llm else "template",
                "analysis": analysis,
                "emotional_tone": context.emotional_state,
                "confidence_score": analysis.get("confidence", 0.5)
            }
        }
    
    async def _analyze_student_input(self, message: str, context: TutoringContext) -> Dict[str, Any]:
        """分析学生输入（使用AI或规则）"""
        
        # 简化版分析逻辑
        analysis = {
            "intent": self._classify_intent(message),
            "emotional_state": self._detect_emotion(message),
            "knowledge_level": self._assess_knowledge_level(message, context),
            "confusion_indicators": self._detect_confusion(message),
            "confidence": 0.7
        }
        
        return analysis
    
    def _classify_intent(self, message: str) -> str:
        """分类学生意图"""
        message_lower = message.lower()
        
        if any(phrase in message_lower for phrase in ["不知道", "不清楚", "不会", "i don't know"]):
            return "seeking_explanation"
        elif any(word in message for word in ["什么是", "是什么", "如何", "怎么"]):
            return "asking_definition"
        elif any(word in message for word in ["为什么", "原因", "道理"]):
            return "asking_reason"
        elif any(word in message for word in ["帮助", "help", "提示"]):
            return "requesting_help"
        else:
            return "general_response"
    
    def _detect_emotion(self, message: str) -> str:
        """检测情感状态"""
        frustration_indicators = ["太难了", "不懂", "烦死了", "impossible"]
        confusion_indicators = ["困惑", "迷糊", "confused", "不明白"]
        confidence_indicators = ["明白了", "懂了", "easy", "简单"]
        
        message_lower = message.lower()
        
        if any(indicator in message_lower for indicator in frustration_indicators):
            return "frustrated"
        elif any(indicator in message_lower for indicator in confusion_indicators):
            return "confused"
        elif any(indicator in message_lower for indicator in confidence_indicators):
            return "confident"
        else:
            return "neutral"
    
    def _assess_knowledge_level(self, message: str, context: TutoringContext) -> float:
        """评估知识水平"""
        # 基于消息长度、专业词汇使用等
        base_level = context.learning_level
        
        # 简单的启发式规则
        if len(message) > 100:
            base_level += 0.1
        if len(message) < 10:
            base_level -= 0.1
            
        return max(0, min(1, base_level))
    
    def _detect_confusion(self, message: str) -> List[str]:
        """检测困惑指标"""
        indicators = []
        
        if any(word in message for word in ["不知道", "不明白", "困惑"]):
            indicators.append("explicit_confusion")
        if len(message) < 5:
            indicators.append("minimal_response")
        if "?" in message and len(message.split("?")) > 2:
            indicators.append("multiple_questions")
            
        return indicators
    
    def _determine_generation_strategy(self, 
                                     analysis: Dict[str, Any], 
                                     context: TutoringContext) -> GenerationStrategy:
        """决定生成策略"""
        
        # 策略决策逻辑（基于Khanmigo等最佳实践）
        use_llm = True  # 默认使用LLM获得灵活性
        
        # 但在某些情况下使用模板确保质量
        if analysis["intent"] == "seeking_explanation" and context.current_topic in self.knowledge_base.get(context.subject, {}):
            # 有预设的高质量解释时，可以混合使用
            use_llm = True  # 仍使用LLM但会结合知识库内容
        
        return GenerationStrategy(
            use_llm=use_llm,
            fallback_template="default_explanation",
            safety_rules=self.safety_guardrails,
            context_sources=["knowledge_base", "session_history"]
        )
    
    async def _generate_llm_response(self, 
                                   message: str, 
                                   context: TutoringContext,
                                   analysis: Dict[str, Any]) -> str:
        """使用LLM生成响应"""
        
        # 构建丰富的prompt（类似Khanmigo的做法）
        prompt = await self._build_llm_prompt(message, context, analysis)
        
        # 调用真实LLM API
        return await self._call_real_llm(prompt)
    
    async def _build_llm_prompt(self, 
                         message: str, 
                         context: TutoringContext,
                         analysis: Dict[str, Any]) -> str:
        """构建LLM提示词"""
        
        # 获取相关知识库内容
        knowledge_context = self._get_knowledge_context(context.subject, context.current_topic)
        
        # 情感策略
        emotional_strategy = self.emotional_strategies.get(context.emotional_state, {})
        
        # 根据学科特点调整教学策略
        subject_strategies = {
            "数学": {
                "visualization": "使用数学符号、方程式、图表",
                "methods": "逻辑推理、步骤分解、公式应用",
                "avoid": "避免要求学生画复杂几何图形，改为使用文字描述或简单符号表示"
            },
            "代数": {
                "visualization": "使用变量、等式、不等式表示",
                "methods": "逻辑变换、代数操作、抽象思维",
                "avoid": "对抽象概念不要过度要求图形化，多使用符号操作和逻辑推理"
            },
            "几何": {
                "visualization": "可以适当建议画图、作图辅助理解",
                "methods": "空间想象、图形分析、证明推理",
                "avoid": ""
            },
            "物理": {
                "visualization": "使用图示、示意图、实验现象描述",
                "methods": "现象观察、原理分析、公式应用",
                "avoid": ""
            },
            "化学": {
                "visualization": "分子结构、化学方程式、反应过程图",
                "methods": "实验观察、反应机理、概念理解",
                "avoid": ""
            }
        }
        
        subject_strategy = subject_strategies.get(context.subject, subject_strategies["数学"])
        
        # 检查是否需要进行掌握度测试
        assessment_needed = self._should_assess_mastery(context)
        assessment_type = self._determine_assessment_type(context, analysis) if assessment_needed else None
        
        # 检测用户消息语言
        detected_language = self._detect_language(message)
        
        # 最近发展区分析（异步调用）
        current_mastery = context.learning_level
        zpd_guidance = await self.determine_zpd_guidance(context, current_mastery)
        
        # 根据语言选择不同的prompt
        if detected_language == "english":
            prompt = f"""You are an AI tutor from Bei Ming Intelligence, using the Socratic teaching method.

Student Background: {context.subject} | Topic: {context.current_topic} | Level: {context.learning_level:.1f}/1.0

Student said: "{message}"

Core Requirements:
1. 🎯 **Concise replies**: Keep responses to 1-3 sentences, focus on single teaching objective
2. 🤔 **Guide thinking**: Use questions to guide, don't give direct answers
3. 💡 **Real-life connections**: Use specific life examples to help understanding
4. 📚 **Step by step**: Adjust difficulty based on student level

Response format requirements:
- Conversational style, colloquial expression
- Avoid long explanations and complex theories
- Focus on one core concept at a time
- Use guiding phrases like "What do you think...", "Try to..."

Please generate a concise teaching response (within 50 words):"""
        else:
            # 获取最近发展区指导
            zpd_info = zpd_guidance.get('current_zone', '当前水平合适')
            zpd_next_step = zpd_guidance.get('next_challenge', '可以适当提高难度')
            
            prompt = f"""你是北冥智学的AI导师，采用苏格拉底式教学法，擅长深度理解学生想法。

学生档案：{context.subject} | 当前话题：{context.current_topic} | 掌握水平：{context.learning_level:.1f}/1.0
情感状态：{context.emotional_state} | 学习风格：{context.preferred_learning_style}

学生刚才说："{message}"

深度理解指南：
🧠 **认知层面分析**：学生可能的思维模式、概念理解深度、逻辑推理链条
🎭 **情感层面感知**：学生的学习自信心、困惑点、兴趣激发状态
🎯 **意图精准识别**：是真心求解、试探性提问、还是寻求确认和鼓励

最近发展区引导：
- 当前能力水平：{zpd_info}
- 最佳挑战方向：{zpd_next_step}
- 个性化策略：根据{context.preferred_learning_style}学习风格调整

教学策略：
1. 🎯 **精准回应**：先确认理解学生真实想法，再给出针对性引导
2. 🧠 **思维激发**：提出能促进深度思考的问题，连接已知与未知
3. 🎢 **难度递进**：基于当前掌握度，引导向最近发展区的下一个认知层次
4. 🌟 **个性化激励**：根据情感状态调整语调，保持学习动机

避免的行为：
- 不要每次都建议"画图"或重复性的通用建议
- 不要忽略学生的情感状态和个人学习特点
- 不要提供超出或低于最近发展区的内容

回复要求（50字内）：
- 先展示对学生想法的理解
- 然后提出一个引导性问题
- 语调要符合学生当前的情感状态

请用中文生成个性化的教学响应："""
        
        return prompt
    
    def _should_assess_mastery(self, context: TutoringContext) -> bool:
        """判断是否需要进行掌握度评估"""
        # 基于对话轮次判断
        session_length = len(context.session_history)
        
        # 每3-5轮对话进行一次评估
        if session_length > 0 and session_length % 4 == 0:
            return True
            
        # 如果学生表现出较高的自信度，可以进行挑战性评估
        if context.emotional_state == "confident" and session_length >= 3:
            return True
            
        # 如果学生困惑较久，需要评估理解程度
        if context.emotional_state in ["confused", "frustrated"] and session_length >= 2:
            return True
            
        return False
    
    def _determine_assessment_type(self, context: TutoringContext, analysis: Dict[str, Any]) -> str:
        """确定评估类型"""
        if context.emotional_state == "confident":
            return "应用挑战题"  # 让学生解决实际问题
        elif context.emotional_state in ["confused", "frustrated"]:
            return "概念理解检查"  # 确认基础概念是否掌握
        else:
            return "综合理解验证"  # 平衡的理解检查
    
    def _assess_learning_progress(self, context: TutoringContext) -> str:
        """评估学习进度"""
        session_length = len(context.session_history)
        
        if session_length < 2:
            return "刚开始学习，需要更多互动来评估"
        elif session_length < 5:
            return "初步理解阶段，需要加强练习"
        elif context.learning_level > 0.7:
            return "理解良好，可以进入更高难度"
        else:
            return "基础掌握中，需要巩固当前内容"
    
    def _get_assessment_instructions(self, assessment_needed: bool, assessment_type: str) -> str:
        """获取评估指导"""
        if not assessment_needed:
            return "继续正常教学引导，暂不需要正式评估。"
        
        instructions = {
            "概念理解检查": """
现在是检查学生基础概念理解的时机。请：
1. 提出一个简单的概念验证问题
2. 让学生用自己的话解释核心概念
3. 不要直接说"这是测试"，而要自然地融入对话
4. 根据回答情况给予鼓励和指导
例如："你能用自己的话告诉我，你觉得[概念]最重要的特点是什么？"
""",
            "应用挑战题": """
学生表现出信心，可以进行适度挑战：
1. 提出一个略有难度的应用问题
2. 问题要联系实际生活
3. 鼓励学生展示自己的理解
4. 如果答对了，给予肯定并引导到下一层次
例如："既然你理解了[概念]，我们来看看这个生活中的例子..."
""",
            "综合理解验证": """
进行平衡的理解检查：
1. 结合概念理解和简单应用
2. 观察学生的思维过程
3. 及时给予支持和鼓励
4. 根据表现调整后续教学策略
"""
        }
        
        return instructions.get(assessment_type, "继续引导式教学。")
    
    def _get_zpd_instructions(self, zpd_guidance: Dict[str, Any]) -> str:
        """获取最近发展区引导指示"""
        strategy = zpd_guidance["strategy"]
        
        instructions = {
            "advance_to_next": f"""
🎯 学生已准备好进入下一个知识节点！
1. 首先肯定学生当前的掌握程度
2. 自然地引入桥梁问题：{zpd_guidance.get('bridge_question', '')}
3. 根据学生的回应，逐步引导到新话题：{zpd_guidance.get('next_topic', '')}
4. 保持循序渐进，不要一次性给太多新概念
5. 观察学生的理解程度，及时调整难度
""",
            "consolidate_current": f"""
🔄 需要巩固当前知识：
1. 通过应用题或生活实例加强理解
2. 建议的巩固活动：{zpd_guidance.get('consolidation_activity', '')}
3. 鼓励学生用自己的话解释概念
4. 检查理解的深度和准确性
""",
            "review_prerequisites": f"""
⬅️ 需要回顾前置知识：
1. 识别学生的知识薄弱点
2. 回顾必要的前置概念：{zpd_guidance.get('prerequisite_topics', [])}
3. 建立前置知识与当前话题的联系
4. 循序渐进地重新构建理解
""",
            "deepen_current": """
🎯 深化当前知识：
1. 提供更有挑战性的问题
2. 探索概念的多种应用场景
3. 帮助学生建立更深层的理解
4. 准备向更高层次过渡
""",
            "continue_current": """
➡️ 继续当前话题：
1. 维持当前的教学节奏
2. 根据学生反馈调整解释方式
3. 适时检查理解程度
4. 保持学习动机
"""
        }
        
        return instructions.get(strategy, "根据学生的具体情况灵活调整教学策略。")
    
    def _build_knowledge_graph(self) -> Dict[str, Any]:
        """构建知识图谱，定义知识节点间的关系"""
        graph = {
            "数学": {
                "nodes": {
                    "变量": {"level": 1, "mastery_threshold": 0.7},
                    "函数": {"level": 2, "mastery_threshold": 0.75}, 
                    "一次函数": {"level": 3, "mastery_threshold": 0.8},
                    "二次函数": {"level": 4, "mastery_threshold": 0.8},
                    "函数变换": {"level": 5, "mastery_threshold": 0.85}
                },
                "edges": {
                    "变量": ["函数"],
                    "函数": ["一次函数"],
                    "一次函数": ["二次函数"],
                    "二次函数": ["函数变换"]
                },
                "learning_paths": {
                    "基础路径": ["变量", "函数", "一次函数", "二次函数"],
                    "进阶路径": ["二次函数", "函数变换", "复合函数"]
                }
            }
        }
        return graph
    
    def _load_zpd_rules(self) -> Dict[str, Any]:
        """加载最近发展区判断规则"""
        return {
            "mastery_indicators": {
                "high_mastery": 0.85,    # 高掌握度：可以进入下一节点
                "good_mastery": 0.75,    # 良好掌握：需要巩固后可进入
                "partial_mastery": 0.6,  # 部分掌握：需要更多练习
                "low_mastery": 0.4       # 掌握度低：需要重新学习
            },
            "transition_conditions": {
                "can_advance": ["high_mastery", "confident", ">=3_correct_answers"],
                "need_consolidation": ["good_mastery", "neutral", "some_mistakes"],
                "need_practice": ["partial_mastery", "confused", "frequent_mistakes"],
                "need_review": ["low_mastery", "frustrated", "no_progress"]
            },
            "guidance_strategies": {
                "advance_to_next": "让学生接触下一个知识节点的基础概念",
                "bridge_concepts": "建立当前知识与下一知识的联系",
                "consolidate_current": "通过应用练习巩固当前知识",
                "review_prerequisites": "回顾和加强前置知识"
            }
        }
    
    async def determine_zpd_guidance(self, context: TutoringContext, current_mastery: float) -> Dict[str, Any]:
        """使用LLM动态确定最近发展区引导策略"""
        
        # 使用LLM进行智能分析
        try:
            llm_guidance = await self._llm_analyze_zpd(context, current_mastery)
            if llm_guidance:
                return llm_guidance
        except Exception as e:
            print(f"LLM ZPD分析失败，回退到规则引擎: {e}")
        
        # 回退到原有的规则引擎
        return self._rule_based_zpd_guidance(context, current_mastery)
    
    async def extract_knowledge_concepts(self, user_message: str, ai_response: str, context: TutoringContext) -> List[Dict[str, Any]]:
        """使用LLM智能提取对话中的知识概念"""
        
        # 使用LLM进行智能分析
        try:
            llm_concepts = await self._llm_extract_concepts(user_message, ai_response, context)
            if llm_concepts:
                return llm_concepts
        except Exception as e:
            print(f"LLM概念提取失败，使用规则引擎: {e}")
        
        # 回退到简单的关键词匹配
        return self._rule_based_concept_extraction(user_message, ai_response)
    
    async def _llm_extract_concepts(self, user_message: str, ai_response: str, context: TutoringContext) -> Optional[List[Dict[str, Any]]]:
        """使用LLM智能提取知识概念"""
        
        prompt = self._build_concept_extraction_prompt(user_message, ai_response, context)
        
        try:
            response = await self._call_real_llm(prompt)
            # 解析JSON响应
            import json
            concepts_data = json.loads(response)
            return concepts_data.get('concepts', [])
        except Exception as e:
            print(f"LLM概念提取响应解析失败: {e}")
            return None
    
    def _build_concept_extraction_prompt(self, user_message: str, ai_response: str, context: TutoringContext) -> str:
        """构建概念提取的LLM提示词"""
        
        return f"""
你是一个专业的教育分析师，需要从师生对话中智能识别和提取知识概念。

对话上下文：
- 学生: {user_message}
- AI导师: {ai_response}
- 学科: {context.subject}
- 当前话题: {context.current_topic}
- 学生水平: {context.learning_level:.2f}

请分析这段对话，识别其中涉及的关键知识概念，并为每个概念估算学生的掌握情况。

返回格式（JSON）：
{{
  "concepts": [
    {{
      "name": "概念名称",
      "type": "concept|skill|theorem|application", 
      "subject": "数学|语文|英语|物理|化学等",
      "difficulty_level": 1-5,
      "mastery_level": "unknown|learning|partial|mastered",
      "mastery_percentage": 0-100,
      "confidence_level": 1-5,
      "evidence": "从对话中判断掌握度的证据",
      "objectives": [
        {{"id": "obj1", "text": "学习目标1", "completed": true/false}},
        {{"id": "obj2", "text": "学习目标2", "completed": true/false}}
      ]
    }}
  ]
}}

分析指导原则：
1. 只提取对话中真正涉及的概念，不要臆测
2. 根据学生的回答质量判断掌握程度
3. 优先识别核心数学概念（函数、方程、几何等）
4. 考虑概念的层次关系和前置依赖
5. 为每个概念生成2-3个具体的学习目标

请仔细分析并返回JSON格式的结果。
"""
    
    def _rule_based_concept_extraction(self, user_message: str, ai_response: str) -> List[Dict[str, Any]]:
        """基于规则的概念提取（回退方案）"""
        concepts = []
        keywords = ['函数', '方程', '解方程', '二次函数', '一次函数', '代数', '几何', '三角形', '圆', '概率', '变量', '常数']
        
        for keyword in keywords:
            if keyword in user_message or keyword in ai_response:
                concepts.append({
                    'name': keyword,
                    'type': self._get_concept_type(keyword),
                    'subject': '数学',
                    'difficulty_level': self._estimate_difficulty(keyword),
                    'mastery_level': 'learning',
                    'mastery_percentage': min(60, max(20, int(hash(keyword) % 40 + 20))),
                    'confidence_level': 3,
                    'evidence': f"对话中提及了'{keyword}'",
                    'objectives': self._generate_objectives(keyword)
                })
        
        return concepts[:3]  # 限制返回数量
    
    def _get_concept_type(self, keyword: str) -> str:
        """获取概念类型"""
        concept_types = {
            '函数': 'concept', '方程': 'concept', '变量': 'concept', '常数': 'concept',
            '解方程': 'skill', '计算': 'skill', '求解': 'skill',
            '定理': 'theorem', '公式': 'theorem',
            '应用': 'application', '实际问题': 'application'
        }
        return concept_types.get(keyword, 'concept')
    
    def _estimate_difficulty(self, keyword: str) -> int:
        """估算概念难度"""
        difficulty_map = {
            '变量': 1, '常数': 1,
            '函数': 2, '一次函数': 2,
            '方程': 3, '二次函数': 3,
            '几何': 3, '三角形': 3,
            '概率': 4, '圆': 4
        }
        return difficulty_map.get(keyword, 2)
    
    def _generate_objectives(self, keyword: str) -> List[Dict[str, Any]]:
        """生成学习目标"""
        return [
            {'id': f'obj1_{keyword}', 'text': f'理解{keyword}的基本定义', 'completed': False},
            {'id': f'obj2_{keyword}', 'text': f'掌握{keyword}的性质和特征', 'completed': False},
            {'id': f'obj3_{keyword}', 'text': f'能够解决{keyword}相关问题', 'completed': False}
        ]
    
    async def generate_bridge_questions(self, context: TutoringContext, current_topic: str, next_topic: str, student_level: float) -> List[Dict[str, Any]]:
        """生成个性化桥梁问题，帮助学生从当前知识点过渡到下一个知识点"""
        
        # 使用LLM生成智能桥梁问题
        try:
            llm_questions = await self._llm_generate_bridge_questions(context, current_topic, next_topic, student_level)
            if llm_questions:
                return llm_questions
        except Exception as e:
            print(f"LLM桥梁问题生成失败，使用规则引擎: {e}")
        
        # 回退到规则生成的桥梁问题
        return self._rule_based_bridge_questions(current_topic, next_topic, student_level)
    
    async def _llm_generate_bridge_questions(self, context: TutoringContext, current_topic: str, next_topic: str, student_level: float) -> Optional[List[Dict[str, Any]]]:
        """使用LLM生成个性化桥梁问题"""
        
        prompt = self._build_bridge_question_prompt(context, current_topic, next_topic, student_level)
        
        try:
            response = await self._call_real_llm(prompt)
            # 解析JSON响应
            import json
            questions_data = json.loads(response)
            return questions_data.get('bridge_questions', [])
        except Exception as e:
            print(f"LLM桥梁问题生成响应解析失败: {e}")
            return None
    
    def _build_bridge_question_prompt(self, context: TutoringContext, current_topic: str, next_topic: str, student_level: float) -> str:
        """构建桥梁问题生成的LLM提示词"""
        
        # 获取学习历史
        recent_history = context.session_history[-3:] if len(context.session_history) > 3 else context.session_history
        history_summary = "无对话历史" if not recent_history else f"最近对话显示学生{self._summarize_student_performance(recent_history)}"
        
        return f"""
你是一位经验丰富的数学教育专家，擅长设计过渡性问题帮助学生从一个知识点平滑过渡到下一个知识点。

学生当前情况：
- 学科：{context.subject}
- 当前掌握知识点：{current_topic}
- 下一个目标知识点：{next_topic}
- 学生掌握水平：{student_level:.2f}/1.0
- 学习偏好：{context.preferred_learning_style}
- 情感状态：{context.emotional_state}
- 知识薄弱点：{context.knowledge_gaps}
- 学习历史：{history_summary}

请设计3-5个个性化桥梁问题，帮助学生从"{current_topic}"平滑过渡到"{next_topic}"。

桥梁问题设计原则：
1. 循序渐进：从学生已掌握的概念开始，逐步引入新概念
2. 连接性：明确显示两个知识点之间的内在联系
3. 适应性：根据学生水平调整问题难度
4. 启发性：通过问题引导学生自主发现规律
5. 实用性：结合实际应用场景增强理解

返回格式（JSON）：
{{
  "bridge_questions": [
    {{
      "id": "bridge_q1",
      "question": "问题内容",
      "type": "concept_connection|skill_building|application|reflection",
      "difficulty_level": 1-5,
      "purpose": "这个问题的教学目的",
      "expected_response": "期望的学生回答类型",
      "hints": ["提示1", "提示2"],
      "follow_up": "后续引导问题或活动建议"
    }}
  ]
}}

请根据学生的具体情况生成高质量的个性化桥梁问题。
"""
    
    def _summarize_student_performance(self, history: List[Dict]) -> str:
        """总结学生的学习表现"""
        if not history:
            return "积极参与学习"
        
        # 简单的表现分析
        total_interactions = len(history)
        question_count = sum(1 for h in history if '?' in h.get('user', ''))
        
        if question_count / total_interactions > 0.6:
            return "经常提问，学习积极主动"
        elif question_count / total_interactions > 0.3:
            return "适度提问，学习态度良好"
        else:
            return "较少提问，可能需要更多引导"
    
    def _rule_based_bridge_questions(self, current_topic: str, next_topic: str, student_level: float) -> List[Dict[str, Any]]:
        """基于规则生成桥梁问题（回退方案）"""
        
        # 预设的知识点过渡关系
        topic_bridges = {
            ("变量", "函数"): [
                {
                    "id": "bridge_q1",
                    "question": "在表达式y = 2x + 1中，x和y分别代表什么？它们之间有什么关系？",
                    "type": "concept_connection",
                    "difficulty_level": 2,
                    "purpose": "从变量概念过渡到函数关系",
                    "expected_response": "认识到x是自变量，y是因变量，存在对应关系",
                    "hints": ["思考x变化时y如何变化", "每个x值对应唯一的y值"],
                    "follow_up": "很好！这种对应关系就是函数的核心思想。"
                },
                {
                    "id": "bridge_q2", 
                    "question": "如果给x不同的值，比如x=0,1,2，你能计算出对应的y值吗？",
                    "type": "skill_building",
                    "difficulty_level": 2,
                    "purpose": "练习函数值计算，加深函数关系理解",
                    "expected_response": "计算出y=1,3,5",
                    "hints": ["代入公式计算", "按顺序计算每个值"],
                    "follow_up": "非常棒！这就是函数的输入输出关系。"
                }
            ],
            ("函数", "一次函数"): [
                {
                    "id": "bridge_q1",
                    "question": "观察函数y = 3x + 2和y = -2x + 5，它们有什么共同特点？",
                    "type": "concept_connection",
                    "difficulty_level": 3,
                    "purpose": "识别一次函数的一般形式",
                    "expected_response": "都是x的一次方加常数的形式",
                    "hints": ["看x的次数", "观察表达式结构"],
                    "follow_up": "正确！这类函数就是一次函数。"
                }
            ],
            ("一次函数", "二次函数"): [
                {
                    "id": "bridge_q1",
                    "question": "从y = 2x + 1到y = x² + 2x + 1，主要变化是什么？",
                    "type": "concept_connection", 
                    "difficulty_level": 4,
                    "purpose": "从一次函数过渡到二次函数",
                    "expected_response": "增加了x的二次项",
                    "hints": ["比较两个表达式的项", "注意x的最高次数"],
                    "follow_up": "很好！包含二次项的函数就是二次函数。"
                }
            ]
        }
        
        # 获取对应的桥梁问题
        bridge_key = (current_topic, next_topic)
        questions = topic_bridges.get(bridge_key, [])
        
        # 根据学生水平调整问题
        if student_level < 0.5:
            # 低水平学生，提供更多提示和简化问题
            for q in questions:
                q['difficulty_level'] = max(1, q['difficulty_level'] - 1)
                q['hints'].append("不用担心，慢慢思考")
        elif student_level > 0.8:
            # 高水平学生，增加挑战性
            for q in questions:
                q['difficulty_level'] = min(5, q['difficulty_level'] + 1)
                q['follow_up'] += " 你能想到类似的其他例子吗？"
        
        return questions if questions else self._generate_generic_bridge_questions(current_topic, next_topic)
    
    def _generate_generic_bridge_questions(self, current_topic: str, next_topic: str) -> List[Dict[str, Any]]:
        """生成通用的桥梁问题"""
        return [
            {
                "id": "bridge_generic_1",
                "question": f"你觉得{current_topic}和{next_topic}之间有什么联系？",
                "type": "reflection",
                "difficulty_level": 2,
                "purpose": "引导学生思考知识点间的联系",
                "expected_response": "学生的个人思考和理解",
                "hints": ["回想已学内容", "思考新概念的特点"],
                "follow_up": "很好的思考！让我们一起探索这个联系。"
            },
            {
                "id": "bridge_generic_2",
                "question": f"能否用你对{current_topic}的理解来解释{next_topic}的某个方面？",
                "type": "application",
                "difficulty_level": 3,
                "purpose": "运用已有知识理解新知识",
                "expected_response": "尝试用旧知识解释新概念",
                "hints": ["找出相似之处", "运用已有经验"],
                "follow_up": "很棒的尝试！这说明你正在建立知识间的联系。"
            }
        ]
    
    async def update_adaptive_knowledge_graph(self, user_id: str, learning_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新自适应知识图谱 - 基于学习数据动态调整知识关系"""
        
        # 使用LLM进行智能知识图谱调整
        try:
            llm_graph_update = await self._llm_optimize_knowledge_graph(user_id, learning_data)
            if llm_graph_update:
                return llm_graph_update
        except Exception as e:
            print(f"LLM知识图谱优化失败，使用规则引擎: {e}")
        
        # 回退到规则优化的知识图谱调整
        return self._rule_based_graph_optimization(user_id, learning_data)
    
    async def _llm_optimize_knowledge_graph(self, user_id: str, learning_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """使用LLM优化知识图谱结构"""
        
        prompt = self._build_knowledge_graph_optimization_prompt(user_id, learning_data)
        
        try:
            response = await self._call_real_llm(prompt)
            # 解析JSON响应
            import json
            graph_optimization = json.loads(response)
            
            # 应用LLM建议的优化
            self._apply_graph_optimization(graph_optimization)
            
            return graph_optimization
        except Exception as e:
            print(f"LLM知识图谱优化响应解析失败: {e}")
            return None
    
    def _build_knowledge_graph_optimization_prompt(self, user_id: str, learning_data: Dict[str, Any]) -> str:
        """构建知识图谱优化的LLM提示词"""
        
        # 获取当前知识图谱状态
        current_graph = self.knowledge_graph.get("数学", {})
        nodes = current_graph.get("nodes", {})
        edges = current_graph.get("edges", {})
        
        # 分析学习数据
        mastery_levels = learning_data.get("mastery_levels", {})
        learning_path = learning_data.get("learning_path", [])
        difficulty_patterns = learning_data.get("difficulty_patterns", {})
        success_transitions = learning_data.get("success_transitions", [])
        failed_transitions = learning_data.get("failed_transitions", [])
        
        return f"""
你是一位教育数据科学专家，专门分析学生学习数据并优化知识图谱结构。

当前知识图谱状态：
节点: {list(nodes.keys())}
连接关系: {dict(list(edges.items())[:5])}  # 显示前5个关系

学生学习数据分析：
- 学生ID: {user_id}
- 各知识点掌握度: {mastery_levels}
- 学习路径: {learning_path[-10:]}  # 最近10步
- 难度模式: {difficulty_patterns}
- 成功过渡: {success_transitions[-5:]}  # 最近5次成功
- 失败过渡: {failed_transitions[-5:]}  # 最近5次失败

请基于学习数据分析，提出知识图谱优化建议：

返回格式（JSON）：
{{
  "optimization_type": "structure_adjustment|difficulty_calibration|path_optimization",
  "recommended_changes": [
    {{
      "action": "adjust_prerequisite|modify_threshold|add_connection|remove_connection|reorder_sequence",
      "from_concept": "概念A",
      "to_concept": "概念B", 
      "reason": "基于学习数据的分析原因",
      "confidence": 0.0-1.0,
      "expected_improvement": "预期的改进效果"
    }}
  ],
  "threshold_adjustments": {{
    "concept_name": {{
      "old_threshold": 0.75,
      "new_threshold": 0.80,
      "reason": "调整原因"
    }}
  }},
  "new_learning_paths": [
    {{
      "path_name": "个性化路径名称",
      "sequence": ["概念1", "概念2", "概念3"],
      "target_students": "适合的学生类型",
      "estimated_success_rate": 0.0-1.0
    }}
  ],
  "insights": [
    "从数据中发现的关键学习模式",
    "知识点间的意外关联",
    "学习困难点的识别"
  ]
}}

优化原则：
1. 数据驱动：基于真实学习数据而非理论假设
2. 个性化：考虑不同学生的学习特点
3. 循序渐进：确保知识点间的平滑过渡
4. 实证验证：建议可以通过后续数据验证效果
5. 适应性：支持动态调整和持续优化

请进行深度分析并提供具体的优化建议。
"""
    
    def _apply_graph_optimization(self, optimization: Dict[str, Any]) -> None:
        """应用知识图谱优化建议"""
        
        try:
            # 应用推荐的结构调整
            for change in optimization.get("recommended_changes", []):
                action = change.get("action")
                from_concept = change.get("from_concept")
                to_concept = change.get("to_concept")
                confidence = change.get("confidence", 0.5)
                
                # 只应用高置信度的建议
                if confidence > 0.7:
                    if action == "add_connection":
                        self._add_knowledge_connection(from_concept, to_concept)
                    elif action == "remove_connection":
                        self._remove_knowledge_connection(from_concept, to_concept)
                    elif action == "adjust_prerequisite":
                        self._adjust_prerequisite_relation(from_concept, to_concept)
            
            # 应用阈值调整
            for concept, threshold_info in optimization.get("threshold_adjustments", {}).items():
                new_threshold = threshold_info.get("new_threshold")
                if new_threshold and 0.5 <= new_threshold <= 0.95:
                    self._update_mastery_threshold(concept, new_threshold)
            
            print(f"✅ 知识图谱优化已应用: {len(optimization.get('recommended_changes', []))} 个结构调整")
            
        except Exception as e:
            print(f"知识图谱优化应用失败: {e}")
    
    def _add_knowledge_connection(self, from_concept: str, to_concept: str) -> None:
        """添加知识连接"""
        subject_graph = self.knowledge_graph.get("数学", {})
        edges = subject_graph.get("edges", {})
        
        if from_concept not in edges:
            edges[from_concept] = []
        
        if to_concept not in edges[from_concept]:
            edges[from_concept].append(to_concept)
            print(f"📈 添加连接: {from_concept} → {to_concept}")
    
    def _remove_knowledge_connection(self, from_concept: str, to_concept: str) -> None:
        """移除知识连接"""
        subject_graph = self.knowledge_graph.get("数学", {})
        edges = subject_graph.get("edges", {})
        
        if from_concept in edges and to_concept in edges[from_concept]:
            edges[from_concept].remove(to_concept)
            print(f"📉 移除连接: {from_concept} ↛ {to_concept}")
    
    def _adjust_prerequisite_relation(self, from_concept: str, to_concept: str) -> None:
        """调整前置依赖关系"""
        # 这里可以实现更复杂的前置关系调整逻辑
        print(f"🔄 调整前置关系: {from_concept} ⟺ {to_concept}")
    
    def _update_mastery_threshold(self, concept: str, new_threshold: float) -> None:
        """更新掌握度阈值"""
        subject_graph = self.knowledge_graph.get("数学", {})
        nodes = subject_graph.get("nodes", {})
        
        if concept in nodes:
            old_threshold = nodes[concept].get("mastery_threshold", 0.75)
            nodes[concept]["mastery_threshold"] = new_threshold
            print(f"🎯 调整阈值: {concept} {old_threshold:.2f} → {new_threshold:.2f}")
    
    def _rule_based_graph_optimization(self, user_id: str, learning_data: Dict[str, Any]) -> Dict[str, Any]:
        """基于规则的知识图谱优化（回退方案）"""
        
        mastery_levels = learning_data.get("mastery_levels", {})
        failed_transitions = learning_data.get("failed_transitions", [])
        
        optimization_result = {
            "optimization_type": "rule_based_adjustment",
            "recommended_changes": [],
            "threshold_adjustments": {},
            "insights": []
        }
        
        # 规则1: 如果某个概念掌握度持续偏低，降低其阈值
        for concept, mastery in mastery_levels.items():
            if mastery < 0.5 and concept in self.knowledge_graph.get("数学", {}).get("nodes", {}):
                current_threshold = self.knowledge_graph["数学"]["nodes"][concept].get("mastery_threshold", 0.75)
                new_threshold = max(0.6, current_threshold - 0.05)
                
                optimization_result["threshold_adjustments"][concept] = {
                    "old_threshold": current_threshold,
                    "new_threshold": new_threshold,
                    "reason": f"掌握度偏低({mastery:.2f})，适当降低要求"
                }
                
                self._update_mastery_threshold(concept, new_threshold)
        
        # 规则2: 分析失败的知识点过渡，建议调整连接
        failed_transition_count = {}
        for transition in failed_transitions:
            from_concept = transition.get("from")
            to_concept = transition.get("to")
            if from_concept and to_concept:
                key = f"{from_concept}->{to_concept}"
                failed_transition_count[key] = failed_transition_count.get(key, 0) + 1
        
        # 如果某个过渡失败次数过多，建议移除或调整
        for transition, count in failed_transition_count.items():
            if count >= 3:  # 失败3次以上
                from_concept, to_concept = transition.split("->")
                optimization_result["recommended_changes"].append({
                    "action": "review_connection",
                    "from_concept": from_concept,
                    "to_concept": to_concept,
                    "reason": f"过渡失败{count}次，建议审查",
                    "confidence": 0.8,
                    "expected_improvement": "减少学习困难"
                })
        
        optimization_result["insights"].append(
            f"分析了{len(mastery_levels)}个概念的掌握情况和{len(failed_transitions)}次过渡记录"
        )
        
        return optimization_result
    
    def get_personalized_learning_path(self, user_id: str, target_concept: str, current_mastery: Dict[str, float]) -> List[str]:
        """为学生生成个性化学习路径"""
        
        subject_graph = self.knowledge_graph.get("数学", {})
        nodes = subject_graph.get("nodes", {})
        edges = subject_graph.get("edges", {})
        
        if target_concept not in nodes:
            return []
        
        # 使用简化的路径规划算法
        def find_prerequisites(concept: str, visited: set = None) -> List[str]:
            if visited is None:
                visited = set()
            
            if concept in visited:
                return []
            
            visited.add(concept)
            prerequisites = []
            
            # 查找指向当前概念的前置概念
            for from_concept, to_concepts in edges.items():
                if concept in to_concepts and from_concept not in visited:
                    # 检查是否需要先掌握前置概念
                    current_level = current_mastery.get(from_concept, 0)
                    threshold = nodes.get(from_concept, {}).get("mastery_threshold", 0.75)
                    
                    if current_level < threshold:
                        prerequisites.extend(find_prerequisites(from_concept, visited.copy()))
                        prerequisites.append(from_concept)
            
            return prerequisites
        
        # 生成到目标概念的路径
        path = find_prerequisites(target_concept)
        
        # 添加目标概念
        if target_concept not in path:
            path.append(target_concept)
        
        # 去重并保持顺序
        unique_path = []
        for concept in path:
            if concept not in unique_path:
                unique_path.append(concept)
        
        return unique_path
    
    async def _llm_analyze_zpd(self, context: TutoringContext, current_mastery: float) -> Dict[str, Any]:
        """使用LLM分析最近发展区并推荐下一步"""
        
        # 构建专门用于ZPD分析的prompt
        zpd_prompt = self._build_zpd_analysis_prompt(context, current_mastery)
        
        # 调用LLM获取分析结果
        llm_response = await self._call_real_llm(zpd_prompt)
        
        # 解析LLM返回的结构化结果
        return self._parse_zpd_response(llm_response, context)
    
    def _build_zpd_analysis_prompt(self, context: TutoringContext, current_mastery: float) -> str:
        """构建ZPD分析的专用提示词"""
        
        # 获取最近几轮对话历史
        recent_history = context.session_history[-5:] if len(context.session_history) > 5 else context.session_history
        history_text = "\n".join([f"学生: {h.get('user', '')}\nAI: {h.get('assistant', '')[:200]}..." for h in recent_history])
        
        prompt = f"""你是一位教育心理学专家，专门分析学生的最近发展区（Zone of Proximal Development）。

请基于以下信息，分析学生的学习状态并推荐最适合的下一步学习内容：

学生当前状况：
- 学科：{context.subject}
- 当前学习话题：{context.current_topic}
- 掌握度评估：{current_mastery:.2f}/1.0
- 情感状态：{context.emotional_state}
- 学习偏好：{context.preferred_learning_style}
- 已识别的知识差距：{context.knowledge_gaps}
- 对话轮次：{len(context.session_history)}

最近对话历史：
{history_text}

请基于维果茨基的最近发展区理论，分析并返回以下JSON格式的建议：

{{
    "current_mastery_analysis": "对学生当前掌握情况的深入分析",
    "learning_readiness": "学生准备学习新内容的程度 (low/medium/high)",
    "strategy": "建议策略 (advance_to_next/consolidate_current/review_prerequisites/continue_current)",
    "next_topic": "推荐的下一个学习话题（如果strategy是advance_to_next）",
    "reasoning": "推荐理由的详细解释",
    "bridge_question": "连接当前知识与下一知识的过渡问题",
    "personalized_message": "给学生的个性化鼓励信息",
    "estimated_difficulty": "预估的学习难度 (1-10)",
    "learning_objectives": ["具体的学习目标1", "具体的学习目标2"]
}}

重要要求：
1. 分析要基于对话内容中的实际证据
2. 推荐的下一个话题要与当前话题有逻辑关联
3. 考虑学生的情感状态和学习偏好
4. 确保建议在学生的最近发展区内（挑战性但可达成）
5. 返回的必须是有效的JSON格式"""

        return prompt
    
    def _parse_zpd_response(self, llm_response: str, context: TutoringContext) -> Dict[str, Any]:
        """解析LLM返回的ZPD分析结果"""
        try:
            # 尝试提取JSON部分
            import json
            import re
            
            # 寻找JSON块
            json_match = re.search(r'\{.*\}', llm_response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                result = json.loads(json_str)
                
                # 验证必要的字段
                if "strategy" in result and "reasoning" in result:
                    return {
                        "strategy": result.get("strategy", "continue_current"),
                        "next_topic": result.get("next_topic"),
                        "message": result.get("personalized_message", "让我们继续学习！"),
                        "bridge_question": result.get("bridge_question"),
                        "reasoning": result.get("reasoning"),
                        "mastery_analysis": result.get("current_mastery_analysis"),
                        "learning_readiness": result.get("learning_readiness"),
                        "difficulty": result.get("estimated_difficulty", 5),
                        "objectives": result.get("learning_objectives", []),
                        "llm_generated": True
                    }
            
            # 如果JSON解析失败，尝试从文本中提取关键信息
            return self._extract_guidance_from_text(llm_response)
            
        except Exception as e:
            print(f"解析LLM ZPD响应失败: {e}")
            # 返回基础的分析结果
            return {
                "strategy": "continue_current",
                "message": "让我根据你的学习情况继续引导",
                "reasoning": "LLM分析过程中出现问题，使用安全的默认策略",
                "llm_generated": False
            }
    
    def _extract_guidance_from_text(self, text: str) -> Dict[str, Any]:
        """从LLM文本响应中提取关键指导信息"""
        text_lower = text.lower()
        
        # 策略判断
        if any(phrase in text_lower for phrase in ["advance", "next topic", "ready for", "move to"]):
            strategy = "advance_to_next"
        elif any(phrase in text_lower for phrase in ["consolidate", "practice", "strengthen"]):
            strategy = "consolidate_current"
        elif any(phrase in text_lower for phrase in ["review", "prerequisite", "foundation"]):
            strategy = "review_prerequisites"
        else:
            strategy = "continue_current"
        
        # 提取可能的下一个话题
        next_topic = None
        import re
        topic_pattern = r'(?:next topic|recommend|suggest).{0,50}?([一二三四五六七八九十\u4e00-\u9fff]+(?:函数|方程|几何|代数|概率|统计|三角|微积分))'
        match = re.search(topic_pattern, text)
        if match:
            next_topic = match.group(1)
        
        return {
            "strategy": strategy,
            "next_topic": next_topic,
            "message": text[:200] + "..." if len(text) > 200 else text,
            "reasoning": "从LLM文本响应中提取的信息",
            "llm_generated": True
        }
    
    def _rule_based_zpd_guidance(self, context: TutoringContext, current_mastery: float) -> Dict[str, Any]:
        """基于规则的ZPD引导（原有逻辑的备份）"""
        current_topic = context.current_topic
        subject = context.subject
        
        # 获取知识图谱信息
        if subject not in self.knowledge_graph:
            return {"strategy": "continue_current", "message": "继续当前话题的学习"}
            
        graph = self.knowledge_graph[subject]
        nodes = graph.get("nodes", {})
        edges = graph.get("edges", {})
        
        if current_topic not in nodes:
            return {"strategy": "continue_current", "message": "继续当前话题的学习"}
        
        # 获取当前节点信息
        current_node = nodes[current_topic]
        mastery_threshold = current_node.get("mastery_threshold", 0.75)
        
        # 判断掌握程度
        zpd_analysis = self._analyze_zpd_status(current_mastery, mastery_threshold, context)
        
        # 确定引导策略
        if zpd_analysis["status"] == "ready_for_next":
            # 可以进入下一个知识节点
            next_topics = edges.get(current_topic, [])
            if next_topics:
                next_topic = next_topics[0]  # 选择第一个推荐的下一个节点
                return {
                    "strategy": "advance_to_next",
                    "next_topic": next_topic,
                    "message": f"你对{current_topic}掌握得很好！让我们来探索{next_topic}吧",
                    "bridge_question": self._generate_bridge_question(current_topic, next_topic, subject),
                    "rule_based": True
                }
            else:
                return {
                    "strategy": "deepen_current",
                    "message": f"你对{current_topic}已经掌握得不错！让我们深入探索一些更有趣的应用"
                }
        
        elif zpd_analysis["status"] == "need_consolidation":
            # 需要巩固当前知识
            return {
                "strategy": "consolidate_current",
                "message": f"你对{current_topic}理解得不错，让我们通过一些实际应用来巩固理解",
                "consolidation_activity": self._suggest_consolidation_activity(current_topic, subject)
            }
        
        elif zpd_analysis["status"] == "need_prerequisites":
            # 需要回顾前置知识
            prerequisites = self.knowledge_base[subject][current_topic].get("prerequisites", [])
            if prerequisites:
                return {
                    "strategy": "review_prerequisites",
                    "prerequisite_topics": prerequisites,
                    "message": f"让我们先回顾一下{prerequisites[0]}的概念，这会帮助你更好地理解{current_topic}"
                }
        
        # 默认：继续当前话题
        return {
            "strategy": "continue_current",
            "message": f"让我们继续深入理解{current_topic}"
        }
    
    def _analyze_zpd_status(self, current_mastery: float, threshold: float, context: TutoringContext) -> Dict[str, Any]:
        """分析当前的最近发展区状态"""
        rules = self.zpd_rules["mastery_indicators"]
        
        # 综合考虑掌握度、情感状态、会话历史
        session_length = len(context.session_history)
        emotional_state = context.emotional_state
        
        if current_mastery >= rules["high_mastery"] and emotional_state == "confident":
            return {"status": "ready_for_next", "confidence": 0.9}
        elif current_mastery >= threshold and session_length >= 4:
            return {"status": "ready_for_next", "confidence": 0.75}
        elif current_mastery >= rules["good_mastery"]:
            return {"status": "need_consolidation", "confidence": 0.7}
        elif current_mastery < rules["partial_mastery"] or emotional_state in ["confused", "frustrated"]:
            return {"status": "need_prerequisites", "confidence": 0.6}
        else:
            return {"status": "continue_current", "confidence": 0.5}
    
    def _generate_bridge_question(self, current_topic: str, next_topic: str, subject: str) -> str:
        """生成连接当前知识和下一知识的桥梁问题"""
        bridge_questions = {
            ("变量", "函数"): "现在你知道变量可以变化，那么你想过两个变量之间可能有什么关系吗？比如你的身高和年龄之间？",
            ("函数", "一次函数"): "既然你理解了函数是两个变量的对应关系，那么你见过哪些关系是按固定比例变化的吗？",
            ("一次函数", "二次函数"): "一次函数的图像是直线，那你想过如果我们让变量的次数更高会发生什么吗？比如投篮时球的轨迹？",
            ("二次函数", "函数变换"): "你已经熟悉了二次函数的抛物线，那么我们能否让这条抛物线移动、翻转或改变大小呢？"
        }
        
        key = (current_topic, next_topic)
        return bridge_questions.get(key, f"你觉得{current_topic}和{next_topic}之间可能有什么联系？")
    
    def _suggest_consolidation_activity(self, topic: str, subject: str) -> str:
        """建议巩固活动"""
        activities = {
            "变量": "尝试找出生活中3个会变化的量，并思考它们是如何变化的",
            "函数": "举例说明一个输入如何对应一个输出的生活实例", 
            "一次函数": "画出一个简单的一次函数图像，并解释斜率的含义",
            "二次函数": "观察抛物线的开口方向，并解释参数a的作用",
            "函数变换": "比较原函数和变换后函数的图像差异"
        }
        
        return activities.get(topic, f"通过具体例子练习{topic}的应用")
    
    async def should_suggest_next_topic(self, context: TutoringContext, current_mastery: float) -> bool:
        """判断是否应该建议进入下一个话题"""
        zpd_guidance = await self.determine_zpd_guidance(context, current_mastery)
        return zpd_guidance["strategy"] == "advance_to_next"
    
    def _detect_language(self, message: str) -> str:
        """检测用户消息的语言"""
        import re
        
        # 检测中文字符
        chinese_pattern = r'[\u4e00-\u9fff]'
        chinese_chars = len(re.findall(chinese_pattern, message))
        
        # 检测英文字符
        english_pattern = r'[a-zA-Z]'
        english_chars = len(re.findall(english_pattern, message))
        
        # 简单的语言检测逻辑
        if chinese_chars > english_chars:
            return "chinese"
        elif english_chars > chinese_chars and english_chars >= 3:
            return "english"
        else:
            return "chinese"  # 默认中文
    
    def _get_knowledge_context(self, subject: str, topic: str) -> Dict[str, Any]:
        """获取知识库相关内容"""
        return self.knowledge_base.get(subject, {}).get(topic, {})
    
    
    async def _call_real_llm(self, prompt: str) -> str:
        """调用真实LLM API"""
        
        if self.llm_provider == LLMProvider.GPT4:
            return await self._call_openai_api(prompt)
        elif self.llm_provider == LLMProvider.CLAUDE:
            return await self._call_anthropic_api(prompt)
        elif self.llm_provider == LLMProvider.QWEN:
            return await self._call_qwen_api(prompt)
        elif self.llm_provider == LLMProvider.DEEPSEEK:
            return await self._call_deepseek_api(prompt)
        else:
            return "API调用失败：不支持的模型提供商"
    
    async def _call_openai_api(self, prompt: str) -> str:
        """调用OpenAI GPT-4 API"""
        try:
            import openai
            import os
            
            openai.api_key = os.getenv("OPENAI_API_KEY")
            if not openai.api_key:
                return "错误：未设置OPENAI_API_KEY环境变量"
            
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"OpenAI API调用失败: {str(e)}"
    
    async def _call_anthropic_api(self, prompt: str) -> str:
        """调用Anthropic Claude API"""
        try:
            import anthropic
            import os
            
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            if not client.api_key:
                return "错误：未设置ANTHROPIC_API_KEY环境变量"
            
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text
        except Exception as e:
            return f"Claude API调用失败: {str(e)}"
    
    async def _call_qwen_api(self, prompt: str) -> str:
        """调用阿里云通义千问API"""
        try:
            import requests
            import json
            import os
            
            api_key = os.getenv("QWEN_API_KEY")
            if not api_key:
                return "错误：未设置QWEN_API_KEY环境变量"
            
            url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "qwen-max",
                "input": {
                    "messages": [
                        {"role": "user", "content": prompt}
                    ]
                },
                "parameters": {
                    "max_tokens": 1000,
                    "temperature": 0.7
                }
            }
            
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            
            result = response.json()
            return result["output"]["text"]
        except Exception as e:
            return f"通义千问API调用失败: {str(e)}"
    
    async def _call_deepseek_api(self, prompt: str) -> str:
        """调用DeepSeek API"""
        try:
            import requests
            import json
            import os
            
            api_key = os.getenv("DEEPSEEK_API_KEY")
            if not api_key:
                return "错误：未设置DEEPSEEK_API_KEY环境变量"
            
            url = "https://api.deepseek.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            return f"DeepSeek API调用失败: {str(e)}"
    
    def _generate_template_response(self, 
                                  analysis: Dict[str, Any], 
                                  context: TutoringContext) -> str:
        """使用模板生成响应（备用方案）"""
        
        # 基于分析选择合适模板
        intent = analysis["intent"]
        knowledge = self._get_knowledge_context(context.subject, context.current_topic)
        
        if intent == "seeking_explanation" and knowledge:
            return self._format_explanation_template(knowledge, context)
        else:
            return "让我们一起探索这个有趣的问题！你能先告诉我你对这个话题的初步想法吗？"
    
    def _format_explanation_template(self, 
                                   knowledge: Dict[str, Any], 
                                   context: TutoringContext) -> str:
        """格式化解释模板"""
        
        examples = knowledge.get("life_examples", [])
        definition = knowledge.get("definition", "")
        analogy = knowledge.get("analogies", [""])[0]
        
        response = f"我理解你需要帮助！让我用生活中的例子来解释：\n\n"
        
        if examples:
            response += f"🌟 **生活实例**: 比如{examples[0]}，这就是{context.current_topic}的典型体现。\n\n"
        
        if analogy:
            response += f"🎯 **形象比喻**: {analogy}\n\n"
        
        if definition:
            response += f"📚 **准确定义**: {definition}\n\n"
            
        response += "现在你对这个概念有更清楚的认识了吗？哪个部分你想进一步了解？"
        
        return response
    
    def _apply_safety_filters(self, response: str, context: TutoringContext) -> str:
        """应用安全过滤器"""
        
        if response is None:
            return "抱歉，我需要重新组织一下回答。能再说一遍你的问题吗？"
        
        # 检查是否直接给出答案
        if "答案是" in response or "等于" in response:
            response = response.replace("答案是", "我们可以推导出") + "\n\n你能解释一下是怎么得出这个结论的吗？"
        
        # 确保语调积极
        negative_phrases = ["你错了", "不对", "完全不是"]
        for phrase in negative_phrases:
            if phrase in response:
                response = response.replace(phrase, "让我们重新思考一下")
        
        return response
    
    def _personalize_response(self, response: str, context: TutoringContext) -> str:
        """个性化响应"""
        
        # 根据学习风格调整
        if context.preferred_learning_style == "visual":
            response = "🎨 " + response
        elif context.preferred_learning_style == "kinesthetic":
            response = "🤸 " + response
        
        return response

# 使用示例
async def demo_hybrid_ai_tutor():
    """演示混合AI导师"""
    
    tutor = HybridAITutor(LLMProvider.QWEN)
    
    # 创建学生上下文
    context = TutoringContext(
        user_id="demo_student",
        subject="数学",
        current_topic="二次函数",
        learning_level=0.4,
        emotional_state="confused",
        session_history=[],
        knowledge_gaps=["函数概念", "图像理解"],
        preferred_learning_style="visual"
    )
    
    # 模拟对话
    messages = [
        "什么是二次函数？",
        "不知道",
        "能再解释一下吗？"
    ]
    
    print("🤖 北冥智学混合智能AI导师演示")
    print("=" * 50)
    
    for i, msg in enumerate(messages):
        print(f"\n👨‍🎓 学生: {msg}")
        
        response = await tutor.generate_response(msg, context)
        
        print(f"🤖 AI导师: {response['content']}")
        print(f"📊 元数据: {response['metadata']['generation_method']}")
        
        # 更新上下文
        context.session_history.append({"user": msg, "tutor": response['content']})

if __name__ == "__main__":
    asyncio.run(demo_hybrid_ai_tutor())