# 天道决策2.0 迭代计划（已修正）
## DaoDecision Roadmap - V2.0 (专家评审后)

> 基于产品、技术、品牌、内容四维度专家评审后的优化版本
> 修正日期: 2025-12-26
> 评审文档: PRODUCT_REVIEW_MINUTES.md

---

## 📊 修正后的优先级矩阵

### ✅ 核心功能（P0 - 立即开发）

| 功能 | 原优先级 | 修正后 | 理由 |
|------|---------|--------|------|
| **决策追踪系统** | P1 | **P0** | 形成核心差异化，用户粘性关键 |
| **数字灵性档案** | P0 | **P0** | 数据基础，所有高级功能依赖 |
| **错误处理统一** | 无 | **P0** | 影响用户体验，可能导致用户流失 |
| **监控告警系统** | 无 | **P0** | 预警系统必须有监控，否则无法保证SLA |

### 🟡 重要功能（P1 - 核心稳定后开发）

| 功能 | 原优先级 | 修正后 | 调整理由 |
|------|---------|--------|---------|
| **智能预警系统** | P0 | **P1** | 降级为"占卜时提醒"，暂不做主动推送 |
| **API性能优化** | 无 | **P1** | 预警系统会增加API调用量 |
| **特征存储（Redis）** | 无 | **P1** | 决策模式特征需要持久化 |

### 🟢 增值功能（P2 - 用户量增长后开发）

| 功能 | 原优先级 | 修正后 | 调整理由 |
|------|---------|--------|---------|
| **AI个性化引擎** | P2 | **P2** | 简化为仅"响应风格"一维，限制token成本 |
| **测试覆盖** | 中 | **P2** | 保持现状 |
| **A/B测试框架** | 无 | **P2** | AI参数优化需要 |

### ⚪ 暂缓功能（P3 - 后期考虑）

| 功能 | 原优先级 | 修正后 | 暂缓理由 |
|------|---------|--------|---------|
| **匿名社区系统** | P3 | **P3** | 改为"案例精选库"，冷启动难 |
| **命运共鸣者** | P3 | **P3** | 创新但价值不明确 |
| **文档完善** | 中 | **P3** | 内部项目可降低优先级 |

---

## 🎯 修正后的核心价值主张

### 单一核心价值
**"让每一次决策都有据可循"**

### 功能分层策略

| 层级 | 功能 | 心智占比 | 开发优先级 |
|------|------|---------|-----------|
| **核心层** | 占卜解读 | 80% | V1.0已完成 |
| **增值层** | 灵性档案、预警 | 15% | P0-P1 |
| **延伸层** | 案例精选 | 5% | P3 |

---

## 📅 修正后的开发路线图

### Sprint 1（4周）：决策追踪系统 + 基础设施

#### Week 1: 数据库设计 + 基础设施
**后端任务**：
- [ ] 创建 `decision_follow_ups` 表
- [ ] 创建 `spiritual_profiles` 表
- [ ] 实现统一错误处理中间件
- [ ] 集成监控告警系统（建议使用Sentry）
- [ ] 数据库索引优化

**前端任务**：
- [ ] 设计反馈收集UI组件
- [ ] 创建灵性档案基础页面
- [ ] 实现错误提示组件

#### Week 2: 反馈收集系统
**后端任务**：
- [ ] 实现 `decisionFollowUpService.ts`
- [ ] 自动生成提醒任务（占卜后7天/30天/季度）
- [ ] 用户反馈API（评分+反思）
- [ ] AI评估算法（对比预测与实际）

**前端任务**：
- [ ] `FollowUpView.tsx` - 追踪中心
- [ ] 占卜记录详情页新增"反馈"模块
- [ ] 用户反思表单（简化版：3选1+简答）
- [ ] AI辅助反思功能（生成草稿）

#### Week 3: 灵性档案基础版
**后端任务**：
- [ ] 实现 `spiritualProfileService.ts`
- [ ] 决策模式统计分析
- [ ] 命运周期相位计算
- [ ] 冷启动引导问卷API

**前端任务**：
- [ ] `SpiritualProfileView.tsx` - 灵性档案仪表盘
- [ ] 决策趋势可视化图表
- [ ] 命运周期进度条
- [ ] 冷启动引导流程

