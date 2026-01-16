# 不使用Vite的React配置指南
## React Setup Without Vite

> 如果你想使用纯React（不依赖Vite），本文档说明如何配置环境变量和构建项目

---

## 📋 当前项目状态

当前项目使用 **Vite** 作为构建工具：
- ✅ `vite` 已安装
- ✅ `vite.config.ts` 已配置
- ✅ 使用 `import.meta.env.*` 读取环境变量
- ✅ 支持 `.env` 文件

---

## 🔄 方案一：使用Create React App（推荐）

如果想要不使用Vite，最简单的方式是使用Create React App（CRA）。

### 1. 初始化新项目

```bash
# 创建新的CRA项目
npx create-react-app daodecision-cra --template typescript

# 或使用Yarn
yarn create react-app daodecision-cra --template typescript
```

### 2. 复制代码

将以下文件/文件夹从当前项目复制到新项目：

```
src/
├── components/      # 所有React组件
├── contexts/        # React Context
├── services/        # 后端服务
├── utils/          # 工具函数
├── types.ts        # TypeScript类型定义
├── App.tsx        # 主应用组件
├── index.tsx       # 入口文件
└── ...

public/             # 静态资源
```

### 3. 环境变量配置差异

**Vite方式**（当前）：
```typescript
// 使用 import.meta.env
const apiKey = import.meta.env.VITE_TONGYI_API_KEY;
```

**CRA方式**（需要改为）：
```typescript
// 使用 process.env
const apiKey = process.env.REACT_APP_TONGYI_API_KEY;
```

### 4. 更新.env文件

将 `.env` 文件中的 `VITE_` 前缀改为 `REACT_APP_`：

```bash
# Vite方式（旧）
VITE_SUPABASE_URL=https://uspohbkmqzgnirfmuurx.supabase.co
VITE_TONGYI_API_KEY=sk-xxx

# CRA方式（新）
REACT_APP_SUPABASE_URL=https://uspohbkmqzgnirfmuurx.supabase.co
REACT_APP_TONGYI_API_KEY=sk-xxx
```

### 5. 更新代码

#### 更新 supabaseClient.ts

```typescript
// 旧代码（Vite）
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || '...';
const supabaseKey = import.meta.env.VITE_SUPABASE_ANON_KEY || '...';

// 新代码（CRA）
const supabaseUrl = process.env.REACT_APP_SUPABASE_URL || 'https://uspohbkmqzgnirfmuurx.supabase.co';
const supabaseKey = process.env.REACT_APP_SUPABASE_ANON_KEY || '...';
```

#### 更新 App.tsx

```typescript
// 旧代码（Vite）
apiKey = import.meta.env.VITE_TONGYI_API_KEY || localStorage.getItem('tongyi_api_key') || '';

// 新代码（CRA）
apiKey = process.env.REACT_APP_TONGYI_API_KEY || localStorage.getItem('tongyi_api_key') || '';
```

#### 更新 index.tsx（Sentry）

```typescript
// 旧代码（Vite）
const sentryDsn = import.meta.env.VITE_SENTRY_DSN || '';

// 新代码（CRA）
const sentryDsn = process.env.REACT_APP_SENTRY_DSN || '';
```

### 6. 删除vite相关文件

```bash
rm vite.config.ts
rm vite-env.d.ts
```

### 7. 安装依赖

```bash
npm install @supabase/supabase-js lucide-react html2canvas jspdf lunar-javascript @sentry/react
npm install --save-dev @types/node typescript
```

### 8. 启动项目

```bash
npm start
```

应用将在 http://localhost:3000 启动

---

## 🔄 方案二：使用Next.js（推荐用于生产）

Next.js是React的生产级框架，提供更好的性能和SEO。

### 1. 初始化新项目

```bash
npx create-next-app@latest daodecision-next --typescript --app
```

### 2. 复制代码

复制以下文件到 `app/` 或 `src/` 目录

### 3. 环境变量配置

**Next.js方式**：
```bash
# .env.local
NEXT_PUBLIC_SUPABASE_URL=https://uspohbkmqzgnirfmuurx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=...
NEXT_PUBLIC_TONGYI_API_KEY=sk-xxx
NEXT_PUBLIC_SENTRY_DSN=...
```

### 4. 更新代码

```typescript
// 使用 process.env.NEXT_PUBLIC_*
const apiKey = process.env.NEXT_PUBLIC_TONGYI_API_KEY;
```

### 5. 启动项目

```bash
npm run dev
```

---

## 🔄 方案三：继续使用Vite（最简单）

如果你已经在使用Vite，继续使用是最简单的方式。

