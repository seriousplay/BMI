import React, { useState, useEffect } from 'react';
import { EnergyNode, ScenarioType } from '../types';
import { X, Save, Loader2 } from 'lucide-react';

interface EnergyNodeEditorProps {
  isOpen: boolean;
  node?: EnergyNode;
  defaultYear?: number;
  onSave: (node: Partial<EnergyNode>) => void;
  onClose: () => void;
  isLoading?: boolean;
}

const CATEGORIES: { id: ScenarioType; label: string; color: string }[] = [
  { id: 'career', label: '事业', color: 'text-seal-red bg-seal-red/5' },
  { id: 'wealth', label: '财富', color: 'text-jade-green bg-jade-green/5' },
  { id: 'relationship', label: '情感', color: 'text-mystic-gold bg-mystic-gold/5' },
  { id: 'health', label: '健康', color: 'text-ink-900 bg-ink-900/5' },
  { id: 'general', label: '其他', color: 'text-purple-600 bg-purple-100' }
];

const EnergyNodeEditor: React.FC<EnergyNodeEditorProps> = ({
  isOpen,
  node,
  defaultYear,
  onSave,
  onClose,
  isLoading = false
}) => {
  const [year, setYear] = useState<number>(node?.year || defaultYear || new Date().getFullYear());
  const [title, setTitle] = useState<string>(node?.title || '');
  const [description, setDescription] = useState<string>(node?.description || '');
  const [energyScore, setEnergyScore] = useState<number>(node?.energyScore || 50);
  const [category, setCategory] = useState<ScenarioType>(node?.category || 'general');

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

  const handleSave = () => {
    if (!year || !title || !title.trim()) return;

    onSave({
      id: node?.id,
      year,
      age: 0, // 会在保存时计算
      title: title.trim(),
      description: description.trim(),
      energyScore,
      category,
      createdAt: node?.createdAt,
      updatedAt: Date.now()
    });
  };

  useEffect(() => {
    if (node) {
      setYear(node.year);
      setTitle(node.title);
      setDescription(node.description);
      setEnergyScore(node.energyScore);
      setCategory(node.category);
    }
  }, [node]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink-900/40 backdrop-blur-sm p-4">
      <div className="bg-paper-100 w-full max-w-lg rounded-sm shadow-2xl border border-ink-800/10 animate-fade-in relative max-h-[90vh] overflow-y-auto custom-scrollbar">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 p-2 hover:bg-black/5 rounded-full transition-colors"
        >
          <X size={20} />
        </button>

        <div className="p-8">
          <h3 className="text-2xl font-serif font-black mb-6 border-l-4 border-seal-red pl-4">
            {node ? '调整能量节点' : '铭刻能量节点'}
          </h3>

          <div className="space-y-6">
            {/* 年份 */}
            <div>
              <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">
                年份
              </label>
              <input
                type="number"
                value={year}
                onChange={(e) => setYear(Number(e.target.value))}
                className="w-full bg-white p-4 border border-ink-800/10 font-serif text-lg focus:border-seal-red outline-none transition-colors rounded-sm"
                min={1900}
                max={2100}
              />
            </div>

            {/* 能量评分 */}
            <div>
              <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-3 block">
                能量感知评分 · 0-100
              </label>
              
              <div className="bg-white p-6 rounded-sm border border-ink-800/10">
                <div className="flex items-center justify-between mb-4">
                  <span className="text-3xl font-black text-ink-900">
                    {energyScore}
                  </span>
                  <span className={`px-4 py-2 rounded-sm text-sm font-bold ${getEnergyColor(energyScore)}`}>
                    {getEnergyLabel(energyScore)}
                  </span>
                </div>

                {/* 能量条 */}
                <div className="relative h-3 bg-gray-200 rounded-full overflow-hidden mb-3">
                  <div
                    className={`absolute top-0 left-0 h-full transition-all duration-300 ${
                      energyScore >= 85 ? 'bg-jade-green' :
                      energyScore >= 70 ? 'bg-emerald-500' :
                      energyScore >= 55 ? 'bg-teal-500' :
                      energyScore >= 45 ? 'bg-gray-400' :
                      energyScore >= 30 ? 'bg-orange-400' :
                      energyScore >= 15 ? 'bg-orange-600' : 'bg-red-600'
                    }`}
                    style={{ width: `${energyScore}%` }}
                  />
                </div>

                {/* 滑块 */}
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={energyScore}
                  onChange={(e) => setEnergyScore(Number(e.target.value))}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                  style={{
                    background: `linear-gradient(to right, ${
                      energyScore >= 85 ? '#10b981' :
                      energyScore >= 70 ? '#10b981' :
                      energyScore >= 55 ? '#14b8a6' :
                      energyScore >= 45 ? '#9ca3af' :
                      energyScore >= 30 ? '#fb923c' :
                      energyScore >= 15 ? '#ea580c' : '#dc2626'
                    } ${energyScore}%, #e5e7eb ${energyScore}%)`
                  }}
                />
              </div>

              {/* 能量描述 */}
              <div className="mt-3 text-sm text-ink-800/60 space-y-1">
                <p className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-jade-green"></span>
                  85-100：人生巅峰时刻
                </p>
                <p className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  70-84：高光时刻
                </p>
                <p className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-gray-400"></span>
                  45-69：平淡日常
                </p>
                <p className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-orange-600"></span>
                  15-44：低谷时期
                </p>
                <p className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-red-600"></span>
                  0-14：至暗时刻
                </p>
              </div>
            </div>

            {/* 领域 */}
            <div>
              <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">
                领域
              </label>
              <div className="grid grid-cols-5 gap-2">
                {CATEGORIES.map(cat => (
                  <button
                    key={cat.id}
                    onClick={() => setCategory(cat.id)}
                    className={`p-3 border rounded-sm transition-all ${
                      category === cat.id
                        ? `${cat.color} border-current`
                        : 'bg-white border-ink-800/10 hover:border-ink-800/30'
                    }`}
                  >
                    <span className="text-xs font-medium">{cat.label}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* 标题 */}
            <div>
              <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">
                标题
              </label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full bg-white p-4 border border-ink-800/10 font-serif focus:border-seal-red outline-none transition-colors rounded-sm"
                placeholder="譬如：大学毕业、创业开始..."
              />
            </div>

            {/* 描述 */}
            <div>
              <label className="text-xs uppercase tracking-widest text-ink-800/40 mb-2 block">
                详情描述
              </label>
              <textarea
                rows={4}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full bg-white p-4 border border-ink-800/10 font-serif focus:border-seal-red outline-none transition-colors resize-none rounded-sm"
                placeholder="当时发生了什么？你当时的感受如何？"
              />
            </div>
          </div>

          {/* 按钮 */}
          <div className="mt-8 flex gap-4">
            <button
              onClick={onClose}
              disabled={isLoading}
              className="flex-1 py-4 border border-ink-800/10 font-serif hover:bg-paper-200 transition-colors disabled:opacity-50"
            >
              取消
            </button>
            <button
              onClick={handleSave}
              disabled={isLoading || !year || !title || !title.trim()}
              className="flex-1 py-4 bg-ink-900 text-paper-100 font-serif font-black tracking-widest hover:bg-seal-red transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {isLoading ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  保存中...
                </>
              ) : (
                <>
                  <Save size={16} />
                  保存节点
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EnergyNodeEditor;
