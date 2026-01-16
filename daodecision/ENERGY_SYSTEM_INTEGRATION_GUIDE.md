# 双轨能量回观系统集成指南

## 已完成的组件

### 1. 核心服务层 ✅

- **types.ts** - 扩展了能量相关类型
- **services/energyCalculationService.ts** - 五行生克算法（核心技术护城河）
- **services/energyNodeService.ts** - 能量节点存储服务
- **services/energyAnalysisService.ts** - AI能量分析服务
- **supabase/migrations/20241227_add_energy_nodes.sql** - 数据库迁移

### 2. UI组件层 ✅

- **components/EnergyCurveView.tsx** - 双轨能量曲线可视化（依赖Recharts）
- **components/EnergyNodeEditor.tsx** - 能量节点编辑器
- **components/EnergyAnalysisResult.tsx** - AI分析结果展示

## 需要手动完成的集成步骤

### 步骤1: 安装依赖

```bash
npm install recharts
```

### 步骤2: 运行数据库迁移

将 `supabase/migrations/20241227_add_energy_nodes.sql` 运行到你的Supabase项目中。

### 步骤3: 修改TimelineView添加视图切换

在 `components/TimelineView.tsx` 中添加以下状态和功能：

```typescript
// 添加状态
const [viewMode, setViewMode] = useState<'timeline' | 'energy'>('timeline');
const [energyNodes, setEnergyNodes] = useState<EnergyNode[]>([]);
const [destinyEnergyCurve, setDestinyEnergyCurve] = useState<DestinyEnergyPoint[]>([]);
const [isEnergyEditorOpen, setIsEnergyEditorOpen] = useState(false);
const [currentEnergyNode, setCurrentEnergyNode] = useState<Partial<EnergyNode>>({});
const [energyAnalysis, setEnergyAnalysis] = useState<EnergyComparisonAnalysis | null>(null);
const [isAnalyzingEnergy, setIsAnalyzingEnergy] = useState(false);

// 加载能量节点和命理曲线
useEffect(() => {
  const loadEnergyData = async () => {
    if (user.birthDate && daYunList.length > 0) {
      // 加载用户感知节点
      const nodes = await getEnergyNodes();
      setEnergyNodes(nodes);
      
      // 计算命理能量曲线
      const bazi = calculateBazi(user);
      const birthYear = new Date(user.birthDate).getFullYear();
      const startYear = Math.max(birthYear, nodes.length > 0 ? Math.min(...nodes.map(n => n.year)) : birthYear);
      const endYear = Math.max(new Date().getFullYear(), nodes.length > 0 ? Math.max(...nodes.map(n => n.year)) : birthYear + 60);
      
      const curve = calculateDestinyEnergyCurve(
        user,
        bazi,
        daYunList,
        startYear,
        endYear
      );
      setDestinyEnergyCurve(curve);
    }
  };
  loadEnergyData();
}, [user, daYunList]);

// 保存能量节点
const handleSaveEnergyNode = async (node: Partial<EnergyNode>) => {
  if (!user.birthDate || !node.year) return;
  
  // 计算年龄
  const age = node.year - new Date(user.birthDate).getFullYear();
  const nodeToSave = { ...node, age };
  
  const saved = await saveEnergyNode(nodeToSave);
  if (saved) {
    const updated = energyNodes.some(n => n.id === saved.id)
      ? energyNodes.map(n => n.id === saved.id ? saved : n)
      : [...energyNodes, saved];
    setEnergyNodes(updated);
    setIsEnergyEditorOpen(false);
  }
};

// AI能量分析
const handleAnalyzeEnergy = async () => {
  if (!user.birthDate || energyNodes.length === 0 || destinyEnergyCurve.length === 0) {
    alert('请先添加至少一个能量节点');
    return;
  }
  
  setIsAnalyzingEnergy(true);
  try {
    const bazi = calculateBazi(user);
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
    alert('AI 分析失败，请重试');
  } finally {
    setIsAnalyzingEnergy(false);
  }
};
```

### 步骤4: 在TimelineView中添加视图切换按钮

在标题下方添加视图切换器：

```tsx
<div className="flex items-center gap-4 mb-12">
  <div>
    <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">
      流年运程
    </h2>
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
```

### 步骤5: 渲染能量回观视图

