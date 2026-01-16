import { supabase } from '../supabaseClient';
import { DecisionFollowUp, DivinationRecord } from '../types';

/**
 * 决策追踪服务
 * 负责管理占卜后的反馈收集、提醒和AI评估
 */

// 获取某次占卜的追踪记录
export const getFollowUpByDivinationId = async (divinationId: string): Promise<DecisionFollowUp | null> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return null;

    const { data, error } = await supabase
      .from('decision_follow_ups')
      .select('*')
      .eq('divination_id', divinationId)
      .eq('user_id', user.id)
      .single();

    if (error) {
      if (error.code === 'PGRST116') return null;
      throw error;
    }

    return {
      id: data.id,
      divinationId: data.divination_id,
      userId: data.user_id,
      reminderDates: data.reminder_dates,
      actualOutcome: data.actual_outcome,
      outcomeDate: data.outcome_date ? new Date(data.outcome_date).getTime() : undefined,
      userReflection: data.user_reflection,
      aiEvaluation: data.ai_evaluation,
      relatedAlert: data.related_alert,
      createdAt: new Date(data.created_at).getTime()
    };
  } catch (e) {
    console.error("Get follow-up error", e);
    return null;
  }
};

// 创建占卜后的追踪记录
export const createFollowUp = async (divinationId: string): Promise<DecisionFollowUp | null> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return null;

    // 生成提醒日期
    const now = Date.now();
    const reminderDates = {
      day7: now + 7 * 24 * 60 * 60 * 1000,
      day30: now + 30 * 24 * 60 * 60 * 1000,
      quarter: now + 90 * 24 * 60 * 60 * 1000
    };

    const { data, error } = await supabase
      .from('decision_follow_ups')
      .insert([{
        user_id: user.id,
        divination_id: divinationId,
        reminder_dates: reminderDates
      }])
      .select()
      .single();

    if (error) throw error;

    return {
      id: data.id,
      divinationId: data.divination_id,
      userId: data.user_id,
      reminderDates: data.reminder_dates,
      actualOutcome: data.actual_outcome,
      outcomeDate: data.outcome_date ? new Date(data.outcome_date).getTime() : undefined,
      userReflection: data.user_reflection,
      aiEvaluation: data.ai_evaluation,
      relatedAlert: data.related_alert,
      createdAt: new Date(data.created_at).getTime()
    };
  } catch (e) {
    console.error("Create follow-up error", e);
    return null;
  }
};

// 提交用户反馈
export const submitFeedback = async (
  followUpId: string,
  outcome: 'positive' | 'negative' | 'pending',
  rating: number,
  helpfulAspects: string[],
  unhelpfulAspects: string[],
  personalNotes: string
): Promise<boolean> => {
  try {
    const { error } = await supabase
      .from('decision_follow_ups')
      .update({
        actual_outcome: outcome,
        outcome_date: new Date().toISOString(),
        user_reflection: {
          rating,
          helpfulAspects,
          unhelpfulAspects,
          personalNotes
        }
      })
      .eq('id', followUpId);

    if (error) throw error;

    // 触发AI评估（异步）
    triggerAIEvaluation(followUpId, outcome).catch(console.error);

    return true;
  } catch (e) {
    console.error("Submit feedback error", e);
    return false;
  }
};

// 获取待反馈的追踪列表
export const getPendingFollowUps = async (): Promise<DecisionFollowUp[]> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return [];

    const now = Date.now();

    const { data, error } = await supabase
      .from('decision_follow_ups')
      .select('*, divination_records(*)')
      .eq('user_id', user.id)
      .is('actual_outcome', null)
      .order('created_at', { ascending: false });

    if (error) throw error;

    return data
      .map((item: any) => ({
        id: item.id,
        divinationId: item.divination_id,
        userId: item.user_id,
        reminderDates: item.reminder_dates,
        actualOutcome: item.actual_outcome,
        outcomeDate: item.outcome_date ? new Date(item.outcome_date).getTime() : undefined,
        userReflection: item.user_reflection,
        aiEvaluation: item.ai_evaluation,
        relatedAlert: item.related_alert,
        createdAt: new Date(item.created_at).getTime()
      }))
      .filter((followUp: DecisionFollowUp) => {
        // 检查是否有提醒日期已到
        const day7 = followUp.reminderDates?.day7 || 0;
        return now >= day7;
      });
  } catch (e) {
    console.error("Get pending follow-ups error", e);
    return [];
  }
};

// 触发AI评估（内部函数）
const triggerAIEvaluation = async (followUpId: string, outcome: string): Promise<void> => {
  try {
    // TODO: 实现AI评估逻辑
    // 1. 获取原始占卜记录
    // 2. 对比预测与实际结果
    // 3. 生成学习总结
    // 4. 更新灵性档案
    console.log(`Triggering AI evaluation for follow-up ${followUpId}, outcome: ${outcome}`);
  } catch (e) {
    console.error("AI evaluation error", e);
  }
};
