import { supabase } from '../supabaseClient';
import { SpiritualProfile, ScenarioType } from '../types';

/**
 * 数字灵性档案服务
 * 负责管理用户的决策模式、命运周期和AI个性化参数
 */

// 获取用户灵性档案
export const getSpiritualProfile = async (userId?: string): Promise<SpiritualProfile | null> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return null;

    const targetUserId = userId || user.id;

    const { data, error } = await supabase
      .from('spiritual_profiles')
      .select('*')
      .eq('user_id', targetUserId)
      .single();

    if (error) {
      if (error.code === 'PGRST116') return null;
      throw error;
    }

    // 直接返回数据库中的数据，不做自动同步
    // 自动同步逻辑移到 initializeSpiritualProfile 和用户主动触发的地方
    return {
      id: data.id,
      userId: data.user_id,
      decisionPatterns: data.decision_patterns,
      destinyCycles: data.destiny_cycles,
      aiPersonality: data.ai_personality,
      lastUpdated: new Date(data.last_updated).getTime(),
      learningScore: data.learning_score
    };
  } catch (e) {
    console.error("Get spiritual profile error", e);
    return null;
  }
};

// 创建或初始化灵性档案
export const initializeSpiritualProfile = async (
  initialStyle?: 'traditional' | 'modern' | 'hybrid'
): Promise<SpiritualProfile | null> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return null;

    const now = Date.now();

    // 获取历史占卜记录
    const { data: divinationData, error: divinationError } = await supabase
      .from('divination_records')
      .select('*')
      .eq('user_id', user.id)
      .order('timestamp', { ascending: true });

    // 从历史记录构建决策历史
    let decisionHistory: any[] = [];
    if (!divinationError && divinationData) {
      decisionHistory = divinationData.map(record => ({
        date: record.timestamp,
        scenario: record.scenario,
        actionTaken: '占卜咨询',
        outcome: 'pending' // 历史记录默认为待反馈
      }));
    }

    // 计算初始决策统计
    const totalDecisions = decisionHistory.length;

    // 默认AI个性化参数
    const defaultPersonality = {
      responseStyle: initialStyle || 'hybrid',
      detailLevel: 3,
      actionOrientation: 'balanced',
      preferredMetaphors: ['天道', '五行', '阴阳'],
      languageStyle: '融合传统与现代'
    };

    // 默认决策模式（从历史记录初始化）
    const defaultPatterns = {
      totalDecisions,
      riskTolerance: 50,
      decisionSpeed: 'deliberate',
      decisionHistory,
      successRate: 0
    };

    // 默认命运周期
    const defaultCycles = {
      currentPhase: 'accumulation',
      phaseStartDate: now,
      phaseProgress: 0,
      keyLessons: [],
      nextPhaseTransition: now + 90 * 24 * 60 * 60 * 1000
    };

    const { data, error } = await supabase
      .from('spiritual_profiles')
      .insert([{
        user_id: user.id,
        decision_patterns: defaultPatterns,
        destiny_cycles: defaultCycles,
        ai_personality: defaultPersonality,
        learning_score: 0
      }])
      .select()
      .single();

    if (error) throw error;

    return {
      id: data.id,
      userId: data.user_id,
      decisionPatterns: data.decision_patterns,
      destinyCycles: data.destiny_cycles,
      aiPersonality: data.ai_personality,
      lastUpdated: new Date(data.last_updated).getTime(),
      learningScore: data.learning_score
    };
  } catch (e) {
    console.error("Initialize spiritual profile error", e);
    return null;
  }
};

