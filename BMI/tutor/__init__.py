"""
北冥智学 AI导师模块

专注于AI驱动的个性化学习辅导功能，包括：
- AI导师核心功能
- 学习者分析
- 对话管理
- 工具函数

导出主要模块以便外部使用
"""

from .ai_tutor import (
    get_hybrid_ai_response,
    get_socratic_ai_response, 
    get_optimized_hybrid_ai_response,
    generate_socratic_response
)

from .learner_analysis import (
    analyze_learner_response,
    detect_emotional_state_advanced,
    update_learner_profile_from_hybrid,
    detect_subject_advanced,
    classify_learner_response,
    assess_understanding_level,
    identify_difficulties,
    assess_cognitive_load,
    analyze_question_type
)

from .conversation import (
    get_or_create_learner_profile,
    get_conversation_history,
    update_learner_profile,
    save_conversation_turn,
    format_conversation_history
)

__all__ = [
    # AI导师核心功能
    'get_hybrid_ai_response',
    'get_socratic_ai_response', 
    'get_optimized_hybrid_ai_response',
    'generate_socratic_response',
    
    # 学习者分析功能
    'analyze_learner_response',
    'detect_emotional_state_advanced', 
    'update_learner_profile_from_hybrid',
    'detect_subject_advanced',
    'classify_learner_response',
    'assess_understanding_level',
    'identify_difficulties',
    'assess_cognitive_load',
    'analyze_question_type',
    
    # 对话管理功能
    'get_or_create_learner_profile',
    'get_conversation_history',
    'update_learner_profile',
    'save_conversation_turn',
    'format_conversation_history'
]