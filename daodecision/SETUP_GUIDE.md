# 天道决策2.0 快速设置指南
## Quick Setup Guide

> 最后更新: 2025-12-27 06:35
> 预计设置时间: 10-15分钟

---

## ✅ 已自动配置完成

以下配置已经自动完成，无需手动操作：

### 1. 环境变量文件
- ✅ `.env` 文件已创建
- ✅ `.env.example` 模板文件已创建

### 2. Supabase配置
- ✅ Supabase URL已配置
- ✅ Supabase API Key已配置
- ✅ `supabaseClient.ts` 已更新为使用环境变量

### 3. 数据库
- ✅ v2.0数据库迁移已执行
- ✅ 4个新表已创建（decision_follow_ups, spiritual_profiles, smart_alerts, community_posts）

### 4. Sentry监控
- ✅ Sentry SDK已安装
- ✅ 错误监控已集成到index.tsx
- ✅ Error Boundary已配置

### 5. AI服务
- ✅ App.tsx已配置为从环境变量读取AI密钥
- ✅ 支持的模型：通义千问、智谱AI、DeepSeek

---

## ⚙️ 需要手动配置

### 必需配置（必须完成才能运行）

#### 1. Sentry错误监控

**获取DSN**：
1. 访问 https://sentry.io/
2. 创建新项目

**重要提示**：
- 如果有 "React + Vite" 选项，选择它
- 如果没有 "Vite" 选项，**只选择 "React" 即可**
- Sentry的React SDK完全兼容Vite，两者配置几乎相同

3. 在项目设置中找到Client Keys (DSN)
4. 复制DSN到 `.env` 文件

**配置**：
```bash
# .env 文件
VITE_SENTRY_DSN=https://your-dsn@sentry.io/project-id
```

**验证**：
- 启动应用后，打开浏览器控制台
- 应该看到 "Sentry initialized" 消息
- 故意触发错误，在Sentry控制台查看是否上报

**说明**：
- Sentry的React SDK使用 `@sentry/react` 包
- 这个包与Vite完全兼容
- 我们在 `index.tsx` 中已经正确配置了Sentry
- 无论选择 "React" 还是 "React + Vite"，DSN格式和使用方式完全相同

---

#### 2. AI模型配置（至少配置一个）

你需要至少配置一个AI模型的API密钥。推荐使用**通义千问**（免费额度高）。

#### 选项A: 通义千问（推荐）

**获取API Key**：
1. 访问 https://dashscope.aliyun.com/
2. 注册/登录阿里云账号
3. 进入API-KEY管理
4. 创建新的API-KEY

**配置**：
```bash
# .env 文件
VITE_TONGYI_API_KEY=sk-your-api-key-here
```

**模型**：`qwen-turbo`（默认）

#### 选项B: 智谱AI

**获取API Key**：
1. 访问 https://open.bigmodel.cn/
2. 注册/登录
3. 在API Key页面创建新密钥

**配置**：
```bash
# .env 文件
VITE_ZHIPU_API_KEY=your-api-key-here
```

**模型**：`glm-4`（默认）

#### 选项C: DeepSeek

**获取API Key**：
1. 访问 https://platform.deepseek.com/
2. 注册/登录
3. 在API Keys页面创建新密钥

**配置**：
```bash
# .env 文件
VITE_DEEPSEEK_API_KEY=sk-your-api-key-here
```

**模型**：`deepseek-chat`（默认）

---

### 可选配置

#### 3. A/B测试工具

**PostHog**（推荐用于用户行为分析）：
```bash
# .env 文件
VITE_POSTHOG_KEY=phc_your-key-here
VITE_POSTHOG_HOST=https://app.posthog.com
```

**Mixpanel**（替代方案）：
```bash
# .env 文件
VITE_MIXPANEL_TOKEN=your-token-here
```

---

## 🚀 启动应用

### 开发环境

```bash
# 1. 安装依赖（如果还未安装）
npm install

# 2. 启动开发服务器
npm run dev
```

应用将在 http://localhost:5173 启动

### 生产构建

```bash
# 1. 构建生产版本
npm run build

# 2. 预览构建结果
npm run preview
```

---

## 🔍 验证配置

### 检查清单

启动应用后，检查以下项目：

- [ ] **Supabase连接**：能够正常登录/注册
- [ ] **占卜功能**：能够正常起卦并获得AI解释
- [ ] **Sentry监控**：浏览器控制台显示"Sentry initialized"
- [ ] **环境变量加载**：检查控制台，没有"API密钥未配置"警告

### 测试流程

1. **基础占卜流程**
   - 打开应用
   - 设置用户档案
   - 选择场景
   - 输入问题
   - 起卦并获得结果

2. **v2功能测试**（完成App.tsx集成后）
   - 检查导航菜单是否显示"追踪"和"灵性"
   - 占卜后查看是否创建了追踪记录
   - 首次使用后查看灵性档案是否初始化

---

## ⚠️ 常见问题

### Q1: 启动时报错 "VITE_SENTRY_DSN is not defined"

**原因**：Sentry DSN未配置

**解决**：
1. 在 `.env` 文件中配置 `VITE_SENTRY_DSN`
2. 或者暂时禁用Sentry：设置 `VITE_ENABLE_SENTRY=false`

---

### Q2: 占卜时报错 "请先配置AI模型API密钥"

**原因**：未配置任何AI模型的API密钥

**解决**：
1. 选择至少一个AI模型（通义千问、智谱AI或DeepSeek）
2. 获取对应的API Key
3. 配置到 `.env` 文件
4. 重启应用

---

### Q3: Supabase连接失败

**原因**：Supabase URL或Key配置错误

**解决**：
1. 检查 `.env` 文件中的 `VITE_SUPABASE_URL` 和 `VITE_SUPABASE_ANON_KEY`
2. 确认URL格式：`https://your-project.supabase.co`
3. 确认API Key有效且未过期
4. 在Supabase控制台检查API权限

---

### Q4: AI返回错误 "API调用失败"

**原因**：API Key无效或配额不足

**解决**：
1. 确认API Key格式正确
2. 检查对应AI平台的账户余额/配额
3. 尝试使用其他AI模型
4. 查看浏览器控制台的详细错误信息

---

### Q5: 环境变量不生效

**原因**：修改 `.env` 后未重启应用

**解决**：
1. 停止当前运行的应用（Ctrl+C）
2. 重新启动 `npm run dev`

**注意**：Vite在启动时加载环境变量，运行时修改不会生效。

---

## 📚 相关文档

- [集成检查清单](./INTEGRATION_CHECKLIST.md)
- [详细集成指南](./INTEGRATION_GUIDE.md)
- [实施状态报告](./IMPLEMENTATION_STATUS.md)
- [产品评审会纪要](./PRODUCT_REVIEW_MINUTES.md)
- [修正后的迭代计划](./ITERATION_PLAN_V2.md)

---

## 🆘 获取帮助

如果遇到问题：

1. **查看文档**：先检查本文档和相关文档
2. **检查控制台**：浏览器控制台会显示详细的错误信息
3. **查看Sentry**：如果Sentry已配置，查看错误报告
4. **检查GitHub Issues**：查看是否有类似问题的解决方案

---

**最后更新**: 2025-12-27 06:35  
**版本**: 2.0.0-Sprint1
