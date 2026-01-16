# 天道决策2.0 集成检查清单
## Integration Checklist

> 最后更新: 2025-12-27 06:30
> 状态: 核心代码已完成，需手动集成到App.tsx

---

## ✅ 已完成的基础设施

### 数据库层
- [x] SQL迁移文件创建并执行
- [x] 4个新表已创建（decision_follow_ups, spiritual_profiles, smart_alerts, community_posts）
- [x] 索引和RLS策略已配置

### 服务层
- [x] decisionFollowUpService.ts - 决策追踪服务
- [x] spiritualProfileService.ts - 灵性档案服务
- [x] errorHandler.ts - 统一错误处理

### 组件层
- [x] FollowUpView.tsx - 决策追踪中心
- [x] SpiritualProfileView.tsx - 灵性档案仪表盘
- [x] SmartAlertView.tsx - 智能预警中心

### 监控和配置
- [x] Sentry错误监控集成到index.tsx
- [x] .env.example配置文件
- [x] 集成指南文档（INTEGRATION_GUIDE.md）

---

## 📝 需要手动完成的集成步骤

### 步骤1: 扩展AppView类型（可选）

**文件**: `types.ts`

如果你想让TypeScript类型检查通过，需要扩展AppView类型：

```typescript
export type AppView = 
  | 'divination' 
  | 'journal' 
  | 'timeline' 
  | 'profile'
  | 'dashboard'
  | 'followup'      // 新增：决策追踪中心
  | 'spiritual';     // 新增：数字灵性档案
```

**注意**: 当前App.tsx中的实际路由逻辑会自动处理新视图，即使类型中没有定义。

---

### 步骤2: 在App.tsx中添加导入

**文件**: `App.tsx`
**位置**: 文件顶部，其他import语句之后

```typescript
// 新增v2相关导入
import { createFollowUp } from './services/decisionFollowUpService';
import { initializeSpiritualProfile, getSpiritualProfile } from './services/spiritualProfileService';
import { withErrorHandling } from './utils/errorHandler';
import { Activity, AlertTriangle } from 'lucide-react';
```

---

### 步骤3: 添加导航菜单项

#### 桌面导航

**文件**: `App.tsx`
**位置**: 在 `<nav className="hidden md:flex gap-8">` 内部

在现有的nav数组中添加：

```typescript
{[
  { id: 'divination', label: '问卦', en: 'Consult' },
  { id: 'journal', label: '手札', en: 'Journal' },
  { id: 'timeline', label: '流年', en: 'Timeline' },
  { id: 'profile', label: '本命', en: 'Profile' },
  { id: 'followup', label: '追踪', en: 'Track' },        // 新增
  { id: 'spiritual', label: '灵性', en: 'Soul' },      // 新增
].map((nav) => (
```

#### 移动端导航

**文件**: `App.tsx`
**位置**: 在 `<div className="fixed bottom-6 left-6 right-6...">` 内部

添加两个新按钮：

```typescript
<button onClick={() => setCurrentView('followup')} className={`flex flex-col items-center gap-1 ${currentView === 'followup' ? 'text-seal-red' : 'text-ink-800/40'}`}>
  <Activity size={20} />
  <span className="text-[9px] font-display font-bold uppercase tracking-widest">追踪</span>
</button>
<button onClick={() => setCurrentView('spiritual')} className={`flex flex-col items-center gap-1 ${currentView === 'spiritual' ? 'text-seal-red' : 'text-ink-800/40'}`}>
  <AlertTriangle size={20} />
  <span className="text-[9px] font-display font-bold uppercase tracking-widest">灵性</span>
</button>
```

---

### 步骤4: 在主渲染区域添加视图

**文件**: `App.tsx`
**位置**: 在 `<main className="flex-1...">` 内部

在现有的视图渲染之后添加：

```typescript
<main className="flex-1 flex flex-col items-center px-6 md:px-12 relative w-full max-w-[1440px] mx-auto z-0">
  {currentView === 'divination' && renderDivinationFlow()}
  {currentView === 'journal' && <JournalView />}
  {currentView === 'timeline' && <TimelineView user={user} />}
  {currentView === 'profile' && <ProfileSettings user={user} onUpdate={(u) => setUser(u)} />}
  {/* 新增 */}
  {currentView === 'followup' && <FollowUpView onBack={() => setCurrentView('divination')} />}
  {currentView === 'spiritual' && <SpiritualProfileView onBack={() => setCurrentView('profile')} />}
</main>
```

---

### 步骤5: 占卜成功后自动创建追踪

**文件**: `App.tsx`
**位置**: 在 `startAnalysis` 函数中，`saveDivinationRecord` 成功后

找到这段代码：

```typescript
const newRecordId = await saveDivinationRecord({
  id: '', 
  timestamp: Date.now(),
  // ... 其他字段
});
```

在 `setDivination` 之前添加：

```typescript
const newRecordId = await saveDivinationRecord({
  id: '', 
  timestamp: Date.now(),
  // ... 其他字段
  alignmentScore: mission?.alignmentScore
});

// 新增：创建决策追踪记录
if (newRecordId) {
  await withErrorHandling(async () => {
    await createFollowUp(newRecordId, divination.scenario);
  });
}

setDivination(prev => ({
```

---

