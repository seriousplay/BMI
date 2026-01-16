# 天道决策2.0 功能集成指南
## Integration Guide for Sprint 1 Features

> 本文档说明如何将v2的新功能集成到现有App.tsx中
> 更新时间: 2025-12-26

---

## 📋 集成任务清单

### ✅ 已完成
- [x] 创建后端服务
- [x] 创建前端组件
- [x] 执行数据库迁移
- [x] 集成Sentry错误监控

### ⏳ 待完成
- [ ] 在App.tsx中导入新组件
- [ ] 添加导航菜单项
- [ ] 集成占卜成功后的追踪创建
- [ ] 集成首次使用的灵性档案初始化

---

## 🔧 集成步骤

### 步骤1: 添加导入语句

在 `App.tsx` 顶部添加以下导入：

```typescript
// 新增v2相关导入
import { createFollowUp, updateDecisionPatterns } from './services/decisionFollowUpService';
import { initializeSpiritualProfile, getSpiritualProfile } from './services/spiritualProfileService';
import { withErrorHandling } from './utils/errorHandler';
```

### 步骤2: 扩展AppView类型

在 `types.ts` 中添加新的视图类型：

```typescript
export type AppView = 
  | 'divination' 
  | 'journal' 
  | 'timeline' 
  | 'profile'
  | 'followup'      // 新增：决策追踪中心
  | 'spiritual';     // 新增：数字灵性档案
```

### 步骤3: 添加导航菜单项

在桌面导航中添加新菜单项：

```typescript
// 在nav数组中添加
{ id: 'followup', label: '追踪', en: 'Track' },
{ id: 'spiritual', label: '灵性', en: 'Soul' },
```

在移动端导航中添加：

```typescript
// 在移动导航按钮中添加
<button onClick={() => setCurrentView('followup')} className={`flex flex-col items-center gap-1 ${currentView === 'followup' ? 'text-seal-red' : 'text-ink-800/40'}`}>
  <Activity size={20} />  <!-- 或使用其他图标 -->
  <span className="text-[9px] font-display font-bold uppercase tracking-widest">追踪</span>
</button>
<button onClick={() => setCurrentView('spiritual')} className={`flex flex-col items-center gap-1 ${currentView === 'spiritual' ? 'text-seal-red' : 'text-ink-800/40'}`}>
  <Zap size={20} />  <!-- 或使用其他图标 -->
  <span className="text-[9px] font-display font-bold uppercase tracking-widest">灵性</span>
</button>
```

### 步骤4: 在main中添加视图渲染

在主渲染区域添加：

```typescript
// 在main组件中
{currentView === 'divination' && renderDivinationFlow()}
{currentView === 'journal' && <JournalView />}
{currentView === 'timeline' && <TimelineView user={user} />}
{currentView === 'profile' && <ProfileSettings user={user} onUpdate={(u) => setUser(u)} />}
{/* 新增 */}
{currentView === 'followup' && <FollowUpView onBack={() => setCurrentView('divination')} />}
{currentView === 'spiritual' && <SpiritualProfileView onBack={() => setCurrentView('profile')} />}
```

### 步骤5: 占卜成功后自动创建追踪

在 `startAnalysis` 函数中，保存占卜记录后添加：

```typescript
// 在 saveDivinationRecord 成功后
if (newRecordId) {
  // 使用错误处理包装
  await withErrorHandling(async () => {
    await createFollowUp(newRecordId, divination.scenario);
  });
}
```

### 步骤6: 首次使用时初始化灵性档案

在用户登录后、首次加载时检查：

```typescript
// 在 useEffect loadProfile 中
const profile = await getLatestProfile();
if (profile) {
  setUser(profile);
  setIsProfileLoaded(true);
} else {
  setCurrentView('profile');
  setIsProfileLoaded(true);
}

// 新增：检查灵性档案
const spiritualProfile = await getSpiritualProfile();
if (!spiritualProfile) {
  // 首次使用，初始化灵性档案
  await withErrorHandling(() => initializeSpiritualProfile('hybrid'));
}
```

### 步骤7: 反馈提交后更新决策模式

在 `FollowUpView` 组件的 `handleSubmitFeedback` 中添加：

```typescript
// 提交反馈成功后
if (success) {
  // 更新决策模式
  await withErrorHandling(() => 
    updateDecisionPatterns(
      selectedFollowUp.scenario,
      personalNotes,  // actionTaken
      outcome
    )
  );
  
  setSubmitSuccess(true);
  // ... 其他逻辑
}
```

---

## 📝 注意事项

### 错误处理
- 所有异步操作都应使用 `withErrorHandling` 包装
- 这会自动捕获错误并上报到Sentry

### 用户体验
- 首次使用时，自动初始化灵性档案，不显示引导弹窗
- 占卜成功后静默创建追踪记录，不打扰用户
- 反馈提交成功后显示友好的提示

### 性能考虑
- 灵性档案数据较大，考虑使用React.memo优化
- 决策趋势分析可以考虑缓存

---

## 🧪 测试清单

集成完成后，测试以下场景：

### 基础功能测试
- [ ] 占卜成功后，数据库中创建了一条decision_follow_ups记录
- [ ] 首次登录用户，自动创建了spiritual_profiles记录
- [ ] 导航菜单显示"追踪"和"灵性"选项
- [ ] 点击"追踪"可以进入FollowUpView
- [ ] 点击"灵性"可以进入SpiritualProfileView

### 决策追踪测试
- [ ] 待反馈列表正确显示
- [ ] 反馈表单可以正常提交
- [ ] 提交后决策模式数据正确更新

### 灵性档案测试
- [ ] 首次进入显示冷启动引导
- [ ] 初始化后显示档案内容
- [ ] AI风格切换正常工作
- [ ] 决策趋势数据正确显示

### 错误处理测试
- [ ] 网络错误时显示友好提示
- [ ] Sentry正确上报错误
- [ ] 错误边界正确捕获React错误

---

## 🚀 部署检查清单

部署到生产环境前：

- [ ] 配置 `VITE_SENTRY_DSN` 环境变量
- [ ] 在Sentry控制台验证错误上报
- [ ] 在Supabase生产环境执行SQL迁移
- [ ] 测试生产环境的所有v2功能
- [ ] 准备用户引导文案
- [ ] 准备帮助文档

---

## 📞 问题排查

### Sentry未初始化
**症状**: 控制台显示"Sentry DSN未配置"
**解决**: 在 `.env` 文件中设置 `VITE_SENTRY_DSN`

### 数据库表不存在
**症状**: API返回PGRST116错误
**解决**: 确认SQL迁移已执行，检查表名拼写

### 类型错误
**症状**: TypeScript编译失败
**解决**: 确保 `types.ts` 中已添加新类型定义

### 组件未显示
**症状**: 点击导航无反应
**解决**: 检查AppView类型是否正确扩展，main中是否添加了渲染逻辑

---

## 📚 相关文档

- [产品评审会纪要](./PRODUCT_REVIEW_MINUTES.md)
- [修正后的迭代计划](./ITERATION_PLAN_V2.md)
- [实施状态报告](./IMPLEMENTATION_STATUS.md)
- [类型定义](./types.ts)
- [决策追踪服务](./services/decisionFollowUpService.ts)
- [灵性档案服务](./services/spiritualProfileService.ts)
- [错误处理工具](./utils/errorHandler.ts)

---

**最后更新**: 2025-12-26 23:24  
**负责人**: 开发团队
