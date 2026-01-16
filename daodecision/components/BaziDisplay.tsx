
import React from 'react';
import { BaziChart } from '../types';

interface BaziDisplayProps {
  bazi: BaziChart;
}

const ELEMENT_COLORS: Record<string, string> = {
  '木': 'bg-jade-green',
  '火': 'bg-seal-red',
  '土': 'bg-mystic-gold',
  '金': 'bg-gray-400',
  '水': 'bg-ink-900'
};

const GAN_WUXING: Record<string, string> = {
  '甲': '木', '乙': '木', '丙': '火', '丁': '火', '戊': '土', '己': '土', '庚': '金', '辛': '金', '壬': '水', '癸': '水'
};

const ZHI_WUXING: Record<string, string> = {
  '子': '水', '亥': '水', '寅': '木', '卯': '木', '巳': '火', '午': '火', '申': '金', '酉': '金', '辰': '土', '戌': '土', '丑': '土', '未': '土'
};

const getWuXing = (char: string): string => GAN_WUXING[char] || ZHI_WUXING[char] || '';

const Pillar: React.FC<{ title: string; content: string }> = ({ title, content }) => {
  const chars = content && content.length === 2 && !content.includes('未') 
    ? content.split('') 
    : [content];

  return (
    <div className="flex flex-col items-center p-3 border-r last:border-r-0 border-ink-800/10 bg-paper-100/50">
      <span className="text-[10px] text-ink-800/40 mb-2 font-serif tracking-widest uppercase">{title}</span>
      <div className="flex flex-col items-center space-y-2">
        {chars.map((char, idx) => (
           <span key={idx} className={`font-serif font-bold text-ink-900 leading-none ${chars.length === 1 ? 'text-sm' : 'text-2xl'}`}>
             {char}
           </span>
        ))}
      </div>
    </div>
  );
};

const BaziDisplay: React.FC<BaziDisplayProps> = ({ bazi }) => {
  // Recalculate counts for visualization
  const pillars = [bazi.yearColumn, bazi.monthColumn, bazi.dayColumn, bazi.timeColumn];
  const counts: Record<string, number> = { '木': 0, '火': 0, '土': 0, '金': 0, '水': 0 };
  
  pillars.forEach(p => {
    if (!p || p.length < 2 || p.includes('未')) return;
    const g = getWuXing(p[0]);
    const z = getWuXing(p[1]);
    if (g) counts[g]++;
    if (z) counts[z]++;
  });

  const total = Object.values(counts).reduce((a, b) => a + b, 0) || 1;

  return (
    <div className="w-full bg-paper-200 p-6 rounded-sm shadow-sm my-6 border border-ink-800/5 relative overflow-hidden">
      {/* Decorative BG character */}
      <div className="absolute -right-4 -bottom-4 text-9xl text-ink-800/5 font-serif pointer-events-none select-none">
        命
      </div>

      <h3 className="text-center font-serif text-lg font-bold text-seal-red mb-1 tracking-[0.5em] border-b border-ink-800/10 pb-3 uppercase">
        四柱八字能量场
      </h3>
      {bazi.adjustedTimeStr && (
        <div className="text-center text-[10px] font-serif text-jade-green mb-4 opacity-70">
          {bazi.adjustedTimeStr} 真太阳时校正
        </div>
      )}
      
      <div className="grid grid-cols-4 gap-0 mb-8 border border-ink-800/10 rounded-sm overflow-hidden bg-white/60 shadow-inner">
        <Pillar title="年柱" content={bazi.yearColumn} />
        <Pillar title="月柱" content={bazi.monthColumn} />
        <Pillar title="日柱" content={bazi.dayColumn} />
        <Pillar title="时柱" content={bazi.timeColumn} />
      </div>

      {/* WuXing Visualization */}
      <div className="space-y-4 relative z-10">
        <div className="flex items-center justify-between mb-1">
          <span className="text-[10px] font-serif uppercase tracking-[0.3em] text-ink-800/40">五行能量分布 / Energy Balance</span>
        </div>
        <div className="flex h-3 w-full bg-ink-800/5 rounded-full overflow-hidden shadow-inner border border-white/20">
          {Object.entries(counts).map(([element, count]) => {
            if (count === 0) return null;
            return (
              <div 
                key={element}
                className={`${ELEMENT_COLORS[element]} transition-all duration-1000 ease-out h-full relative group`}
                style={{ width: `${(count / total) * 100}%` }}
              >
                <div className="absolute inset-0 bg-white/10 opacity-0 group-hover:opacity-100 transition-opacity"></div>
              </div>
            );
          })}
        </div>
        <div className="flex justify-between px-1">
          {Object.entries(counts).map(([element, count]) => (
            <div key={element} className="flex flex-col items-center">
              <div className={`w-2 h-2 rounded-full ${ELEMENT_COLORS[element]} mb-1 shadow-sm`}></div>
              <span className={`text-[10px] font-serif ${count > 0 ? 'text-ink-900 font-bold' : 'text-ink-800/20'}`}>
                {element} {count}
              </span>
            </div>
          ))}
        </div>
      </div>
      
      {bazi.elementAnalysis && (
        <div className="relative mt-8 bg-white/30 p-4 rounded-sm border border-ink-800/5">
            <div className="absolute top-0 left-0 w-1 h-full bg-mystic-gold/40"></div>
            <div className="pl-2 text-[11px] font-serif text-ink-800 leading-relaxed text-justify opacity-80 italic">
                {bazi.elementAnalysis}
            </div>
        </div>
      )}
    </div>
  );
};

export default BaziDisplay;
