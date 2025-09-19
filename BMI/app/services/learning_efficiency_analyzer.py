"""
学习效率分析引擎
Learning Efficiency Analyzer Engine

核心功能：
1. 实时学习效率计算
2. 个性化学习模式识别
3. 瓶颈诊断与优化建议
4. 同龄人对比分析
5. 学习路径智能调整
"""

import asyncio
import logging
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Any, Tuple
from decimal import Decimal
from dataclasses import dataclass
import statistics

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.models.student_growth_companion import (
    LearningSession, 
    DailyLearningGoal, 
    LearningChallenge,
    LearningEfficiencyMetrics,
    PersonalizedLearningPath,
    StudentGrowthSummary,
    LearningGoalStatus,
    ChallengeType,
    ChallengeLevel
)
from app.core.database import get_db
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


@dataclass
class EfficiencyAnalysisResult:
    """效率分析结果"""
    overall_efficiency: float
    time_optimization_potential: float
    learning_velocity: float
    retention_rate: float
    bottlenecks: List[Dict[str, Any]]
    recommendations: List[Dict[str, Any]]
    peer_comparison: Dict[str, float]
    trend_analysis: Dict[str, Any]


@dataclass 
class LearningPattern:
    """学习模式"""
    pattern_type: str
    confidence: float
    description: str
    supporting_evidence: List[str]
    optimization_suggestions: List[str]


