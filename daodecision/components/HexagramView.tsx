
import React from 'react';
import { LineValue } from '../types';
import { Zap, ZapOff } from 'lucide-react';

interface HexagramViewProps {
  lines: LineValue[];
  isAnimated?: boolean;
  onToggleAnimation?: () => void;
}

const Line: React.FC<{ value: LineValue; isAnimated?: boolean }> = ({ value, isAnimated }) => {
  // 6 (Old Yin) - Moving Broken (X)
  // 7 (Young Yang) - Static Solid
  // 8 (Young Yin) - Static Broken
  // 9 (Old Yang) - Moving Solid (O)

  const isYang = value === LineValue.YoungYang || value === LineValue.OldYang;
  const isMoving = value === LineValue.OldYin || value === LineValue.OldYang;

  // Moving lines use 'seal-red' and have a more active appearance.
  // Static lines use 'ink-900'.
  const baseColor = isMoving ? 'bg-seal-red' : 'bg-ink-900';
  
  // Create a dashed pattern effect for moving lines using CSS gradients
  const patternStyle = isMoving ? {
    backgroundImage: 'repeating-linear-gradient(45deg, transparent, transparent 5px, rgba(255,255,255,0.15) 5px, rgba(255,255,255,0.15) 10px)'
  } : {};

  return (
    <div className="w-full max-w-[200px] sm:max-w-[240px] h-8 sm:h-10 flex items-center justify-between my-1 sm:my-1.5 relative group">
      {/* The Line Graphic Container */}
      <div className={`flex-1 flex items-center h-full relative p-0.5 sm:p-1 rounded-sm transition-all duration-700 ${isMoving ? 'bg-seal-red/5 ring-1 ring-seal-red/20 shadow-[0_0_15px_rgba(166,27,27,0.1)]' : ''}`}>
        
        {isYang ? (
          // Solid Line (Yang)
          <div
            className={`w-full h-4 sm:h-5 rounded-sm relative flex items-center justify-center transition-all duration-500 shadow-sm ${baseColor} ${isMoving && isAnimated ? 'animate-pulse scale-[1.02]' : ''}`}
            style={patternStyle}
          >
            {/* Old Yang Marker (O) */}
            {value === LineValue.OldYang && (
              <div className="w-2.5 h-2.5 sm:w-3 sm:h-3 rounded-full border-2 border-white/60 flex items-center justify-center">
                <div className="w-0.5 h-0.5 sm:w-1 sm:h-1 rounded-full bg-white/40"></div>
              </div>
            )}
            {!isMoving && <div className="absolute top-0 left-0 w-full h-[1px] bg-white/10"></div>}
          </div>
        ) : (
          // Broken Line (Yin)
          <div className="w-full flex justify-between h-4 sm:h-5 relative items-center">
            <div
              className={`w-[44%] h-full rounded-sm shadow-sm transition-all duration-500 ${baseColor} ${isMoving && isAnimated ? 'animate-pulse scale-[1.02]' : ''}`}
              style={patternStyle}
            >
              {!isMoving && <div className="absolute top-0 left-0 w-full h-[1px] bg-white/10"></div>}
            </div>
            
            {/* Center Area for Old Yin Marker (X) */}
            <div className="flex-1 flex items-center justify-center">
              {value === LineValue.OldYin && (
                <div className="relative w-3 h-3 sm:w-4 sm:h-4 flex items-center justify-center opacity-60">
                  <div className="absolute w-full h-[1.5px] bg-white rotate-45"></div>
                  <div className="absolute w-full h-[1.5px] bg-white -rotate-45"></div>
                </div>
              )}
            </div>

            <div
              className={`w-[44%] h-full rounded-sm shadow-sm transition-all duration-500 ${baseColor} ${isMoving && isAnimated ? 'animate-pulse scale-[1.02]' : ''}`}
              style={patternStyle}
            >
              {!isMoving && <div className="absolute top-0 right-0 w-full h-[1px] bg-white/10"></div>}
            </div>
          </div>
        )}
      </div>

      {/* Side Status Indicator - 移动端简化 */}
      <div className={`w-8 sm:w-10 flex flex-col items-center justify-center ml-2 sm:ml-3 font-serif font-black ${isMoving ? 'text-seal-red scale-110' : 'text-ink-900/10'}`}>
        <span className="text-[8px] sm:text-[10px] uppercase tracking-tighter leading-none mb-0.5">
          {isMoving ? '动' : '静'}
        </span>
        <span className="text-xs sm:text-sm">
          {value === 6 && '╳'}
          {value === 7 && '—'}
          {value === 8 && '--'}
          {value === 9 && '○'}
        </span>
      </div>

      {/* Enhanced Tooltip - 移动端隐藏，桌面端hover显示 */}
      <div className="absolute left-full ml-4 hidden sm:group-hover:flex flex-col bg-ink-900 text-paper-100 text-[11px] p-3 rounded-sm z-50 shadow-2xl font-serif border-l-2 border-mystic-gold min-w-[120px]">
        <span className="font-black text-mystic-gold mb-1 tracking-widest uppercase">
          {value === 6 && "老阴 (变爻)"}
          {value === 7 && "少阳 (静爻)"}
          {value === 8 && "少阴 (静爻)"}
          {value === 9 && "老阳 (变爻)"}
        </span>
        <p className="opacity-60 leading-relaxed italic">
          {isMoving ? "局势正在发生质变，阳变阴/阴变阳" : "当前能量稳定，维持现状"}
        </p>
      </div>
    </div>
  );
};

