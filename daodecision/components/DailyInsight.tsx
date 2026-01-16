
import React, { useMemo } from 'react';
import { UserProfile } from '../types';
import { calculateBazi, calculateDailyInsight } from '../services/baziService';
import { Sun, Cloud, Zap, Droplets, Mountain, Wind } from 'lucide-react';

interface DailyInsightProps {
  user: UserProfile;
}

const ELEMENT_ICONS: Record<string, React.ReactNode> = {
  '木': <Wind size={20} className="text-jade-green" />,
  '火': <Sun size={20} className="text-seal-red" />,
  '土': <Mountain size={20} className="text-mystic-gold" />,
  '金': <Zap size={20} className="text-gray-400" />,
  '水': <Droplets size={20} className="text-ink-900" />
};

const DailyInsight: React.FC<DailyInsightProps> = ({ user }) => {
  const insight = useMemo(() => {
    if (!user.birthDate) return null;
    const bazi = calculateBazi(user);
    return calculateDailyInsight(bazi.dayColumn);
  }, [user]);

  if (!insight) return null;

  return (
    <div className="w-full max-w-4xl mx-auto mb-16 animate-fade-in px-4">
      <div className="bg-white/60 backdrop-blur-sm border border-ink-800/5 rounded-sm p-6 flex flex-col md:flex-row items-center justify-between shadow-sm hover:shadow-md transition-shadow">
        
        {/* Left: Date & GanZhi */}
        <div className="flex items-center gap-6 mb-4 md:mb-0">
          <div className="flex flex-col items-center justify-center w-16 h-16 bg-paper-200 rounded-sm border border-ink-800/10">
            <span className="text-2xl font-serif font-black text-ink-900">{new Date().getDate()}</span>
            <span className="text-[10px] uppercase font-serif text-ink-800/40">{new Date().toLocaleString('default', { month: 'short' })}</span>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xl font-serif font-bold text-ink-900 tracking-widest">{insight.todayGanZhi}日</span>
              <div className="bg-ink-900 text-paper-100 text-[10px] px-2 py-0.5 rounded-full flex items-center gap-1">
                 {ELEMENT_ICONS[insight.todayWuXing]} 
                 <span>{insight.todayWuXing}旺</span>
              </div>
            </div>
            <p className="text-xs font-serif text-ink-800/40 mt-1 tracking-wider">今日天律 · Heavenly Rhythm</p>
          </div>
        </div>

        {/* Right: Personal Insight */}
        <div className="flex-1 md:ml-12 border-t md:border-t-0 md:border-l border-ink-800/10 pt-4 md:pt-0 md:pl-8 flex items-center justify-between">
           <div className="flex flex-col">
             <span className="text-[10px] uppercase tracking-[0.2em] text-seal-red font-bold mb-1">今日运势主星</span>
             <h3 className="text-2xl font-serif font-black text-ink-900">{insight.relationLabel}</h3>
           </div>
           <div className="text-right max-w-[200px]">
             <p className="text-sm font-serif text-ink-800/70 italic leading-relaxed">
               “{insight.relationDesc}”
             </p>
           </div>
        </div>

      </div>
    </div>
  );
};

export default DailyInsight;
