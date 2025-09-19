"""
Agent协调器测试
测试Agent团队协作和问题路由功能
"""

import pytest
from unittest.mock import MagicMock, patch

from agents.agent_coordinator import AgentCoordinator


class TestAgentCoordinator:
    """Agent协调器测试类"""
    
    def test_coordinator_initialization(self, agent_coordinator):
        """测试协调器初始化"""
        assert len(agent_coordinator.agents) == 6
        assert "strategy" in agent_coordinator.agents
        assert "technology" in agent_coordinator.agents
        assert "education" in agent_coordinator.agents
        assert "operations" in agent_coordinator.agents
        assert "financial" in agent_coordinator.agents
        assert "marketing" in agent_coordinator.agents
        
        # 验证会议模板
        assert "strategy_meeting" in agent_coordinator.meeting_templates
        assert "product_meeting" in agent_coordinator.meeting_templates
        assert "all_hands" in agent_coordinator.meeting_templates
    
    @pytest.mark.parametrize("question,expected_agent", [
        ("我们需要多少启动资金？", "financial"),
        ("MVP的技术架构如何设计？", "technology"),
        ("如何培训教师使用新系统？", "education"),
        ("试点学校的实施步骤是什么？", "operations"),
        ("我们的品牌定位策略？", "marketing"),
        ("商业模式应该怎么设计？", "strategy"),
    ])
    def test_question_routing(self, agent_coordinator, question, expected_agent):
        """测试问题智能路由"""
        result = agent_coordinator.route_question(question)
        
        assert "primary_advisor" in result
        assert "agent_type" in result
        assert "response" in result
        assert result["agent_type"] == expected_agent
    
    def test_strategy_meeting(self, agent_coordinator):
        """测试战略会议"""
        agenda = "制定北冥智学的商业模式和市场策略"
        context = {"stage": "startup", "resources": "limited"}
        
        result = agent_coordinator.hold_team_meeting("strategy_meeting", agenda, context)
        
        assert result["meeting_type"] == "strategy_meeting"
        assert "strategy" in result["participants"]
        assert "financial" in result["participants"]
        assert "marketing" in result["participants"]
        assert "discussions" in result
        assert "decisions" in result
        assert "action_items" in result
        assert "next_steps" in result
    
    def test_product_meeting(self, agent_coordinator):
        """测试产品会议"""
        agenda = "确定MVP版本的功能范围和技术实现"
        
        result = agent_coordinator.hold_team_meeting("product_meeting", agenda)
        
        assert result["meeting_type"] == "product_meeting"
        assert "technology" in result["participants"]
        assert "education" in result["participants"]
        assert "operations" in result["participants"]
    
    def test_all_hands_meeting(self, agent_coordinator):
        """测试全员会议"""
        agenda = "项目整体进展回顾和下阶段规划"
        
        result = agent_coordinator.hold_team_meeting("all_hands", agenda)
        
        assert result["meeting_type"] == "all_hands"
        assert len(result["participants"]) == 6
        assert all(agent_type in result["participants"] 
                  for agent_type in agent_coordinator.agents.keys())
    
    def test_invalid_meeting_type(self, agent_coordinator):
        """测试无效会议类型"""
        result = agent_coordinator.hold_team_meeting("invalid_meeting", "test agenda")
        
        assert "error" in result
        assert "未知的会议类型" in result["error"]
    
    def test_complex_question_handling(self, agent_coordinator):
        """测试复杂问题处理"""
        # 测试产品发布相关问题
        question = "如何规划我们的产品发布策略和实施计划？"
        
        result = agent_coordinator.handle_complex_question(question)
        
        # 验证返回结构
        assert "question" in result
        assert result["question"] == question
        
        # 如果匹配到复杂模式，应该有协作信息
        if "lead_agent" in result:
            assert "collaborating_agents" in result
            assert "integrated_response" in result
    
    def test_funding_related_complex_question(self, agent_coordinator):
        """测试融资相关复杂问题"""
        question = "我们需要制定融资策略和投资计划"
        
        result = agent_coordinator.handle_complex_question(question)
        
        # 融资相关问题应该触发多Agent协作
        assert isinstance(result, dict)
        assert "question" in result
    
    def test_meeting_outcomes_synthesis(self, agent_coordinator):
        """测试会议结果综合"""
        # Mock讨论结果
        discussions = {
            "谋远": {"analysis": "战略分析", "recommendations": ["建议1", "建议2"]},
            "算筹": {"analysis": "财务分析", "recommendations": ["财务建议"]},
            "品文": {"analysis": "营销分析", "recommendations": ["营销建议"]}
        }
        
        result = agent_coordinator._synthesize_meeting_outcomes("strategy_meeting", discussions)
        
        assert "decisions" in result
        assert "action_items" in result
        assert "next_steps" in result
        assert isinstance(result["decisions"], list)
        assert isinstance(result["action_items"], list)
        assert len(result["decisions"]) > 0
    
    def test_general_consultation_fallback(self, agent_coordinator):
        """测试通用咨询后备方案"""
        # 使用不包含关键词的问题
        question = "你好"
        
        result = agent_coordinator.route_question(question)
        
        # 应该回退到通用咨询
        assert "message" in result or "primary_advisor" in result
        if "suggested_agents" in result:
            assert len(result["suggested_agents"]) == 6
    
    def test_context_passing(self, agent_coordinator):
        """测试上下文传递"""
        question = "技术架构设计"
        context = {
            "project_stage": "MVP",
            "team_size": 5,
            "timeline": "3 months",
            "budget": 500000
        }
        
        result = agent_coordinator.route_question(question, context)
        
        assert "primary_advisor" in result
        assert "response" in result
        # 验证上下文被正确传递（通过检查Agent是否是technology类型）
        assert result["agent_type"] == "technology"
    
    def test_agent_response_quality(self, agent_coordinator):
        """测试Agent响应质量"""
        questions = [
            "如何设计可扩展的技术架构？",
            "初期需要多少资金？",
            "如何进行市场推广？",
            "教师培训计划怎么制定？"
        ]
        
        for question in questions:
            result = agent_coordinator.route_question(question)
            
            # 验证响应质量
            assert "primary_advisor" in result
            assert "response" in result
            assert isinstance(result["response"], dict)
    
    def test_integration_response_structure(self, agent_coordinator):
        """测试整合响应结构"""
        pattern = {
            "pattern": ["产品", "发布"],
            "agents": ["strategy", "technology", "marketing"],
            "lead": "strategy"
        }
        agent_inputs = {
            "strategy": {"analysis": "战略分析"},
            "technology": {"analysis": "技术分析"}, 
            "marketing": {"analysis": "营销分析"}
        }
        
        result = agent_coordinator._integrate_agent_responses(
            "产品发布", pattern, agent_inputs
        )
        
        assert "comprehensive_analysis" in result
        assert "multi_perspective_insights" in result
        assert "integrated_recommendations" in result
        assert "implementation_roadmap" in result
        assert "risk_assessment" in result
        assert "success_metrics" in result
    
    @pytest.mark.slow
    def test_performance_with_multiple_questions(self, agent_coordinator, performance_timer):
        """测试多问题处理性能"""
        questions = [
            "战略定位如何确定？",
            "技术选型建议？",
            "财务规划要点？",
            "运营执行策略？",
            "品牌建设方案？"
        ]
        
        timer = performance_timer.start()
        
        results = []
        for question in questions:
            result = agent_coordinator.route_question(question)
            results.append(result)
        
        timer.stop()
        
        # 验证所有问题都得到了处理
        assert len(results) == len(questions)
        for result in results:
            assert "primary_advisor" in result
        
        # 性能检查（应该在合理时间内完成）
        assert timer.elapsed < 5.0  # 5秒内完成5个问题
    
    def test_error_handling_in_meetings(self, agent_coordinator):
        """测试会议中的错误处理"""
        # 测试空议程
        result = agent_coordinator.hold_team_meeting("strategy_meeting", "")
        assert "discussions" in result
        
        # 测试None上下文
        result = agent_coordinator.hold_team_meeting("product_meeting", "test", None)
        assert "meeting_type" in result
    
    def test_agent_availability(self, agent_coordinator):
        """测试Agent可用性"""
        # 验证所有Agent都正确初始化
        for agent_type, agent in agent_coordinator.agents.items():
            assert agent is not None
            assert hasattr(agent, 'name')
            assert hasattr(agent, 'role')
    
    def test_meeting_template_completeness(self, agent_coordinator):
        """测试会议模板完整性"""
        templates = agent_coordinator.meeting_templates
        
        # 验证每个模板都有正确的Agent配置
        for template_name, participants in templates.items():
            assert isinstance(participants, list)
            assert len(participants) > 0
            # 验证参与者都是有效的Agent类型
            for participant in participants:
                assert participant in agent_coordinator.agents