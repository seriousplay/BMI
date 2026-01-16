import React, { useState, useEffect } from 'react';
import { UserProfile, DivinationState, AppStep, BaziChart, ScenarioType, AppView } from './types';
import CoinToss from './components/CoinToss';
import HexagramView from './components/HexagramView';
import ReportView from './components/ReportView';
import ProfileSettings from './components/ProfileSettings'; 
import TimelineView from './components/TimelineView';
import JournalView from './components/JournalView';
import DailyInsight from './components/DailyInsight';
import Logo from './components/Logo';
import AuthView from './components/AuthView';
// v2新增组件导入
import { FollowUpView } from './components/FollowUpView';
import { SpiritualProfileView } from './components/SpiritualProfileView';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { ModalProvider } from './contexts/ModalContext';
import { interpretDivinationWithAI, AIModelFactory } from './services/aiModelService';
import { calculateBazi, calculateCurrentBazi } from './services/baziService';
import { saveProfile, saveDivinationRecord, getLatestProfile } from './services/storageService';
import { interpretWithRAG } from './services/ragService';
// v2新增导入
import { createFollowUp } from './services/decisionFollowUpService';
import { initializeSpiritualProfile, getSpiritualProfile } from './services/spiritualProfileService';
import { withErrorHandling } from './utils/errorHandler';
import { InputValidator } from './utils/inputValidator';
import { divinationRateLimiter } from './utils/rateLimiter';
import { ArrowRight, ShieldCheck, Briefcase, Heart, Wallet, Activity, Zap, Compass, BookOpen, History, LogOut, User as UserIcon, Eye, Sparkles } from 'lucide-react';

const initialDivinationState: DivinationState = {
  scenario: 'general',
  question: '',
  lines: [],
  isComplete: false,
  interpretation: null,
  missionInsight: null,
  isLoading: false,
  baziJson: null,
  error: null,
  historicalRef: null,
  recordId: undefined
};

const initialUserState: UserProfile = {
  name: '', birthDate: '', birthTime: '', gender: 'male', locationName: '北京 (UTC+8)', longitude: 116.40, latitude: 39.90, timezoneOffset: 8
};

// Marketing Update: Renamed labels to be more "Mystical" and "Eastern"
const SCENARIOS: { id: ScenarioType; label: string; enLabel: string; icon: React.ReactNode; desc: string }[] = [
  { id: 'career', label: '功名 · 前程', enLabel: 'Career & Destiny', icon: <Briefcase size={22} />, desc: '探寻天赋所属，推演仕途进退' },
  { id: 'wealth', label: '财禄 · 显化', enLabel: 'Wealth & Manifestation', icon: <Wallet size={22} />, desc: '洞察财库盈亏，显化物质丰盛' },
  { id: 'relationship', label: '因缘 · 羁绊', enLabel: 'Karma & Bonds', icon: <Heart size={22} />, desc: '解析宿世情缘，指引红尘聚散' },
  { id: 'health', label: '身心 · 能量', enLabel: 'Vitality & Energy', icon: <Activity size={22} />, desc: '调和五行磁场，净化身心能量' },
  { id: 'general', label: '通识 · 抉择', enLabel: 'General Guidance', icon: <Zap size={22} />, desc: '破除眼前迷雾，洞悉万事吉凶' },
];