class LearningEfficiencyAnalyzer:
    """学习效率分析器"""
    
    def __init__(self, db: AsyncSession, ai_service: AIService):
        self.db = db
        self.ai_service = ai_service
        
    async def analyze_student_efficiency(
        self, 
        student_id: str,
        analysis_period_days: int = 30,
        include_peer_comparison: bool = True
    ) -> EfficiencyAnalysisResult:
        """分析学生学习效率"""
        logger.info(f"开始分析学生 {student_id} 的学习效率")
        
        # 获取分析期间的数据
        end_date = date.today()
        start_date = end_date - timedelta(days=analysis_period_days)
        
        # 并行获取所需数据
        sessions_data, goals_data, challenges_data, efficiency_data = await asyncio.gather(
            self._get_learning_sessions(student_id, start_date, end_date),
            self._get_learning_goals(student_id, start_date, end_date),
            self._get_learning_challenges(student_id, start_date, end_date),
            self._get_efficiency_metrics(student_id, start_date, end_date)
        )
        
        # 基础效率计算
        basic_efficiency = await self._calculate_basic_efficiency(sessions_data, goals_data)
        
        # 学习速度分析
        learning_velocity = await self._calculate_learning_velocity(sessions_data, goals_data)
        
        # 知识保持率分析
        retention_rate = await self._estimate_retention_rate(student_id, sessions_data)
        
        # 瓶颈识别
        bottlenecks = await self._identify_bottlenecks(sessions_data, challenges_data)
        
        # 生成优化建议
        recommendations = await self._generate_optimization_recommendations(
            student_id, sessions_data, goals_data, challenges_data, bottlenecks
        )
        
        # 同龄人对比（如果启用）
        peer_comparison = {}
        if include_peer_comparison:
            peer_comparison = await self._compare_with_peers(student_id, basic_efficiency)
        
        # 趋势分析
        trend_analysis = await self._analyze_efficiency_trends(student_id, start_date, end_date)
        
        return EfficiencyAnalysisResult(
            overall_efficiency=basic_efficiency,
            time_optimization_potential=await self._calculate_optimization_potential(bottlenecks),
            learning_velocity=learning_velocity,
            retention_rate=retention_rate,
            bottlenecks=bottlenecks,
            recommendations=recommendations,
            peer_comparison=peer_comparison,
            trend_analysis=trend_analysis
        )
    
    async def _get_learning_sessions(self, student_id: str, start_date: date, end_date: date) -> List[LearningSession]:
        """获取学习会话数据"""
        query = select(LearningSession).where(
            and_(
                LearningSession.student_id == student_id,
                LearningSession.session_date >= start_date,
                LearningSession.session_date <= end_date
            )
        ).order_by(LearningSession.session_date)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _get_learning_goals(self, student_id: str, start_date: date, end_date: date) -> List[DailyLearningGoal]:
        """获取学习目标数据"""
        query = select(DailyLearningGoal).where(
            and_(
                DailyLearningGoal.student_id == student_id,
                DailyLearningGoal.goal_date >= start_date,
                DailyLearningGoal.goal_date <= end_date
            )
        ).order_by(DailyLearningGoal.goal_date)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _get_learning_challenges(self, student_id: str, start_date: date, end_date: date) -> List[LearningChallenge]:
        """获取学习挑战数据"""
        query = select(LearningChallenge).where(
            and_(
                LearningChallenge.student_id == student_id,
                LearningChallenge.identified_date >= start_date,
                LearningChallenge.identified_date <= end_date
            )
        ).order_by(LearningChallenge.identified_date)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _get_efficiency_metrics(self, student_id: str, start_date: date, end_date: date) -> List[LearningEfficiencyMetrics]:
        """获取历史效率指标"""
        query = select(LearningEfficiencyMetrics).where(
            and_(
                LearningEfficiencyMetrics.student_id == student_id,
                LearningEfficiencyMetrics.metric_date >= start_date,
                LearningEfficiencyMetrics.metric_date <= end_date
            )
        ).order_by(LearningEfficiencyMetrics.metric_date)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _calculate_basic_efficiency(self, sessions: List[LearningSession], goals: List[DailyLearningGoal]) -> float:
        """计算基础学习效率"""
        if not sessions or not goals:
            return 0.0
        
        # 计算目标完成效率
        completed_goals = len([g for g in goals if g.status == LearningGoalStatus.COMPLETED])
        goal_completion_rate = completed_goals / len(goals) if goals else 0.0
        
        # 计算时间效率
        total_expected_time = sum(g.expected_duration_minutes or 0 for g in goals)
        total_actual_time = sum(g.actual_duration_minutes or 0 for g in goals if g.actual_duration_minutes)
        
        time_efficiency = total_expected_time / total_actual_time if total_actual_time > 0 else 1.0
        time_efficiency = min(time_efficiency, 2.0)  # 限制最大值
        
        # 计算理解程度效率
        comprehension_scores = [s.comprehension_level for s in sessions if s.comprehension_level is not None]
        avg_comprehension = statistics.mean(comprehension_scores) if comprehension_scores else 0.5
        
        # 综合效率计算
        efficiency = (goal_completion_rate * 0.4 + time_efficiency * 0.3 + avg_comprehension * 0.3)
        return min(efficiency, 1.0)
    
    async def _calculate_learning_velocity(self, sessions: List[LearningSession], goals: List[DailyLearningGoal]) -> float:
        """计算学习速度（概念/小时）"""
        if not sessions:
            return 0.0
        
        total_concepts = 0
        total_hours = 0
        
        for session in sessions:
            if session.duration_minutes:
                total_hours += session.duration_minutes / 60.0
                
                # 从AI分析结果中提取学会的概念数
                if session.concept_mastery:
                    concepts = session.concept_mastery.get('concepts_learned', 0)
                    total_concepts += concepts
        
        return total_concepts / total_hours if total_hours > 0 else 0.0
    
    async def _estimate_retention_rate(self, student_id: str, sessions: List[LearningSession]) -> float:
        """估算知识保持率"""
        if not sessions:
            return 0.0
        
        # 获取更早期的学习记录进行对比
        early_date = min(s.session_date for s in sessions) - timedelta(days=30)
        earlier_sessions = await self._get_learning_sessions(
            student_id, early_date, min(s.session_date for s in sessions)
        )
        
        if not earlier_sessions:
            return 0.8  # 默认保持率
        
        # 计算重复概念的掌握情况
        current_topics = set()
        earlier_topics = set()
        
        for session in sessions:
            if session.topic:
                current_topics.add(session.topic)
        
        for session in earlier_sessions:
            if session.topic:
                earlier_topics.add(session.topic)
        
        overlapping_topics = current_topics & earlier_topics
        if not overlapping_topics:
            return 0.8
        
        # 分析重复主题的理解程度变化
        retention_scores = []
        for topic in overlapping_topics:
            current_comprehension = [
                s.comprehension_level for s in sessions 
                if s.topic == topic and s.comprehension_level is not None
            ]
            earlier_comprehension = [
                s.comprehension_level for s in earlier_sessions
                if s.topic == topic and s.comprehension_level is not None
            ]
            
            if current_comprehension and earlier_comprehension:
                current_avg = statistics.mean(current_comprehension)
                earlier_avg = statistics.mean(earlier_comprehension)
                retention_score = current_avg / earlier_avg if earlier_avg > 0 else 1.0
                retention_scores.append(min(retention_score, 1.0))
        
        return statistics.mean(retention_scores) if retention_scores else 0.8
    
    async def _identify_bottlenecks(self, sessions: List[LearningSession], challenges: List[LearningChallenge]) -> List[Dict[str, Any]]:
        """识别学习瓶颈"""
        bottlenecks = []
        
        # 时间瓶颈分析
        time_bottlenecks = await self._identify_time_bottlenecks(sessions)
        bottlenecks.extend(time_bottlenecks)
        
        # 理解瓶颈分析
        comprehension_bottlenecks = await self._identify_comprehension_bottlenecks(sessions)
        bottlenecks.extend(comprehension_bottlenecks)
        
        # 挑战模式分析
        challenge_bottlenecks = await self._identify_challenge_patterns(challenges)
        bottlenecks.extend(challenge_bottlenecks)
        
        return bottlenecks
    
    async def _identify_time_bottlenecks(self, sessions: List[LearningSession]) -> List[Dict[str, Any]]:
        """识别时间相关瓶颈"""
        bottlenecks = []
        
        # 按主题分组分析学习时间
        topic_times = {}
        for session in sessions:
            if session.topic and session.duration_minutes:
                if session.topic not in topic_times:
                    topic_times[session.topic] = []
                topic_times[session.topic].append(session.duration_minutes)
        
        # 识别耗时异常的主题
        for topic, times in topic_times.items():
            if len(times) >= 3:  # 至少3次记录才进行分析
                avg_time = statistics.mean(times)
                std_time = statistics.stdev(times) if len(times) > 1 else 0
                
                # 如果平均时间过长或变异度过大
                if avg_time > 120 or (std_time > 0 and std_time / avg_time > 0.5):
                    bottlenecks.append({
                        'type': 'time_inefficiency',
                        'topic': topic,
                        'average_time': avg_time,
                        'variability': std_time / avg_time if avg_time > 0 else 0,
                        'severity': 'high' if avg_time > 180 else 'medium',
                        'description': f'主题"{topic}"的学习时间过长或不稳定'
                    })
        
        return bottlenecks
    
    async def _identify_comprehension_bottlenecks(self, sessions: List[LearningSession]) -> List[Dict[str, Any]]:
        """识别理解相关瓶颈"""
        bottlenecks = []
        
        # 按学科分组分析理解程度
        subject_comprehension = {}
        for session in sessions:
            if session.subject and session.comprehension_level is not None:
                if session.subject not in subject_comprehension:
                    subject_comprehension[session.subject] = []
                subject_comprehension[session.subject].append(session.comprehension_level)
        
        # 识别理解程度低的学科
        for subject, levels in subject_comprehension.items():
            avg_level = statistics.mean(levels)
            if avg_level < 0.6:  # 理解程度低于60%
                bottlenecks.append({
                    'type': 'comprehension_difficulty',
                    'subject': subject,
                    'average_comprehension': avg_level,
                    'severity': 'high' if avg_level < 0.4 else 'medium',
                    'description': f'学科"{subject}"的理解程度偏低'
                })
        
        return bottlenecks
    
    async def _identify_challenge_patterns(self, challenges: List[LearningChallenge]) -> List[Dict[str, Any]]:
        """识别挑战模式瓶颈"""
        bottlenecks = []
        
        # 统计挑战类型分布
        challenge_counts = {}
        unresolved_challenges = []
        
        for challenge in challenges:
            challenge_type = challenge.challenge_type
            if challenge_type not in challenge_counts:
                challenge_counts[challenge_type] = 0
            challenge_counts[challenge_type] += 1
            
            if not challenge.is_resolved:
                unresolved_challenges.append(challenge)
        
        # 识别高频挑战类型
        total_challenges = len(challenges)
        for challenge_type, count in challenge_counts.items():
            frequency = count / total_challenges if total_challenges > 0 else 0
            if frequency > 0.3:  # 超过30%的挑战都是同一类型
                bottlenecks.append({
                    'type': 'recurring_challenge',
                    'challenge_type': challenge_type.value,
                    'frequency': frequency,
                    'count': count,
                    'severity': 'high' if frequency > 0.5 else 'medium',
                    'description': f'反复出现{challenge_type.value}类型的挑战'
                })
        
        # 识别长期未解决的挑战
        if unresolved_challenges:
            high_priority_unresolved = [
                c for c in unresolved_challenges 
                if c.level in [ChallengeLevel.HIGH, ChallengeLevel.CRITICAL]
            ]
            
            if high_priority_unresolved:
                bottlenecks.append({
                    'type': 'persistent_challenges',
                    'count': len(high_priority_unresolved),
                    'challenges': [
                        {'title': c.title, 'type': c.challenge_type.value, 'level': c.level.value}
                        for c in high_priority_unresolved[:3]  # 只显示前3个
                    ],
                    'severity': 'critical',
                    'description': f'存在{len(high_priority_unresolved)}个未解决的高优先级挑战'
                })
        
        return bottlenecks
    
    async def _generate_optimization_recommendations(
        self, 
        student_id: str,
        sessions: List[LearningSession], 
        goals: List[DailyLearningGoal],
        challenges: List[LearningChallenge],
        bottlenecks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """生成优化建议"""
        recommendations = []
        
        # 基于瓶颈生成针对性建议
        for bottleneck in bottlenecks:
            if bottleneck['type'] == 'time_inefficiency':
                recommendations.append({
                    'type': 'time_management',
                    'priority': 'high',
                    'title': '优化时间分配',
                    'description': f'针对"{bottleneck["topic"]}"主题，建议采用番茄工作法，分解为25分钟的学习块',
                    'specific_actions': [
                        '设定明确的25分钟学习目标',
                        '使用计时器严格控制学习时间',
                        '每25分钟后休息5分钟',
                        '记录每个时间块的学习成果'
                    ],
                    'expected_improvement': '学习时间减少20-30%'
                })
            
            elif bottleneck['type'] == 'comprehension_difficulty':
                recommendations.append({
                    'type': 'learning_strategy',
                    'priority': 'high',
                    'title': '改善理解策略',
                    'description': f'针对"{bottleneck["subject"]}"学科理解困难，建议采用多感官学习方法',
                    'specific_actions': [
                        '使用思维导图整理知识结构',
                        '通过实例和类比理解抽象概念',
                        '定期进行自我解释练习',
                        '寻求多种资源和视角'
                    ],
                    'expected_improvement': '理解程度提升15-25%'
                })
            
            elif bottleneck['type'] == 'recurring_challenge':
                challenge_type = bottleneck['challenge_type']
                recommendations.append({
                    'type': 'challenge_resolution',
                    'priority': 'medium',
                    'title': f'解决{challenge_type}挑战',
                    'description': f'针对反复出现的{challenge_type}问题，建议制定系统性解决方案',
                    'specific_actions': await self._get_challenge_specific_actions(challenge_type),
                    'expected_improvement': '减少50%的类似挑战'
                })
        
        # 基于学习模式生成建议
        learning_patterns = await self._identify_learning_patterns(sessions)
        for pattern in learning_patterns:
            if pattern.confidence > 0.7:
                recommendations.extend(pattern.optimization_suggestions)
        
        # 使用AI生成个性化建议
        ai_recommendations = await self._generate_ai_recommendations(
            student_id, sessions, goals, challenges, bottlenecks
        )
        recommendations.extend(ai_recommendations)
        
        # 按优先级排序
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        recommendations.sort(key=lambda x: priority_order.get(x.get('priority', 'low'), 3))
        
        return recommendations[:10]  # 返回前10个建议
    
    async def _get_challenge_specific_actions(self, challenge_type: str) -> List[str]:
        """获取针对特定挑战类型的行动建议"""
        action_map = {
            'conceptual': [
                '使用概念图可视化抽象概念之间的关系',
                '通过具体实例理解抽象概念',
                '进行概念对比练习',
                '定期回顾和连接相关概念'
            ],
            'procedural': [
                '分步骤练习复杂程序',
                '创建程序执行的检查清单',
                '通过重复练习形成自动化',
                '分析错误步骤并针对性练习'
            ],
            'metacognitive': [
                '培养学习前的计划习惯',
                '学习过程中定期自我陪伴关注',
                '学习后进行反思和总结',
                '发展自我评估能力'
            ],
            'motivational': [
                '设定清晰的短期目标',
                '建立奖励机制',
                '寻找学习的个人意义',
                '与同伴分享学习经验'
            ],
            'attention': [
                '创造专注的学习环境',
                '使用注意力训练技巧',
                '合理安排学习和休息时间',
                '消除分散注意力的因素'
            ],
            'memory': [
                '使用记忆宫殿等记忆技巧',
                '通过联想和联系增强记忆',
                '定期复习巩固记忆',
                '采用间隔重复学习法'
            ],
            'transfer': [
                '在不同情境中应用学到的知识',
                '寻找知识的跨领域应用',
                '通过类比理解新知识',
                '练习将抽象知识具体化'
            ],
            'emotional': [
                '识别和管理学习中的负面情绪',
                '培养学习的自信心',
                '寻求适当的情感支持',
                '建立积极的学习态度'
            ]
        }
        
        return action_map.get(challenge_type, ['寻求个性化的解决方案'])
    
    async def _identify_learning_patterns(self, sessions: List[LearningSession]) -> List[LearningPattern]:
        """识别学习模式"""
        patterns = []
        
        if not sessions:
            return patterns
        
        # 时间模式分析
        time_pattern = await self._analyze_time_patterns(sessions)
        if time_pattern:
            patterns.append(time_pattern)
        
        # 理解程度模式分析
        comprehension_pattern = await self._analyze_comprehension_patterns(sessions)
        if comprehension_pattern:
            patterns.append(comprehension_pattern)
        
        # 学科偏好模式分析
        subject_pattern = await self._analyze_subject_patterns(sessions)
        if subject_pattern:
            patterns.append(subject_pattern)
        
        return patterns
    
    async def _analyze_time_patterns(self, sessions: List[LearningSession]) -> Optional[LearningPattern]:
        """分析时间学习模式"""
        if len(sessions) < 5:
            return None
        
        # 提取学习时间（小时）
        learning_hours = []
        for session in sessions:
            if session.start_time:
                hour = session.start_time.hour
                learning_hours.append(hour)
        
        if not learning_hours:
            return None
        
        # 统计最活跃的时间段
        hour_counts = {}
        for hour in learning_hours:
            hour_counts[hour] = hour_counts.get(hour, 0) + 1
        
        most_active_hour = max(hour_counts, key=hour_counts.get)
        activity_ratio = hour_counts[most_active_hour] / len(learning_hours)
        
        if activity_ratio > 0.4:  # 超过40%的学习都在这个时间段
            return LearningPattern(
                pattern_type='optimal_time_preference',
                confidence=activity_ratio,
                description=f'学生在{most_active_hour}点左右学习效果最好',
                supporting_evidence=[f'{activity_ratio:.1%}的学习都在这个时间段进行'],
                optimization_suggestions=[{
                    'type': 'schedule_optimization',
                    'priority': 'medium',
                    'title': '优化学习时间安排',
                    'description': f'建议将重要或困难的学习内容安排在{most_active_hour}点左右',
                    'specific_actions': [
                        f'将核心学习时间固定在{most_active_hour}:00-{most_active_hour+2}:00',
                        '在最佳时间段学习最具挑战性的内容',
                        '避免在非最佳时间段安排重要学习任务'
                    ],
                    'expected_improvement': '学习效率提升10-20%'
                }]
            )
        
        return None
    
    async def _analyze_comprehension_patterns(self, sessions: List[LearningSession]) -> Optional[LearningPattern]:
        """分析理解程度模式"""
        comprehension_data = [
            (s.comprehension_level, s.duration_minutes)
            for s in sessions
            if s.comprehension_level is not None and s.duration_minutes is not None
        ]
        
        if len(comprehension_data) < 5:
            return None
        
        # 分析理解程度与学习时间的关系
        short_sessions = [(c, d) for c, d in comprehension_data if d <= 45]  # 45分钟以内
        long_sessions = [(c, d) for c, d in comprehension_data if d > 45]    # 45分钟以上
        
        if short_sessions and long_sessions:
            short_avg = statistics.mean([c for c, d in short_sessions])
            long_avg = statistics.mean([c for c, d in long_sessions])
            
            if short_avg > long_avg + 0.15:  # 短时间学习效果明显更好
                return LearningPattern(
                    pattern_type='short_session_preference',
                    confidence=min((short_avg - long_avg) * 2, 0.9),
                    description='学生更适合短时间集中学习',
                    supporting_evidence=[
                        f'短时间学习平均理解程度: {short_avg:.1%}',
                        f'长时间学习平均理解程度: {long_avg:.1%}'
                    ],
                    optimization_suggestions=[{
                        'type': 'session_length_optimization',
                        'priority': 'high',
                        'title': '优化学习时长',
                        'description': '建议采用短时间高强度的学习方式',
                        'specific_actions': [
                            '将学习任务分解为30-45分钟的小块',
                            '每个学习块之间安排10-15分钟休息',
                            '避免超过1小时的连续学习',
                            '在状态不佳时及时停止学习'
                        ],
                        'expected_improvement': '理解程度提升10-15%'
                    }]
                )
        
        return None
    
    async def _analyze_subject_patterns(self, sessions: List[LearningSession]) -> Optional[LearningPattern]:
        """分析学科偏好模式"""
        subject_performance = {}
        
        for session in sessions:
            if session.subject and session.comprehension_level is not None:
                if session.subject not in subject_performance:
                    subject_performance[session.subject] = []
                subject_performance[session.subject].append(session.comprehension_level)
        
        if len(subject_performance) < 2:
            return None
        
        # 计算各学科平均表现
        subject_averages = {
            subject: statistics.mean(scores)
            for subject, scores in subject_performance.items()
            if len(scores) >= 3  # 至少3次记录
        }
        
        if not subject_averages:
            return None
        
        best_subject = max(subject_averages, key=subject_averages.get)
        worst_subject = min(subject_averages, key=subject_averages.get)
        performance_gap = subject_averages[best_subject] - subject_averages[worst_subject]
        
        if performance_gap > 0.2:  # 学科间差异超过20%
            return LearningPattern(
                pattern_type='subject_strength_pattern',
                confidence=min(performance_gap * 2, 0.9),
                description=f'学生在{best_subject}方面表现突出，{worst_subject}相对薄弱',
                supporting_evidence=[
                    f'{best_subject}平均表现: {subject_averages[best_subject]:.1%}',
                    f'{worst_subject}平均表现: {subject_averages[worst_subject]:.1%}'
                ],
                optimization_suggestions=[{
                    'type': 'cross_subject_learning',
                    'priority': 'medium',
                    'title': '跨学科学习策略',
                    'description': f'利用{best_subject}的学习方法来改善{worst_subject}的学习',
                    'specific_actions': [
                        f'分析在{best_subject}中有效的学习策略',
                        f'将成功经验迁移到{worst_subject}学习中',
                        f'通过{best_subject}的知识来理解{worst_subject}的概念',
                        '寻找学科间的联系和相似性'
                    ],
                    'expected_improvement': f'{worst_subject}学习效果提升15-25%'
                }]
            )
        
        return None
    
    async def _generate_ai_recommendations(
        self, 
        student_id: str,
        sessions: List[LearningSession],
        goals: List[DailyLearningGoal],
        challenges: List[LearningChallenge],
        bottlenecks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """使用AI生成个性化建议"""
        try:
            # 准备数据摘要
            data_summary = {
                'student_id': student_id,
                'analysis_period': f'{len(sessions)} sessions, {len(goals)} goals',
                'main_subjects': list(set(s.subject for s in sessions if s.subject)),
                'completion_rate': len([g for g in goals if g.status == LearningGoalStatus.COMPLETED]) / len(goals) if goals else 0,
                'avg_comprehension': statistics.mean([s.comprehension_level for s in sessions if s.comprehension_level is not None]) if sessions else 0,
                'major_bottlenecks': [b['type'] for b in bottlenecks[:3]],
                'unresolved_challenges': len([c for c in challenges if not c.is_resolved])
            }
            
            # AI分析提示
            prompt = f"""
基于以下学生学习数据，请提供3个个性化的学习优化建议：

学生分析数据：
- 分析周期：{data_summary['analysis_period']}
- 主要学科：{', '.join(data_summary['main_subjects'])}
- 目标完成率：{data_summary['completion_rate']:.1%}
- 平均理解程度：{data_summary['avg_comprehension']:.1%}
- 主要瓶颈：{', '.join(data_summary['major_bottlenecks'])}
- 未解决挑战数：{data_summary['unresolved_challenges']}

请提供具体可执行的建议，包括：
1. 建议类型和优先级
2. 具体实施步骤
3. 预期改善效果

以JSON格式返回，每个建议包含type, priority, title, description, specific_actions, expected_improvement字段。
            """
            
            ai_response = await self.ai_service.generate_learning_recommendations(prompt)
            
            # 解析AI响应
            import json
            try:
                ai_recommendations = json.loads(ai_response)
                if isinstance(ai_recommendations, list):
                    return ai_recommendations[:3]  # 最多返回3个AI建议
                else:
                    return [ai_recommendations] if isinstance(ai_recommendations, dict) else []
            except json.JSONDecodeError:
                logger.warning("AI建议响应格式错误，跳过AI建议")
                return []
                
        except Exception as e:
            logger.error(f"生成AI建议时出错: {e}")
            return []
    
    async def _compare_with_peers(self, student_id: str, efficiency_score: float) -> Dict[str, float]:
        """与同龄人对比分析"""
        try:
            # 获取同龄学生的效率数据（这里简化处理，实际应该根据年级、学校等筛选）
            peer_query = select(func.avg(LearningEfficiencyMetrics.efficiency_score)).where(
                and_(
                    LearningEfficiencyMetrics.student_id != student_id,
                    LearningEfficiencyMetrics.efficiency_score.is_not(None),
                    LearningEfficiencyMetrics.metric_date >= date.today() - timedelta(days=30)
                )
            )
            
            result = await self.db.execute(peer_query)
            peer_average = result.scalar() or 0.5
            
            return {
                'student_score': efficiency_score,
                'peer_average': peer_average,
                'percentile_rank': min(efficiency_score / peer_average * 50, 100) if peer_average > 0 else 50,
                'performance_gap': efficiency_score - peer_average
            }
            
        except Exception as e:
            logger.error(f"同龄人对比分析失败: {e}")
            return {}
    
    async def _analyze_efficiency_trends(self, student_id: str, start_date: date, end_date: date) -> Dict[str, Any]:
        """分析效率趋势"""
        try:
            # 获取历史效率数据
            historical_data = await self._get_efficiency_metrics(student_id, start_date, end_date)
            
            if len(historical_data) < 5:
                return {'trend': 'insufficient_data'}
            
            # 计算趋势
            scores = [m.efficiency_score for m in historical_data if m.efficiency_score is not None]
            dates = [m.metric_date for m in historical_data if m.efficiency_score is not None]
            
            if len(scores) < 3:
                return {'trend': 'insufficient_data'}
            
            # 简单线性趋势分析
            recent_scores = scores[-5:]  # 最近5个数据点
            earlier_scores = scores[:-5] if len(scores) > 5 else scores[:len(scores)//2]
            
            if recent_scores and earlier_scores:
                recent_avg = statistics.mean(recent_scores)
                earlier_avg = statistics.mean(earlier_scores)
                improvement_rate = (recent_avg - earlier_avg) / earlier_avg if earlier_avg > 0 else 0
                
                if improvement_rate > 0.1:
                    trend_type = 'improving'
                elif improvement_rate < -0.1:
                    trend_type = 'declining'
                else:
                    trend_type = 'stable'
                
                return {
                    'trend': trend_type,
                    'improvement_rate': improvement_rate,
                    'current_level': recent_avg,
                    'baseline_level': earlier_avg,
                    'data_points': len(scores)
                }
            
            return {'trend': 'stable'}
            
        except Exception as e:
            logger.error(f"趋势分析失败: {e}")
            return {'trend': 'error'}
    
    async def _calculate_optimization_potential(self, bottlenecks: List[Dict[str, Any]]) -> float:
        """计算时间优化潜力"""
        if not bottlenecks:
            return 0.0
        
        total_potential = 0.0
        
        for bottleneck in bottlenecks:
            if bottleneck['type'] == 'time_inefficiency':
                # 时间瓶颈可以节省20-40%的时间
                potential = 0.3  # 30%的优化潜力
                severity_multiplier = {'high': 1.0, 'medium': 0.7, 'low': 0.4}
                total_potential += potential * severity_multiplier.get(bottleneck.get('severity', 'low'), 0.4)
            
            elif bottleneck['type'] == 'comprehension_difficulty':
                # 理解困难解决后可以节省10-25%的时间
                potential = 0.15  # 15%的优化潜力
                severity_multiplier = {'high': 1.0, 'medium': 0.7, 'low': 0.4}
                total_potential += potential * severity_multiplier.get(bottleneck.get('severity', 'low'), 0.4)
            
            elif bottleneck['type'] == 'recurring_challenge':
                # 解决重复挑战可以节省15-30%的时间
                potential = 0.2  # 20%的优化潜力
                frequency = bottleneck.get('frequency', 0)
                total_potential += potential * frequency
        
        return min(total_potential, 0.8)  # 最大优化潜力80%
    
    async def update_efficiency_metrics(self, student_id: str, metric_date: date = None) -> bool:
        """更新学生效率指标"""
        if metric_date is None:
            metric_date = date.today()
        
        try:
            # 分析最近的效率并更新数据库
            analysis_result = await self.analyze_student_efficiency(student_id, analysis_period_days=7, include_peer_comparison=False)
            
            # 获取当天已有的指标记录
            existing_query = select(LearningEfficiencyMetrics).where(
                and_(
                    LearningEfficiencyMetrics.student_id == student_id,
                    LearningEfficiencyMetrics.metric_date == metric_date
                )
            )
            
            result = await self.db.execute(existing_query)
            existing_metrics = result.scalars().all()
            
            # 更新或创建指标记录
            subjects = await self._get_student_subjects(student_id)
            
            for subject in subjects:
                subject_metrics = next((m for m in existing_metrics if m.subject == subject), None)
                
                if subject_metrics:
                    # 更新现有记录
                    subject_metrics.efficiency_score = analysis_result.overall_efficiency
                    subject_metrics.learning_velocity = analysis_result.learning_velocity
                    subject_metrics.retention_rate = analysis_result.retention_rate
                    subject_metrics.bottleneck_analysis = {
                        'bottlenecks': analysis_result.bottlenecks,
                        'optimization_potential': analysis_result.time_optimization_potential
                    }
                    subject_metrics.optimization_suggestions = analysis_result.recommendations
                else:
                    # 创建新记录
                    new_metrics = LearningEfficiencyMetrics(
                        student_id=student_id,
                        metric_date=metric_date,
                        subject=subject,
                        efficiency_score=analysis_result.overall_efficiency,
                        learning_velocity=analysis_result.learning_velocity,
                        retention_rate=analysis_result.retention_rate,
                        bottleneck_analysis={
                            'bottlenecks': analysis_result.bottlenecks,
                            'optimization_potential': analysis_result.time_optimization_potential
                        },
                        optimization_suggestions=analysis_result.recommendations
                    )
                    self.db.add(new_metrics)
            
            await self.db.commit()
            return True
            
        except Exception as e:
            logger.error(f"更新效率指标失败: {e}")
            await self.db.rollback()
            return False
    
    async def _get_student_subjects(self, student_id: str) -> List[str]:
        """获取学生学习的学科列表"""
        query = select(LearningSession.subject).distinct().where(
            and_(
                LearningSession.student_id == student_id,
                LearningSession.session_date >= date.today() - timedelta(days=30)
            )
        )
        
        result = await self.db.execute(query)
        return [subject for subject in result.scalars().all() if subject]


# 使用示例和工厂函数
async def create_efficiency_analyzer(db: AsyncSession) -> LearningEfficiencyAnalyzer:
    """创建学习效率分析器实例"""
    ai_service = AIService()  # 假设已经配置好的AI服务
    return LearningEfficiencyAnalyzer(db, ai_service)


# 定期任务：更新所有学生的效率指标
async def batch_update_efficiency_metrics():
    """批量更新所有学生的效率指标"""
    async with get_db() as db:
        analyzer = await create_efficiency_analyzer(db)
        
        # 获取所有活跃学生
        query = select(LearningSession.student_id).distinct().where(
            LearningSession.session_date >= date.today() - timedelta(days=7)
        )
        
        result = await db.execute(query)
        active_students = result.scalars().all()
        
        success_count = 0
        for student_id in active_students:
            try:
                success = await analyzer.update_efficiency_metrics(student_id)
                if success:
                    success_count += 1
            except Exception as e:
                logger.error(f"更新学生 {student_id} 效率指标失败: {e}")
        
        logger.info(f"批量更新完成：{success_count}/{len(active_students)} 学生更新成功")