# 天道决策 2.0 迭代计划
## DaoDecision Roadmap

> 基于当前代码实现与类型定义的差距分析
> 生成时间: 2025-12-26

---

## 📊 当前状态分析

### ✅ 已完成功能（V1.0）

| 模块 | 功能 | 实现状态 |
|------|------|---------|
| **核心引擎** | | |
| 六爻占卜 | 投币起卦、卦象展示 | ✅ 完成 |
| 八字计算 | 生辰八字计算、五行分析 | ✅ 完成 |
| AI解读 | 通义/智谱/DeepSeek多模型支持 | ✅ 完成 |
| RAG检索 | 历史卦象典故检索 | ✅ 完成 |
| **用户系统** | | |
| 认证 | Supabase Auth 集成 | ✅ 完成 |
| 生辰档案 | 多档案管理、CRUD | ✅ 完成 |
| 流年分析 | 大运周期、人生事件记录 | ✅ 完成 |
| 占卜手札 | 历史记录、PDF导出 | ✅ 完成 |
| 每日洞察 | 当天运势展示 | ✅ 完成 |
| **数据层** | | |
| 数据库 | Supabase PostgreSQL | ✅ 完成 |
| 存储服务 | 文件上传、URL管理 | ✅ 完成 |

### 📋 已定义但未实现（V2.0）

| 模块 | 类型定义 | 优先级 |
|------|---------|--------|
| **数字灵性档案** | `SpiritualProfile` | 🔴 高 |
| **智能预警系统** | `SmartAlert` | 🔴 高 |
| **决策追踪系统** | `DecisionFollowUp` | 🟡 中 |
| **社区互动系统** | `CommunityPost` | 🟢 低 |
| **命运共鸣者** | `KindredSpirits` | 🟢 低 |

---

## 🎯 2.0 迭代路线图

### 阶段一：智能决策闭环系统（优先级：🔴 极高）

**目标**：将单次占卜升级为可持续的决策管理系统

#### 1.1 数字灵性档案（SpiritualProfile）

**功能描述**：
- 基于用户历史决策数据，AI自动学习用户的决策模式
- 分析用户的风险偏好、决策速度、成功率
- 追踪用户当前命运周期阶段
- 个性化AI响应风格

**技术实现**：
```typescript
// 新增服务：services/spiritualProfileService.ts
- 分析历史决策记录，提取决策模式
- 计算命运周期相位（基于大运+流年）
- 学习用户偏好（响应风格、详细程度、行动倾向）
- 实时更新用户画像
```

**数据库扩展**：
```sql
CREATE TABLE spiritual_profiles (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id),
  decision_patterns JSONB, -- 决策模式分析
  destiny_cycles JSONB,    -- 命运周期数据
  ai_personality JSONB,    -- AI个性化参数
  last_updated TIMESTAMPTZ DEFAULT NOW(),
  learning_score INTEGER DEFAULT 0 -- 学习分数 0-100
);
```

**UI组件**：
- `SpiritualProfileView.tsx` - 灵性档案仪表盘
- 决策趋势可视化图表
- 命运周期进度条
- AI个性化设置面板

#### 1.2 智能预警系统（SmartAlert）

**功能描述**：
- 基于大运+流年+用户灵性档案，主动推送时机预警
- 识别机遇窗口期、危险时段、关键转换点
- 与用户历史决策关联，提供上下文化建议

**技术实现**：
```typescript
// 新增服务：services/smartAlertService.ts
- 定时分析用户当前时空能量
- 生成预警规则（如：大运冲克流年）
- 关联历史决策，预测相似模式
- 推送时机提醒（7天/30天/季度）
```

**数据库扩展**：
```sql
CREATE TABLE smart_alerts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id),
  type TEXT NOT NULL, -- opportunity/warning/reminder/transition
  priority TEXT NOT NULL, -- high/medium/low
  title TEXT,
  description TEXT,
  suggested_actions TEXT[],
  related_decade INTEGER,
  related_year INTEGER,
  time_window JSONB,
  source TEXT,
  confidence INTEGER, -- 0-100
  status TEXT DEFAULT 'pending',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  acknowledged_at TIMESTAMPTZ,
  acted_at TIMESTAMPTZ
);
```