const AppContent: React.FC = () => {
  const { session, loading, signOut } = useAuth();
  const [currentView, setCurrentView] = useState<AppView>('divination');
  const [step, setStep] = useState<AppStep>('onboarding');
  const [user, setUser] = useState<UserProfile>(initialUserState);
  const [divination, setDivination] = useState<DivinationState>(initialDivinationState);
  const [meditationProgress, setMeditationProgress] = useState(0);
  const [isProfileLoaded, setIsProfileLoaded] = useState(false);

  // Load User Profile on Mount
  useEffect(() => {
    const loadProfile = async () => {
        if (!session) return;
        const profile = await getLatestProfile();
        if (profile) {
            setUser(profile);
            setIsProfileLoaded(true);
        } else {
            // If no profile, we force user to profile view to set it up
            setCurrentView('profile');
            setIsProfileLoaded(true); 
        }

        // v2新增：检查并初始化灵性档案（仅在用户完成首次占卜后）
        // 不在这里自动初始化，让 SpiritualProfileView 组件自己处理首次初始化
        // 避免新用户在没有占卜记录时创建空档案
    };
    loadProfile();
  }, [session]);

  const startAnalysis = async () => {
    if (divination.isLoading) return;
    setDivination(prev => ({ ...prev, isLoading: true, error: null }));
    try {
      const userBazi = calculateBazi(user);
      const currentBazi = calculateCurrentBazi();
      const historicalRef = await interpretWithRAG(divination.lines, divination.question);

      // 获取AI服务实例（使用安全配置管理器）
      const { secureConfig } = await import('./utils/secureConfig');
      const provider = secureConfig.getCurrentProvider();
      const apiKey = secureConfig.getAPIKey(provider);
      const model = secureConfig.getModelName(provider);

      const aiService = AIModelFactory.getInstance({
        provider,
        apiKey,
        model,
        capabilities: {
          maxTokens: 4000,
          supportJsonMode: true,
          supportSystemInstruction: false,
          supportThinkingMode: false
        }
      });
      
      const resultJsonString = await interpretDivinationWithAI(
        user, divination.question, divination.lines, userBazi, currentBazi, historicalRef, divination.scenario, aiService
      );
      const resultData = JSON.parse(resultJsonString);
      
      const markdown = resultData.markdownAnalysis;
      const mission = resultData.missionInsight;
      
      let summary = resultData.summary;
      if (!summary && markdown) {
        const paragraphs = markdown.split('\n').filter((p: string) => {
          const t = p.trim();
          return t.length > 0 && !t.startsWith('#') && !t.startsWith('>') && !t.startsWith('-');
        });
        
        if (paragraphs.length > 0) {
          const firstPara = paragraphs[0].trim();
          const endIdx = firstPara.search(/[。！？.!?]/);
          if (endIdx > 20) {
             summary = firstPara.substring(0, endIdx + 1);
          } else {
             summary = firstPara.length > 100 ? firstPara.substring(0, 100) + '...' : firstPara;
          }
        } else {
           summary = "暂无摘要，请查看完整报告详情。";
        }
      }

      const newRecordId = await saveDivinationRecord({
        id: '', 
        timestamp: Date.now(),
        dateStr: new Date().toLocaleDateString(),
        question: divination.question,
        scenario: divination.scenario,
        hexagramName: historicalRef?.hexagramName || '未知卦',
        lines: divination.lines,
        interpretationSummary: summary,
        fullInterpretation: markdown,
        alignmentScore: mission?.alignmentScore
      });

      // v2新增：创建决策追踪记录
      if (newRecordId) {
        try {
          await createFollowUp(newRecordId);
        } catch (error) {
          console.error('创建决策追踪记录失败', error);
          // 不阻塞主流程，静默失败
        }
      }

      setDivination(prev => ({
        ...prev,
        isLoading: false,
        interpretation: markdown,
        missionInsight: mission,
        baziJson: { ...userBazi, elementAnalysis: resultData.elementAnalysis } as BaziChart,
        historicalRef: historicalRef,
        recordId: newRecordId || undefined
      }));

    } catch (error) {
      setDivination(prev => ({ ...prev, isLoading: false, error: "天机信号波动，请确认API Key并在清静处重试。" }));
    }
  };

  useEffect(() => {
    if (step === 'result' && !divination.interpretation && !divination.isLoading && !divination.error) {
      startAnalysis();
    }
  }, [step]);

  useEffect(() => {
    if (step === 'meditation') {
      const interval = setInterval(() => {
        setMeditationProgress(prev => {
          if (prev >= 100) { clearInterval(interval); setTimeout(() => setStep('divination'), 600); return 100; }
          return prev + 1;
        });
      }, 30);
      return () => clearInterval(interval);
    }
  }, [step]);

  const handleStartJourney = () => {
    if (user.name && user.birthDate) {
        setStep('select-scenario');
    } else {
        setCurrentView('profile');
    }
  };

  const handleSubmitQuestion = async () => {
    try {
      // 1. 验证问题输入
      InputValidator.validateDivinationQuestion(divination.question);

      // 2. 检查速率限制
      const userId = session?.user?.id || 'anonymous';
      await divinationRateLimiter.checkLimit(userId);

      // 3. 验证通过，进入冥想阶段
      setStep('meditation');
    } catch (error: any) {
      // 显示验证或速率限制错误
      setDivination(prev => ({
        ...prev,
        error: error.userMessage || error.message || '请求失败，请稍后重试'
      }));

      // 3秒后清除错误
      setTimeout(() => {
        setDivination(prev => ({ ...prev, error: null }));
      }, 3000);
    }
  };

  const renderDivinationFlow = () => {
    switch (step) {
      case 'onboarding':
        return (
          <div className="flex flex-col items-center text-center py-20 animate-fade-in-up max-w-4xl mx-auto z-10">
             {(user.birthDate || user.name) && <div className="mb-12 w-full"><DailyInsight user={user} /></div>}

            <div className="relative mb-12 group cursor-pointer" onClick={handleStartJourney}>
              <div className="absolute inset-0 bg-mystic-gold/20 blur-[60px] rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-1000"></div>
              <Logo size={180} className="animate-float" />
            </div>
            
            <div className="space-y-6 mb-16">
              <div>
                <h1 className="text-6xl md:text-8xl font-serif font-black text-ink-900 tracking-[0.2em] mb-4">
                  天道决策
                </h1>
                <p className="font-display text-lg md:text-xl text-seal-red tracking-[0.4em] uppercase font-bold">
                  Dao Strategic Compass
                </p>
              </div>
              <div className="w-16 h-px bg-ink-900/10 mx-auto"></div>
              <p className="text-xl md:text-2xl text-ink-800/60 font-serif italic tracking-widest max-w-2xl mx-auto leading-relaxed">
                “观天道流变，断人生进退”
              </p>
            </div>

            <button 
              onClick={handleStartJourney}
              className="group relative px-12 py-5 bg-ink-900 text-paper-50 rounded-sm overflow-hidden transition-all hover:shadow-[0_20px_40px_-10px_rgba(0,0,0,0.3)]"
            >
              <div className="absolute inset-0 bg-seal-red translate-y-full group-hover:translate-y-0 transition-transform duration-500 ease-out"></div>
              <span className="relative z-10 flex items-center gap-4 font-display font-semibold text-lg tracking-[0.3em]">
                启 程 · 问 卦 <ArrowRight size={18} />
              </span>
            </button>
          </div>
        );
      case 'input-profile':
         setTimeout(() => setCurrentView('profile'), 0);
         return null;
      case 'select-scenario':
        return (
          <div className="w-full max-w-6xl py-20 animate-fade-in-up space-y-16">
            <div className="text-center space-y-3">
              <span className="font-display text-seal-red text-sm tracking-[0.4em] font-bold uppercase">Select Realm</span>
              <h2 className="text-4xl font-serif font-black text-ink-900 tracking-widest">择选所问之事</h2>
              <div className="flex items-center justify-center gap-2 text-ink-800/40 text-sm font-serif mt-2">
                 <span>当前命主：{user.name}</span>
                 <button onClick={() => setCurrentView('profile')} className="underline hover:text-seal-red">切换</button>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
              {SCENARIOS.map((s) => (
                <button key={s.id} onClick={() => { setDivination({...divination, scenario: s.id}); setStep('input-question'); }} className="group flex flex-col items-center p-8 bg-white/60 backdrop-blur-sm border border-ink-800/5 hover:border-mystic-gold transition-all duration-500 hover:shadow-float hover:-translate-y-1 rounded-sm relative overflow-hidden">
                  <div className="absolute inset-0 bg-gradient-to-b from-transparent to-paper-200/50 opacity-0 group-hover:opacity-100 transition-opacity"></div>
                  <div className="p-4 rounded-full bg-paper-200 text-ink-700 group-hover:bg-ink-900 group-hover:text-paper-50 mb-6 transition-all duration-500 relative z-10">{s.icon}</div>
                  <span className="font-serif font-bold text-lg mb-2 text-ink-900 relative z-10">{s.label}</span>
                  <span className="font-display text-[9px] font-bold text-ink-800/30 tracking-widest uppercase mb-4 relative z-10">{s.enLabel}</span>
                  <span className="text-[10px] text-center font-serif text-ink-800/50 leading-relaxed tracking-wider relative z-10 px-2">{s.desc}</span>
                </button>
              ))}
            </div>
          </div>
        );
      case 'input-question':
        return (
          <div className="w-full max-w-3xl py-20 animate-fade-in-up space-y-12">
             <div className="text-center space-y-3">
              <span className="font-display text-seal-red text-sm tracking-[0.4em] font-bold uppercase">Formulate Intention</span>
              <h2 className="text-4xl font-serif font-black text-ink-900 tracking-widest">诚 心 叩 问</h2>
            </div>
            
            <div className="bg-ink-900 p-16 rounded-sm shadow-2xl relative overflow-hidden group border border-ink-800">
              <div className="absolute top-0 right-0 p-12 opacity-[0.03] group-hover:scale-110 transition-transform duration-[3000ms]">
                <Logo size={240} className="text-paper-50" />
              </div>
              <textarea 
                value={divination.question} 
                onChange={(e) => setDivination({...divination, question: e.target.value})} 
                className="w-full h-48 bg-transparent text-paper-50 text-2xl md:text-3xl font-serif leading-relaxed outline-none resize-none placeholder:text-paper-50/10 text-center relative z-10 selection:bg-seal-red selection:text-white" 
                placeholder="所思即所问，心诚则灵..." 
              />
              <div className="absolute bottom-6 left-0 right-0 text-center">
                 <span className="font-display text-[10px] text-paper-50/20 tracking-[0.5em] uppercase">Sincerity Evokes Response</span>
              </div>
            </div>

            {divination.error && (
              <div className="bg-red-50 border border-red-200 text-red-800 px-6 py-4 rounded-sm text-center">
                <p className="font-serif">{divination.error}</p>
              </div>
            )}

            <div className="flex gap-6">
              <button onClick={() => setStep('select-scenario')} className="px-10 py-4 border border-ink-800/10 hover:bg-paper-200 font-display text-xs font-bold uppercase tracking-[0.2em] transition-colors">Back</button>
              <button onClick={handleSubmitQuestion} disabled={!divination.question} className="flex-1 py-4 bg-seal-red text-paper-50 font-display font-bold text-sm uppercase tracking-[0.4em] shadow-lg hover:shadow-xl hover:bg-seal-red-light transition-all disabled:opacity-50 disabled:shadow-none">
                感 应 天 机
              </button>
            </div>
          </div>
        );
      case 'meditation':
        return (
          <div className="flex flex-col items-center py-40 animate-fade-in space-y-16">
            <div className="relative w-64 h-64 flex items-center justify-center">
               <div className="absolute inset-0 rounded-full border border-mystic-gold/10"></div>
               <div className="absolute inset-0 rounded-full border border-mystic-gold/30 animate-ping opacity-20"></div>
               <div className="absolute inset-0 rounded-full border-[3px] border-seal-red/60" style={{ clipPath: `inset(${100 - meditationProgress}% 0 0 0)`, transition: 'clip-path 0.1s linear' }}></div>
               <div className="font-serif font-black text-4xl tracking-[0.5em] text-ink-900 ml-4">静 谧</div>
            </div>
            <div className="text-center space-y-2">
              <p className="text-xl font-serif italic text-ink-800/60 tracking-widest">“屏息凝神，观照内在之光”</p>
              <p className="font-display text-[10px] font-bold text-ink-800/20 tracking-[0.5em] uppercase">Synchronizing Energy Field</p>
            </div>
          </div>
        );
      case 'divination':
        return (
          <div className="w-full max-w-6xl py-12 animate-fade-in-up space-y-12">
            <div className="flex justify-between items-end border-b border-ink-800/5 pb-8">
              <div>
                <span className="font-display text-seal-red text-xs tracking-[0.4em] font-bold uppercase block mb-2">Hexagram Formation</span>
                <h2 className="text-5xl font-serif font-black tracking-[0.3em] text-ink-900">起 卦 演 化</h2>
              </div>
              <div className="font-display text-5xl font-bold text-seal-red opacity-20">{divination.lines.length}<span className="text-2xl">/6</span></div>
            </div>
            <div className="grid lg:grid-cols-[1.2fr_1fr] gap-16 lg:gap-24 items-center">
              <CoinToss onLineGenerated={(l) => {
                const nl = [...divination.lines, l];
                setDivination({...divination, lines: nl});
                if (nl.length === 6) setTimeout(() => setStep('result'), 1000);
              }} currentLineIndex={divination.lines.length} />
              <div className="bg-white/50 backdrop-blur-sm p-12 rounded-sm border border-ink-800/5 shadow-glass"><HexagramView lines={divination.lines} /></div>
            </div>
          </div>
        );
      case 'result':
        return <ReportView {...divination} recordId={divination.recordId} bazi={divination.baziJson} user={user} onReset={() => { setDivination(initialDivinationState); setStep('select-scenario'); }} onRetry={startAnalysis} />;
    }
  };

  if (loading) return <div className="min-h-screen bg-paper-100 flex items-center justify-center"><Logo className="animate-pulse" /></div>;
  if (!session) return <AuthView />;

  return (
    <div className="min-h-screen paper-texture selection:bg-seal-red selection:text-white custom-cursor font-sans text-ink-900">
      <div className="max-w-[1600px] mx-auto min-h-screen bg-paper-100/95 shadow-2xl relative flex flex-col border-x border-ink-800/5">
        
        <header className="fixed top-0 left-0 right-0 z-50 flex justify-center pointer-events-none mt-3 sm:mt-6">
           <div className="pointer-events-auto bg-white/80 backdrop-blur-md px-4 sm:px-6 md:px-8 py-2.5 sm:py-3 md:py-4 rounded-full border border-ink-800/5 shadow-glass flex items-center gap-4 sm:gap-8 md:gap-12 max-w-[95vw] sm:max-w-[90vw]">
              <div
                className="flex items-center gap-2.5 sm:gap-3 md:gap-4 cursor-pointer group"
                onClick={() => { setCurrentView('divination'); setStep('onboarding'); }}
              >
                <div className="w-8 h-8 sm:w-9 sm:h-9 md:w-10 md:h-10 flex items-center justify-center group-hover:rotate-180 transition-transform duration-700">
                  <Logo size={32} className="sm:w-9 sm:h-9 md:w-10 md:h-10" />
                </div>
                <div className="flex flex-col">
                  <span className="text-sm sm:text-base md:text-lg font-serif font-black tracking-wide sm:tracking-wider md:tracking-widest text-ink-900 group-hover:text-seal-red transition-colors">天道决策</span>
                  <span className="text-[7px] sm:text-[8px] font-display font-bold uppercase tracking-[0.2em] sm:tracking-[0.25em] md:tracking-[0.3em] text-ink-800/40">Dao Decision</span>
                </div>
              </div>

              <div className="w-px h-6 sm:h-8 bg-ink-800/5 hidden md:block"></div>

              <nav className="hidden md:flex gap-6 lg:gap-8">
                 {[
                   { id: 'divination', label: '问卦', en: 'Consult' },
                   { id: 'journal', label: '手札', en: 'Journal' },
                   { id: 'timeline', label: '流年', en: 'Timeline' },
                   { id: 'spiritual', label: '命盘', en: 'Destiny' },
                   { id: 'followup', label: '印证', en: 'Insight' },
                   { id: 'profile', label: '设置', en: 'Settings' }
                 ].map((nav) => (
                   <button
                    key={nav.id}
                    onClick={() => setCurrentView(nav.id as AppView)}
                    className={`group flex flex-col items-center justify-center px-2 lg:px-4 py-1 relative ${currentView === nav.id ? 'text-ink-900' : 'text-ink-800/40 hover:text-ink-800/70'}`}
                   >
                     <span className="text-xs lg:text-sm font-serif font-bold tracking-wide lg:tracking-widest">{nav.label}</span>
                     <span className="text-[7px] lg:text-[8px] font-display font-bold uppercase tracking-wider opacity-0 group-hover:opacity-100 transition-opacity absolute -bottom-3">{nav.en}</span>
                     {currentView === nav.id && <div className="absolute -bottom-1 w-1 h-1 rounded-full bg-seal-red"></div>}
                   </button>
                 ))}
              </nav>

              <button onClick={() => signOut()} className="ml-2 sm:ml-4 text-ink-800/30 hover:text-seal-red transition-colors">
                <LogOut size={14} className="sm:w-4 sm:h-4" />
              </button>
           </div>
        </header>

        <div className="h-20 sm:h-24 md:h-32"></div>

        <main className="flex-1 flex flex-col items-center px-3 sm:px-4 md:px-6 lg:px-12 relative w-full max-w-[1440px] mx-auto z-0">
          {currentView === 'divination' && renderDivinationFlow()}
          {currentView === 'journal' && <JournalView />}
          {currentView === 'timeline' && <TimelineView user={user} />}
          {currentView === 'profile' && <ProfileSettings user={user} onUpdate={(u) => setUser(u)} />}
          {/* v2新增视图 */}
          {currentView === 'followup' && (
            <div className="w-full max-w-6xl py-20 animate-fade-in-up">
              <FollowUpView />
            </div>
          )}
          {currentView === 'spiritual' && (
            <div className="w-full max-w-6xl py-20 animate-fade-in-up">
              <SpiritualProfileView />
            </div>
          )}
        </main>
        
        <div className="fixed bottom-6 left-6 right-6 bg-white/90 backdrop-blur-xl border border-ink-800/5 rounded-full p-4 md:hidden z-50 flex justify-around shadow-float">
            <button onClick={() => setCurrentView('divination')} className={`flex flex-col items-center gap-1 ${currentView === 'divination' ? 'text-seal-red' : 'text-ink-800/40'}`}>
              <Compass size={20} />
              <span className="text-[9px] font-display font-bold uppercase tracking-widest">问卦</span>
            </button>
            <button onClick={() => setCurrentView('journal')} className={`flex flex-col items-center gap-1 ${currentView === 'journal' ? 'text-seal-red' : 'text-ink-800/40'}`}>
              <BookOpen size={20} />
              <span className="text-[9px] font-display font-bold uppercase tracking-widest">手札</span>
            </button>
            <button onClick={() => setCurrentView('timeline')} className={`flex flex-col items-center gap-1 ${currentView === 'timeline' ? 'text-seal-red' : 'text-ink-800/40'}`}>
              <History size={20} />
              <span className="text-[9px] font-display font-bold uppercase tracking-widest">流年</span>
            </button>
            <button onClick={() => setCurrentView('spiritual')} className={`flex flex-col items-center gap-1 ${currentView === 'spiritual' ? 'text-seal-red' : 'text-ink-800/40'}`}>
              <Sparkles size={20} />
              <span className="text-[9px] font-display font-bold uppercase tracking-widest">命盘</span>
            </button>
            <button onClick={() => setCurrentView('followup')} className={`flex flex-col items-center gap-1 ${currentView === 'followup' ? 'text-seal-red' : 'text-ink-800/40'}`}>
              <Eye size={20} />
              <span className="text-[9px] font-display font-bold uppercase tracking-widest">印证</span>
            </button>
            <button onClick={() => setCurrentView('profile')} className={`flex flex-col items-center gap-1 ${currentView === 'profile' ? 'text-seal-red' : 'text-ink-800/40'}`}>
              <UserIcon size={20} />
              <span className="text-[9px] font-display font-bold uppercase tracking-widest">设置</span>
            </button>
        </div>

        <footer className="mt-20 border-t border-ink-800/5 bg-paper-200/30">
          <div className="max-w-7xl mx-auto px-10 py-16 flex flex-col md:flex-row justify-between items-center gap-8">
            <div className="flex items-center gap-4 opacity-50">
              <Logo size={24} className="grayscale" />
              <span className="font-display text-xs font-bold tracking-[0.2em] uppercase">Dao Decision © {new Date().getFullYear()}</span>
            </div>
            <div className="flex items-center gap-2 text-[10px] font-display font-bold tracking-[0.2em] text-ink-800/30 uppercase">
              <ShieldCheck size={14} />
              <span>Powered by AI plus Chinese Traditional Wisdom</span>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
};

const App: React.FC = () => {
  return (
    <AuthProvider>
      <ModalProvider>
        <AppContent />
      </ModalProvider>
    </AuthProvider>
  );
};

export default App;