### 优势
- ✅ 更快的开发服务器启动
- ✅ 更快的热模块替换（HMR）
- ✅ 更好的TypeScript支持
- ✅ 更小的构建体积
- ✅ 项目已经配置好

### 只需配置环境变量

```bash
# .env 文件已创建
VITE_SUPABASE_URL=https://uspohbkmqzgnirfmuurx.supabase.co
VITE_SUPABASE_ANON_KEY=...
VITE_TONGYI_API_KEY=sk-xxx
VITE_ZHIPU_API_KEY=...
VITE_DEEPSEEK_API_KEY=...
VITE_SENTRY_DSN=...
```

### 启动

```bash
npm run dev
```

---

## 📊 方案对比

| 特性 | Vite | Create React App | Next.js |
|------|-------|-----------------|----------|
| 启动速度 | ⚡ 最快 | 🐢 慢 | ⚡ 快 |
| 热更新 | ⚡ 最快 | 🐢 慢 | ⚡ 快 |
| 构建速度 | ⚡ 最快 | 🐢 慢 | ⚡ 快 |
| 生产优化 | ✅ 优秀 | ✅ 良好 | ✅ 最优 |
| SEO | ⚠️ 需配置 | ⚠️ 需配置 | ✅ 原生支持 |
| API Routes | ❌ 不支持 | ❌ 不支持 | ✅ 原生支持 |
| 学习曲线 | 📉 低 | 📉 低 | 📈 中 |
| 当前项目 | ✅ 已配置 | ❌ 需迁移 | ❌ 需迁移 |

---

## 🎯 推荐

### 继续使用Vite
如果你：
- 已经有vite配置
- 想要快速开发
- 不需要SSR（服务端渲染）

**建议**：继续使用Vite，只需配置环境变量

### 切换到Next.js
如果你：
- 需要生产级框架
- 需要SEO优化
- 需要API Routes
- 计划使用SSR/SSG

**建议**：切换到Next.js（见方案二）

### 使用Create React App
如果你：
- 想要最简单的配置
- 不需要高级特性
- 习惯使用CRA

**建议**：切换到CRA（见方案一）

---

## 📝 环境变量前缀对照表

| 变量名 | Vite | Create React App | Next.js |
|---------|-------|-----------------|----------|
| Supabase URL | `VITE_SUPABASE_URL` | `REACT_APP_SUPABASE_URL` | `NEXT_PUBLIC_SUPABASE_URL` |
| Supabase Key | `VITE_SUPABASE_ANON_KEY` | `REACT_APP_SUPABASE_ANON_KEY` | `NEXT_PUBLIC_SUPABASE_ANON_KEY` |
| 通义千问API | `VITE_TONGYI_API_KEY` | `REACT_APP_TONGYI_API_KEY` | `NEXT_PUBLIC_TONGYI_API_KEY` |
| 智谱AI API | `VITE_ZHIPU_API_KEY` | `REACT_APP_ZHIPU_API_KEY` | `NEXT_PUBLIC_ZHIPU_API_KEY` |
| DeepSeek API | `VITE_DEEPSEEK_API_KEY` | `REACT_APP_DEEPSEEK_API_KEY` | `NEXT_PUBLIC_DEEPSEEK_API_KEY` |
| Sentry DSN | `VITE_SENTRY_DSN` | `REACT_APP_SENTRY_DSN` | `NEXT_PUBLIC_SENTRY_DSN` |

---

## 🔧 迁移检查清单

### 从Vite迁移到Create React App
- [ ] 创建新的CRA项目
- [ ] 复制src目录内容
- [ ] 更新环境变量前缀（VITE_ → REACT_APP_）
- [ ] 更新所有 import.meta.env 为 process.env
- [ ] 删除vite.config.ts
- [ ] 删除vite-env.d.ts
- [ ] 安装所需依赖
- [ ] 测试所有功能

### 从Vite迁移到Next.js
- [ ] 创建新的Next.js项目
- [ ] 复制组件到app目录
- [ ] 更新环境变量前缀（VITE_ → NEXT_PUBLIC_）
- [ ] 更新所有 import.meta.env 为 process.env
- [ ] 将index.tsx转换为page.tsx
- [ ] 配置Sentry for Next.js
- [ ] 测试所有功能

---

## 📚 相关资源

- [Vite文档](https://vitejs.dev/)
- [Create React App文档](https://create-react-app.dev/)
- [Next.js文档](https://nextjs.org/docs)
- [环境变量最佳实践](https://create-react-app.dev/docs/adding-custom-environment-variables)

---

**最后更新**: 2025-12-27 06:42  
**当前推荐**: 继续使用Vite（最快）