#### Week 4: 集成测试 + 内测准备
**测试任务**：
- [ ] 单元测试（Jest）
- [ ] E2E测试（Playwright）
- [ ] 性能测试（API响应时间 < 2s）

**运营任务**：
- [ ] 准备种子用户招募（20-50人）
- [ ] 编写用户测试指南
- [ ] 准备 seeded content（经典案例库）

---

### Sprint 2（3周）：智能预警系统（简化版）

#### Week 1: 占卜时实时预警
**后端任务**：
- [ ] 创建 `smart_alerts` 表
- [ ] 实现 `smartAlertService.ts`
- [ ] 事件驱动预警（占卜后立即分析）
- [ ] 预警规则引擎基础版（大运冲克）

**前端任务**：
- [ ] `SmartAlertView.tsx` - 预警中心
- [ ] 占卜结果页预警卡片
- [ ] 通知小红点（导航栏）

#### Week 2: 预警规则优化
**后端任务**：
- [ ] 实现向量检索相似历史案例
- [ ] 预警置信度计算
- [ ] 预警去重和优先级排序

**前端任务**：
- [ ] 预警详情页
- [ ] 操作建议列表
- [ ] 预警历史记录

#### Week 3: UI完善 + 数据优化
**前端任务**：
- [ ] 预警通知优化（避免焦虑感）
- [ ] 时间轴上标记预警点
- [ ] 响应式设计优化

**后端任务**：
- [ ] API性能优化（缓存、索引）
- [ ] 数据一致性校验Job
- [ ] 降级策略实现

---

### Sprint 3（2周）：AI个性化引擎（简化版）

#### Week 1: 响应风格个性化
**后端任务**：
- [ ] 扩展 `aiModelService.ts`
- [ ] 实现响应风格Prompt个性化
- [ ] 风格参数存储（traditional/modern）

**前端任务**：
- [ ] `AIPersonalitySettings.tsx` - 简化版设置
- [ ] 响应示例预览
- [ ] 风格切换开关

#### Week 2: Prompt优化 + A/B测试
**后端任务**：
- [ ] 实现Prompt缓存机制
- [ ] Token使用优化（注入历史数据量控制）
- [ ] A/B测试框架（PostHog或Mixpanel）

**前端任务**：
- [ ] A/B测试埋点
- [ ] 用户偏好学习可视化
- [ ] 个性化效果反馈

---

### Sprint 4（2周）：案例精选库（替代社区）

#### Week 1: 案例投稿功能
**后端任务**：
- [ ] 创建 `community_posts` 表（简化版，仅精选）
- [ ] 实现 `communityService.ts`
- [ ] 脱敏算法（NLP）
- [ ] 内容审核（AI+关键词库）

**前端任务**：
- [ ] 案例投稿表单
- [ ] 脱敏预览功能
- [ ] 投稿成功页

#### Week 2: 精选展示 + 搜索
**后端任务**：
- [ ] 案例推荐算法
- [ ] 搜索功能（全文检索）
- [ ] 热度计算

**前端任务**：
- [ ] `CommunityView.tsx` - 精选库首页
- [ ] 案例详情页
- [ ] 标签筛选
- [ ] 点赞功能

---

## 🔧 技术债务优先级（已修正）

### P0 - 极高（本周完成）

1. **统一错误处理**
   - 创建 `middleware/errorHandler.ts`
   - 实现全局try-catch包装
   - 优化用户友好的错误提示
   - 错误日志上报（Sentry）

2. **监控告警系统**
   - 集成Sentry或Datadog
   - 设置关键指标告警（API错误率、响应时间）
   - 预警系统SLA监控
   - 用户行为埋点基础

### P1 - 高（Sprint 1完成）

3. **API性能优化**
   - Redis缓存热数据
   - 数据库查询优化
   - 响应压缩（gzip）
   - CDN静态资源加速

4. **特征存储**
   - Redis缓存决策模式特征
   - 缓存过期策略
   - 缓存预热

### P2 - 中（Sprint 2-3完成）

5. **A/B测试框架**
   - 集成PostHog或Mixpanel
   - AI参数A/B测试
   - UI变体测试

6. **测试覆盖**
   - 单元测试 > 60%
   - E2E测试核心流程

### P3 - 低（后期补充）

7. **文档完善**
   - API文档（Swagger）
   - 组件文档（Storybook）
   - 部署文档

---

## 💡 关键功能设计要点

### 1. 决策追踪系统 - 简化反馈流程

