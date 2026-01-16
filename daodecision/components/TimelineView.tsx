import React, { useState, useEffect, useMemo, useRef } from 'react';
import { LifeEvent, ScenarioType, UserProfile, DaYunInfo, DecadeAnalysisRecord, EnergyNode, DestinyEnergyPoint, EnergyComparisonAnalysis } from '../types';
import { getLifeEvents, saveLifeEvent, deleteLifeEvent, getDecadeAnalysis, saveDecadeAnalysis } from '../services/storageService';
import { calculateDaYunList, calculateBazi, getYearGanZhi } from '../services/baziService';
import { calculateDestinyEnergyCurve, convertLifeEventToEnergyNode } from '../services/energyCalculationService';
import { 
  calculateFullLifecycleEnergyCurve,
  calculateTemperature,
  identifyDisease,
  identifyMedicine,
  EnergyBreakPoint
} from '../services/advancedEnergyService';
import { analyzeEnergyComparison } from '../services/energyAnalysisService';
import { Plus, Trash2, Edit2, Mountain, TrendingDown, Flag, Briefcase, Heart, Wallet, Activity, Zap, X, Save, Sparkles, Loader2, Wind, Users, Brain, RefreshCcw, History } from 'lucide-react';
import EnergyCurveView from './EnergyCurveView';
import EnergyAnalysisResult from './EnergyAnalysisResult';
import { useModal } from '../contexts/ModalContext';
import { analyzeTimelineDecade } from '../services/energyAnalysisService';

interface TimelineViewProps {
  user: UserProfile;
}

const EVENT_TYPES: { id: 'peak' | 'valley' | 'milestone'; label: string; icon: React.ReactNode; color: string }[] = [
  { id: 'peak', label: '高光时刻', icon: <Mountain size={16} />, color: 'text-seal-red bg-seal-red/5 border-seal-red/20' },
  { id: 'valley', label: '至暗时刻', icon: <TrendingDown size={16} />, color: 'text-ink-900 bg-ink-900/5 border-ink-900/20' },
  { id: 'milestone', label: '关键转折', icon: <Flag size={16} />, color: 'text-mystic-gold bg-mystic-gold/5 border-mystic-gold/20' },
];

const CATEGORIES: { id: ScenarioType; label: string; icon: React.ReactNode }[] = [
  { id: 'career', label: '事业', icon: <Briefcase size={14} /> },
  { id: 'wealth', label: '财富', icon: <Wallet size={14} /> },
  { id: 'relationship', label: '情感', icon: <Heart size={14} /> },
  { id: 'health', label: '健康', icon: <Activity size={14} /> },
  { id: 'general', label: '其他', icon: <Zap size={14} /> },
];

const ELEMENT_COLORS: Record<string, string> = {
  '木': 'bg-jade-green',
  '火': 'bg-seal-red',
  '土': 'bg-mystic-gold',
  '金': 'bg-gray-400',
  '水': 'bg-ink-900'
};

const ELEMENT_STYLES: Record<string, string> = {
  '木': 'from-jade-green/10 to-transparent text-jade-green',
  '火': 'from-seal-red/10 to-transparent text-seal-red',
  '土': 'from-mystic-gold/10 to-transparent text-mystic-gold',
  '金': 'from-gray-400/10 to-transparent text-gray-500',
  '水': 'from-ink-900/10 to-transparent text-ink-900'
};

