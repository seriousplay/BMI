"""
战略Agent测试
测试战略官"谋远"的核心功能
"""

import pytest
from unittest.mock import MagicMock, patch

from agents.strategy_agent import StrategyAgent


class TestStrategyAgent:
    """战略Agent测试类"""
    
    def test_agent_initialization(self, strategy_agent):
        """测试Agent初始化"""
        assert strategy_agent.name == "谋远"
        assert strategy_agent.role == "Chief Strategy Agent"
        assert "深谋远虑" in strategy_agent.personality
        assert len(strategy_agent.expertise) > 0
        assert len(strategy_agent.specialization) > 0
    
    def test_analyze_market_position(self, strategy_agent):
        """测试市场定位分析"""
        context = {
            "company_stage": "startup",
            "target_market": "K12教育",
            "competitors": ["作业帮", "猿辅导", "掌门一对一"]
        }
        
        result = strategy_agent.analyze_market_position(context)
        
        assert "core_competitiveness" in result
        assert "market_opportunity" in result
        assert "differentiation_strategy" in result
        assert "entry_strategy" in result
        
        # 验证核心竞争力分析包含关键要素
        competitiveness = result["core_competitiveness"]
        assert isinstance(competitiveness, dict)
        assert "technology_advantage" in competitiveness
    
    def test_design_business_model(self, strategy_agent):
        """测试商业模式设计"""
        resources = {
            "schools": 5,
            "students": 8000,
            "teachers": 100,
            "funding": 500000
        }
        constraints = {
            "timeline": "6 months",
            "budget": 300000,
            "team_size": 15
        }
        
        result = strategy_agent.design_business_model(resources, constraints)
        
        assert "value_proposition" in result
        assert "revenue_streams" in result
        assert "cost_structure" in result
        assert "key_partnerships" in result
        assert "scalability" in result
    
    def test_evaluate_investment_strategy(self, strategy_agent):
        """测试投资策略评估"""
        funding_needs = {
            "mvp_development": 300000,
            "team_expansion": 200000,
            "marketing": 100000
        }
        timeline = "12 months"
        
        result = strategy_agent.evaluate_investment_strategy(funding_needs, timeline)
        
        assert "funding_rounds" in result
        assert "investor_targeting" in result
        assert "valuation_strategy" in result
        assert "risk_mitigation" in result
    
    def test_assess_competitive_landscape(self, strategy_agent):
        """测试竞争格局评估"""
        competitors = [
            {"name": "作业帮", "strength": "用户规模", "weakness": "个性化不足"},
            {"name": "猿辅导", "strength": "AI技术", "weakness": "成本高"},
            {"name": "掌门一对一", "strength": "个性化", "weakness": "规模效应差"}
        ]
        
        result = strategy_agent.assess_competitive_landscape(competitors)
        
        assert "competitor_analysis" in result
        assert "market_gaps" in result
        assert "competitive_moats" in result
        assert "market_positioning" in result
    
    @pytest.mark.parametrize("question,expected_keyword", [
        ("我们的核心竞争壁垒是什么？", "竞争优势"),
        ("如何设计可持续的盈利模式？", "盈利模式"),
        ("第一阶段应该重点突破哪个市场？", "市场突破"),
        ("融资策略应该如何制定？", "融资策略"),
    ])
    def test_provide_strategic_advice(self, strategy_agent, question, expected_keyword):
        """测试战略建议提供"""
        context = {"stage": "MVP", "resources": "limited"}
        
        result = strategy_agent.provide_strategic_advice(question, context)
        
        assert isinstance(result, dict)
        # 验证返回结果包含分析或建议
        assert any(key in result for key in [
            "analysis", "recommendations", "strategic_analysis"
        ])
    
    def test_competitive_advantage_analysis(self, strategy_agent):
        """测试竞争优势分析"""
        context = {"technology": "AI", "market": "education"}
        
        result = strategy_agent._analyze_competitive_advantage(context)
        
        assert isinstance(result, dict)
        assert "technology_advantage" in result
        assert "data_advantage" in result
        assert "network_effect" in result
        assert "brand_advantage" in result
    
    def test_market_opportunity_evaluation(self, strategy_agent):
        """测试市场机会评估"""
        context = {"market": "K12", "technology": "AI"}
        
        result = strategy_agent._evaluate_market_opportunity(context)
        
        assert isinstance(result, dict)
        assert "market_size" in result
        assert "growth_rate" in result
        assert "policy_support" in result
        assert "technology_readiness" in result
    
    def test_general_consultation(self, strategy_agent):
        """测试通用咨询功能"""
        question = "如何在竞争激烈的教育市场中脱颖而出？"
        context = {"competitors": 3, "budget": "limited"}
        
        result = strategy_agent._general_strategic_consultation(question, context)
        
        assert "analysis" in result
        assert "recommendations" in result
        assert "next_steps" in result
        assert "risks" in result
        
        # 验证建议是合理的
        recommendations = result["recommendations"]
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
    
    def test_agent_response_structure(self, strategy_agent):
        """测试Agent响应结构的一致性"""
        questions = [
            "市场定位策略",
            "商业模式设计", 
            "竞争分析",
            "投资规划"
        ]
        
        for question in questions:
            result = strategy_agent.provide_strategic_advice(question)
            
            # 验证响应结构
            assert isinstance(result, dict)
            # 验证包含必要的分析要素
            assert any(key in result for key in [
                "analysis", "recommendations", "strategic_analysis"
            ])
    
    @pytest.mark.slow
    def test_complex_scenario_analysis(self, strategy_agent):
        """测试复杂场景分析"""
        # 模拟复杂的业务场景
        scenario = {
            "market_conditions": "竞争激烈",
            "resources": {"funding": "有限", "team": "小规模", "time": "紧迫"},
            "objectives": ["快速获客", "降低成本", "提升质量"],
            "constraints": ["监管要求", "技术限制", "资金压力"]
        }
        
        question = "在当前条件下，如何制定最优的市场进入策略？"
        
        result = strategy_agent.provide_strategic_advice(question, scenario)
        
        # 验证复杂分析的质量
        assert isinstance(result, dict)
        assert len(str(result)) > 100  # 确保回复有足够的深度
    
    def test_error_handling(self, strategy_agent):
        """测试错误处理"""
        # 测试空输入
        result = strategy_agent.provide_strategic_advice("", None)
        assert isinstance(result, dict)
        
        # 测试无效上下文
        result = strategy_agent.provide_strategic_advice("战略问题", "invalid_context")
        assert isinstance(result, dict)
    
    def test_consistency_across_calls(self, strategy_agent):
        """测试多次调用的一致性"""
        question = "我们的核心竞争优势是什么？"
        context = {"stage": "startup", "focus": "AI教育"}
        
        results = []
        for _ in range(3):
            result = strategy_agent.provide_strategic_advice(question, context)
            results.append(result)
        
        # 验证结构一致性（内容可能不同，但结构应该一致）
        for result in results:
            assert isinstance(result, dict)
            # 确保都包含关键分析要素
            assert any(key in result for key in [
                "analysis", "recommendations", "strategic_analysis"
            ])