**原设计问题**：用户懒得写反思

**优化方案**：
```
第一步（必填）：结果如何？
  ○ 符合  ○ 部分符合  ○ 不符合

第二步（条件展示）：
  选"符合"：你做了什么？（简答，30字内）
  选"不符合"：实际情况是什么？（简答，30字内）
  
第三步（可选）：AI帮你生成反思草稿
  [生成草稿] → 用户确认/修改
```

**数据收集优先级**：
- P0：是否符合（必填）
- P1：简短描述（建议）
- P2：详细反思（可选）

### 2. 数字灵性档案 - 冷启动引导

**问题**：新用户无历史数据

**解决方案**：
```
首次使用时弹出3个问题（快速建立初始画像）：

1. 你做决策时更倾向于？
   ○ 迅速果断  ○ 谨慎思考  ○ 听取他人建议

2. 面对风险时你通常？
   ○ 主动迎接  ○ 评估后行动  ○ 避免风险

3. 你希望AI的建议风格？
   ○ 传统文言  ○ 现代通俗  ○ 融合风格
```

**预设模版**：
- 前3次占卜，提供"决策模式模版"供用户选择
- 例如："事业开拓型""稳健保守型""平衡理性型"

### 3. 智能预警系统 - 降级方案

**原方案问题**：实时推送成本高，技术复杂

**优化方案**：
- **占卜时提醒**：用户占卜后，在结果页显示相关预警（立即显示）
- **不做主动推送**：暂不实现定时任务和WebSocket推送
- **预警时机**：
  - 大运冲克流年（立即提醒）
  - 相似历史案例（占卜时显示）

**预警措辞优化**：
- ❌ "危险预警" → ✅ "机遇提醒"
- ❌ "注意风险" → ✅ "建议关注"

### 4. AI个性化引擎 - 极简配置

**原方案问题**：配置项过多，用户不会用

**简化方案**：
```
只保留一个维度：响应风格

○ 传统风格（文言、引经据典）
○ 现代风格（通俗、直白）
○ 融合风格（平衡）
```

**去除的配置项**：
- ❌ 详细程度（1-5级）
- ❌ 行动倾向（谨慎/平衡/激进）
- ❌ 偏好隐喻库

**实现方式**：
- 自动学习（基于用户反馈）
- 用户只需切换风格，其他全部自动化

### 5. 案例精选库 - 替代社区

**原方案问题**：匿名社区负面内容多，运营成本高

**优化方案**：
- **案例投稿**：用户可投稿自己的案例
- **人工审核**：AI+人工双重审核
- **精选展示**：只展示高质量案例
- **无评论功能**：避免负面讨论

**内容要求**：
- 必须有反思和教训
- 必须是正面结果或成长经历
- 不得涉及迷信、消极情绪

---

## 📊 修正后的成功指标

### 用户指标

| 指标 | 目标 | 原目标 | 调整理由 |
|------|------|--------|---------|
| 首次占卜7天内反馈率 | > 30% | 无 | 新增指标 |
| 深度用户占比（月度≥5） | > 15% | 无 | 新增指标 |
| NPS（净推荐值） | > 40 | 无 | 行业基准 |
| 核心功能渗透率 | > 60% | 无 | 新增指标 |
| 7日留存率 | > 40% | > 40% | 保持 |
| 决策追踪完成率 | > 25% | > 50% | 更现实 |

### 产品指标

| 指标 | 目标 | 备注 |
|------|------|------|
| AI建议准确率 | > 75% | 基于用户反馈 |
| 预警触发准确率 | > 70% | 用户认可预警的价值 |
| 案例精选库UGC | > 50篇/月 | 替代社区指标 |

### 技术指标

| 指标 | 目标 | 备注 |
|------|------|------|
| API响应时间（P95） | < 2s | 新增监控 |
| 错误率 | < 0.1% | 监控告警 |
| 测试覆盖率 | > 70% | 提高标准 |

---

## 🚀 立即执行任务（本周）

### 后端开发