const TimelineView: React.FC<TimelineViewProps> = ({ user }) => {
  const [events, setEvents] = useState<LifeEvent[]>([]);
  const [daYunList, setDaYunList] = useState<DaYunInfo[]>([]);
  const [selectedDaYunIndex, setSelectedDaYunIndex] = useState<number>(0);
  
  const [isEditing, setIsEditing] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [currentEvent, setCurrentEvent] = useState<Partial<LifeEvent>>({ 
    type: 'milestone', 
    category: 'career',
    energyScore: 50  // 默认值
  });
  
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<DecadeAnalysisRecord | null>(null);

  // 能量回观相关状态
  const [viewMode, setViewMode] = useState<'timeline' | 'energy'>('timeline');
  const [energyNodes, setEnergyNodes] = useState<EnergyNode[]>([]);
  const [destinyEnergyCurve, setDestinyEnergyCurve] = useState<DestinyEnergyPoint[]>([]);
  const [energyAnalysis, setEnergyAnalysis] = useState<EnergyComparisonAnalysis | null>(null);
  const [isAnalyzingEnergy, setIsAnalyzingEnergy] = useState(false);
  
  // 年份范围控制状态
  const [startYear, setStartYear] = useState<number>(0);
  const [endYear, setEndYear] = useState<number>(0);

  const scrollRef = useRef<HTMLDivElement>(null);
  const { alert, confirm } = useModal();

  // 能量感知辅助函数
  const getEnergyLabel = (score: number): string => {
    if (score >= 85) return '人生巅峰';
    if (score >= 70) return '高光时刻';
    if (score >= 55) return '高于平均';
    if (score >= 45) return '平淡日常';
    if (score >= 30) return '低于平均';
    if (score >= 15) return '低谷时期';
    return '至暗时刻';
  };

  const getEnergyColor = (score: number): string => {
    if (score >= 85) return 'bg-jade-green text-white';
    if (score >= 70) return 'bg-emerald-500 text-white';
    if (score >= 55) return 'bg-teal-500 text-white';
    if (score >= 45) return 'bg-gray-400 text-white';
    if (score >= 30) return 'bg-orange-400 text-white';
    if (score >= 15) return 'bg-orange-600 text-white';
    return 'bg-red-600 text-white';
  };

  const getEnergyLabelColor = (score: number): string => {
    if (score >= 85) return 'bg-jade-green text-white';
    if (score >= 70) return 'bg-emerald-500 text-white';
    if (score >= 55) return 'bg-teal-500 text-white';
    if (score >= 45) return 'bg-gray-400 text-white';
    if (score >= 30) return 'bg-orange-400 text-white';
    if (score >= 15) return 'bg-orange-600 text-white';
    return 'bg-red-600 text-white';
  };

  const getEnergyLabelText = (score: number): string => {
    return getEnergyLabel(score);
  };

  const getEnergyBarColor = (score: number): string => {
    if (score >= 85) return '#10b981';
    if (score >= 70) return '#10b981';
    if (score >= 55) return '#14b8a6';
    if (score >= 45) return '#9ca3af';
    if (score >= 30) return '#fb923c';
    if (score >= 15) return '#ea580c';
    return '#dc2626';
  };

  useEffect(() => {
    const load = async () => {
      setIsLoading(true);
      const data = await getLifeEvents();
      setEvents(data);
      
      if (user.birthDate) {
        const dys = calculateDaYunList(user);
        setDaYunList(dys);
        
        // 设置默认年份范围：从出生年到当前年份+10年
        const birthYear = new Date(user.birthDate).getFullYear();
        const currentYear = new Date().getFullYear();
        const defaultStartYear = Math.max(birthYear, currentYear - 30);
        const defaultEndYear = Math.min(birthYear + 100, currentYear + 10);
        
        setStartYear(defaultStartYear);
        setEndYear(defaultEndYear);
        
        // Default to current year's DaYun
        const currentIdx = dys.findIndex(dy => currentYear >= dy.startYear && currentYear <= dy.endYear);
        if (currentIdx !== -1) setSelectedDaYunIndex(currentIdx);
      }
      
      setIsLoading(false);
    };
    load();
  }, [user]);

  // 加载能量节点和命理曲线
  useEffect(() => {
    const loadEnergyData = async () => {
      // 确保所有必要条件都已满足
      if (!user.birthDate || daYunList.length === 0 || startYear === 0 || endYear === 0) {
        return;
      }
      
      // ✨ 自动从关键印记转换能量节点（包括没有energyScore的旧事件，默认给50分）
      const convertedNodes = events
        .map(event => {
          const age = getAge(event.year);
          return {
            id: `event_${event.id}`,
            year: event.year,
            age,
            title: event.title,
            description: event.description,
            energyScore: event.energyScore ?? 50, // 旧事件默认50分
            category: event.category,
            createdAt: event.createdAt || Date.now(),
            updatedAt: event.updatedAt || Date.now()
          } as EnergyNode;
        });
      
      setEnergyNodes(convertedNodes);
      
      // ✨ 计算指定年份范围的能量曲线
      const bazi = calculateBazi(user) as any;
      const birthYear = new Date(user.birthDate).getFullYear();
      const startAge = Math.max(0, startYear - birthYear);
      const endAge = Math.min(100, endYear - birthYear);
      
      const fullCurve = calculateFullLifecycleEnergyCurve(
        user,
        bazi,
        daYunList,
        startAge,  // 从用户选择的开始年份转换为年龄
        endAge      // 到用户选择的结束年份转换为年龄
      );
      setDestinyEnergyCurve(fullCurve);
    };
    loadEnergyData();
  }, [user, daYunList, events, startYear, endYear]); // ✨ 添加startYear和endYear依赖，更新年份范围时重新计算

  // Load existing analysis when selectedDaYun changes
  useEffect(() => {
    const fetchAnalysis = async () => {
        if (!daYunList.length) return;
        const currentDy = daYunList[selectedDaYunIndex];
        if (!currentDy) return;

        // Reset result first to avoid showing wrong data while loading
        setAnalysisResult(null); 
        
        // Try to get from DB
        const savedRecord = await getDecadeAnalysis(currentDy.startYear);
        if (savedRecord) {
            setAnalysisResult(savedRecord);
        }
    };
    
    fetchAnalysis();

    // Scroll Logic
    if (scrollRef.current && daYunList.length > 0) {
      const el = scrollRef.current.children[selectedDaYunIndex] as HTMLElement;
      if (el) {
        scrollRef.current.scrollTo({
          left: el.offsetLeft - scrollRef.current.clientWidth / 2 + el.clientWidth / 2,
          behavior: 'smooth'
        });
      }
    }
  }, [selectedDaYunIndex, daYunList]);

  const selectedDaYun = daYunList[selectedDaYunIndex];

  const currentDecadeEvents = useMemo(() => {
    if (!selectedDaYun) return [];
    return events
      .filter(e => e.year >= selectedDaYun.startYear && e.year <= selectedDaYun.endYear)
      .sort((a, b) => b.year - a.year);
  }, [events, selectedDaYun]);

  // Helper to calculate age relative to user birth year
  const getAge = (year: number) => {
    if (!user.birthDate) return 0;
    return year - new Date(user.birthDate).getFullYear();
  };

  const handleSave = async () => {
    if (!currentEvent.title || !currentEvent.year) return;
    setIsLoading(true);
    const eventToSave: LifeEvent = {
      id: currentEvent.id || '', 
      year: Number(currentEvent.year),
      title: currentEvent.title,
      description: currentEvent.description || '',
      impact: currentEvent.impact || '',
      type: currentEvent.type as any,
      category: currentEvent.category as any,
      energyScore: currentEvent.energyScore || 50, // ✨ 保存能量感知评分
      createdAt: currentEvent.createdAt || Date.now(),
      updatedAt: Date.now()
    };
    const updated = await saveLifeEvent(eventToSave);
    setEvents(updated);
    setIsEditing(false);
    setIsLoading(false);
  };

  const handleDelete = async (id: string) => {
    confirm(
      '删除确认',
      '确定要删除这条关键印记吗？删除后无法恢复。',
      async () => {
        setIsLoading(true);
        const updated = await deleteLifeEvent(id);
        setEvents(updated);
        setIsLoading(false);
      }
    );
  };

  const handleEdit = (event: LifeEvent) => {
    setCurrentEvent(event);
    setIsEditing(true);
  };

  const handleAnalyzeDecade = async (forceRefresh: boolean = false) => {
    if (!selectedDaYun) return;
    setIsAnalyzing(true);
    try {
      const bazi = calculateBazi(user);
      // AI Gen
      const resultJson = await analyzeTimelineDecade(user, selectedDaYun, currentDecadeEvents, bazi);
      const result = JSON.parse(resultJson);
      
      // Save to DB
      const recordToSave: DecadeAnalysisRecord = {
          startYear: selectedDaYun.startYear,
          summary: result.summary,
          socialContext: result.socialContext,
          energyField: result.energyField,
          consciousness: result.consciousness
      };
      
      const saved = await saveDecadeAnalysis(recordToSave);
      if (saved) {
          setAnalysisResult(saved);
      } else {
          // Fallback if save fails, just show it
          setAnalysisResult(recordToSave);
      }

    } catch (e) {
      console.error("Analysis failed", e);
      alert("AI 连接波动，请重试", { type: 'error', title: '分析失败' });
    } finally {
      setIsAnalyzing(false);
    }
  };

  // AI能量分析
  const handleAnalyzeEnergy = async () => {
    if (!user.birthDate || energyNodes.length === 0 || destinyEnergyCurve.length === 0) {
      alert('请先添加至少一个能量节点', { type: 'warning', title: '提示' });
      return;
    }
    
    setIsAnalyzingEnergy(true);
    try {
      const bazi = calculateBazi(user) as any;
      const analysis = await analyzeEnergyComparison(
        user,
        bazi,
        daYunList,
        energyNodes,
        destinyEnergyCurve
      );
      setEnergyAnalysis(analysis);
    } catch (e) {
      console.error('Energy analysis failed', e);
      alert('AI 分析失败，请重试', { type: 'error', title: '分析失败' });
    } finally {
      setIsAnalyzingEnergy(false);
    }
  };

  if (!user.birthDate) {
     return (
       <div className="w-full py-20 text-center animate-fade-in">
         <p className="text-ink-800/40 font-serif italic mb-4">“命由天定，运由己造。”</p>
         <p className="text-ink-900 font-bold">请先在首页完善生辰信息，以开启大运推演。</p>
       </div>
     );
  }

  if (isLoading && daYunList.length === 0) {
    return (
      <div className="w-full flex flex-col items-center justify-center py-40 opacity-50">
        <Loader2 size={40} className="animate-spin text-ink-900" />
        <p className="mt-4 font-serif text-sm tracking-widest">Calculaing Life Cycles...</p>
      </div>
    );
  }

  return (
    <div className="w-full max-w-5xl mx-auto py-12 px-4 animate-fade-in pb-32">
      <div className="flex items-center gap-4 mb-12">
        <div>
          <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">流年运程</h2>
          <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">Chronicles of Destiny</p>
        </div>
        
        <div className="flex bg-paper-200 rounded-sm p-1 ml-auto">
          <button
            onClick={() => setViewMode('timeline')}
            className={`px-4 py-2 rounded-sm text-sm font-serif transition-all ${
              viewMode === 'timeline'
                ? 'bg-white shadow-sm text-ink-900'
                : 'text-ink-800/50 hover:text-ink-900'
            }`}
          >
            <History size={16} className="inline mr-2" />
            关键印记
          </button>
          <button
            onClick={() => setViewMode('energy')}
            className={`px-4 py-2 rounded-sm text-sm font-serif transition-all ${
              viewMode === 'energy'
                ? 'bg-white shadow-sm text-ink-900'
                : 'text-ink-800/50 hover:text-ink-900'
            }`}
          >
            <Sparkles size={16} className="inline mr-2" />
            能量回观
          </button>
        </div>
      </div>

      {/* Da Yun Navigation Scroll */}
      <div className="relative mb-12 group">
        <div className="absolute left-0 top-0 bottom-0 w-12 bg-gradient-to-r from-paper-100 to-transparent z-10 pointer-events-none"></div>
        <div className="absolute right-0 top-0 bottom-0 w-12 bg-gradient-to-l from-paper-100 to-transparent z-10 pointer-events-none"></div>
        
        <div 
          ref={scrollRef}
          className="flex overflow-x-auto gap-4 pb-6 pt-2 px-12 snap-x scrollbar-hide no-scrollbar"
          style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}
        >
          {daYunList.map((dy, idx) => {
            const isActive = idx === selectedDaYunIndex;
            return (
              <button 
                key={idx}
                onClick={() => setSelectedDaYunIndex(idx)}
                className={`
                  snap-center flex-shrink-0 relative w-44 p-4 rounded-sm border transition-all duration-300
                  ${isActive 
                    ? `bg-white border-ink-800/20 shadow-lg scale-105 ring-1 ring-inset ${ELEMENT_STYLES[dy.ganWuXing].split(' ')[1]}` 
                    : 'bg-paper-200/50 border-transparent opacity-60 hover:opacity-100 hover:bg-white/50'
                  }
                `}
              >
                <div className="flex justify-between items-center mb-2">
                   <div className="flex flex-col items-start">
                     <span className={`text-xs font-serif font-bold ${isActive ? 'text-ink-900' : 'text-ink-800/40'}`}>
                       {dy.startYear}-{dy.endYear}
                     </span>
                     <span className="text-[9px] font-mono text-ink-800/30">
                       {getAge(dy.startYear)}-{getAge(dy.endYear)}岁
                     </span>
                   </div>
                   {isActive && <div className={`w-1.5 h-1.5 rounded-full ${ELEMENT_COLORS[dy.ganWuXing]}`}></div>}
                </div>
                <div className="text-center mt-2">
                   <div className={`text-2xl font-serif font-black mb-1 ${isActive ? 'text-ink-900' : 'text-ink-800/30'}`}>
                     {dy.ganZhi}
                   </div>
                   <div className="text-[10px] uppercase tracking-widest text-ink-800/40 truncate">
                     {dy.relationLabel.split('·')[0]}运
                   </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {viewMode === 'timeline' && selectedDaYun && (
        <div className="animate-fade-in">
          {/* Main Decade Dashboard */}
          <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 md:p-12 mb-16 relative overflow-hidden">
             {/* Dynamic Background Tint */}
             <div className={`absolute top-0 right-0 w-1/2 h-full bg-gradient-to-l opacity-20 pointer-events-none ${ELEMENT_STYLES[selectedDaYun.ganWuXing].split(' ')[0]}`}></div>

             <div className="relative z-10 flex flex-col md:flex-row gap-12">
                {/* Left: Energy Info */}
                <div className="w-full md:w-1/3 space-y-6">
                   <div>
                     <span className="font-display text-[10px] text-ink-800/30 tracking-[0.3em] uppercase block mb-2">Decade Energy</span>
                     <h3 className="text-4xl font-serif font-black text-ink-900 mb-2 flex items-center gap-3">
                       {selectedDaYun.ganZhi} 
                       <span className="text-lg font-normal text-ink-800/40 italic">大运</span>
                     </h3>
                     <div className="flex items-center gap-3">
                        <span className="inline-block px-2 py-1 bg-ink-900 text-paper-100 text-[10px] rounded-sm font-serif">
                           {getAge(selectedDaYun.startYear)} - {getAge(selectedDaYun.endYear)} 岁
                        </span>
                        <p className={`font-serif text-sm tracking-widest ${ELEMENT_STYLES[selectedDaYun.ganWuXing].split(' ')[1].replace('text-', 'text-opacity-80 text-')}`}>
                           {selectedDaYun.ganWuXing}{selectedDaYun.zhiWuXing} · {selectedDaYun.relationLabel}
                        </p>
                     </div>
                   </div>
                   
                   <p className="font-serif text-ink-800/60 leading-relaxed text-justify">
                     此十年行<span className="font-bold text-ink-900 mx-1">{selectedDaYun.relationLabel}</span>。
                     {selectedDaYun.ganWuXing}气主导，同时也受{selectedDaYun.zhiWuXing}气暗藏影响。
                     是生命历程中{selectedDaYun.relationLabel.includes('财') ? '资源整合与价值实现' : selectedDaYun.relationLabel.includes('官') ? '责任承担与地位提升' : selectedDaYun.relationLabel.includes('印') ? '积淀内涵与修养身心' : '自我探索与才华释放'}的关键周期。
                   </p>

                   <button 
                     onClick={() => handleAnalyzeDecade(true)}
                     disabled={isAnalyzing}
                     className="w-full py-3 border border-ink-800/10 hover:border-mystic-gold hover:text-mystic-gold-dark transition-colors font-serif text-xs font-bold tracking-[0.2em] flex items-center justify-center gap-2 group bg-white/50"
                   >
                     {isAnalyzing ? <Loader2 size={14} className="animate-spin" /> : (
                       analysisResult ? <RefreshCcw size={14} className="group-hover:rotate-180 transition-transform duration-500" /> : <Sparkles size={14} className="group-hover:text-mystic-gold" />
                     )}
                     {analysisResult ? (currentDecadeEvents.length > 0 ? '结合印记重析' : '重新推演气象') : 'AI 深度流年复盘'}
                   </button>
                   {analysisResult && (
                     <p className="text-[9px] text-center text-ink-800/30">
                       * 分析已存档。{currentDecadeEvents.length > 0 ? '若添加新印记，请点击重析。' : '添加印记后重析更精准。'}
                     </p>
                   )}
                </div>

                {/* Right: AI Analysis Result - Enhanced Structure */}
                <div className="flex-1 border-l border-ink-800/5 pl-0 md:pl-12 pt-8 md:pt-0">
                  {analysisResult ? (
                    <div className="space-y-8 animate-fade-in">
                       {/* Summary */}
                       <div className="relative mb-6">
                          <span className="absolute -top-4 -left-4 text-4xl text-seal-red/10 font-serif font-black">“</span>
                          <h4 className="text-xl font-serif font-bold text-ink-900 leading-relaxed italic relative z-10">
                            {analysisResult.summary}
                          </h4>
                       </div>
                       
                       <div className="grid md:grid-cols-2 gap-6">
                           {/* Social Context Card */}
                           <div className="bg-paper-200/30 p-5 rounded-sm border border-ink-800/5 hover:bg-paper-200/60 transition-colors">
                              <div className="flex items-center gap-2 mb-3 text-seal-red">
                                 <Users size={14} />
                                 <span className="text-[10px] uppercase font-bold tracking-widest">红尘羁绊 · Social Reality</span>
                              </div>
                              <p className="text-sm text-ink-900/80 leading-loose text-justify font-serif">
                                {analysisResult.socialContext}
                              </p>
                           </div>

                           {/* Energy Field Card */}
                           <div className="bg-paper-200/30 p-5 rounded-sm border border-ink-800/5 hover:bg-paper-200/60 transition-colors">
                              <div className="flex items-center gap-2 mb-3 text-jade-green">
                                 <Wind size={14} />
                                 <span className="text-[10px] uppercase font-bold tracking-widest">五行生克 · Energy Flow</span>
                              </div>
                              <p className="text-sm text-ink-900/80 leading-loose text-justify font-serif">
                                {analysisResult.energyField}
                              </p>
                           </div>
                       </div>

                       {/* Consciousness Card (Full Width) */}
                       <div className="bg-ink-900/5 p-5 rounded-sm border border-ink-900/10">
                           <div className="flex items-center gap-2 mb-3 text-ink-900">
                               <Brain size={14} />
                               <span className="text-[10px] uppercase font-bold tracking-widest">灵性觉知 · Consciousness</span>
                           </div>
                           <p className="text-sm text-ink-900/90 font-serif font-medium leading-loose">
                               {analysisResult.consciousness}
                           </p>
                       </div>
                    </div>
                  ) : (
                    <div className="h-full flex flex-col items-center justify-center text-center opacity-40 py-10">
                      <Wind size={40} className="mb-4 text-ink-800/20" />
                      <p className="text-sm font-serif italic max-w-xs mb-4">
                        “点击左侧按钮，让 AI 结合您的当下年龄、社会角色与五行能量，深度解读这十年的生命课题。”
                      </p>
                      {currentDecadeEvents.length > 0 && (
                        <span className="text-[10px] font-bold text-seal-red bg-seal-red/10 px-2 py-1 rounded-full">
                          已检测到 {currentDecadeEvents.length} 条关键印记，分析将更精准
                        </span>
                      )}
                    </div>
                  )}
                </div>
             </div>
          </div>

          {/* Events Timeline for this Decade */}
          <div className="relative">
             <div className="flex items-center justify-between mb-8">
               <h4 className="text-lg font-serif font-bold text-ink-900 flex items-center gap-3">
                 <span className="w-2 h-8 bg-ink-900 rounded-sm"></span>
                 关键印记 ({selectedDaYun.startYear}-{selectedDaYun.endYear})
               </h4>
               <button 
                onClick={() => { setCurrentEvent({ year: selectedDaYun.startYear, type: 'milestone', category: 'career' }); setIsEditing(true); }}
                className="text-xs font-serif font-bold text-seal-red hover:bg-seal-red/5 px-4 py-2 rounded-full transition-colors flex items-center gap-2 border border-seal-red/20"
               >
                 <Plus size={14} /> 铭刻瞬间
               </button>
             </div>

             <div className="space-y-6 relative pl-8 border-l border-ink-800/10 ml-4">
                {currentDecadeEvents.length === 0 ? (
                  <div className="py-12 text-ink-800/30 font-serif text-sm italic">
                    此大运暂无记录。回首向来萧瑟处，也无风雨也无晴？
                  </div>
                ) : (
                  currentDecadeEvents.map((event) => {
                     const typeStyle = EVENT_TYPES.find(t => t.id === event.type) || EVENT_TYPES[2];
                     const eventAge = getAge(event.year);
                     return (
                       <div key={event.id} className="relative group">
                          {/* Timeline Dot */}
                          <div className={`absolute -left-[41px] top-4 w-5 h-5 rounded-full border-[3px] border-paper-100 shadow-sm z-10 ${typeStyle.color.split(' ')[1].replace('bg-', 'bg-').replace('/5', '')}`}></div>
                          
                          <div className={`bg-white border rounded-sm p-6 shadow-sm hover:shadow-lg transition-all duration-300 group-hover:-translate-y-1 relative overflow-hidden ${typeStyle.color.replace('text-', 'border-').split(' ')[2]}`}>
                            {/* Type Indicator Bar */}
                            <div className={`absolute left-0 top-0 bottom-0 w-1 ${typeStyle.color.split(' ')[1].replace('bg-', 'bg-').replace('/5', '')}`}></div>
                            
                            <div className="flex justify-between items-start mb-2">
                               <div className="flex items-center gap-3">
                                 <span className="text-xl font-serif font-black text-ink-900">{event.year}</span>
                                 <span className="text-xs font-mono text-ink-800/40">({eventAge}岁)</span>
                                 <div className="flex items-center gap-1.5 px-2 py-0.5 bg-paper-100 rounded-sm text-[10px] text-ink-800/60 font-serif uppercase tracking-wider">
                                   {getYearGanZhi(event.year)}年
                                 </div>
                               </div>
                               <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                                  <button onClick={() => handleEdit(event)} className="p-1.5 hover:bg-paper-200 rounded-sm"><Edit2 size={12} /></button>
                                  <button onClick={() => handleDelete(event.id)} className="p-1.5 hover:bg-paper-200 rounded-sm text-seal-red"><Trash2 size={12} /></button>
                               </div>
                            </div>

                            <div className="pl-2">
                              <h5 className="font-serif font-bold text-lg text-ink-900 mb-2">{event.title}</h5>
                              <p className="text-sm font-serif text-ink-800/70 leading-relaxed mb-3">{event.description}</p>
                              {event.impact && (
                                <div className="text-xs font-serif text-seal-red/80 italic bg-seal-red/5 p-3 rounded-sm border border-seal-red/5">
                                   <Sparkles size={10} className="inline mr-1"/> {event.impact}
                                </div>
                              )}
                            </div>
                          </div>
                       </div>
                     );
                  })
                )}
             </div>
          </div>
        </div>
      )}

      {/* 能量回观视图 */}
      {viewMode === 'energy' && (
        <div className="animate-fade-in">
          <div className="bg-paper-200/30 border-l-4 border-mystic-gold p-4 mb-6 rounded-sm">
            <p className="text-sm font-serif text-ink-900/80 leading-relaxed">
              <Sparkles size={14} className="inline mr-2 text-mystic-gold" />
              能量回观将您的关键印记能量感知与命理能量曲线进行对比分析。
              <br />
              <span className="text-xs text-ink-800/50">提示：请在"关键印记"视图添加或修改事件，系统将自动同步到能量回观。</span>
            </p>
          </div>

          {/* 年份范围控制器 */}
          <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-4 mb-6">
            <div className="flex flex-wrap items-center gap-4">
              <div className="flex items-center gap-2">
                <label className="text-xs font-bold text-ink-800/60 uppercase tracking-widest">起始年份</label>
                <input
                  type="number"
                  value={startYear || ''}
                  onChange={(e) => {
                    const val = Number(e.target.value);
                    if (!isNaN(val)) {
                      setStartYear(val);
                    }
                  }}
                  onBlur={(e) => {
                    const val = Number(e.target.value);
                    const birthYear = new Date(user.birthDate).getFullYear();
                    // 验证并修正值
                    const validated = Math.max(birthYear, Math.min(val, endYear - 1));
                    setStartYear(validated);
                  }}
                  className="w-24 px-3 py-2 border border-ink-800/10 rounded-sm font-serif text-sm focus:border-seal-red outline-none"
                  placeholder="起始年"
                />
              </div>
              <div className="flex items-center gap-2">
                <label className="text-xs font-bold text-ink-800/60 uppercase tracking-widest">结束年份</label>
                <input
                  type="number"
                  value={endYear || ''}
                  onChange={(e) => {
                    const val = Number(e.target.value);
                    if (!isNaN(val)) {
                      setEndYear(val);
                    }
                  }}
                  onBlur={(e) => {
                    const val = Number(e.target.value);
                    const birthYear = new Date(user.birthDate).getFullYear();
                    // 验证并修正值
                    const validated = Math.max(startYear + 1, Math.min(val, birthYear + 100));
                    setEndYear(validated);
                  }}
                  className="w-24 px-3 py-2 border border-ink-800/10 rounded-sm font-serif text-sm focus:border-seal-red outline-none"
                  placeholder="结束年"
                />
              </div>
              <button
                onClick={() => {
                  // 验证年份范围
                  const birthYear = new Date(user.birthDate).getFullYear();
                  const validStartYear = Math.max(birthYear, Math.min(startYear, endYear - 1));
                  const validEndYear = Math.max(validStartYear + 1, Math.min(endYear, birthYear + 100));
                  
                  setStartYear(validStartYear);
                  setEndYear(validEndYear);
                  
                  // 重新计算能量曲线
                  const bazi = calculateBazi(user) as any;
                  const startAge = Math.max(0, validStartYear - birthYear);
                  const endAge = Math.min(100, validEndYear - birthYear);
                  
                  const newCurve = calculateFullLifecycleEnergyCurve(
                    user,
                    bazi,
                    daYunList,
                    startAge,
                    endAge
                  );
                  setDestinyEnergyCurve(newCurve);
                }}
                className="px-4 py-2 bg-ink-900 text-paper-100 text-sm font-bold rounded-sm hover:bg-seal-red transition-colors"
              >
                更新视图
              </button>
              <span className="text-xs text-ink-800/40 ml-auto">
                当前显示范围：{startYear}-{endYear}（{endYear - startYear + 1}年）
              </span>
            </div>
          </div>

          <EnergyCurveView
            energyNodes={energyNodes}
            destinyEnergyCurve={destinyEnergyCurve}
            startYear={startYear}
            endYear={endYear}
            daYunList={daYunList}
            onNodeClick={(node) => {
              // ✨ 点击能量节点，自动跳转到关键印记编辑
              const event = events.find(e => e.year === node.year);
              if (event) {
                handleEdit(event);
              } else {
                alert('未找到对应的关键印记，请添加该年份的关键印记。', { type: 'warning', title: '未找到记录' });
              }
            }}
          />
          
          <div className="grid md:grid-cols-2 gap-8 mt-8">
            {/* 能量节点列表 */}
            <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6">
              <div className="flex items-center justify-between mb-6">
                <h4 className="text-lg font-serif font-bold text-ink-900">能量节点来源</h4>
              </div>
              
              {energyNodes.length === 0 ? (
                <div className="py-12 text-center text-ink-800/30 font-serif text-sm italic">
                  暂无能量节点。请先在"关键印记"视图中添加带能量感知评分的事件。
                </div>
              ) : (
                <div className="space-y-4 max-h-96 overflow-y-auto custom-scrollbar">
                  {energyNodes.map(node => (
                    <div
                      key={node.id}
                      onClick={() => {
                        // ✨ 点击节点，跳转到关键印记编辑
                        const event = events.find(e => e.year === node.year);
                        if (event) {
                          handleEdit(event);
                        } else {
                          alert('未找到对应的关键印记', { type: 'warning', title: '未找到记录' });
                        }
                      }}
                      className="p-4 bg-paper-200/30 rounded-sm hover:bg-paper-200/60 transition-colors cursor-pointer group"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-serif font-bold text-ink-900">{node.year}年 ({node.age}岁)</span>
                        <span className="text-xs font-bold px-2 py-1 rounded-full bg-ink-900 text-paper-100">
                          {node.energyScore}分
                        </span>
                      </div>
                      <h5 className="font-serif font-medium text-ink-900 mb-1">{node.title}</h5>
                      <p className="text-xs text-ink-800/60 line-clamp-2">{node.description}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
            
            {/* AI分析结果 */}
            <EnergyAnalysisResult
              analysis={energyAnalysis}
              isAnalyzing={isAnalyzingEnergy}
              onAnalyze={handleAnalyzeEnergy}
            />
          </div>
        </div>
      )}


      {/* Editor Modal */}
      {isEditing && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink-900/40 backdrop-blur-sm p-4">
          <div className="bg-paper-100 w-full max-w-lg rounded-sm shadow-2xl p-8 border border-ink-800/10 animate-fade-in relative">
            <button onClick={() => setIsEditing(false)} className="absolute top-4 right-4 p-2 hover:bg-black/5 rounded-full"><X size={20}/></button>
            <h3 className="text-2xl font-serif font-black mb-6 border-l-4 border-seal-red pl-4">
              {currentEvent.id ? '修整记忆' : '铭刻时光'}
            </h3>
            
            <div className="space-y-6 max-h-[70vh] overflow-y-auto pr-2 custom-scrollbar">
              <div className="grid grid-cols-2 gap-4">
                <div>
                   <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">年份</label>
                   <input type="number" value={currentEvent.year} onChange={e => setCurrentEvent({...currentEvent, year: Number(e.target.value)})} className="w-full bg-white p-3 border border-ink-800/10 font-serif focus:border-seal-red outline-none transition-colors" />
                </div>
                <div>
                   <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">领域</label>
                   <select value={currentEvent.category} onChange={e => setCurrentEvent({...currentEvent, category: e.target.value as ScenarioType})} className="w-full bg-white p-3 border border-ink-800/10 font-serif focus:border-seal-red outline-none transition-colors">
                     {CATEGORIES.map(c => <option key={c.id} value={c.id}>{c.label}</option>)}
                   </select>
                </div>
              </div>

              <div>
                <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">事件性质</label>
                <div className="flex gap-2">
                  {EVENT_TYPES.map(t => (
                    <button 
                      key={t.id}
                      onClick={() => {
                        const defaultScore = t.id === 'peak' ? 85 : t.id === 'valley' ? 15 : 50;
                        setCurrentEvent({...currentEvent, type: t.id, energyScore: defaultScore});
                      }}
                      className={`flex-1 flex flex-col items-center p-3 border rounded-sm transition-all ${currentEvent.type === t.id ? t.color + ' ring-1 ring-offset-1' : 'bg-white border-ink-800/10 opacity-60 hover:opacity-100'}`}
                    >
                      {t.icon}
                      <span className="text-xs mt-1 font-serif">{t.label}</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* 能量感知评分 */}
              <div>
                <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">能量感知评分 · 0-100</label>
                <div className="bg-white p-4 rounded-sm border border-ink-800/10">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-2xl font-black text-ink-900">
                      {currentEvent.energyScore || 50}
                    </span>
                    <span className={`px-3 py-1 rounded-sm text-xs font-bold ${getEnergyLabelColor(currentEvent.energyScore || 50)}`}>
                      {getEnergyLabelText(currentEvent.energyScore || 50)}
                    </span>
                  </div>

                  {/* 能量条 */}
                  <div className="relative h-2 bg-gray-200 rounded-full overflow-hidden mb-3">
                    <div
                      className={`absolute top-0 left-0 h-full transition-all duration-300 ${getEnergyBarColor(currentEvent.energyScore || 50)}`}
                      style={{ width: `${currentEvent.energyScore || 50}%` }}
                    />
                  </div>

                  {/* 滑块 */}
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={currentEvent.energyScore || 50}
                    onChange={(e) => setCurrentEvent({...currentEvent, energyScore: Number(e.target.value)})}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                    style={{
                      background: `linear-gradient(to right, ${getEnergyBarColor(currentEvent.energyScore || 50)} ${currentEvent.energyScore || 50}%, #e5e7eb ${currentEvent.energyScore || 50}%)`
                    }}
                  />
                </div>
              </div>

              <div>
                 <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">标题</label>
                 <input type="text" value={currentEvent.title || ''} onChange={e => setCurrentEvent({...currentEvent, title: e.target.value})} className="w-full bg-white p-3 border border-ink-800/10 font-serif focus:border-seal-red outline-none transition-colors" placeholder="譬如：大学毕业、创业失败..." />
              </div>

              <div>
                 <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">详情描述</label>
                 <textarea rows={3} value={currentEvent.description || ''} onChange={e => setCurrentEvent({...currentEvent, description: e.target.value})} className="w-full bg-white p-3 border border-ink-800/10 font-serif focus:border-seal-red outline-none transition-colors" placeholder="当时发生了什么？" />
              </div>

              <div>
                 <label className="text-xs uppercase tracking-widest text-seal-red/60 mb-2 block flex items-center gap-2"><Sparkles size={12}/> 对生命轨迹的影响 (Impact)</label>
                 <textarea rows={3} value={currentEvent.impact || ''} onChange={e => setCurrentEvent({...currentEvent, impact: e.target.value})} className="w-full bg-red-50/30 p-3 border border-seal-red/10 font-serif placeholder-seal-red/20 text-ink-900 focus:border-seal-red outline-none transition-colors" placeholder="这件事如何改变了你对世界的看法或性格？" />
              </div>
            </div>

            <div className="mt-8 flex gap-4">
              <button onClick={() => setIsEditing(false)} className="flex-1 py-3 border border-ink-800/10 font-serif hover:bg-paper-200 transition-colors">取消</button>
              <button onClick={handleSave} disabled={isLoading} className="flex-1 py-3 bg-ink-900 text-paper-100 font-serif font-black tracking-widest hover:bg-seal-red transition-colors flex items-center justify-center gap-2 disabled:opacity-50">
                 {isLoading ? <Loader2 className="animate-spin" size={16}/> : <><Save size={16} /> 保存印记</>}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TimelineView;
