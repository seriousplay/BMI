# 能量回观系统 - 下一步集成步骤

## 当前完成状态

### 已创建的核心文件
- ✅ `types.ts` - 完整的能量相关类型
- ✅ `services/energyCalculationService.ts` - 五行生克算法
- ✅ `services/energyNodeService.ts` - 能量节点存储
- ✅ `services/energyAnalysisService.ts` - AI能量分析
- ✅ `supabase/migrations/20241227_add_energy_nodes.sql` - 数据库迁移
- ✅ `components/EnergyCurveView.tsx` - 双轨能量曲线
- ✅ `components/EnergyNodeEditor.tsx` - 能量节点编辑器
- ✅ `components/EnergyAnalysisResult.tsx` - AI分析结果展示

### TimelineView当前状态
- ✅ 已添加所有必要的导入
- ✅ 已添加能量相关状态变量
- ⚠️ TimelineView的编辑遇到困难（文件过大）

## 建议的完成方式

由于TimelineView.tsx文件复杂且替换编辑遇到困难，建议采用以下任一方式完成：

### 方式1：手动编辑 TimelineView.tsx（推荐）

在 `components/TimelineView.tsx` 中找到对应位置，手动添加以下代码：

#### 1. 在现有useEffect后添加能量数据加载useEffect（约在第145行后）

```typescript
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
```

#### 2. 在handleAnalyzeDecade函数后添加能量处理函数（约在第235行后）

```typescript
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

#### 3. 替换标题部分添加视图切换器（约在第282行的return div内）

```typescript
<div className="flex items-center gap-4 mb-12">
  <div>
    <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">
      流年运程
    </h2>
    <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">
      Chronicles of Destiny
    </p>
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

#### 4. 在return末尾添加条件渲染和编辑器（约在第580行后，在最后的</div>之前）

```typescript
{/* 能量回观视图 */}
{viewMode === 'energy' && (
  <div className="animate-fade-in">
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
    
    <div className="grid md:grid-cols-2 gap-8 mt-8">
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

### 方式2：创建独立的EnergyTimelineView组件

创建一个新的独立组件 `components/EnergyTimelineView.tsx`，然后在App.tsx中根据用户选择显示不同的视图。

### 需要执行的手动步骤

1. **安装依赖**:
```bash
npm install recharts
```

2. **运行数据库迁移**:
   将 `supabase/migrations/20241227_add_energy_nodes.sql` 执行到Supabase

3. **在TimelineView中手动添加代码**:
   按照上述"方式1"中的步骤，在文件对应位置添加代码

## 测试清单

- [ ] 能量节点可以添加、编辑、删除
- [ ] 命理能量曲线正确显示
- [ ] 双轨曲线正确对比
- [ ] AI分析可以正常运行
- [ ] 两个视图可以正常切换
- [ ] 数据库迁移成功执行

## 预期效果

完成集成后，TimelineView将有两个子视图：
1. **关键印记** - 现有的Timeline功能
2. **能量回观** - 新增的双轨能量对比系统

用户可以在两个视图间自由切换，查看不同的生命分析维度。
