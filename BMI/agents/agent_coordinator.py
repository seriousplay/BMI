"""
北冥智学 - Agent协调器 (Agent Coordinator)
管理和协调6个核心Agent的协作，处理跨领域问题和团队会议
"""

from typing import Dict, List, Any, Optional
from .strategy_agent import StrategyAgent
from .technology_agent import TechnologyAgent
from .education_agent import EducationAgent
from .operations_agent import OperationsAgent
from .financial_agent import FinancialAgent
from .marketing_agent import MarketingAgent

class AgentCoordinator:
    def __init__(self):
        self.agents = {
            "strategy": StrategyAgent(),      # 谋远
            "technology": TechnologyAgent(),  # 智臻
            "education": EducationAgent(),    # 育心
            "operations": OperationsAgent(),  # 行知
            "financial": FinancialAgent(),    # 算筹
            "marketing": MarketingAgent()     # 品文
        }
        
        self.meeting_templates = {
            "strategy_meeting": ["strategy", "financial", "marketing"],
            "product_meeting": ["technology", "education", "operations"],
            "implementation_meeting": ["operations", "education", "technology"],
            "funding_meeting": ["strategy", "financial", "marketing"],
            "all_hands": ["strategy", "technology", "education", "operations", "financial", "marketing"]
        }
    
    def hold_team_meeting(self, meeting_type: str, agenda: str, context: Dict = None):
        """召开团队会议"""
        if meeting_type not in self.meeting_templates:
            return {"error": f"未知的会议类型: {meeting_type}"}
        
        participants = self.meeting_templates[meeting_type]
        meeting_results = {
            "meeting_type": meeting_type,
            "participants": participants,
            "agenda": agenda,
            "discussions": {},
            "decisions": [],
            "action_items": [],
            "next_steps": []
        }
        
        # 收集各Agent的观点
        for agent_type in participants:
            agent = self.agents[agent_type]
            response = agent.provide_strategic_advice(agenda, context) if hasattr(agent, 'provide_strategic_advice') else \
                      agent.provide_technical_advice(agenda, context) if hasattr(agent, 'provide_technical_advice') else \
                      agent.provide_educational_advice(agenda, context) if hasattr(agent, 'provide_educational_advice') else \
                      agent.provide_operational_advice(agenda, context) if hasattr(agent, 'provide_operational_advice') else \
                      agent.provide_financial_advice(agenda, context) if hasattr(agent, 'provide_financial_advice') else \
                      agent.provide_marketing_advice(agenda, context)
            
            meeting_results["discussions"][agent.name] = response
        
        # 综合决策和行动项
        meeting_results.update(self._synthesize_meeting_outcomes(meeting_type, meeting_results["discussions"]))
        
        return meeting_results
    
    def route_question(self, question: str, context: Dict = None):
        """智能路由问题到合适的Agent"""
        routing_keywords = {
            "strategy": ["战略", "商业模式", "竞争", "市场定位", "融资", "风险"],
            "technology": ["技术", "架构", "AI", "开发", "系统", "性能", "安全"],
            "education": ["教育", "教学", "课程", "学生", "教师", "学习"],
            "operations": ["运营", "实施", "执行", "项目", "管理", "试点"],
            "financial": ["财务", "成本", "收入", "投资", "预算", "盈利"],
            "marketing": ["营销", "品牌", "推广", "获客", "传播", "宣传"]
        }
        
        # 计算匹配分数
        agent_scores = {}
        for agent_type, keywords in routing_keywords.items():
            score = sum(1 for keyword in keywords if keyword in question)
            if score > 0:
                agent_scores[agent_type] = score
        
        if not agent_scores:
            return self._general_consultation(question, context)
        
        # 选择最匹配的Agent
        primary_agent_type = max(agent_scores.keys(), key=lambda k: agent_scores[k])
        primary_agent = self.agents[primary_agent_type]
        
        # 获取主要回答
        if hasattr(primary_agent, 'provide_strategic_advice'):
            response = primary_agent.provide_strategic_advice(question, context)
        elif hasattr(primary_agent, 'provide_technical_advice'):
            response = primary_agent.provide_technical_advice(question, context)
        elif hasattr(primary_agent, 'provide_educational_advice'):
            response = primary_agent.provide_educational_advice(question, context)
        elif hasattr(primary_agent, 'provide_operational_advice'):
            response = primary_agent.provide_operational_advice(question, context)
        elif hasattr(primary_agent, 'provide_financial_advice'):
            response = primary_agent.provide_financial_advice(question, context)
        else:
            response = primary_agent.provide_marketing_advice(question, context)
        
        return {
            "primary_advisor": primary_agent.name,
            "agent_type": primary_agent_type,
            "response": response,
            "related_agents": [agent_type for agent_type, score in agent_scores.items() if agent_type != primary_agent_type]
        }
    
    def handle_complex_question(self, question: str, context: Dict = None):
        """处理需要多个Agent协作的复杂问题"""
        complex_patterns = {
            "product_launch": {
                "pattern": ["产品", "发布", "上线"],
                "agents": ["strategy", "technology", "marketing", "operations"],
                "lead": "strategy"
            },
            "funding_strategy": {
                "pattern": ["融资", "投资", "资金"],
                "agents": ["financial", "strategy", "marketing"],
                "lead": "financial"
            },
            "school_pilot": {
                "pattern": ["试点", "学校", "实施"],
                "agents": ["operations", "education", "technology"],
                "lead": "operations"
            },
            "technology_roadmap": {
                "pattern": ["技术", "路线", "开发"],
                "agents": ["technology", "strategy", "financial"],
                "lead": "technology"
            }
        }
        
        # 识别复杂问题类型
        matched_pattern = None
        for pattern_name, pattern_info in complex_patterns.items():
            if all(keyword in question for keyword in pattern_info["pattern"]):
                matched_pattern = pattern_info
                break
        
        if not matched_pattern:
            return self.route_question(question, context)
        
        # 协作处理
        lead_agent = self.agents[matched_pattern["lead"]]
        collaboration_results = {
            "question": question,
            "lead_agent": lead_agent.name,
            "collaborating_agents": [],
            "integrated_response": {}
        }
        
        # 收集各Agent的输入
        agent_inputs = {}
        for agent_type in matched_pattern["agents"]:
            agent = self.agents[agent_type]
            if hasattr(agent, 'provide_strategic_advice'):
                input_response = agent.provide_strategic_advice(question, context)
            elif hasattr(agent, 'provide_technical_advice'):
                input_response = agent.provide_technical_advice(question, context)
            elif hasattr(agent, 'provide_educational_advice'):
                input_response = agent.provide_educational_advice(question, context)
            elif hasattr(agent, 'provide_operational_advice'):
                input_response = agent.provide_operational_advice(question, context)
            elif hasattr(agent, 'provide_financial_advice'):
                input_response = agent.provide_financial_advice(question, context)
            else:
                input_response = agent.provide_marketing_advice(question, context)
            
            agent_inputs[agent_type] = input_response
            collaboration_results["collaborating_agents"].append(agent.name)
        
        # 整合响应
        collaboration_results["integrated_response"] = self._integrate_agent_responses(
            question, matched_pattern, agent_inputs
        )
        
        return collaboration_results
    
    def _synthesize_meeting_outcomes(self, meeting_type: str, discussions: Dict):
        """综合会议结果"""
        decisions = []
        action_items = []
        next_steps = []
        
        if meeting_type == "strategy_meeting":
            decisions.extend([
                "确定核心市场定位和价值主张",
                "制定阶段性发展目标和关键指标",
                "明确资金需求和融资时间表"
            ])
            action_items.extend([
                "完善商业计划书 (谋远负责)",
                "准备投资者展示材料 (品文协助)",
                "建立财务模型和预测 (算筹负责)"
            ])
        
        elif meeting_type == "product_meeting":
            decisions.extend([
                "确定MVP功能范围和技术架构",
                "制定产品开发时间表",
                "明确教育质量保证标准"
            ])
            action_items.extend([
                "完成技术架构设计 (智臻负责)",
                "制定课程内容框架 (育心负责)",
                "规划产品测试计划 (行知负责)"
            ])
        
        elif meeting_type == "implementation_meeting":
            decisions.extend([
                "确定试点学校选择标准",
                "制定详细实施计划",
                "建立质量监控体系"
            ])
            action_items.extend([
                "联系和筛选试点学校 (行知负责)",
                "准备教师培训材料 (育心负责)",
                "搭建技术支持体系 (智臻负责)"
            ])
        
        next_steps = [
            "定期回顾和更新项目进展",
            "保持团队间的密切沟通",
            "根据市场反馈调整策略"
        ]
        
        return {
            "decisions": decisions,
            "action_items": action_items,
            "next_steps": next_steps
        }
    
    def _integrate_agent_responses(self, question: str, pattern: Dict, agent_inputs: Dict):
        """整合Agent响应"""
        return {
            "comprehensive_analysis": f"针对'{question}'的综合分析",
            "multi_perspective_insights": {
                agent_type: response.get("analysis", response.get("recommendations", str(response)))
                for agent_type, response in agent_inputs.items()
            },
            "integrated_recommendations": self._generate_integrated_recommendations(pattern, agent_inputs),
            "implementation_roadmap": self._create_implementation_roadmap(pattern, agent_inputs),
            "risk_assessment": self._assess_integrated_risks(agent_inputs),
            "success_metrics": self._define_integrated_metrics(agent_inputs)
        }
    
    def _generate_integrated_recommendations(self, pattern: Dict, agent_inputs: Dict):
        """生成整合建议"""
        return [
            "采用跨职能团队协作模式",
            "建立定期沟通和反馈机制",
            "分阶段实施，控制风险",
            "持续监控关键指标和用户反馈"
        ]
    
    def _create_implementation_roadmap(self, pattern: Dict, agent_inputs: Dict):
        """创建实施路线图"""
        return {
            "phase_1": "准备和规划阶段 (4-6周)",
            "phase_2": "试点实施阶段 (8-12周)",
            "phase_3": "优化和扩展阶段 (12-16周)",
            "ongoing": "持续运营和改进"
        }
    
    def _assess_integrated_risks(self, agent_inputs: Dict):
        """评估整合风险"""
        return [
            "跨部门协调可能存在沟通障碍",
            "资源配置需要平衡各方需求",
            "时间节点可能面临压力",
            "外部环境变化的不确定性"
        ]
    
    def _define_integrated_metrics(self, agent_inputs: Dict):
        """定义整合指标"""
        return [
            "项目里程碑完成率",
            "用户满意度和采用率",
            "财务指标和成本控制",
            "团队协作效率"
        ]
    
    def _general_consultation(self, question: str, context: Dict = None):
        """通用咨询"""
        return {
            "message": "您的问题将由我们的专业团队协作回答",
            "suggested_agents": [
                "🎯 谋远 - 战略和商业问题",
                "💻 智臻 - 技术和系统问题", 
                "📚 育心 - 教育和教学问题",
                "⚡ 行知 - 运营和执行问题",
                "💰 算筹 - 财务和投资问题",
                "📱 品文 - 营销和品牌问题"
            ],
            "recommendation": "建议明确问题的具体领域，以获得更精准的专业建议"
        }

# 使用示例
def demonstrate_agent_coordination():
    """演示Agent协调功能"""
    coordinator = AgentCoordinator()
    
    # 1. 单个问题路由
    print("=== 单个问题路由 ===")
    question1 = "我们的MVP技术架构应该如何设计？"
    result1 = coordinator.route_question(question1)
    print(f"问题: {question1}")
    print(f"主要顾问: {result1['primary_advisor']}")
    print()
    
    # 2. 复杂问题协作
    print("=== 复杂问题协作 ===")
    question2 = "如何规划我们的产品发布策略？"
    result2 = coordinator.handle_complex_question(question2)
    print(f"问题: {question2}")
    print(f"主导Agent: {result2.get('lead_agent', '未匹配')}")
    print()
    
    # 3. 团队会议
    print("=== 团队会议 ===")
    meeting_result = coordinator.hold_team_meeting(
        "strategy_meeting", 
        "制定北冥智学的商业模式和市场策略"
    )
    print(f"会议类型: {meeting_result['meeting_type']}")
    print(f"参与者: {meeting_result['participants']}")
    print(f"决策数量: {len(meeting_result['decisions'])}")

if __name__ == "__main__":
    demonstrate_agent_coordination()