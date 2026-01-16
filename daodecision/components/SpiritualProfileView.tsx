import React, { useState, useEffect } from 'react';
import { UserProfile, SpiritualProfile, ScenarioType } from '../types';
import { initializeSpiritualProfile, getSpiritualProfile } from '../services/spiritualProfileService';
import { Shield, TrendingUp, TrendingDown, Clock, Brain, Activity, Sparkles, RefreshCw, Check } from 'lucide-react';

/**
 * 灵韵图鉴
 * 展示用户的灵性档案、决策模式和成长轨迹
 */

interface SpiritualProfileViewProps {
  user: UserProfile;
  onBack?: () => void;
}

export const SpiritualProfileView: React.FC<SpiritualProfileViewProps> = ({ user, onBack }) => {
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState<any>(null);
  const [coldStart, setColdStart] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [selectedStyle, setSelectedStyle] = useState('');

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const data = await getSpiritualProfile();
      if (data) {
        setProfile(data);
        setSelectedStyle(data.aiPersonality?.responseStyle || 'hybrid');
      } else {
        setColdStart(true);
      }
    } catch (error) {
      console.error('加载灵韵档案失败', error);
    } finally {
      setLoading(false);
    }
  };

  const handleInitialize = async () => {
    try {
      const newProfile = await initializeSpiritualProfile();
      setProfile(newProfile);
      setColdStart(false);
      setSelectedStyle(newProfile.aiPersonality?.responseStyle || 'hybrid');
    } catch (error) {
      console.error('初始化灵韵档案失败', error);
      alert('初始化失败，请重试');
    }
  };

  const handleUpdateStyle = () => {
    if (!profile) return;
    // TODO: 实现更新风格的API调用
    console.log('更新风格为:', selectedStyle);
    // 临时更新本地状态
    setProfile({
      ...profile,
      aiPersonality: {
        ...profile.aiPersonality,
        responseStyle: selectedStyle as any
      }
    });
    setShowEditModal(false);
  };

  const getPhaseLabel = (phase: string) => {
    const labels: Record<string, { name: string; icon: string; color: string }> = {
      'accumulation': { name: '积蓄期', icon: '🌱', color: 'jade-green' },
      'breakthrough': { name: '突破期', icon: '⚡', color: 'mystic-gold' },
      'stabilization': { name: '稳定期', icon: '⚖️', color: 'ink-700' },
      'transformation': { name: '转型期', icon: '🔥', color: 'seal-red' }
    };
    return labels[phase] || { name: phase, icon: '⚪', color: 'ink-500' };
  };

  const getPhaseProgress = (phase: string, daysInCycle: number) => {
    const phaseDays: Record<string, number> = {
      'accumulation': 90,
      'breakthrough': 60,
      'stabilization': 120,
      'transformation': 30
    };
    const total = phaseDays[phase] || 30;
    const progress = Math.min((daysInCycle % total) / total * 100, 100);
    return Math.floor(progress);
  };

  if (loading) {
    return (
      <div className="w-full max-w-5xl mx-auto py-12 animate-fade-in-up px-4 pb-32">
        <div className="text-center py-20 text-ink-800/40 font-serif">加载中...</div>
      </div>
    );
  }

  if (coldStart) {
    return (
      <div className="w-full max-w-5xl mx-auto py-12 animate-fade-in px-4 pb-32">
        <div className="flex items-end justify-between mb-12 border-b border-ink-800/10 pb-6">
          <div>
            <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">灵韵图鉴</h2>
            <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">Spiritual Archive</p>
          </div>
        </div>

        <div className="text-center py-20">
          <div className="text-6xl mb-6">✨</div>
          <h2 className="text-3xl font-serif font-black text-ink-900 mb-3">灵韵档案待开启</h2>
          <p className="text-ink-800/60 font-serif text-lg leading-relaxed mb-8">
            首次占卜后，系统将为您构建灵性档案<br />
            从此，AI将更懂您的决策模式与命运流转
          </p>
          <button 
            className="px-10 py-4 bg-ink-900 text-paper-50 font-display font-bold text-sm uppercase tracking-widest rounded-sm hover:bg-seal-red transition-all shadow-lg hover:shadow-xl hover:-translate-y-0.5"
            onClick={handleInitialize}
          >
            开启灵韵档案
          </button>
        </div>
      </div>
    );
  }

  if (!profile) return null;

  const phaseInfo = getPhaseLabel(profile.destinyCycles.currentPhase);
  const phaseProgress = profile.destinyCycles.phaseProgress;

  return (
    <div className="w-full max-w-5xl mx-auto py-12 animate-fade-in px-4 pb-32">
      <div className="flex items-end justify-between mb-12 border-b border-ink-800/10 pb-6">
        <div>
          <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">灵韵图鉴</h2>
          <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">Spiritual Archive</p>
        </div>
        <span className="text-4xl font-serif font-black text-ink-800/10">{profile.decisionPatterns?.totalDecisions || 0}</span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 命运流转周期卡片 */}
        <div className="bg-white/90 backdrop-blur-xl rounded-sm shadow-glass border border-ink-800/5 p-6 md:p-8 transition-all hover:shadow-lg lg:col-span-2">
          <div className="flex justify-between items-center mb-6 pb-4 border-b border-ink-800/5">
            <h2 className="text-xl font-serif font-black text-ink-900 tracking-wider">命运流转周期</h2>
              <div className="flex items-center gap-4">
                <span className="px-3 py-1 bg-paper-200 text-ink-800/60 text-xs font-display font-bold uppercase tracking-wider rounded-sm">
                  已占卜 {profile.decisionPatterns?.totalDecisions || 0} 次
                </span>
              <span className="text-xs font-display font-bold text-ink-800/40 uppercase tracking-wider">
                更新于 {new Date().toLocaleDateString()}
              </span>
            </div>
          </div>

          <div className="space-y-8">
            {/* 阶段展示 */}
            <div className="flex items-center gap-6">
              <div className="w-20 h-20 rounded-full bg-paper-200 border border-ink-800/10 flex items-center justify-center text-4xl shadow-inner">
                {phaseInfo.icon}
              </div>
              <div className="flex-1">
                <h3 className="text-2xl font-serif font-black text-ink-900 mb-3">
                  {phaseInfo.name}
                </h3>
                <div className="flex items-center gap-4">
                  <div className="flex-1 h-2 bg-paper-200 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-gradient-to-r from-mystic-gold to-seal-red rounded-full transition-all duration-1000"
                      style={{ width: `${phaseProgress}%` }}
                    />
                  </div>
                  <span className="text-sm font-display font-bold text-seal-red min-w-[50px] text-right">
                    {phaseProgress}%
                  </span>
                </div>
              </div>
            </div>

            {/* 关键课题 */}
            <div className="bg-paper-50 border border-ink-800/5 rounded-sm p-6">
              <h4 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-wider mb-4">当前关键课题</h4>
              <ul className="space-y-2">
                {profile.destinyCycles?.keyLessons?.map((lesson: string, idx: number) => (
                  <li key={idx} className="flex items-start gap-2 text-ink-800/70 font-serif text-sm leading-relaxed">
                    <span className="text-seal-red font-bold">•</span>
                    {lesson}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* 决策心迹卡片 */}
        <div className="bg-white/90 backdrop-blur-xl rounded-sm shadow-glass border border-ink-800/5 p-6 md:p-8 transition-all hover:shadow-lg">
          <div className="flex justify-between items-center mb-6 pb-4 border-b border-ink-800/5">
            <h2 className="text-xl font-serif font-black text-ink-900 tracking-wider">决策心迹</h2>
            <span className="text-xs font-display font-bold text-ink-800/40 uppercase tracking-wider">
              决策模式识别
            </span>
          </div>

          <div className="space-y-6">
            {/* 核心指标 */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              {/* 风险偏好 */}
              <div className="space-y-2">
                <label className="text-[10px] font-display font-bold text-ink-800/40 uppercase tracking-wider">风险偏好</label>
                <div className="relative">
                  <div className="h-2 bg-paper-200 rounded-full overflow-hidden relative">
                    <div 
                      className="absolute top-0 bottom-0 bg-gradient-to-r from-green-500 to-seal-red rounded-full transition-all duration-500"
                      style={{ left: '0%', right: `${100 - (profile.decisionPatterns?.riskTolerance || 50)}%` }}
                    />
                  </div>
                  <div className="text-lg font-serif font-black text-ink-900 mt-2">
                    {profile.decisionPatterns?.riskTolerance || 50}%
                  </div>
                </div>
              </div>

              {/* 决策速度 */}
              <div className="space-y-2">
                <label className="text-[10px] font-display font-bold text-ink-800/40 uppercase tracking-wider">决策速度</label>
                <div className="text-lg font-serif font-bold text-ink-900">
                  {profile.decisionPatterns?.decisionSpeed === 'impulsive' ? '冲动' : 
                   profile.decisionPatterns?.decisionSpeed === 'cautious' ? '谨慎' : '深思熟虑'}
                </div>
              </div>

              {/* 成功率 */}
              <div className="space-y-2">
                <label className="text-[10px] font-display font-bold text-ink-800/40 uppercase tracking-wider">成功率</label>
                <div className="text-lg font-serif font-bold text-seal-red">
                  {profile.decisionPatterns?.successRate || 0}%
                </div>
              </div>
            </div>

            {/* 决策心迹轨迹 */}
            <div className="bg-paper-50 border border-ink-800/5 rounded-sm p-6">
              <h4 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-wider mb-4">最近决策</h4>
              <div className="space-y-2">
                {profile.decisionPatterns?.decisionHistory?.slice(0, 5).map((history, idx) => (
                  <div key={idx} className="flex items-center justify-between text-sm">
                    <span className="font-serif text-ink-800/70">
                      {new Date(history.date).toLocaleDateString()} · {history.scenario}
                    </span>
                    <span className={`font-display font-bold uppercase tracking-wider text-xs px-2 py-1 rounded-sm ${
                      history.outcome === 'positive' ? 'bg-jade-green/10 text-jade-green' :
                      history.outcome === 'negative' ? 'bg-seal-red/10 text-seal-red' :
                      'bg-paper-200 text-ink-800/60'
                    }`}>
                      {history.outcome === 'positive' ? '成功' : 
                       history.outcome === 'negative' ? '待定' : '待反馈'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* AI灵韵配置卡片 */}
        <div className="bg-white/90 backdrop-blur-xl rounded-sm shadow-glass border border-ink-800/5 p-6 md:p-8 transition-all hover:shadow-lg">
          <div className="flex justify-between items-center mb-6 pb-4 border-b border-ink-800/5">
            <h2 className="text-xl font-serif font-black text-ink-900 tracking-wider">AI灵韵配置</h2>
            <button 
              className="text-xs font-serif text-ink-800/50 hover:text-seal-red transition-colors"
              onClick={() => setShowEditModal(true)}
            >
              编辑
            </button>
          </div>

          <div className="space-y-4">
            <div className="bg-paper-50 border border-ink-800/5 rounded-sm p-6">
              <label className="text-[10px] font-display font-bold text-ink-800/40 uppercase tracking-wider mb-2 block">当前风格</label>
              <div className="text-lg font-serif font-black text-ink-900">
                {profile.aiPersonality?.responseStyle === 'traditional' ? '传统' :
                 profile.aiPersonality?.responseStyle === 'modern' ? '现代' : '融合'}
              </div>
            </div>

            <p className="text-sm font-serif text-ink-800/70 leading-relaxed">
              AI将根据您的灵韵配置调整建议风格，包括语言表达、内容深度、行动建议等维度。
            </p>
          </div>
        </div>
      </div>

      {/* 编辑风格模态框 */}
      {showEditModal && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-ink-900/60 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-2xl bg-paper-100 rounded-sm shadow-2xl border border-ink-800/10 flex flex-col max-h-[90vh] overflow-hidden">
            <div className="flex items-center justify-between p-6 border-b border-ink-800/5 bg-white">
              <h2 className="font-serif font-black text-xl text-ink-900">编辑AI风格</h2>
              <button 
                className="p-2 hover:bg-paper-200 rounded-full text-ink-800/50 transition-colors"
                onClick={() => setShowEditModal(false)}
              >
                ✕
              </button>
            </div>

            <div className="overflow-y-auto p-8 md:p-12 space-y-6 bg-white/50 custom-scrollbar">
              {[
                { id: 'traditional', icon: '⚙️', name: '传统', desc: '直接、具体、行动导向' },
                { id: 'modern', icon: '⚖️', name: '现代', desc: '全面、中肯、兼顾理论' },
                { id: 'hybrid', icon: '📖', name: '融合', desc: '深度、抽象、富有诗意' }
              ].map(style => (
                <button
                  key={style.id}
                  className={`p-6 border-2 border-ink-800/10 rounded-sm transition-all hover:border-mystic-gold/30 hover:bg-mystic-gold/5 group ${selectedStyle === style.id ? 'border-mystic-gold bg-mystic-gold/10' : ''}`}
                  onClick={() => setSelectedStyle(style.id)}
                >
                  <span className="text-3xl mb-3 block">{style.icon}</span>
                  <h3 className="font-serif font-bold text-ink-900 text-lg mb-2">{style.name}</h3>
                  <p className="font-serif text-sm text-ink-800/60 leading-relaxed">{style.desc}</p>
                </button>
              ))}
            </div>

            <div className="p-6 border-t border-ink-800/5 bg-white">
              <button 
                className="w-full py-3 bg-seal-red text-paper-50 font-display font-bold text-sm uppercase tracking-widest rounded-sm hover:bg-seal-red-light transition-all shadow-lg"
                onClick={handleUpdateStyle}
              >
                保存更改
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
