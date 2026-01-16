/**
 * 算法验证组件
 * 核心功能：展示历史名人八字算法验证结果
 * 技术护城河：算法准确度可视化展示
 */

import React, { useState, useEffect } from 'react';
import { 
  validateAlgorithmBatch, 
  HISTORICAL_FIGURES,
  AlgorithmValidationResult
} from '../services/algorithmValidationService';
import { Loader2, TrendingUp, TrendingDown, CheckCircle2, XCircle, Activity, Target } from 'lucide-react';

interface AlgorithmValidationProps {
  className?: string;
}

const AlgorithmValidation: React.FC<AlgorithmValidationProps> = ({ className }) => {
  const [isLoading, setIsLoading] = useState(true);
  const [validationResults, setValidationResults] = useState<{
    overallAccuracy: number;
    individualResults: AlgorithmValidationResult[];
    summary: any;
    recommendations: string[];
  } | null>(null);
  const [selectedFigure, setSelectedFigure] = useState<AlgorithmValidationResult | null>(null);

  useEffect(() => {
    const runValidation = async () => {
      setIsLoading(true);
      try {
        const results = await validateAlgorithmBatch(HISTORICAL_FIGURES);
        setValidationResults(results);
        if (results.individualResults.length > 0) {
          setSelectedFigure(results.individualResults[0]);
        }
      } catch (error) {
        console.error('算法验证失败:', error);
      } finally {
        setIsLoading(false);
      }
    };

    runValidation();
  }, []);

  if (isLoading) {
    return (
      <div className={`flex flex-col items-center justify-center py-20 ${className}`}>
        <Loader2 size={48} className="animate-spin text-ink-900 mb-4" />
        <p className="text-ink-800/40 font-serif">正在验证算法准确度...</p>
      </div>
    );
  }

  if (!validationResults) {
    return (
      <div className={`text-center py-20 ${className}`}>
        <p className="text-red-600">算法验证失败</p>
      </div>
    );
  }

  const { overallAccuracy, individualResults, summary, recommendations } = validationResults;

  return (
    <div className={`w-full max-w-7xl mx-auto ${className}`}>
      {/* 标题 */}
      <div className="mb-12">
        <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">
          算法验证报告
        </h2>
        <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">
          Algorithm Validation Report
        </p>
      </div>

      {/* 总体准确度 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-8 mb-8">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-2xl font-serif font-bold text-ink-900">总体准确度</h3>
          <div className="flex items-center gap-2">
            {overallAccuracy >= 70 ? (
              <CheckCircle2 size={24} className="text-jade-green" />
            ) : overallAccuracy >= 60 ? (
              <Activity size={24} className="text-orange-500" />
            ) : (
              <XCircle size={24} className="text-red-600" />
            )}
            <span className={`text-4xl font-black ${
              overallAccuracy >= 70 ? 'text-jade-green' :
              overallAccuracy >= 60 ? 'text-orange-500' :
              'text-red-600'
            }`}>
              {overallAccuracy}%
            </span>
          </div>
        </div>

        {/* 准确度进度条 */}
        <div className="relative h-4 bg-gray-200 rounded-full overflow-hidden mb-6">
          <div
            className={`absolute top-0 left-0 h-full transition-all duration-1000 ${
              overallAccuracy >= 70 ? 'bg-jade-green' :
              overallAccuracy >= 60 ? 'bg-orange-500' :
              'bg-red-600'
            }`}
            style={{ width: `${overallAccuracy}%` }}
          />
        </div>

        {/* 统计数据 */}
        <div className="grid grid-cols-4 gap-6">
          <div className="text-center">
            <div className="text-3xl font-black text-ink-900 mb-1">
              {summary.totalFigures}
            </div>
            <div className="text-xs text-ink-800/40 uppercase tracking-wider">
              验证人物
            </div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-black text-jade-green mb-1">
              {summary.bestFigure}
            </div>
            <div className="text-xs text-ink-800/40 uppercase tracking-wider">
              准确度最高
            </div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-black text-red-600 mb-1">
              {summary.worstFigure}
            </div>
            <div className="text-xs text-ink-800/40 uppercase tracking-wider">
              准确度最低
            </div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-black text-ink-900 mb-1">
              {summary.avgAccuracy}%
            </div>
            <div className="text-xs text-ink-800/40 uppercase tracking-wider">
              平均准确度
            </div>
          </div>
        </div>
      </div>

      {/* 建议 */}
      {recommendations.length > 0 && (
        <div className={`${
          overallAccuracy >= 70 ? 'bg-jade-green/5 border-jade-green/20' :
          overallAccuracy >= 60 ? 'bg-orange-500/5 border-orange-500/20' :
          'bg-red-600/5 border-red-600/20'
        } border rounded-sm p-6 mb-8`}>
          <h4 className="text-lg font-serif font-bold text-ink-900 mb-4 flex items-center gap-2">
            <Target size={20} />
            验证结论与建议
          </h4>
          <ul className="space-y-2">
            {recommendations.map((rec, idx) => (
              <li key={idx} className="text-sm text-ink-900/80 font-serif">
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="grid md:grid-cols-2 gap-8">
        {/* 左侧：人物列表 */}
        <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6">
          <h4 className="text-xl font-serif font-bold text-ink-900 mb-4">
            历史人物验证结果
          </h4>
          <div className="space-y-3 max-h-96 overflow-y-auto custom-scrollbar">
            {individualResults.map((result, idx) => (
              <button
                key={result.figureId}
                onClick={() => setSelectedFigure(result)}
                className={`w-full text-left p-4 rounded-sm border transition-all ${
                  selectedFigure?.figureId === result.figureId
                    ? 'border-mystic-gold bg-mystic-gold/5'
                    : 'border-ink-800/5 hover:border-mystic-gold/50'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-serif font-bold text-ink-900">
                    {result.figureName}
                  </span>
                  <span className={`text-xs font-bold px-2 py-1 rounded-full ${
                    result.accuracy.overall >= 70 ? 'bg-jade-green text-white' :
                    result.accuracy.overall >= 60 ? 'bg-orange-500 text-white' :
                    'bg-red-600 text-white'
                  }`}>
                    {result.accuracy.overall}%
                  </span>
                </div>
                <div className="text-xs text-ink-800/40 font-serif">
                  {result.patternDescription}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* 右侧：详细分析 */}
        {selectedFigure && (
          <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6">
            <h4 className="text-xl font-serif font-bold text-ink-900 mb-4">
              {selectedFigure.figureName} 详细分析
            </h4>

            {/* 命局信息 */}
            <div className="mb-6">
              <h5 className="text-sm font-bold text-ink-900 mb-3 flex items-center gap-2">
                <Target size={16} />
                命局分析
              </h5>
              <div className="bg-paper-200/30 p-4 rounded-sm space-y-2">
                {selectedFigure.insights.map((insight, idx) => (
                  <div key={idx} className="text-sm text-ink-900/80 font-serif">
                    {insight}
                  </div>
                ))}
              </div>
            </div>

            {/* 准确度统计 */}
            <div className="mb-6">
              <h5 className="text-sm font-bold text-ink-900 mb-3 flex items-center gap-2">
                <Activity size={16} />
                准确度统计
              </h5>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-paper-200/30 p-3 rounded-sm">
                  <div className="text-2xl font-black text-ink-900 mb-1">
                    {selectedFigure.accuracy.correctPredictions}/
                    {selectedFigure.accuracy.totalEvents}
                  </div>
                  <div className="text-xs text-ink-800/40 uppercase tracking-wider">
                    正确预测
                  </div>
                </div>
                <div className="bg-paper-200/30 p-3 rounded-sm">
                  <div className="text-2xl font-black text-ink-900 mb-1">
                    {selectedFigure.accuracy.overall}%
                  </div>
                  <div className="text-xs text-ink-800/40 uppercase tracking-wider">
                    总体准确度
                  </div>
                </div>
              </div>
            </div>

            {/* 关键事件验证 */}
            <div>
              <h5 className="text-sm font-bold text-ink-900 mb-3 flex items-center gap-2">
                <Activity size={16} />
                关键事件验证
              </h5>
              <div className="space-y-2 max-h-64 overflow-y-auto custom-scrollbar">
                {selectedFigure.validationTests.map((test, idx) => (
                  <div
                    key={idx}
                    className={`p-3 rounded-sm border ${
                      test.isMatch ? 'bg-jade-green/5 border-jade-green/20' :
                      'bg-red-600/5 border-red-600/20'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm font-bold text-ink-900">
                        {test.event}
                      </span>
                      <div className="flex items-center gap-2">
                        <span className="text-xs text-ink-800/40">
                          {test.age}岁
                        </span>
                        {test.isMatch ? (
                          <CheckCircle2 size={16} className="text-jade-green" />
                        ) : (
                          <XCircle size={16} className="text-red-600" />
                        )}
                      </div>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-ink-800/60">
                        期望: {test.energyExpected === 'high' ? '高' : test.energyExpected === 'medium' ? '中' : '低'}
                      </span>
                      <span className="text-ink-800/60">
                        实际: {test.calculatedEnergy}分
                      </span>
                      <span className="text-ink-800/60">
                        结果: {test.actualOutcome === 'success' ? '成功' : test.actualOutcome === 'failure' ? '失败' : '混合'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 按格局统计 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6 mt-8">
        <h4 className="text-xl font-serif font-bold text-ink-900 mb-4">
          按格局类型统计
        </h4>
        <div className="grid md:grid-cols-3 gap-4">
          {Object.entries(summary.byPattern).map(([pattern, accuracy]) => {
            const accuracyNum = accuracy as number;
            return (
              <div key={pattern} className="bg-paper-200/30 p-4 rounded-sm">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-bold text-ink-900">
                    {pattern}
                  </span>
                  <span className={`text-2xl font-black ${
                    accuracyNum >= 70 ? 'text-jade-green' :
                    accuracyNum >= 60 ? 'text-orange-500' :
                    'text-red-600'
                  }`}>
                    {accuracyNum}%
                  </span>
                </div>
                <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${
                      accuracyNum >= 70 ? 'bg-jade-green' :
                      accuracyNum >= 60 ? 'bg-orange-500' :
                      'bg-red-600'
                    }`}
                    style={{ width: `${accuracyNum}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default AlgorithmValidation;