1. **创建数据库表**
```sql
-- 决策追踪表
CREATE TABLE decision_follow_ups (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  divination_id UUID REFERENCES divination_records(id),
  user_id UUID REFERENCES auth.users(id),
  reminder_dates JSONB,
  actual_outcome TEXT,
  outcome_date TIMESTAMPTZ,
  user_reflection JSONB,
  ai_evaluation JSONB,
  related_alert UUID REFERENCES smart_alerts(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 灵性档案表
CREATE TABLE spiritual_profiles (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id),
  decision_patterns JSONB,
  destiny_cycles JSONB,
  ai_personality JSONB,
  last_updated TIMESTAMPTZ DEFAULT NOW(),
  learning_score INTEGER DEFAULT 0
);

-- 智能预警表
CREATE TABLE smart_alerts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id),
  type TEXT NOT NULL,
  priority TEXT NOT NULL,
  title TEXT,
  description TEXT,
  suggested_actions TEXT[],
  related_decade INTEGER,
  related_year INTEGER,
  time_window JSONB,
  source TEXT,
  confidence INTEGER,
  status TEXT DEFAULT 'pending',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  acknowledged_at TIMESTAMPTZ,
  acted_at TIMESTAMPTZ
);
```

2. **创建服务文件**
```
services/
  ├── decisionFollowUpService.ts  (新建)
  ├── spiritualProfileService.ts   (新建)
  ├── smartAlertService.ts        (新建)
  └── errorHandler.ts             (新建)
```

3. **集成监控**
```bash
npm install @sentry/react
```

### 前端开发

1. **创建组件文件**
```
components/
  ├── FollowUpView.tsx           (新建)
  ├── SpiritualProfileView.tsx    (新建)
  ├── SmartAlertView.tsx         (新建)
  ├── AIPersonalitySettings.tsx  (新建)
  └── CommunityView.tsx         (新建)
```

2. **创建类型定义**
```typescript
// 更新 types.ts
export interface DecisionFollowUp { ... }
export interface SpiritualProfile { ... }
export interface SmartAlert { ... }
export interface CommunityPost { ... }
```

### 产品设计

1. **设计冷启动流程**
   - 绘制引导问卷UI
   - 设计决策模式模版选择页

2. **设计反馈收集UI**
   - 简化反馈表单（3选1+简答）
   - AI辅助反思界面

3. **设计灵性档案仪表盘**
   - 决策趋势图表
   - 命运周期进度条

---

## 📋 待确认问题（需团队决策）

1. **隐私保护方案**
   - 是否提供"仅本地存储"模式？
   - 用户是否可以一键删除所有决策历史？

2. **种子用户招募**
   - 招募渠道？（知乎、小红书、命理社群）
   - 种子用户激励方案？（免费使用、灵性值奖励）

3. **命理师背书**
   - 是否邀请知名命理师作为顾问？
   - 背书如何展示？（官网、AI解读页）

4. **降级策略**
   - AI服务故障时，是否返回经典卦辞？
   - 哪些功能可以降级，哪些必须保证？

5. **A/B测试工具**
   - 使用PostHog还是Mixpanel？
   - 预算是否充足？

---

## 📞 联系人

| 角色 | 姓名 | 负责模块 | 联系方式 |
|------|------|---------|---------|
| 产品负责人 | 待定 | 需求管理 | - |
| 技术负责人 | 待定 | 架构设计 | - |
| 前端开发 | 待定 | React组件 | - |
| 后端开发 | 待定 | API开发 | - |
| UI设计师 | 待定 | 视觉设计 | - |

---

## 📄 相关文档

- [产品评审会纪要](./PRODUCT_REVIEW_MINUTES.md) - 四维度专家评审详细报告
- [原迭代计划](./ITERATION_PLAN.md) - 专家评审前的原始计划
- [类型定义](./types.ts) - TypeScript接口定义
- [AI服务](./services/aiModelService.ts) - AI模型服务

---

**文档版本**: v2.0  
**修正日期**: 2025-12-26  
**审核状态**: 已通过专家评审  
**执行状态**: 🟢 立即启动

---

## 附录：快速启动命令

```bash
# 安装依赖
npm install @sentry/react posthog-js

# 创建数据库迁移
supabase migration new add_v2_features

# 创建服务文件
touch services/decisionFollowUpService.ts
touch services/spiritualProfileService.ts
touch services/smartAlertService.ts
touch middleware/errorHandler.ts

# 创建组件文件
touch components/FollowUpView.tsx
touch components/SpiritualProfileView.tsx
touch components/SmartAlertView.tsx
touch components/AIPersonalitySettings.tsx
touch components/CommunityView.tsx

# 运行开发服务器
npm run dev