**UI组件**：
- `SmartAlertView.tsx` - 预警中心
- 通知小红点（导航栏）
- 时机卡片（时间轴上标记）
- 操作建议列表

#### 1.3 决策追踪系统（DecisionFollowUp）

**功能描述**：
- 占卜后自动提醒（7天/30天/季度）
- 记录用户实际采取的行动
- 反馈决策结果，AI评估准确度
- 形成闭环学习，提升AI建议质量

**技术实现**：
```typescript
// 新增服务：services/decisionFollowUpService.ts
- 自动生成提醒任务（占卜后）
- 用户反馈收集（5星评价+文字反思）
- AI自动评估（对比预测与实际）
- 更新灵性档案的成功率数据
```

**数据库扩展**：
```sql
CREATE TABLE decision_follow_ups (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  divination_id UUID REFERENCES divination_records(id),
  user_id UUID REFERENCES auth.users(id),
  reminder_dates JSONB, -- {day7, day30, quarter}
  actual_outcome TEXT, -- positive/negative/pending/unknown
  outcome_date TIMESTAMPTZ,
  user_reflection JSONB, -- 评价、笔记
  ai_evaluation JSONB,    -- AI评估
  related_alert UUID REFERENCES smart_alerts(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**UI组件**：
- `FollowUpView.tsx` - 追踪中心
- 占卜记录详情页新增"反馈"模块
- 用户反思表单（评分、有用/无用点、个人笔记）
- AI学习反馈展示

---

### 阶段二：个性化AI进化系统（优先级：🟡 中）

**目标**：让AI越用越懂用户，形成独特的决策顾问

#### 2.1 AI个性化引擎

**功能描述**：
- 响应风格适配（传统/现代/融合）
- 详细程度动态调整（1-5级）
- 行动倾向匹配（谨慎/平衡/激进）
- 偏好隐喻库学习
- 语言风格同化

**技术实现**：
```typescript
// 扩展：services/aiModelService.ts
- 添加Prompt个性化前缀
- 动态调整temperature
- 注入用户历史成功案例
- 使用少样本学习（Few-shot）
```

**UI组件**：
- `AIPersonalitySettings.tsx` - AI个性化设置
- 响应示例预览
- 风格滑动条控制

#### 2.2 决策模式识别

**功能描述**：
- 识别用户在特定场景下的典型决策模式
- 对比历史决策结果，发现模式
- AI主动提示潜在盲点

**技术实现**：
```typescript
// 新增服务：services/patternRecognitionService.ts
- 聚类分析历史决策
- 场景-结果关联分析
- 生成模式报告
```

**UI组件**：
- `PatternInsightView.tsx` - 模式洞察仪表盘
- 热力图（场景×成功率）
- 模式卡片（如："你在事业决策上过于谨慎"）

---

### 阶段三：社区与共鸣系统（优先级：🟢 低）

**目标**：连接命运相似的用户，形成共鸣社区

#### 3.1 匿名社区（CommunityPost）

**功能描述**：
- 用户可匿名分享占卜案例
- 自动脱敏（敏感信息替换）
- 标签分类（场景/卦象/结果）
- 社区点赞/评论

**技术实现**：
```typescript
// 新增服务：services/communityService.ts
- 脱敏算法（NLP）
- 内容审核（AI）
- 匿名ID生成
- 热度算法
```

**数据库扩展**：
```sql
CREATE TABLE community_posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  author_anonymous_id TEXT, -- 匿名ID
  question TEXT, -- 脱敏后
  scenario TEXT,
  hexagram TEXT,
  outcome TEXT,
  lessons TEXT[],
  likes INTEGER DEFAULT 0,
  is_approved BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**UI组件**：
- `CommunityView.tsx` - 社区首页
- 案例分享表单
- 脱敏预览
- 流/推荐/最新

#### 3.2 命运共鸣者（KindredSpirits）

**功能描述**：
- 基于八字+决策历史，计算用户相似度
- 发现共同经历的"命运共鸣者"
- 推荐共鸣者的学习案例

