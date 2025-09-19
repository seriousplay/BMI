"""
北冥智学 - 核心Agent团队
六个专业Agent构成的虚拟合伙人团队
"""

from .strategy_agent import StrategyAgent
from .technology_agent import TechnologyAgent
from .education_agent import EducationAgent
from .operations_agent import OperationsAgent
from .financial_agent import FinancialAgent
from .marketing_agent import MarketingAgent
from .agent_coordinator import AgentCoordinator

__all__ = [
    'StrategyAgent',
    'TechnologyAgent', 
    'EducationAgent',
    'OperationsAgent',
    'FinancialAgent',
    'MarketingAgent',
    'AgentCoordinator'
]

# Agent信息字典
AGENT_INFO = {
    "strategy": {
        "name": "谋远",
        "title": "Chief Strategy Agent",
        "emoji": "🎯",
        "personality": "深谋远虑、大局观强、理性冷静",
        "expertise": "战略规划、商业模式、市场定位"
    },
    "technology": {
        "name": "智臻", 
        "title": "Chief Technology Agent",
        "emoji": "💻",
        "personality": "严谨专业、追求极致、创新驱动",
        "expertise": "AI技术、系统架构、产品开发"
    },
    "education": {
        "name": "育心",
        "title": "Chief Education Agent", 
        "emoji": "📚",
        "personality": "教育情怀深、以人为本、实践经验丰富",
        "expertise": "教学设计、课程开发、教师培训"
    },
    "operations": {
        "name": "行知",
        "title": "Chief Operations Agent",
        "emoji": "⚡",
        "personality": "执行力强、细节导向、结果驱动", 
        "expertise": "项目管理、运营执行、质量控制"
    },
    "financial": {
        "name": "算筹",
        "title": "Chief Financial Agent",
        "emoji": "💰", 
        "personality": "精打细算、风险意识强、数据敏感",
        "expertise": "财务模型、成本控制、融资策略"
    },
    "marketing": {
        "name": "品文",
        "title": "Chief Marketing Agent",
        "emoji": "📱",
        "personality": "创意十足、善于沟通、品牌意识强",
        "expertise": "品牌建设、市场推广、用户增长"
    }
}

def get_agent_info(agent_type: str):
    """获取Agent信息"""
    return AGENT_INFO.get(agent_type, {})

def list_all_agents():
    """列出所有Agent"""
    return [
        f"{info['emoji']} {info['name']} - {info['title']}"
        for info in AGENT_INFO.values()
    ]