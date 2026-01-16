import React from 'react';
import { XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine, Area, CartesianGrid, ComposedChart } from 'recharts';
import { EnergyNode, DestinyEnergyPoint, DaYunInfo } from '../types';

interface EnergyCurveViewProps {
  energyNodes: EnergyNode[];
  destinyEnergyCurve: DestinyEnergyPoint[];
  startYear: number;
  endYear: number;
  daYunList?: DaYunInfo[];
  onNodeClick?: (node: EnergyNode) => void;
}

const EnergyCurveView: React.FC<EnergyCurveViewProps> = ({
  energyNodes,
  destinyEnergyCurve,
  startYear,
  endYear,
  daYunList = [],
  onNodeClick
}) => {
  const perceivedData = React.useMemo(() => {
    return energyNodes.map(node => ({
      year: node.year,
      energy: node.energyScore,
      isNode: true,
      nodeTitle: node.title,
      nodeDescription: node.description,
      category: node.category
    }));
  }, [energyNodes]);

  const destinyData = React.useMemo(() => {
    return destinyEnergyCurve.map(point => {
      const matchingNode = energyNodes.find(node => node.year === point.year);
      return {
        year: point.year,
        energy: point.totalEnergy,
        baseEnergy: point.baseEnergy,
        daYunInfluence: point.daYunInfluence,
        liuNianFactor: point.liuNianFactor,
        daYunGanZhi: point.daYunGanZhi,
        liuNianGanZhi: point.liuNianGanZhi,
        age: point.age,
        userEnergy: matchingNode ? matchingNode.energyScore : undefined, // 改为 undefined 而不是 null
        userTitle: matchingNode ? matchingNode.title : null,
        userDescription: matchingNode ? matchingNode.description : null,
        userCategory: matchingNode ? matchingNode.category : null,
        isNode: !!matchingNode,
        hasNode: !!matchingNode
      };
    });
  }, [destinyEnergyCurve, energyNodes]);

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload || payload.length === 0) return null;

    const destinyEntry = payload.find((p: any) => p.name === '命理能量');

    return (
      <div className="bg-white/95 backdrop-blur-sm border border-ink-800/10 rounded-sm shadow-lg p-4 min-w-[280px]">
        <div className="text-sm font-bold text-ink-900 mb-2 border-b border-ink-800/10 pb-2">
          {label}年 ({destinyEntry?.payload?.age || '?'}岁)
        </div>
        {payload.map((entry: any, index: number) => {
          if (entry.name === '用户感知') {
            return (
              <div key={index} className="flex items-center justify-between gap-4 mb-1">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-seal-red"></div>
                  <span className="text-sm font-semibold text-seal-red">用户感知</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-ink-900">{entry.value}分</span>
                  {entry.payload?.isNode && (
                    <span className="text-xs text-ink-800/60 italic max-w-[120px] truncate">
                      {entry.payload.userTitle}
                    </span>
                  )}
                </div>
              </div>
            );
          } else if (entry.name === '命理能量') {
            return (
              <div key={index} className="flex items-center justify-between gap-4 mb-1">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-mystic-gold"></div>
                  <span className="text-sm font-semibold text-mystic-gold">命理能量</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-ink-900">{entry.value}分</span>
                </div>
              </div>
            );
          }
          return null;
        })}
      </div>
    );
  };

  if (!destinyData || destinyData.length === 0) {
    return (
      <div className="w-full">
        <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-serif font-bold text-ink-900 tracking-widest">
              双轨能量回观
            </h3>
          </div>
          <div className="h-[300px] flex items-center justify-center text-ink-800/40">
            <p className="text-sm font-serif italic text-center">
              请先完善个人信息，系统将自动生成命理能量曲线
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full">
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-serif font-bold text-ink-900 tracking-widest">
            双轨能量回观
          </h3>
          <div className="flex items-center gap-6 text-sm text-ink-800/60">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-seal-red"></div>
              <span className="text-sm font-semibold text-seal-red">用户感知（主观体验）</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-mystic-gold"></div>
              <span className="text-sm font-semibold text-mystic-gold">命理能量（客观结构）</span>
            </div>
          </div>
        </div>

        <div className="w-full overflow-hidden">
          <ResponsiveContainer width="100%" height={500}>
            <ComposedChart
              data={destinyData}
              margin={{ top: 40, right: 50, left: 60, bottom: 60 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                dataKey="year"
                type="number"
                scale="linear"
                domain={['dataMin', 'dataMax']}
                tickFormatter={(value) => `${value}`}
                stroke="#9ca3af"
                fontSize={12}
              />
              <YAxis
                domain={[0, 100]}
                tickFormatter={(value) => `${value}`}
                stroke="#9ca3af"
                fontSize={12}
                label={{ value: '能量值', angle: -90, position: 'insideLeft' }}
              />
              <Tooltip content={<CustomTooltip />} />
              
              <ReferenceLine y={50} stroke="#9ca3af" strokeDasharray="3 3" label="中立" />
              
              {daYunList.map((dy, idx) => {
                if (dy.startYear >= startYear && dy.startYear <= endYear) {
                  return (
                    <ReferenceLine
                      key={idx}
                      x={dy.startYear}
                      stroke="#9ca3af"
                      strokeDasharray="3 3"
                      strokeWidth={1}
                      label={{
                        value: dy.ganZhi,
                        position: 'top',
                        fill: '#6b7280',
                        fontSize: 10,
                        fontWeight: 'bold'
                      }}
                    />
                  );
                }
                return null;
              })}
              
              <Area
                type="monotone"
                dataKey="energy"
                stroke="#d4af37"
                strokeWidth={2}
                fill="#d4af37"
                fillOpacity={0.15}
                name="命理能量"
                activeDot={false}
              />
              
              <Area
                type="monotone"
                dataKey="userEnergy"
                connectNulls={true}
                stroke="#dc2626"
                strokeWidth={2.5}
                fill="none" // 不填充，只显示线
                name="用户感知"
                dot={(p: any) => {
                  const isNode = p.payload?.hasNode;
                  const hasValue = p.payload?.userEnergy !== undefined && p.payload?.userEnergy !== null;
                  // 只在有能量节点的年份显示点
                  if (!hasValue) return null;
                  return (
                    <circle
                      r={isNode ? 8 : 4}
                      fill="#dc2626"
                      stroke="#fff"
                      strokeWidth={2}
                      className={isNode ? 'cursor-pointer hover:r-10 transition-all' : ''}
                      onClick={() => isNode && onNodeClick && onNodeClick({
                        id: `event_${p.payload.year}`,
                        year: p.payload.year,
                        age: p.payload.age,
                        title: p.payload.userTitle,
                        description: p.payload.userDescription,
                        energyScore: p.payload.userEnergy,
                        category: p.payload.userCategory,
                        createdAt: Date.now(),
                        updatedAt: Date.now()
                      })}
                    />
                  );
                }}
              />
            </ComposedChart>
          </ResponsiveContainer>
        </div>

        <div className="mt-6 grid grid-cols-3 gap-4 text-center">
          <div className="bg-paper-200/50 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">能量节点</div>
            <div className="text-2xl font-black text-ink-900">{energyNodes.length}</div>
            <div className="text-xs text-ink-800/60 mt-1">个关键时期</div>
          </div>
          <div className="bg-paper-200/50 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">感知平均值</div>
            <div className="text-2xl font-black text-seal-red">
              {energyNodes.length > 0 
                ? Math.round(energyNodes.reduce((sum, n) => sum + n.energyScore, 0) / energyNodes.length)
                : '-'}
            </div>
            <div className="text-xs text-ink-800/60 mt-1">主观评分</div>
          </div>
          <div className="bg-paper-200/50 p-4 rounded-sm">
            <div className="text-xs text-ink-800/40 uppercase tracking-widest mb-2">命理平均值</div>
            <div className="text-2xl font-black text-mystic-gold">
              {destinyEnergyCurve.length > 0
                ? Math.round(destinyEnergyCurve.reduce((sum, p) => sum + p.totalEnergy, 0) / destinyEnergyCurve.length)
                : '-'}
            </div>
            <div className="text-xs text-ink-800/60 mt-1">客观评分</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EnergyCurveView;