// 更新决策模式
export const updateDecisionPatterns = async (
  scenario: ScenarioType,
  actionTaken: string,
  outcome: 'positive' | 'negative'
): Promise<boolean> => {
  try {
    const profile = await getSpiritualProfile();
    if (!profile) return false;

    const newHistoryItem = {
      date: Date.now(),
      scenario,
      actionTaken,
      outcome
    };

    // 计算新的成功率
    const allHistory = [...profile.decisionPatterns.decisionHistory, newHistoryItem];
    const completed = allHistory.filter(h => h.outcome !== 'pending');
    const positive = completed.filter(h => h.outcome === 'positive').length;
    const newSuccessRate = completed.length > 0 ? Math.round((positive / completed.length) * 100) : 0;

    // 更新风险偏好（简单算法：正向反馈增加，负向减少）
    const riskAdjustment = outcome === 'positive' ? 5 : -5;
    const newRiskTolerance = Math.max(0, Math.min(100, profile.decisionPatterns.riskTolerance + riskAdjustment));

    const updatedPatterns = {
      ...profile.decisionPatterns,
      totalDecisions: profile.decisionPatterns.totalDecisions + 1,
      riskTolerance: newRiskTolerance,
      decisionHistory: allHistory,
      successRate: newSuccessRate
    };

    const { error } = await supabase
      .from('spiritual_profiles')
      .update({
        decision_patterns: updatedPatterns,
        learning_score: Math.min(100, profile.learningScore + 5),
        last_updated: new Date().toISOString()
      })
      .eq('user_id', profile.userId);

    if (error) throw error;

    return true;
  } catch (e) {
    console.error("Update decision patterns error", e);
    return false;
  }
};

// 更新AI个性化参数
export const updateAIPersonality = async (
  updates: Partial<SpiritualProfile['aiPersonality']>
): Promise<boolean> => {
  try {
    const profile = await getSpiritualProfile();
    if (!profile) return false;

    const updatedPersonality = {
      ...profile.aiPersonality,
      ...updates
    };

    const { error } = await supabase
      .from('spiritual_profiles')
      .update({
        ai_personality: updatedPersonality,
        last_updated: new Date().toISOString()
      })
      .eq('user_id', profile.userId);

    if (error) throw error;

    return true;
  } catch (e) {
    console.error("Update AI personality error", e);
    return false;
  }
};

// 获取决策趋势数据（用于图表展示）
export const getDecisionTrends = async (): Promise<{
  byScenario: Record<ScenarioType, { total: number; positive: number; rate: number }>;
  byMonth: { month: string; total: number; positive: number }[];
  successRateTrend: number[];
}> => {
  try {
    const profile = await getSpiritualProfile();
    if (!profile) {
      return {
        byScenario: {} as any,
        byMonth: [],
        successRateTrend: []
      };
    }

    const history = profile.decisionPatterns.decisionHistory;

    // 按场景统计
    const scenarios: ScenarioType[] = ['career', 'wealth', 'relationship', 'health', 'general'];
    const byScenario = scenarios.reduce((acc, scenario) => {
      const scenarioHistory = history.filter(h => h.scenario === scenario);
      const total = scenarioHistory.length;
      const positive = scenarioHistory.filter(h => h.outcome === 'positive').length;
      acc[scenario] = {
        total,
        positive,
        rate: total > 0 ? Math.round((positive / total) * 100) : 0
      };
      return acc;
    }, {} as Record<ScenarioType, { total: number; positive: number; rate: number }>);

    // 按月统计
    const byMonth: { month: string; total: number; positive: number }[] = [];
    const monthMap = new Map<string, { total: number; positive: number }>();
    
    history.forEach(h => {
      const date = new Date(h.date);
      const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
      if (!monthMap.has(monthKey)) {
        monthMap.set(monthKey, { total: 0, positive: 0 });
      }
      const data = monthMap.get(monthKey)!;
      data.total++;
      if (h.outcome === 'positive') data.positive++;
    });

    monthMap.forEach((value, month) => {
      byMonth.push({ month, total: value.total, positive: value.positive });
    });

    // 成功率趋势（最近10次）
    const recentHistory = history.slice(-10);
    const successRateTrend = recentHistory.map((h, index) => {
      const upToHere = recentHistory.slice(0, index + 1);
      const completed = upToHere.filter(h => h.outcome !== 'pending');
      const positive = completed.filter(h => h.outcome === 'positive').length;
      return completed.length > 0 ? Math.round((positive / completed.length) * 100) : 0;
    });

    return {
      byScenario,
      byMonth: byMonth.sort((a, b) => a.month.localeCompare(b.month)),
      successRateTrend
    };
  } catch (e) {
    console.error("Get decision trends error", e);
    return {
      byScenario: {} as any,
      byMonth: [],
      successRateTrend: []
    };
  }
};
