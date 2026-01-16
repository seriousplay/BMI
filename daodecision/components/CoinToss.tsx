import React, { useState, useEffect, useCallback } from 'react';
import { LineValue } from '../types';

interface CoinTossProps {
  onLineGenerated: (line: LineValue) => void;
  currentLineIndex: number;
}

/**
 * Highly immersive bronze coin sound synthesizer.
 * Uses Web Audio API to simulate physical properties: 
 * metallic impact, air friction, surface rolling, and rattling settlement.
 */
const playRealisticCoinSound = (type: 'shake' | 'toss' | 'spin' | 'land' | 'settle', delay: number = 0) => {
  try {
    const AudioContextClass = (window as any).AudioContext || (window as any).webkitAudioContext;
    if (!AudioContextClass) return;
    
    const ctx = new AudioContextClass();
    const now = ctx.currentTime + delay;

    const createMetalPing = (freq: number, decay: number, volume: number, time: number = now) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      // Bronze has complex overtones, simulate with a triangle/sine mix
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, time);
      osc.frequency.exponentialRampToValueAtTime(freq * 0.98, time + decay);
      
      gain.gain.setValueAtTime(volume, time);
      gain.gain.exponentialRampToValueAtTime(0.0001, time + decay);
      
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(time);
      osc.stop(time + decay);

      // Add a higher harmonic for metallic brilliance
      const overtone = ctx.createOscillator();
      const overtoneGain = ctx.createGain();
      overtone.type = 'sine';
      overtone.frequency.setValueAtTime(freq * 2.13, time);
      overtoneGain.gain.setValueAtTime(volume * 0.3, time);
      overtoneGain.gain.exponentialRampToValueAtTime(0.0001, time + decay * 0.8);
      overtone.connect(overtoneGain);
      overtoneGain.connect(ctx.destination);
      overtone.start(time);
      overtone.stop(time + decay);
    };

    const createFrictionNoise = (decay: number, volume: number, bpFreq: number, time: number = now) => {
      const bufferSize = ctx.sampleRate * decay;
      const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < bufferSize; i++) {
        data[i] = Math.random() * 2 - 1;
      }
      const noise = ctx.createBufferSource();
      noise.buffer = buffer;
      
      const filter = ctx.createBiquadFilter();
      filter.type = 'bandpass';
      filter.frequency.setValueAtTime(bpFreq, time);
      filter.Q.setValueAtTime(3, time);
      
      const gain = ctx.createGain();
      gain.gain.setValueAtTime(volume, time);
      gain.gain.exponentialRampToValueAtTime(0.0001, time + decay);
      
      noise.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);
      noise.start(time);
      noise.stop(time + decay);
    };

    if (type === 'shake') {
      // Rhythmic shaking in palms
      for (let i = 0; i < 3; i++) {
        const t = now + (i * 0.15);
        createMetalPing(2200 + Math.random() * 500, 0.08, 0.04, t);
        createFrictionNoise(0.06, 0.02, 3500, t);
      }
    } else if (type === 'toss') {
      // Sharp air release
      createFrictionNoise(0.25, 0.03, 5000, now);
      createMetalPing(4500, 0.1, 0.01, now);
    } else if (type === 'spin') {
      // Simulate coins whirring in the air (periodic high freq friction)
      for (let i = 0; i < 12; i++) {
        const t = now + (i * 0.08);
        createFrictionNoise(0.03, 0.005 + Math.random() * 0.005, 6000 + i * 100, t);
      }
    } else if (type === 'land') {
      // Main heavy impact on table/paper
      createMetalPing(1100 + Math.random() * 100, 0.35, 0.1, now);
      createFrictionNoise(0.25, 0.06, 1800, now);
      
      // Secondary resonance bounce
      const bounce1 = now + 0.12;
      createMetalPing(2500, 0.1, 0.03, bounce1);
      createFrictionNoise(0.08, 0.02, 4000, bounce1);

      // Final thud (low end)
      const thud = ctx.createOscillator();
      const thudGain = ctx.createGain();
      thud.type = 'triangle';
      thud.frequency.setValueAtTime(140, now);
      thud.frequency.exponentialRampToValueAtTime(50, now + 0.18);
      thudGain.gain.setValueAtTime(0.08, now);
      thudGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.18);
      thud.connect(thudGain);
      thudGain.connect(ctx.destination);
      thud.start(now);
      thud.stop(now + 0.18);
    } else if (type === 'settle') {
      // Final rolling/rattling stop
      for (let i = 0; i < 4; i++) {
        const t = now + (i * 0.07);
        createMetalPing(3500 + Math.random() * 1000, 0.04, 0.02, t);
        createFrictionNoise(0.03, 0.01, 5000, t);
      }
    }
  } catch (e) {
    console.warn("Audio Context failed", e);
  }
};

