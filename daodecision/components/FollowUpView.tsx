import React, { useState, useEffect } from 'react';
import { DecisionFollowUp, DivinationRecord } from '../types';
import { getPendingFollowUps, submitFeedback } from '../services/decisionFollowUpService';

/**
 * 印证回响
 * 验证与成长的闭环
 */

interface FollowUpViewProps {
  onBack?: () => void;
}

export const FollowUpView: React.FC<FollowUpViewProps> = ({ onBack }) => {
  const [pendingFollowUps, setPendingFollowUps] = useState<DecisionFollowUp[]>([]);
  const [selectedFollowUp, setSelectedFollowUp] = useState<DecisionFollowUp | null>(null);
  const [loading, setLoading] = useState(true);
  const [showOnboarding, setShowOnboarding] = useState(false);
  
  // 检查是否首次访问
  useEffect(() => {
    const hasSeenOnboarding = localStorage.getItem('followup_onboarding_seen');
    if (!hasSeenOnboarding) {
      setShowOnboarding(true);
    }
  }, []);
  
  // 反馈表单状态
  const [outcome, setOutcome] = useState<'positive' | 'negative' | 'pending'>('pending');
  const [rating, setRating] = useState(3);
  const [helpfulAspects, setHelpfulAspects] = useState<string[]>([]);
  const [unhelpfulAspects, setUnhelpfulAspects] = useState<string[]>([]);
  const [personalNotes, setPersonalNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitSuccess, setSubmitSuccess] = useState(false);

  useEffect(() => {
    loadPendingFollowUps();
  }, []);

  const loadPendingFollowUps = async () => {
    setLoading(true);
    try {
      const data = await getPendingFollowUps();
      setPendingFollowUps(data);
    } catch (error) {
      console.error('加载待反馈列表失败', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectFollowUp = (followUp: DecisionFollowUp) => {
    setSelectedFollowUp(followUp);
    // 重置表单状态
    setOutcome('pending');
    setRating(3);
    setHelpfulAspects([]);
    setUnhelpfulAspects([]);
    setPersonalNotes('');
    setSubmitSuccess(false);
  };

  const handleSubmitFeedback = async () => {
    if (!selectedFollowUp || outcome === 'pending') return;

    setSubmitting(true);
    try {
      const success = await submitFeedback(
        selectedFollowUp.id,
        outcome,
        rating,
        helpfulAspects,
        unhelpfulAspects,
        personalNotes
      );

      if (success) {
        setSubmitSuccess(true);
        // 3秒后返回列表
        setTimeout(() => {
          loadPendingFollowUps();
          setSelectedFollowUp(null);
        }, 3000);
      }
    } catch (error) {
      console.error('提交反馈失败', error);
      alert('提交失败，请重试');
    } finally {
      setSubmitting(false);
    }
  };

  const toggleAspect = (aspect: string, isHelpful: boolean) => {
    if (isHelpful) {
      setHelpfulAspects(prev => 
        prev.includes(aspect) ? prev.filter(a => a !== aspect) : [...prev, aspect]
      );
    } else {
      setUnhelpfulAspects(prev =>
        prev.includes(aspect) ? prev.filter(a => a !== aspect) : [...prev, aspect]
      );
    }
  };

  const getDaysSince = (timestamp: number) => {
    const days = Math.floor((Date.now() - timestamp) / (1000 * 60 * 60 * 24));
    return days;
  };

  // 列表视图
  if (!selectedFollowUp) {
    return (
      <div className="w-full max-w-4xl mx-auto py-12 animate-fade-in px-4 pb-32">
        <div className="flex items-end justify-between mb-12 border-b border-ink-800/10 pb-6">
          <div>
            <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">印证回响</h2>
            <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">Decision Reflection</p>
          </div>
          <span className="text-4xl font-serif font-black text-ink-800/10">{pendingFollowUps.length}</span>
        </div>

        {loading ? (
          <div className="text-center py-20 text-ink-800/40 font-serif">加载中...</div>
        ) : pendingFollowUps.length === 0 ? (
          <div className="text-center py-20 max-w-2xl mx-auto">
            <div className="text-6xl mb-6 opacity-80">🔮</div>
            <h2 className="text-3xl font-serif font-black text-ink-900 mb-3">印证占卜结果，让AI更懂你</h2>
            <p className="text-lg font-serif text-ink-800/70 mb-10 leading-relaxed">
              占卜后的反思，是提升未来建议准确度的关键
            </p>
            
            <div className="bg-paper-50 border border-ink-800/5 rounded-sm p-8 mb-10 text-left">
              <h4 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-wider mb-6">✨ 如何使用</h4>
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <span className="w-8 h-8 bg-seal-red text-paper-50 rounded-full flex items-center justify-center font-display font-bold text-sm flex-shrink-0">1</span>
                  <span className="font-serif text-base text-ink-900 leading-relaxed pt-1">完成占卜后，系统会在7天后提醒你</span>
                </div>
                <div className="flex items-start gap-4">
                  <span className="w-8 h-8 bg-seal-red text-paper-50 rounded-full flex items-center justify-center font-display font-bold text-sm flex-shrink-0">2</span>
                  <span className="font-serif text-base text-ink-900 leading-relaxed pt-1">回顾当时的决策结果</span>
                </div>
                <div className="flex items-start gap-4">
                  <span className="w-8 h-8 bg-seal-red text-paper-50 rounded-full flex items-center justify-center font-display font-bold text-sm flex-shrink-0">3</span>
                  <span className="font-serif text-base text-ink-900 leading-relaxed pt-1">记录你的感悟，AI将学习你的模式</span>
                </div>
                <div className="flex items-start gap-4">
                  <span className="w-8 h-8 bg-seal-red text-paper-50 rounded-full flex items-center justify-center font-display font-bold text-sm flex-shrink-0">4</span>
                  <span className="font-serif text-base text-ink-900 leading-relaxed pt-1">随着反馈积累，AI的建议会越来越精准</span>
                </div>
              </div>
            </div>
            
            <div className="flex items-center gap-3 justify-center text-ink-800/60 font-serif text-sm">
              <span className="text-xl">💡</span>
              <span>暂无待反馈的占卜记录</span>
              <span>占卜7天后，在这里查看并反馈结果</span>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {pendingFollowUps.map(followUp => (
              <div 
                key={followUp.id} 
                className="bg-white/90 backdrop-blur-xl rounded-sm shadow-glass border border-ink-800/5 p-6 hover:shadow-lg hover:border-seal-red/20 transition-all cursor-pointer group -translate-y-0"
                onClick={() => handleSelectFollowUp(followUp)}
              >
                <div className="flex justify-between items-center mb-4">
                  <span className="px-3 py-1 bg-paper-200 text-ink-800/60 text-xs font-display font-bold uppercase tracking-wider rounded-sm">
                    {getDaysSince(followUp.createdAt)}天前
                  </span>
                  <span className="px-3 py-1 bg-seal-red/10 text-seal-red text-xs font-display font-bold uppercase tracking-wider rounded-sm">
                    {/* TODO: 显示场景标签 */}
                  </span>
                </div>
                <div className="mb-4">
                  <h4 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-wider mb-2">占卜问题</h4>
                  <p className="font-serif text-lg text-ink-900 leading-relaxed">（待实现：显示占卜问题内容）</p>
                </div>
                <div className="flex justify-end">
                  <button className="px-6 py-2 bg-ink-900 text-paper-50 text-xs font-display font-bold uppercase tracking-widest rounded-sm hover:bg-seal-red transition-all shadow-md hover:shadow-lg">
                    记录感悟 →
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  // 反馈表单视图（按专家评审建议简化为3步）
  return (
    <div className="w-full max-w-3xl mx-auto py-12 animate-fade-in px-4 pb-32">
      <div className="flex items-end justify-between mb-12 border-b border-ink-800/10 pb-6">
        <div>
          <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">反馈结果</h2>
          <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">Submit Feedback</p>
        </div>
      </div>

      {showOnboarding && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-ink-900/80 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-lg bg-paper-100 rounded-sm shadow-2xl border border-ink-800/10 p-8 md:p-12 max-h-[90vh] overflow-y-auto custom-scrollbar">
            <h2 className="text-2xl font-serif font-black text-ink-900 mb-8 text-center">✨ 欢迎来到印证回响</h2>
            
            <div className="mb-8 pb-6 border-b border-ink-800/5">
              <h3 className="text-lg font-serif font-bold text-ink-900 mb-4 text-seal-red">【验证你的决策结果】</h3>
              <p className="text-ink-800/70 font-serif text-base leading-relaxed mb-2">占卜不是预言，而是对当下能量的解读。</p>
              <p className="text-ink-800/70 font-serif text-base leading-relaxed mb-2">回顾结果，验证AI建议，建立你的决策信心。</p>
            </div>
            
            <div className="mb-8 pb-6 border-b border-ink-800/5">
              <h3 className="text-lg font-serif font-bold text-ink-900 mb-4 text-seal-red">【让AI更懂你】</h3>
              <p className="text-ink-800/70 font-serif text-base leading-relaxed mb-2">每一次反馈，都是AI学习的机会。</p>
              <p className="text-ink-800/70 font-serif text-base leading-relaxed mb-2">你的决策模式、偏好、成功经验，</p>
              <p className="text-ink-800/70 font-serif text-base leading-relaxed mb-2">都会让未来的建议更加精准。</p>
            </div>
            
            <div className="mb-8">
              <h3 className="text-lg font-serif font-bold text-ink-900 mb-4 text-seal-red">【关键时间节点】</h3>
              <div className="space-y-3 mt-4">
                <div className="flex items-center gap-3">
                  <span className="px-3 py-1 bg-mystic-gold/10 border border-mystic-gold/30 text-mystic-gold text-xs font-display font-bold uppercase tracking-wider rounded-sm flex-shrink-0">7天后</span>
                  <span className="font-serif text-sm text-ink-900">首次回顾（验证短期结果）</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="px-3 py-1 bg-mystic-gold/10 border border-mystic-gold/30 text-mystic-gold text-xs font-display font-bold uppercase tracking-wider rounded-sm flex-shrink-0">30天后</span>
                  <span className="font-serif text-sm text-ink-900">中期复盘（观察趋势变化）</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="px-3 py-1 bg-mystic-gold/10 border border-mystic-gold/30 text-mystic-gold text-xs font-display font-bold uppercase tracking-wider rounded-sm flex-shrink-0">3个月后</span>
                  <span className="font-serif text-sm text-ink-900">长期总结（发现决策规律）</span>
                </div>
              </div>
            </div>
            
            <div className="flex gap-4 mt-8 pt-6 border-t border-ink-800/5">
              <button 
                className="flex-1 py-3 border border-ink-800/10 hover:bg-white text-ink-800/60 font-display font-bold text-xs uppercase tracking-widest transition-colors rounded-sm"
                onClick={() => {
                  localStorage.setItem('followup_onboarding_seen', 'true');
                  setShowOnboarding(false);
                }}
              >
                跳过引导
              </button>
              <button 
                className="flex-1 py-3 bg-seal-red text-paper-50 font-display font-bold text-xs uppercase tracking-widest hover:bg-seal-red-light transition-all shadow-lg rounded-sm"
                onClick={() => {
                  localStorage.setItem('followup_onboarding_seen', 'true');
                  setShowOnboarding(false);
                }}
              >
                开始使用
              </button>
            </div>
          </div>
        </div>
      )}

      {submitSuccess ? (
        <div className="text-center py-20">
          <div className="text-6xl mb-6">✨</div>
          <h3 className="text-2xl font-serif font-black text-ink-900 mb-2">感悟已记录</h3>
          <p className="font-serif text-lg text-ink-800/60 italic">天机自有回响</p>
        </div>
      ) : (
        <div className="bg-white/90 backdrop-blur-xl rounded-sm shadow-glass border border-ink-800/5 p-8 md:p-12">
          {/* 第一步：天意如何（必填）*/}
          <div className="mb-8">
            <h3 className="text-lg font-serif font-black text-ink-900 mb-4 flex items-center gap-3">1. 天意如何？</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <button 
                className={`p-6 border-2 border-ink-800/10 rounded-sm transition-all hover:border-seal-red/30 hover:bg-seal-red/5 ${outcome === 'positive' ? 'border-seal-red bg-seal-red/10' : ''}`}
                onClick={() => setOutcome('positive')}
              >
                <span className="text-3xl mb-3 block">✓</span>
                <span className="font-serif font-bold text-ink-900 text-lg">天随人意</span>
              </button>
              <button 
                className={`p-6 border-2 border-ink-800/10 rounded-sm transition-all hover:border-seal-red/30 hover:bg-seal-red/5 ${outcome === 'negative' ? 'border-seal-red bg-seal-red/10' : ''}`}
                onClick={() => setOutcome('negative')}
              >
                <span className="text-3xl mb-3 block">⟡</span>
                <span className="font-serif font-bold text-ink-900 text-lg">参半之局</span>
              </button>
            </div>
          </div>

          {/* 第二步：简述感悟（条件展示）*/}
          {outcome !== 'pending' && (
            <div className="mb-8">
              <h3 className="text-lg font-serif font-black text-ink-900 mb-4 flex items-center gap-3">
                2. 简述感悟
              </h3>
              <textarea
                className="w-full bg-paper-50 border border-ink-800/10 p-4 font-serif text-lg text-ink-900 leading-relaxed focus:border-seal-red focus:ring-1 focus:ring-seal-red outline-none transition-all rounded-sm resize-none min-h-[120px]"
                placeholder="简述感悟（50字内），AI将生成反思草稿..."
                value={personalNotes}
                onChange={(e) => setPersonalNotes(e.target.value)}
                maxLength={50}
              />
            </div>
          )}

          {/* 第三步：详细反馈（可选）*/}
          {outcome !== 'pending' && (
            <div className="mb-8 border-t border-ink-800/5 pt-8">
              <h3 className="text-lg font-serif font-black text-ink-900 mb-4 flex items-center gap-3">
                3. 详细反馈（可选）
                <button 
                  className="text-xs font-display font-bold text-ink-800/40 hover:text-ink-900 transition-colors ml-auto"
                  onClick={() => {/* TODO: 展开/收起 */}}
                >
                  展开
                </button>
              </h3>

              {/* 评分 */}
              <div className="mb-6">
                <label className="text-sm font-display font-bold text-ink-800/60 uppercase tracking-wider mb-3 block">AI建议的有用程度：</label>
                <div className="flex gap-2">
                  {[1, 2, 3, 4, 5].map(star => (
                    <button
                      key={star}
                      className={`text-2xl text-ink-800/20 hover:text-seal-red transition-colors ${rating >= star ? 'text-seal-red' : ''}`}
                      onClick={() => setRating(star)}
                    >
                      ★
                    </button>
                  ))}
                </div>
              </div>

              {/* 有用的方面 */}
              <div className="mb-6">
                <label className="text-sm font-display font-bold text-ink-800/60 uppercase tracking-wider mb-3 block">AI建议中有用的方面：</label>
                <div className="flex flex-wrap gap-2">
                  {['解读准确', '行动建议实用', '时机把握', '心态启发'].map(aspect => (
                    <button
                      key={aspect}
                      className={`px-4 py-2 border border-ink-800/10 text-sm font-serif text-ink-800/60 rounded-sm hover:border-seal-red/30 hover:text-seal-red transition-all cursor-pointer ${helpfulAspects.includes(aspect) ? 'bg-seal-red/10 border-seal-red text-seal-red' : ''}`}
                      onClick={() => toggleAspect(aspect, true)}
                    >
                      {aspect}
                    </button>
                  ))}
                </div>
              </div>

              {/* 无用的方面 */}
              <div className="mb-6">
                <label className="text-sm font-display font-bold text-ink-800/60 uppercase tracking-wider mb-3 block">AI建议中无用的方面：</label>
                <div className="flex flex-wrap gap-2">
                  {['过于抽象', '不够具体', '与实际不符', '过于消极'].map(aspect => (
                    <button
                      key={aspect}
                      className={`px-4 py-2 border border-ink-800/10 text-sm font-serif text-ink-800/60 rounded-sm hover:border-ink-800/30 hover:text-ink-900 transition-all cursor-pointer ${unhelpfulAspects.includes(aspect) ? 'bg-ink-800/10 border-ink-800 text-ink-900' : ''}`}
                      onClick={() => toggleAspect(aspect, false)}
                    >
                      {aspect}
                    </button>
                  ))}
                </div>
              </div>

              {/* AI辅助反思按钮 */}
              <div className="mt-6">
                <button 
                  className="w-full py-3 bg-mystic-gold/10 border border-mystic-gold/30 text-mystic-gold font-display font-bold text-sm uppercase tracking-wider rounded-sm hover:bg-mystic-gold/20 transition-all flex items-center justify-center gap-2"
                  onClick={() => {/* TODO: AI生成反思草稿 */}}
                >
                  🤖 AI帮你生成反思草稿
                </button>
              </div>
            </div>
          )}

          {/* 提交按钮 */}
          <div className="mt-8 pt-6 border-t border-ink-800/5">
            <button 
              className="w-full py-4 bg-seal-red text-paper-50 font-display font-bold text-sm uppercase tracking-widest rounded-sm hover:bg-seal-red-light transition-all shadow-lg disabled:opacity-50 disabled:shadow-none"
              onClick={handleSubmitFeedback}
              disabled={submitting || outcome === 'pending'}
            >
              {submitting ? '提交中...' : '提交反馈'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
