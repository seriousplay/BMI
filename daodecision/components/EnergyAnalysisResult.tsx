import React from 'react';
import { EnergyComparisonAnalysis } from '../types';
import { Brain, TrendingUp, AlertCircle, Sparkles, RefreshCcw, Loader2 } from 'lucide-react';

interface EnergyAnalysisResultProps {
  analysis: EnergyComparisonAnalysis | null;
  isAnalyzing: boolean;
  onAnalyze: () => void;
}

const EnergyAnalysisResult: React.FC<EnergyAnalysisResultProps> = ({
  analysis,
  isAnalyzing,
  onAnalyze
}) => {
  if (!analysis) {
    return (
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 text-center">
        <Brain size={48} className="mx-auto mb-4 text-ink-800/20" />
        <p className="text-lg font-serif italic text-ink-800/60 mb-6 max-w-md mx-auto leading-relaxed">
          "点击下方按钮，让 AI 深度分析您的感知能量与命理能量的差异，洞察生命模式的真相。"
        </p>
        <button
          onClick={onAnalyze}
          disabled={isAnalyzing}
          className="px-8 py-4 bg-ink-900 text-paper-100 font-serif font-black tracking-widest hover:bg-seal-red transition-colors flex items-center justify-center gap-3 mx-auto disabled:opacity-50"
        >
          {isAnalyzing ? (
            <>
              <Loader2 size={18} className="animate-spin" />
              AI 深度能量分析中...
            </>
          ) : (
            <>
              <Sparkles size={18} />
              AI 能量分析
            </>
          )}
        </button>
      </div>
    );
  }

  return (
    <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h3 className="text-2xl font-serif font-black text-ink-900 mb-2">
            AI 能量回观分析
          </h3>
          <p className="text-sm text-ink-800/60">
            基于命理结构与感知体验的深度对比
          </p>
        </div>
        <button
          onClick={onAnalyze}
          disabled={isAnalyzing}
          className="p-3 hover:bg-paper-200 rounded-full transition-colors group"
          title="重新分析"
        >
          <RefreshCcw size={18} className={`transition-transform ${isAnalyzing ? 'animate-spin' : 'group-hover:rotate-180'}`} />
        </button>
      </div>

      {/* 一致性评分 */}
      <div className="mb-8 bg-gradient-to-r from-ink-900/5 to-transparent p-6 rounded-sm">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-xs uppercase tracking-widest text-ink-800/40 mb-1">
              整体一致性
            </div>
            <div className="text-4xl font-black text-ink-900 flex items-baseline gap-2">
              {analysis.overallConsistency}
              <span className="text-lg text-ink-800/60">/100</span>
            </div>
          </div>
          <div className={`w-16 h-16 rounded-full flex items-center justify-center text-2xl font-bold text-white ${
            analysis.overallConsistency >= 80 ? 'bg-jade-green' :
            analysis.overallConsistency >= 60 ? 'bg-emerald-500' :
            analysis.overallConsistency >= 40 ? 'bg-gray-400' :
            analysis.overallConsistency >= 20 ? 'bg-orange-400' : 'bg-red-600'
          }`}>
            {analysis.overallConsistency >= 60 ? '✓' : '⚠'}
          </div>
        </div>
        <div className="mt-3 text-sm text-ink-800/60">
          平均偏差：{analysis.avgDeviation.toFixed(1)} 分
        </div>
      </div>

      {/* 显著偏差时期 */}
      {analysis.deviations.length > 0 && (
        <div className="mb-8">
          <h4 className="text-lg font-serif font-bold text-ink-900 mb-4 flex items-center gap-2">
            <TrendingUp size={18} className="text-seal-red" />
            显著偏差时期
          </h4>
          <div className="space-y-3">
            {analysis.deviations.map((deviation, index) => (
              <div
                key={index}
                className={`p-4 rounded-sm border-l-4 ${
                  deviation.type === 'over_perceived' 
                    ? 'bg-purple-50 border-purple-400' 
                    : deviation.type === 'under_perceived'
                    ? 'bg-blue-50 border-blue-400'
                    : 'bg-gray-50 border-gray-400'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-serif font-bold text-ink-900">
                    {deviation.period}
                  </span>
                  <span className={`text-xs font-bold px-2 py-1 rounded ${
                    deviation.type === 'over_perceived'
                      ? 'bg-purple-200 text-purple-800'
                      : deviation.type === 'under_perceived'
                      ? 'bg-blue-200 text-blue-800'
                      : 'bg-gray-200 text-gray-800'
                  }`}>
                    {deviation.type === 'over_perceived'
                      ? '感知高于命理'
                      : deviation.type === 'under_perceived'
                      ? '感知低于命理'
                      : '基本一致'}
                  </span>
                </div>
                <div className="flex items-center gap-2 mb-2">
                  <AlertCircle size={14} className={deviation.magnitude > 25 ? 'text-orange-500' : 'text-gray-400'} />
                  <span className="text-sm text-ink-800/70">
                    偏差幅度：{deviation.magnitude > 0 ? '+' : ''}{deviation.magnitude.toFixed(1)} 分
                  </span>
                </div>
                <p className="text-sm text-ink-900/90 leading-relaxed">
                  {deviation.insight}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 整体模式 */}
      {analysis.pattern && (
        <div className="mb-8 bg-ink-900/5 p-6 rounded-sm">
          <h4 className="text-sm font-bold uppercase tracking-widest text-ink-800/40 mb-3">
            能量模式
          </h4>
          <p className="text-base text-ink-900/90 leading-relaxed font-serif italic">
            {analysis.pattern}
          </p>
        </div>
      )}

      {/* 命理启示 */}
      {analysis.destinyInsights && (
        <div className="mb-8 bg-mystic-gold/5 p-6 rounded-sm border border-mystic-gold/20">
          <h4 className="text-sm font-bold uppercase tracking-widest text-mystic-gold-dark mb-3 flex items-center gap-2">
            <Sparkles size={16} />
            命理结构启示
          </h4>
          <p className="text-base text-ink-900 font-medium leading-relaxed">
            {analysis.destinyInsights}
          </p>
        </div>
      )}

      {/* 调整建议 */}
      {analysis.recommendations.length > 0 && (
        <div>
          <h4 className="text-lg font-serif font-bold text-ink-900 mb-4">
            能量调整建议
          </h4>
          <div className="space-y-3">
            {analysis.recommendations.map((recommendation, index) => (
              <div
                key={index}
                className="flex gap-3 p-4 bg-paper-200/30 rounded-sm hover:bg-paper-200/50 transition-colors"
              >
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold text-white flex-shrink-0 ${
                  index === 0 ? 'bg-jade-green' :
                  index === 1 ? 'bg-emerald-500' :
                  index === 2 ? 'bg-teal-500' :
                  index === 3 ? 'bg-orange-400' : 'bg-purple-500'
                }`}>
                  {index + 1}
                </div>
                <p className="text-sm text-ink-900/90 leading-relaxed">
                  {recommendation}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default EnergyAnalysisResult;