const RealisticCoin: React.FC<{ value: number; isTossing: boolean; delay: string }> = ({ value, isTossing, delay }) => {
  return (
    <div className={`relative w-24 h-24 preserve-3d transition-all duration-[1500ms] ease-out ${isTossing ? 'animate-coinPhysics' : ''}`} style={{ transitionDelay: delay }}>
      {/* Front Side (Heads/Yang) */}
      <div className={`absolute inset-0 rounded-full border-[2px] border-[#8b6d31] bg-gradient-to-br from-[#d4af37] via-[#a67c00] to-[#5c4033] shadow-2xl flex items-center justify-center ${!isTossing && value === 3 ? 'rotate-y-0' : 'rotate-y-180'} backface-hidden`}>
        <div className="w-6 h-6 bg-[#1a1a1a] shadow-inner rotate-45 border border-[#5c4033]/30"></div>
        <div className="absolute inset-0 rounded-full border-[12px] border-transparent border-t-[#5c4033]/20 border-b-[#5c4033]/20 border-l-[#5c4033]/10 border-r-[#5c4033]/10"></div>
        <div className="absolute top-1 left-4 w-12 h-6 bg-white/10 blur-md rounded-full -rotate-45 pointer-events-none"></div>
        <div className="absolute inset-2 border border-[#5c4033]/10 rounded-full"></div>
      </div>
      
      {/* Back Side (Tails/Yin) */}
      <div className={`absolute inset-0 rounded-full border-[2px] border-[#8b6d31] bg-gradient-to-br from-[#c5a059] via-[#8b6d31] to-[#3d2b1f] shadow-2xl flex items-center justify-center rotate-y-180 backface-hidden`}>
        <div className="w-6 h-6 bg-[#1a1a1a] shadow-inner rotate-45 border border-[#5c4033]/30"></div>
        <div className="absolute inset-4 rounded-full border border-black/10"></div>
        <div className="absolute bottom-1 right-4 w-10 h-4 bg-black/30 blur-sm rounded-full rotate-45 pointer-events-none"></div>
        <div className="absolute inset-1 border-[0.5px] border-white/5 rounded-full"></div>
      </div>
    </div>
  );
};

