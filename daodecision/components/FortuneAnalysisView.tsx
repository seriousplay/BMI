/**
 * 命盘详细分析组件
 * 核心功能：展示特定出生日期的命局格局和大运趋势
 * 技术护城河：算法准确度可视化展示
 */

import React, { useState, useEffect } from 'react';
import { analyzeFortune, FortuneAnalysisResult } from '../services/fortuneAnalysisService';
import { Loader2, Activity, TrendingUp, TrendingDown, Target, BookOpen, Calendar } from 'lucide-react';

const FortuneAnalysisView: React.FC = () => {
  const [isLoading, setIsLoading] = useState(true);
  const [analysisResult, setAnalysisResult] = useState<FortuneAnalysisResult | null>(null);
  const [birthYear, setBirthYear] = useState(1975);
  const [birthMonth, setBirthMonth] = useState(11);
  const [birthDay, setBirthDay] = useState(12);
  const [birthHour, setBirthHour] = useState(19);
  const [gender, setGender] = useState<'male' | 'female'>('male');

  const handleAnalyze = async () => {
    setIsLoading(true);
    try {
      const result = await analyzeFortune(
        birthYear,
        birthMonth,
        birthDay,
        birthHour,
        gender,
        '安庆'
      );
      setAnalysisResult(result);
    } catch (error) {
      console.error('命盘分析失败:', error);
      alert('命盘分析失败，请检查输入');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    handleAnalyze();
  }, []);

  if (isLoading) {
    return (
      <div className="w-full max-w-7xl mx-auto py-20 flex flex-col items-center justify-center">
        <Loader2 size={48} className="animate-spin text-ink-900 mb-4" />
        <p className="text-ink-800/40 font-serif">正在分析命盘格局...</p>
      </div>
    );
  }

  if (!analysisResult) {
    return (
      <div className="w-full max-w-7xl mx-auto py-20 text-center">
        <p className="text-red-600">命盘分析失败</p>
      </div>
    );
  }

  const { bazi, fatePattern, daYunList, energyCurve, keyInsights } = analysisResult;

  const getEnergyColor = (energy: number): string => {
    if (energy >= 70) return 'bg-jade-green';
    if (energy >= 50) return 'bg-green-500';
    if (energy >= 30) return 'bg-yellow-400';
    if (energy >= 10) return 'bg-orange-400';
    return 'bg-red-500';
  };

  const getEnergyBarHeight = (energy: number): number => {
    return Math.max(8, (energy / 100) * 40);
  };

  return (
    <div className="w-full max-w-7xl mx-auto py-12 px-4 animate-fade-in">
      {/* 标题 */}
      <div className="mb-12">
        <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">
          命盘详细分析
        </h2>
        <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">
          Detailed Fortune Analysis
        </p>
      </div>

      {/* 出生日期 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 mb-8">
        <h3 className="text-2xl font-serif font-bold text-ink-900 mb-6 flex items-center gap-3">
          <Calendar size={28} />
          出生日期信息
        </h3>
        <div className="grid md:grid-cols-2 gap-6">
          <div>
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">出生时间</div>
            <div className="text-xl font-serif text-ink-900">
              {birthYear}年{birthMonth}月{birthDay}日 {birthHour}:45
            </div>
          </div>
          <div>
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">出生地点</div>
            <div className="text-xl font-serif text-ink-900">安庆</div>
          </div>
          <div>
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">性别</div>
            <div className="text-xl font-serif text-ink-900">
              {gender === 'male' ? '男' : '女'}
            </div>
          </div>
          <div>
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">日主</div>
            <div className="text-xl font-serif text-ink-900">
              {bazi.dayMaster}（{bazi.dayMasterElement}命）
            </div>
          </div>
        </div>
      </div>

      {/* 八字信息 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 mb-8">
        <h3 className="text-2xl font-serif font-bold text-ink-900 mb-6 flex items-center gap-3">
          <BookOpen size={28} />
          八字信息
        </h3>
        <div className="grid md:grid-cols-4 gap-6">
          <div className="bg-paper-200/30 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">年柱</div>
            <div className="text-3xl font-serif font-black text-ink-900">
              {bazi.yearColumn}
            </div>
            <div className="text-sm text-ink-800/60 font-serif mt-1">
              {bazi.year.wuXing}命
            </div>
          </div>
          <div className="bg-paper-200/30 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">月柱</div>
            <div className="text-3xl font-serif font-black text-ink-900">
              {bazi.monthColumn}
            </div>
            <div className="text-sm text-ink-800/60 font-serif mt-1">
              {bazi.month.wuXing}命
            </div>
          </div>
          <div className="bg-paper-200/30 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">日柱</div>
            <div className="text-3xl font-serif font-black text-ink-900">
              {bazi.dayColumn}
            </div>
            <div className="text-sm text-ink-800/60 font-serif mt-1">
              {bazi.day.wuXing}命
            </div>
          </div>
          <div className="bg-paper-200/30 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">时柱</div>
            <div className="text-3xl font-serif font-black text-ink-900">
              {bazi.timeColumn}
            </div>
            <div className="text-sm text-ink-800/60 font-serif mt-1">
              {bazi.time.wuXing}命
            </div>
          </div>
        </div>
      </div>

      {/* 命局格局分析 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 mb-8">
        <h3 className="text-2xl font-serif font-bold text-ink-900 mb-6 flex items-center gap-3">
          <Target size={28} />
          命局格局分析
        </h3>
        <div className="grid md:grid-cols-2 gap-8">
          <div>
            <div className="bg-mystic-gold/5 border border-mystic-gold/20 p-6 rounded-sm mb-4">
              <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">格局类型</div>
              <div className="text-2xl font-serif font-bold text-ink-900 mb-3">
                {fatePattern.pattern}
              </div>
              <div className="text-sm text-ink-900/80 font-serif leading-relaxed">
                {fatePattern.description}
              </div>
            </div>

            <div className="bg-paper-200/30 p-6 rounded-sm">
              <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">命局强弱</div>
              <div className="text-4xl font-black text-ink-900 mb-2">
                {fatePattern.strengthScore}/100
              </div>
              <div className="relative h-3 bg-gray-200 rounded-full overflow-hidden">
                <div
                  className={`absolute top-0 left-0 h-full ${
                    fatePattern.strengthScore >= 60 ? 'bg-jade-green' :
                    fatePattern.strengthScore >= 50 ? 'bg-orange-500' :
                    'bg-red-600'
                  }`}
                  style={{ width: `${fatePattern.strengthScore}%` }}
                />
              </div>
            </div>

            <div className="bg-jade-green/5 border border-jade-green/20 p-4 rounded-sm">
              <div className="text-xs text-jade-green uppercase tracking-widest mb-2">喜用五行</div>
              <div className="flex flex-wrap gap-2">
                {fatePattern.favorableWuXings.length > 0 ? (
                  fatePattern.favorableWuXings.map(wx => (
                    <span key={wx} className="px-3 py-1 bg-jade-green text-white text-sm font-serif rounded-sm">
                      {wx}
                    </span>
                  ))
                ) : (
                  <span className="text-ink-800/40 font-serif">无</span>
                )}
              </div>
            </div>

            <div className="bg-red-600/5 border border-red-600/20 p-4 rounded-sm">
              <div className="text-xs text-red-600 uppercase tracking-widest mb-2">忌神五行</div>
              <div className="flex flex-wrap gap-2">
                {fatePattern.unfavorableWuXings.length > 0 ? (
                  fatePattern.unfavorableWuXings.map(wx => (
                    <span key={wx} className="px-3 py-1 bg-red-600 text-white text-sm font-serif rounded-sm">
                      {wx}
                    </span>
                  ))
                ) : (
                  <span className="text-ink-800/40 font-serif">无</span>
                )}
              </div>
            </div>

            <div className="bg-paper-200/30 p-6 rounded-sm">
              <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">命局建议</div>
              <ul className="space-y-2">
                {fatePattern.recommendations.map((rec, idx) => (
                  <li key={idx} className="text-sm text-ink-900/80 font-serif">
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* 能量洞察 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 mb-8">
        <h3 className="text-2xl font-serif font-bold text-ink-900 mb-6 flex items-center gap-3">
          <Activity size={28} />
          生命能量洞察
        </h3>

        <div className="grid md:grid-cols-2 gap-8">
          <div className="bg-paper-200/30 p-6 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-3">整体趋势</div>
            <div className="text-sm text-ink-900/90 font-serif leading-relaxed">
              {keyInsights.overallTrend}
            </div>
          </div>

          <div className="bg-paper-200/30 p-6 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-3">生命阶段</div>
            <div className="text-sm text-ink-900/90 font-serif leading-relaxed">
              {keyInsights.lifeOverview}
            </div>
          </div>
        </div>
      </div>

      {/* 最佳时期 */}
      {keyInsights.bestPeriods.length > 0 && (
        <div className="bg-jade-green/5 border border-jade-green/20 p-8 mb-8 rounded-sm">
          <h3 className="text-xl font-serif font-bold text-jade-green mb-6 flex items-center gap-3">
            <TrendingUp size={24} />
            最佳运势时期
          </h3>
          <div className="grid md:grid-cols-3 gap-4">
            {keyInsights.bestPeriods.map((period, idx) => (
              <div key={idx} className="bg-white/80 p-4 rounded-sm">
                <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">
                  第{idx + 1}佳运
                </div>
                <div className="text-2xl font-serif font-black text-ink-900 mb-1">
                  {period.year}年（{period.age}岁）
                </div>
                <div className="text-sm text-ink-800/60 font-serif mb-2">
                  {period.daYun}运
                </div>
                <div className="text-3xl font-black text-jade-green">
                  {period.energy}分
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 挑战时期 */}
      {keyInsights.challengingPeriods.length > 0 && (
        <div className="bg-red-600/5 border border-red-600/20 p-8 mb-8 rounded-sm">
          <h3 className="text-xl font-serif font-bold text-red-600 mb-6 flex items-center gap-3">
            <TrendingDown size={24} />
            需谨慎时期
          </h3>
          <div className="grid md:grid-cols-3 gap-4">
            {keyInsights.challengingPeriods.map((period, idx) => (
              <div key={idx} className="bg-white/80 p-4 rounded-sm">
                <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">
                  第{idx + 1}挑战
                </div>
                <div className="text-2xl font-serif font-black text-ink-900 mb-1">
                  {period.year}年（{period.age}岁）
                </div>
                <div className="text-sm text-ink-800/60 font-serif mb-2">
                  {period.daYun}运
                </div>
                <div className="text-3xl font-black text-red-600">
                  {period.energy}分
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 大运列表 - 双轨能量立柱展示 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 mb-8">
        <h3 className="text-2xl font-serif font-bold text-ink-900 mb-6 flex items-center gap-3">
          <Calendar size={28} />
          大运能量趋势（双轨立柱展示）
        </h3>
        
        <div className="mb-6">
          <div className="text-sm text-ink-800/60 font-serif">
            每个大运周期显示10年的能量立柱，颜色表示能量高低
          </div>
        </div>

        <div className="grid md:grid-cols-1 gap-4">
          {daYunList.map((daYun, daYunIdx) => {
            // 计算该大运10年的平均能量
            const decadeEnergy = energyCurve
              .filter(ep => ep.age >= daYun.startYear && ep.age <= daYun.endYear)
              .reduce((sum, ep) => sum + ep.totalEnergy, 0) / 
              (energyCurve.filter(ep => ep.age >= daYun.startYear && ep.age <= daYun.endYear).length || 1);
            
            const energyLevel = decadeEnergy >= 65 ? '高' : decadeEnergy >= 45 ? '中' : '低';
            const energyColor = getEnergyColor(decadeEnergy);
            
            return (
              <div key={daYunIdx} className="mb-4">
                <div className="flex items-center justify-between mb-3">
                  <span className="font-serif font-bold text-ink-900 text-lg">
                    {daYun.startYear}-{daYun.endYear}
                    {daYun.ganZhi}运
                  </span>
                  {daYun.isCurrent && (
                    <span className="text-xs font-bold px-2 py-1 bg-mystic-gold text-paper-100 rounded-sm ml-2">
                      当前大运
                    </span>
                  )}
                </div>
                
                {/* 能量等级 */}
                <div className="flex items-center gap-4">
                  <span className={`text-xs font-bold px-2 py-1 rounded-full ${energyColor} text-white`}>
                    {energyLevel}能量
                  </span>
                  <span className="text-sm text-ink-800/60">
                    平均{Math.round(decadeEnergy)}分
                  </span>
                </div>

                {/* 十年能量立柱 */}
                <div className="flex items-end justify-center gap-1 mt-4 bg-paper-200/30 p-4 rounded-sm">
                  {Array.from({ length: 10 }, (_, idx) => {
                    const year = daYun.startYear + idx;
                    const yearEnergy = energyCurve.find(ep => ep.age === year);
                    if (!yearEnergy) return null;
                    
                    const height = getEnergyBarHeight(yearEnergy.totalEnergy);
                    const barColor = getEnergyColor(yearEnergy.totalEnergy);
                    
                    return (
                      <div 
                        key={idx}
                        className="flex-1 flex-col items-center gap-1 w-full"
                        title={`${year}年: ${Math.round(yearEnergy.totalEnergy)}分能量`}
                      >
                        <div 
                          className={`w-full rounded-t-sm transition-all duration-300 ${barColor}`}
                          style={{ height: `${height}px` }}
                        />
                        <div className="text-xs text-center text-ink-900/60 font-serif mt-1">
                          {year}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default FortuneAnalysisView;