### 步骤6: 首次使用时初始化灵性档案

**文件**: `App.tsx`
**位置**: 在 `useEffect loadProfile` 中

找到这段代码：

```typescript
const loadProfile = async () => {
  if (!session) return;
  const profile = await getLatestProfile();
  if (profile) {
    setUser(profile);
    setIsProfileLoaded(true);
  } else {
    setCurrentView('profile');
    setIsProfileLoaded(true); 
  }
};
```

修改为：

```typescript
const loadProfile = async () => {
  if (!session) return;
  const profile = await getLatestProfile();
  if (profile) {
    setUser(profile);
    setIsProfileLoaded(true);
  } else {
    setCurrentView('profile');
    setIsProfileLoaded(true); 
  }

  // 新增：检查并初始化灵性档案
  const spiritualProfile = await getSpiritualProfile();
  if (!spiritualProfile) {
    // 首次使用，自动初始化灵性档案
    await withErrorHandling(() => initializeSpiritualProfile('hybrid'));
  }
};
loadProfile();
```

---

### 步骤7: 反馈提交后更新决策模式

**文件**: `components/FollowUpView.tsx`
**位置**: 在 `handleSubmitFeedback` 函数中

找到成功提交后的逻辑：

```typescript
if (success) {
  setSubmitSuccess(true);
  // 3秒后返回列表
  setTimeout(() => {
    loadPendingFollowUps();
    setSelectedFollowUp(null);
  }, 3000);
}
```

修改为：

```typescript
import { updateDecisionPatterns } from '../services/decisionFollowUpService';

// ...

if (success) {
  // 新增：更新决策模式
  await updateDecisionPatterns(
    selectedFollowUp.scenario,
    personalNotes,  // actionTaken
    outcome
  );
  
  setSubmitSuccess(true);
  // 3秒后返回列表
  setTimeout(() => {
    loadPendingFollowUps();
    setSelectedFollowUp(null);
  }, 3000);
}
```

---

## 🧪 测试检查清单

完成集成后，测试以下场景：

### 基础导航测试
- [ ] 点击桌面导航的"追踪"可以进入FollowUpView
- [ ] 点击桌面导航的"灵性"可以进入SpiritualProfileView
- [ ] 点击移动端导航的"追踪"可以进入FollowUpView
- [ ] 点击移动端导航的"灵性"可以进入SpiritualProfileView
- [ ] 点击"返回"按钮可以返回到之前的视图

### 决策追踪功能测试
- [ ] 首次登录，自动创建了spiritual_profiles记录
- [ ] 占卜成功后，数据库中创建了decision_follow_ups记录
- [ ] 待反馈列表正确显示
- [ ] 反馈表单可以正常填写和提交
- [ ] 提交后决策模式数据正确更新

### 灵性档案功能测试
- [ ] 首次进入显示欢迎引导
- [ ] 初始化后显示档案内容
- [ ] AI风格切换正常工作
- [ ] 决策趋势数据正确显示（有数据时）

### 错误处理测试
- [ ] 网络错误时显示友好提示
- [ ] Sentry正确上报错误（检查Sentry控制台）
- [ ] Error Boundary正确捕获React错误（故意触发错误测试）

---

## 🚀 部署前检查

### 环境变量
- [ ] 配置 `VITE_SENTRY_DSN` （从Sentry控制台获取）
- [ ] 验证 Supabase URL 和 API Key
- [ ] 验证 AI API Key 配置

### 数据库
- [ ] 确认SQL迁移已执行到生产环境
- [ ] 检查表结构和索引
- [ ] 验证RLS策略正确配置

### 功能验证
- [ ] 所有新功能在生产环境正常工作
- [ ] Sentry错误上报正常
- [ ] 性能指标正常（加载时间、响应时间）

---

## 📞 常见问题

### Q1: TypeScript报错 "Type 'followup' is not assignable to type 'AppView'"
**A**: 扩展AppView类型定义（见步骤1），或者暂时使用 `@ts-ignore` 注释

### Q2: 导航点击无反应
**A**: 检查：
1. 导航数组中是否正确添加了新项
2. onClick是否正确绑定到 `setCurrentView`
3. 主渲染区域是否添加了对应的视图渲染逻辑

### Q3: 占卜后没有创建追踪记录
**A**: 检查：
1. 是否正确导入了 `createFollowUp`
2. `saveDivinationRecord` 返回的 `newRecordId` 是否存在
3. 是否使用了 `withErrorHandling` 包装（避免静默失败）

### Q4: 灵性档案显示为空
**A**: 检查：
1. 数据库中是否有记录（直接查询Supabase）
2. `getSpiritualProfile` 是否正确查询
3. 组件是否正确处理null状态

---

## 📚 相关文档

- [产品评审会纪要](./PRODUCT_REVIEW_MINUTES.md)
- [修正后的迭代计划](./ITERATION_PLAN_V2.md)
- [实施状态报告](./IMPLEMENTATION_STATUS.md)
- [详细集成指南](./INTEGRATION_GUIDE.md)
- [决策追踪服务](./services/decisionFollowUpService.ts)
- [灵性档案服务](./services/spiritualProfileService.ts)
- [错误处理工具](./utils/errorHandler.ts)

---

**最后更新**: 2025-12-27 06:30  
**负责人**: 开发团队
