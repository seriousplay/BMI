"""
北冥智学 - Agent团队演示
展示6个核心Agent的协作能力
"""

from agent_coordinator import AgentCoordinator
from . import AGENT_INFO, list_all_agents

def main_demo():
    """主演示程序"""
    print("🐋 欢迎来到北冥智学 - 核心Agent团队")
    print("=" * 50)
    print("让每个孩子在AI赋能下，实现从鲲到鹏的蜕变")
    print()
    
    # 显示团队介绍
    print("📋 核心Agent团队介绍:")
    for agent_type, info in AGENT_INFO.items():
        print(f"  {info['emoji']} {info['name']} - {info['title']}")
        print(f"     性格: {info['personality']}")
        print(f"     专长: {info['expertise']}")
        print()
    
    # 初始化协调器
    coordinator = AgentCoordinator()
    
    # 演示场景
    demo_scenarios = [
        {
            "title": "战略规划会议",
            "type": "strategy_meeting",
            "agenda": "制定北冥智学的市场进入策略和商业模式",
            "description": "谋远、算筹、品文协作制定整体战略"
        },
        {
            "title": "产品开发会议", 
            "type": "product_meeting",
            "agenda": "确定MVP版本的功能范围和技术实现",
            "description": "智臻、育心、行知协作规划产品开发"
        },
        {
            "title": "试点实施会议",
            "type": "implementation_meeting", 
            "agenda": "规划首批试点学校的具体实施方案",
            "description": "行知、育心、智臻协作制定实施计划"
        }
    ]
    
    # 运行演示场景
    for i, scenario in enumerate(demo_scenarios, 1):
        print(f"🎬 场景 {i}: {scenario['title']}")
        print(f"📝 会议议题: {scenario['agenda']}")
        print(f"👥 参与说明: {scenario['description']}")
        print()
        
        # 召开会议
        meeting_result = coordinator.hold_team_meeting(
            scenario["type"],
            scenario["agenda"]
        )
        
        # 显示会议结果
        print("💬 主要讨论:")
        for agent_name, discussion in meeting_result["discussions"].items():
            print(f"  {agent_name}: {discussion.get('analysis', '提供专业建议')}")
        
        print("\n✅ 会议决策:")
        for decision in meeting_result["decisions"][:3]:  # 显示前3个决策
            print(f"  • {decision}")
        
        print("\n📋 行动项目:")
        for action in meeting_result["action_items"][:3]:  # 显示前3个行动项
            print(f"  • {action}")
        
        print("\n" + "="*60 + "\n")
    
    # 智能问答演示
    print("🤖 智能问答演示")
    demo_questions = [
        "我们需要多少启动资金？",
        "MVP的技术架构应该如何设计？", 
        "如何培训教师使用新系统？",
        "试点学校的实施步骤是什么？",
        "如何建立我们的品牌知名度？"
    ]
    
    for question in demo_questions:
        print(f"\n❓ 问题: {question}")
        result = coordinator.route_question(question)
        agent_info = AGENT_INFO.get(result["agent_type"], {})
        print(f"🎯 主要顾问: {agent_info.get('emoji', '')} {result['primary_advisor']}")
        
        # 显示建议摘要
        response = result["response"]
        if isinstance(response, dict):
            if "recommendations" in response:
                print(f"💡 核心建议: {response['recommendations'][0] if response['recommendations'] else '提供专业建议'}")
            elif "analysis" in response:
                print(f"📊 分析观点: {response['analysis']}")
            else:
                print(f"🔍 专业见解: 提供详细的专业分析和建议")
    
    print("\n" + "="*60)
    print("🎉 演示完成！")
    print("北冥智学Agent团队已准备就绪，")
    print("随时为您的教育创新之旅提供全方位支持！")

if __name__ == "__main__":
    main_demo()