const CoinToss: React.FC<CoinTossProps> = ({ onLineGenerated, currentLineIndex }) => {
  const [isTossing, setIsTossing] = useState(false);
  const [coins, setCoins] = useState<number[]>([2, 3, 2]); 
  const [showResult, setShowResult] = useState(false);

  const toss = useCallback(() => {
    if (isTossing || currentLineIndex >= 6) return;
    
    setIsTossing(true);
    setShowResult(false);

    // Initial Ritual Sounds
    playRealisticCoinSound('shake');
    setTimeout(() => playRealisticCoinSound('shake'), 250);
    setTimeout(() => playRealisticCoinSound('toss'), 550);
    setTimeout(() => playRealisticCoinSound('spin'), 700);

    setTimeout(() => {
      const newCoins = [
        Math.random() < 0.5 ? 2 : 3,
        Math.random() < 0.5 ? 2 : 3,
        Math.random() < 0.5 ? 2 : 3,
      ];
      setCoins(newCoins);
      setIsTossing(false);
      setShowResult(true);

      // Impact and Settlement Sequence
      setTimeout(() => playRealisticCoinSound('land'), 0);
      setTimeout(() => playRealisticCoinSound('settle'), 250);
      setTimeout(() => playRealisticCoinSound('settle'), 500);

      const sum = newCoins.reduce((a, b) => a + b, 0);
      setTimeout(() => {
        onLineGenerated(sum as LineValue);
        setShowResult(false);
      }, 2000);

    }, 1500);
  }, [isTossing, currentLineIndex, onLineGenerated]);

  return (
    <div className="flex flex-col items-center justify-center py-12 space-y-20">
      <style>{`
        .preserve-3d { transform-style: preserve-3d; }
        .backface-hidden { backface-visibility: hidden; }
        .rotate-y-180 { transform: rotateY(180deg); }
        .rotate-y-0 { transform: rotateY(0deg); }
        @keyframes coinPhysics {
          0% { transform: rotateY(0) translateY(0) rotateX(0); }
          20% { transform: rotateY(180deg) translateY(-260px) rotateX(45deg); }
          40% { transform: rotateY(720deg) translateY(-300px) rotateX(-30deg) rotateZ(100deg); }
          60% { transform: rotateY(1440deg) translateY(-160px) rotateX(20deg) rotateZ(-50deg); }
          80% { transform: rotateY(2160deg) translateY(-60px) rotateX(15deg); }
          100% { transform: rotateY(2880deg) translateY(0) rotateX(0); }
        }
        .animate-coinPhysics { 
          animation: coinPhysics 1.5s cubic-bezier(0.1, 0, 0.1, 1) infinite; 
        }
      `}</style>

      <div className="flex justify-center items-center space-x-14 h-48">
        {coins.map((val, idx) => (
          <RealisticCoin 
            key={idx} 
            value={val} 
            isTossing={isTossing} 
            delay={`${idx * 160}ms`} 
          />
        ))}
      </div>
      
      <div className="flex flex-col items-center space-y-10">
        <div className="h-16 flex items-center justify-center">
          {showResult ? (
            <div className="animate-fade-in flex flex-col items-center">
              <span className="text-4xl font-serif font-black text-seal-red tracking-[0.5em] uppercase drop-shadow-lg">
                {coins.filter(c => c === 3).length === 3 && "老 阳"}
                {coins.filter(c => c === 3).length === 2 && "少 阴"}
                {coins.filter(c => c === 3).length === 1 && "少 阳"}
                {coins.filter(c => c === 3).length === 0 && "老 阴"}
              </span>
              <div className="h-1 w-24 bg-mystic-gold mt-4 opacity-40"></div>
            </div>
          ) : (
             <p className="text-xl font-serif italic text-ink-800/60 tracking-widest animate-pulse">
               {isTossing ? "卦气交织，天机运筹..." : "屏息凝神，起卦问天"}
             </p>
          )}
        </div>

        <button
          onClick={toss}
          disabled={isTossing || currentLineIndex >= 6}
          className={`
            group relative px-28 py-7 rounded-sm text-2xl font-serif font-black tracking-[0.8em] transition-all overflow-hidden
            ${isTossing || currentLineIndex >= 6
              ? 'bg-paper-200 text-gray-300 cursor-not-allowed border border-ink-800/5' 
              : 'bg-ink-900 text-paper-100 hover:shadow-[0_40px_80px_rgba(0,0,0,0.5)] transform hover:-translate-y-1.5 hover:bg-seal-red transition-all duration-1000'
            }
          `}
        >
          <span className="relative z-10">{isTossing ? '感 应 中' : '起 卦'}</span>
          {!isTossing && (
            <div className="absolute inset-0 bg-gradient-to-r from-white/0 via-white/10 to-white/0 -translate-x-full group-hover:animate-[shimmer_3s_infinite]"></div>
          )}
        </button>
        
        <p className="text-[11px] font-serif uppercase tracking-[0.6em] text-ink-800/30 italic">
          “静思所问，至诚感应”
        </p>
      </div>
    </div>
  );
};

export default CoinToss;