在TimelineView的return中，添加条件渲染：

```tsx
{viewMode === 'timeline' ? (
  // 原有的Timeline视图内容
  <div>...</div>
) : (
  // 新增的能量回观视图
  <div className="space-y-8 animate-fade-in">
    {/* 能量曲线 */}
    <EnergyCurveView
      energyNodes={energyNodes}
      destinyEnergyCurve={destinyEnergyCurve}
      startYear={destinyEnergyCurve[0]?.year || 2000}
      endYear={destinyEnergyCurve[destinyEnergyCurve.length - 1]?.year || 2030}
      onNodeClick={(node) => {
        setCurrentEnergyNode(node);
        setIsEnergyEditorOpen(true);
      }}
    />
    
    <div className="grid md:grid-cols-2 gap-8">
      {/* 能量节点列表 */}
      <div className="bg-white/80 backdrop-blur-sm rounded-sm shadow-sm border border-ink-800/5 p-6">
        <div className="flex items-center justify-between mb-6">
          <h4 className="text-lg font-serif font-bold text-ink-900">能量节点</h4>
          <button
            onClick={() => {
              setCurrentEnergyNode({ year: new Date().getFullYear(), energyScore: 50, category: 'general' });
              setIsEnergyEditorOpen(true);
            }}
            className="text-xs font-serif font-bold text-seal-red hover:bg-seal-red/5 px-4 py-2 rounded-full transition-colors flex items-center gap-2 border border-seal-red/20"
          >
            <Plus size={14} /> 添加节点
          </button>
        </div>
        
        {energyNodes.length === 0 ? (
          <div className="py-12 text-center text-ink-800/30 font-serif text-sm italic">
            暂无能量节点。点击上方按钮开始记录。
          </div>
        ) : (
          <div className="space-y-4 max-h-96 overflow-y-auto custom-scrollbar">
            {energyNodes.map(node => (
              <div
                key={node.id}
                onClick={() => {
                  setCurrentEnergyNode(node);
                  setIsEnergyEditorOpen(true);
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

{/* 能量节点编辑器 */}
<EnergyNodeEditor
  isOpen={isEnergyEditorOpen}
  node={currentEnergyNode as EnergyNode}
  onSave={handleSaveEnergyNode}
  onClose={() => setIsEnergyEditorOpen(false)}
  isLoading={isLoading}
/>
```

## 数据迁移说明

### 从旧版LifeEvent迁移到EnergyNode

如果用户已有LifeEvent数据，可以自动转换为EnergyNode。在 `components/TimelineView.tsx` 的 `load` 函数中添加：

```typescript
// 自动迁移旧数据
if (events.length > 0 && energyNodes.length === 0) {
  const migratedNodes = events.map(convertLifeEventToEnergyNode);
  if (migratedNodes.length > 0) {
    await saveEnergyNodes(migratedNodes);
    setEnergyNodes(migratedNodes);
  }
}
```

## 五行生克算法说明

核心算法在 `services/energyCalculationService.ts` 中实现：

### 1. 八字基础能量
基于日主五行在命局中的旺衰（被生助为正，被克泄为负）

### 2. 大运影响
- 被生：+15
- 生出：-10
- 被克：-15
- 克出：-20
- 同五行：+10
- 地支冲：-8

### 3. 流年因子
- 被生：+10
- 生出：-6
- 被克：-10
- 克出：-15
- 同五行：+5
- 地支冲：-6

## AI分析提示词优化

`services/energyAnalysisService.ts` 中的提示词已包含完整的分析维度，可以根据需要调整。

## 测试清单

- [ ] 能量节点可以添加、编辑、删除
- [ ] 命理能量曲线正确显示
- [ ] 双轨曲线正确对比
- [ ] AI分析可以正常运行
- [ ] 旧版LifeEvent可以自动迁移
- [ ] 两个视图可以正常切换
- [ ] 数据库迁移成功执行

## 后续优化建议

1. **性能优化**：对于长时间跨度，考虑对命理能量曲线进行采样
2. **交互增强**：添加曲线拖拽调整功能
3. **数据导出**：支持导出能量数据为CSV/JSON
4. **分享功能**：生成能量分析报告的分享链接
5. **对比分析**：支持多个用户的能量曲线对比