const HexagramView: React.FC<HexagramViewProps> = ({ lines, isAnimated = true, onToggleAnimation }) => {
  // Lines in array are [bottom (1st), ..., top (6th)]
  // We display them top-to-bottom visually
  const displayLines = [...lines].reverse();

  return (
    <div className="flex flex-col items-center p-4 sm:p-6 border border-ink-800/10 bg-paper-100 rounded-sm relative shadow-inner">
      <div className="w-full flex justify-between items-center mb-4 sm:mb-6 border-b border-ink-800/5 pb-2 sm:pb-3">
        <div className="flex items-center gap-1.5 sm:gap-2">
          <div className="w-1 h-1 sm:w-1.5 sm:h-1.5 rounded-full bg-seal-red animate-pulse"></div>
          <h4 className="text-[9px] sm:text-[11px] font-serif font-black text-ink-900 uppercase tracking-[0.2em] sm:tracking-[0.3em]">
            {lines.length === 6 ? '本卦·格局已成' : '当前感应进度'}
          </h4>
        </div>
        {onToggleAnimation && (
          <button
            onClick={onToggleAnimation}
            className={`transition-all p-1 sm:p-1.5 rounded-full border ${isAnimated ? 'text-seal-red border-seal-red/20 bg-seal-red/5' : 'text-ink-800/30 border-transparent hover:bg-paper-200'}`}
            title={isAnimated ? "暂停气场动态" : "开启气场动态"}
          >
            {isAnimated ? <Zap size={12} className="sm:w-3.5 sm:h-3.5" fill="currentColor" /> : <ZapOff size={12} className="sm:w-3.5 sm:h-3.5" />}
          </button>
        )}
      </div>

      <div className="flex flex-col w-full items-center min-h-[180px] sm:min-h-[240px] justify-center py-2">
        {/* Empty slots for pending lines */}
        {Array.from({ length: 6 - lines.length }).map((_, i) => (
          <div key={`empty-${i}`} className="w-full max-w-[200px] sm:max-w-[240px] h-8 sm:h-10 my-1 sm:my-1.5 flex items-center px-0.5 sm:px-1">
            <div className="w-full h-4 sm:h-5 border border-dashed border-ink-800/10 rounded-sm bg-ink-800/[0.02]" />
          </div>
        ))}

        {displayLines.map((line, index) => (
          <Line
            key={`line-${lines.length - 1 - index}`}
            value={line}
            isAnimated={isAnimated}
          />
        ))}
      </div>

      <div className="mt-4 sm:mt-6 flex gap-3 sm:gap-4 text-[8px] sm:text-[9px] font-serif text-ink-800/30 uppercase tracking-widest border-t border-ink-800/5 pt-3 sm:pt-4 w-full justify-center">
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-sm bg-ink-900"></div>
          <span>静爻</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-sm bg-seal-red"></div>
          <span>动爻 (变数)</span>
        </div>
      </div>
    </div>
  );
};

export default HexagramView;