**技术实现**：
```typescript
// 新增服务：services/kindredSpiritsService.ts
- 八字相似度计算
- 决策轨迹对比
- 时空窗口重叠分析
```

**UI组件**：
- `KindredSpiritsView.tsx` - 共鸣者列表
- 相似度雷达图
- 共同经历时间轴

---

## 📅 实施时间表

### Sprint 1（4周）：数字灵性档案 + 智能预警
- Week 1: 数据库设计与后端服务开发
- Week 2: 灵性档案分析算法实现
- Week 3: 智能预警规则引擎开发
- Week 4: UI开发 + 集成测试

### Sprint 2（3周）：决策追踪系统
- Week 1: 提醒系统 + 反馈收集
- Week 2: AI评估算法
- Week 3: UI完善 + 用户测试

### Sprint 3（2周）：AI个性化引擎
- Week 1: Prompt个性化 + 模式识别
- Week 2: 个性化设置UI + 优化

### Sprint 4（4周）：社区系统
- Week 1: 匿名社区 + 脱敏算法
- Week 2: 命运共鸣算法
- Week 3: 社区UI开发
- Week 4: 内容审核 + 上线

---

## 🔧 技术债务清理

### 优先级：🟡 中

1. **TypeScript 类型完善**
   - 补全所有接口的完整定义
   - 添加严格的类型检查

2. **错误处理统一**
   - 创建统一的错误处理中间件
   - 优化用户友好的错误提示

3. **性能优化**
   - 添加React.memo优化组件
   - 实现虚拟滚动（长列表）
   - 图片懒加载

4. **测试覆盖**
   - 添加单元测试（Jest）
   - E2E测试（Playwright）
   - 目标覆盖率 > 80%

5. **文档完善**
   - API文档（Swagger）
   - 组件文档（Storybook）
   - 部署文档

---

## 💡 创新亮点

### V2.0 核心价值主张

1. **从"占卜工具"到"决策伙伴"**
   - 不再是一次性查询，而是持续的学习型系统
   - AI越用越懂你，建议越来越精准

2. **从"被动查询"到"主动预警"**
   - 识别关键时机，提前准备
   - 避免错过机遇，规避潜在风险

3. **从"个人孤岛"到"命运共鸣"**
   - 与相似的灵魂连接
   - 从他人经验中学习

4. **从"玄学神秘"到"数据驱动"**
   - 用数据验证准确性
   - 用算法学习你的模式

---

## 📈 成功指标

### 用户指标
- DAU 环比增长 > 30%
- 留存率（7日）> 40%
- 决策追踪完成率 > 50%

### 产品指标
- AI建议准确率（用户反馈）> 75%
- 预警触发准确率 > 70%
- 社区UGC内容 > 100篇/月

### 技术指标
- API响应时间 < 2秒（P95）
- 错误率 < 0.1%
- 测试覆盖率 > 80%

---

## 🚀 下一步行动

### 本周待办

1. ✅ **团队对齐**
   - 召开产品需求评审会
   - 确认优先级和时间表
   - 分配开发任务

2. ⬜ **技术预研**
   - 调研AI个性化最佳实践
   - 评估决策追踪的隐私合规
   - 确定社区匿名方案

3. ⬜ **设计启动**
   - 灵性档案UI设计稿
   - 预警通知交互设计
   - 决策追踪用户流程图

4. ⬜ **数据库准备**
   - 编写数据库迁移脚本
   - 设计索引策略
   - 准备测试数据

---

## 📞 需要确认的问题

1. **隐私合规**：收集决策模式数据是否需要用户明确授权？是否支持数据导出/删除？
2. **AI成本**：预警系统会增加API调用频率，是否需要成本预算？
3. **社区治理**：UGC内容的审核机制是人工+AI？是否需要敏感词库？
4. **技术选型**：社区功能是否需要实时通讯（WebSocket）？还是异步即可？
5. **商业模式**：V2.0的高级功能是否考虑付费订阅？

---

**文档版本**: v1.0  
**最后更新**: 2025-12-26  
**负责人**: 待定  
**审核状态**: 待审核
