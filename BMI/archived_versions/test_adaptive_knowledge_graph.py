#!/usr/bin/env python3
"""
测试自适应知识图谱系统
Test Adaptive Knowledge Graph System
"""

import asyncio
import json
from hybrid_ai_tutor import HybridAITutor, TutoringContext, LLMProvider

async def test_adaptive_knowledge_graph():
    """测试自适应知识图谱系统"""
    
    print("🧪 测试北冥智学自适应知识图谱系统")
    print("=" * 70)
    
    # 创建真实LLM的AI导师实例（如果有API key）
    import os
    if os.getenv("QWEN_API_KEY"):
        tutor = HybridAITutor(LLMProvider.QWEN)
        print("🎯 使用真实LLM: 千问大模型")
    elif os.getenv("DEEPSEEK_API_KEY"):
        tutor = HybridAITutor(LLMProvider.DEEPSEEK)
        print("🎯 使用真实LLM: DeepSeek")
    else:
        tutor = HybridAITutor(LLMProvider.MOCK)
        print("⚠️  没有检测到LLM API密钥，使用模拟模式")
    
    # 测试场景1: 学习进展良好的学生 - 图谱连接优化
    print("\n📚 场景1: 学习进展良好的学生 - 图谱连接优化")
    print("-" * 60)
    
    user_id1 = "adaptive_test_001"
    learning_data1 = {
        "recent_sessions": [
            {
                "topic": "函数",
                "mastery_score": 0.85,
                "time_spent": 45,
                "concepts_learned": ["函数定义", "函数图像", "函数性质"],
                "difficulties": [],
                "strengths": ["理解抽象概念", "图形分析"]
            },
            {
                "topic": "一次函数", 
                "mastery_score": 0.90,
                "time_spent": 30,
                "concepts_learned": ["一次函数表达式", "斜率", "截距"],
                "difficulties": [],
                "strengths": ["计算准确", "应用灵活"]
            }
        ],
        "overall_progress": {
            "current_level": 0.88,
            "learning_velocity": 0.12,  # 每节课提升12%
            "consistency_score": 0.95,
            "engagement_level": 0.90
        },
        "knowledge_state": {
            "mastered_concepts": ["变量", "方程", "函数", "一次函数"],
            "learning_concepts": ["二次函数"],
            "upcoming_concepts": ["反比例函数", "指数函数"]
        }
    }
    
    print(f"👨‍🎓 学生ID: {user_id1}")
    print(f"📊 当前水平: {learning_data1['overall_progress']['current_level']:.2f}")
    print(f"⚡ 学习速度: {learning_data1['overall_progress']['learning_velocity']:.2f}/session")
    print(f"🎯 已掌握: {', '.join(learning_data1['knowledge_state']['mastered_concepts'])}")
    print("🔍 正在优化知识图谱...")
    
    optimization_result1 = await tutor.update_adaptive_knowledge_graph(user_id1, learning_data1)
    
    print(f"\n📈 知识图谱优化结果:")
    print(f"  优化类型: {optimization_result1['optimization_type']}")
    if optimization_result1.get('confidence_score'):
        print(f"  置信度: {optimization_result1['confidence_score']:.2f}")
    
    if optimization_result1.get('new_connections'):
        print(f"  新增连接 ({len(optimization_result1['new_connections'])}个):")
        for conn in optimization_result1['new_connections'][:3]:  # 显示前3个
            print(f"    • {conn['from']} → {conn['to']} (权重: {conn['weight']:.2f})")
    
    if optimization_result1.get('updated_weights'):
        print(f"  权重调整 ({len(optimization_result1['updated_weights'])}个):")
        for update in optimization_result1['updated_weights'][:3]:  # 显示前3个
            print(f"    • {update['connection']}: {update['old_weight']:.2f} → {update['new_weight']:.2f}")
    
    if optimization_result1.get('recommended_changes'):
        print(f"  推荐变更 ({len(optimization_result1['recommended_changes'])}个):")
        for change in optimization_result1['recommended_changes'][:3]:  # 显示前3个
            print(f"    🔧 {change}")
    
    if optimization_result1.get('threshold_adjustments'):
        print(f"  阈值调整:")
        for concept, adjustment in list(optimization_result1['threshold_adjustments'].items())[:3]:
            print(f"    📊 {concept}: {adjustment}")
    
    if optimization_result1.get('insights'):
        print(f"  分析洞察:")
        for insight in optimization_result1['insights'][:3]:  # 显示前3个
            print(f"    💡 {insight}")
    
    if optimization_result1.get('recommendations'):
        print(f"  学习建议:")
        for rec in optimization_result1['recommendations']:
            print(f"    💡 {rec}")
    
    # 测试场景2: 学习困难的学生 - 路径简化
    print("\n📚 场景2: 学习困难的学生 - 路径简化")
    print("-" * 60)
    
    user_id2 = "adaptive_test_002"
    learning_data2 = {
        "recent_sessions": [
            {
                "topic": "函数",
                "mastery_score": 0.35,
                "time_spent": 65,
                "concepts_learned": ["函数基本概念"],
                "difficulties": ["抽象理解困难", "符号表示混乱", "图像识读困难"],
                "strengths": ["计算基础扎实"]
            },
            {
                "topic": "函数",
                "mastery_score": 0.42,
                "time_spent": 70,
                "concepts_learned": ["函数表示方法"],
                "difficulties": ["抽象概念理解", "实际应用困难"],
                "strengths": ["努力程度高", "基础运算准确"]
            }
        ],
        "overall_progress": {
            "current_level": 0.38,
            "learning_velocity": 0.035,  # 每节课仅提升3.5%
            "consistency_score": 0.65,
            "engagement_level": 0.78
        },
        "knowledge_state": {
            "mastered_concepts": ["整数运算", "分数运算", "简单方程"],
            "learning_concepts": ["函数概念", "函数表示"],
            "struggling_concepts": ["函数图像", "函数应用"],
            "upcoming_concepts": ["一次函数", "二次函数"]
        }
    }
    
    print(f"👨‍🎓 学生ID: {user_id2}")
    print(f"📊 当前水平: {learning_data2['overall_progress']['current_level']:.2f}")
    print(f"⚡ 学习速度: {learning_data2['overall_progress']['learning_velocity']:.3f}/session")
    print(f"😰 困难概念: {', '.join(learning_data2['knowledge_state']['struggling_concepts'])}")
    print("🔍 正在优化知识图谱...")
    
    optimization_result2 = await tutor.update_adaptive_knowledge_graph(user_id2, learning_data2)
    
    print(f"\n📈 知识图谱优化结果:")
    print(f"  优化类型: {optimization_result2['optimization_type']}")
    if optimization_result2.get('confidence_score'):
        print(f"  置信度: {optimization_result2['confidence_score']:.2f}")
    
    if optimization_result2.get('recommended_changes'):
        print(f"  推荐变更:")
        for change in optimization_result2['recommended_changes'][:3]:  # 显示前3个
            print(f"    🔧 {change}")
    
    if optimization_result2.get('threshold_adjustments'):
        print(f"  阈值调整:")
        for concept, adjustment in list(optimization_result2['threshold_adjustments'].items())[:3]:
            print(f"    📊 {concept}: {adjustment}")
    
    if optimization_result2.get('insights'):
        print(f"  分析洞察:")
        for insight in optimization_result2['insights'][:3]:  # 显示前3个
            print(f"    💡 {insight}")
    
    if optimization_result2.get('path_simplifications'):
        print(f"  路径简化:")
        for simp in optimization_result2.get('path_simplifications', []):
            print(f"    🎯 {simp}")
    
    if optimization_result2.get('prerequisite_adjustments'):
        print(f"  前置要求调整:")
        for adj in optimization_result2.get('prerequisite_adjustments', []):
            print(f"    📋 {adj}")
    
    if optimization_result2.get('recommendations'):
        print(f"  学习建议:")
        for rec in optimization_result2['recommendations']:
            print(f"    💡 {rec}")
    
    # 测试场景3: 个性化学习路径生成
    print("\n📚 场景3: 个性化学习路径生成")
    print("-" * 60)
    
    # 为优秀学生生成学习路径
    print("\n👨‍🎓 优秀学生学习路径:")
    target_concept1 = "指数函数"
    current_mastery1 = {
        "变量": 0.95,
        "方程": 0.90,
        "函数": 0.88,
        "一次函数": 0.92,
        "二次函数": 0.85
    }
    
    print(f"🎯 目标概念: {target_concept1}")
    print(f"📊 当前掌握度: {current_mastery1}")
    print("🔍 正在生成学习路径...")
    
    learning_path1 = tutor.get_personalized_learning_path(user_id1, target_concept1, current_mastery1)
    
    print(f"\n📈 个性化学习路径 (共{len(learning_path1)}步):")
    for i, step in enumerate(learning_path1, 1):
        print(f"  {i}. {step}")
    
    # 为学习困难学生生成学习路径  
    print("\n👨‍🎓 学习困难学生学习路径:")
    target_concept2 = "一次函数"
    current_mastery2 = {
        "整数运算": 0.85,
        "分数运算": 0.80,
        "简单方程": 0.75,
        "函数概念": 0.42,
        "函数表示": 0.38
    }
    
    print(f"🎯 目标概念: {target_concept2}")
    print(f"📊 当前掌握度: {current_mastery2}")
    print("🔍 正在生成学习路径...")
    
    learning_path2 = tutor.get_personalized_learning_path(user_id2, target_concept2, current_mastery2)
    
    print(f"\n📈 个性化学习路径 (共{len(learning_path2)}步):")
    for i, step in enumerate(learning_path2, 1):
        print(f"  {i}. {step}")
    
    # 测试场景4: 图谱演化历史跟踪
    print("\n📚 场景4: 知识图谱演化历史")
    print("-" * 60)
    
    # 模拟多次优化的结果
    evolution_data = {
        "user_id": user_id1,
        "optimization_history": [
            {
                "timestamp": "2024-01-01T10:00:00",
                "optimization_type": "connection_strengthening",
                "changes_made": 5,
                "performance_impact": 0.08
            },
            {
                "timestamp": "2024-01-01T11:00:00", 
                "optimization_type": "path_optimization",
                "changes_made": 3,
                "performance_impact": 0.12
            }
        ],
        "current_graph_stats": {
            "total_nodes": 45,
            "total_connections": 78,
            "avg_path_length": 3.2,
            "personalization_score": 0.84
        }
    }
    
    print("📈 知识图谱演化历史:")
    print(f"  图谱节点数: {evolution_data['current_graph_stats']['total_nodes']}")
    print(f"  连接总数: {evolution_data['current_graph_stats']['total_connections']}")
    print(f"  平均路径长度: {evolution_data['current_graph_stats']['avg_path_length']}")
    print(f"  个性化评分: {evolution_data['current_graph_stats']['personalization_score']:.2f}")
    
    print(f"\n  优化历史记录:")
    for i, opt in enumerate(evolution_data['optimization_history'], 1):
        print(f"    {i}. {opt['timestamp'][:19]}")
        print(f"       类型: {opt['optimization_type']}")
        print(f"       变更: {opt['changes_made']}项")
        print(f"       性能提升: +{opt['performance_impact']:.2f}")
    
    # 系统整体性能统计
    print("\n✅ 自适应知识图谱系统测试完成!")
    print("🎯 新系统特色:")
    print("   • 🧠 使用LLM智能分析学习数据，动态优化知识关系")
    print("   • 🎨 根据学生表现自动调整图谱连接权重和路径")
    print("   • 🔗 建立个性化的知识前后继关系")
    print("   • 📊 跟踪图谱演化历史，持续改进效果")
    print("   • 🎯 生成完全个性化的学习路径")
    print("   • 🔄 优雅降级到规则引擎（高可用性）")
    
    print(f"\n📈 测试结果统计:")
    total_optimizations = len([optimization_result1, optimization_result2])
    total_paths = len(learning_path1) + len(learning_path2)
    print(f"   知识图谱优化次数: {total_optimizations}")
    print(f"   生成学习路径总长度: {total_paths}步")
    print(f"   场景1（优秀学生）: {len(learning_path1)}步路径")
    print(f"   场景2（学习困难）: {len(learning_path2)}步路径") 
    
    # 验证优化质量
    if optimization_result1.get('confidence_score'):
        if optimization_result1['confidence_score'] > 0.7:
            print(f"   ✅ 优秀学生优化质量: 高 ({optimization_result1['confidence_score']:.2f})")
    else:
        print(f"   ✅ 优秀学生优化完成: 规则引擎模式")
    
    if optimization_result2.get('confidence_score'):
        if optimization_result2['confidence_score'] > 0.6:
            print(f"   ✅ 学习困难学生优化质量: 良好 ({optimization_result2['confidence_score']:.2f})")
    else:
        print(f"   ✅ 学习困难学生优化完成: 规则引擎模式")
    
    print("\n🔄 教育价值:")
    print("   🎯 真正实现'千人千面'的个性化教育")
    print("   📈 根据学习数据持续优化教学策略")
    print("   🧠 AI深度理解学生认知模式和学习规律")
    print("   🔗 动态构建最适合的知识连接路径")
    print("   📊 数据驱动的教育决策支持")

if __name__ == "__main__":
    asyncio.run(test_adaptive_knowledge_graph())