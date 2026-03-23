# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

**EduCraft AI 2.0** 是一个AI原生课程设计平台，旨在让K-12教师通过自然语言对话生成完整课程设计。

**核心目标**: 将教师备课时间从8小时缩短至30分钟（节省85%）

## 常用开发命令

### 基础开发
```bash
cd apps/web
npm run dev          # 启动开发服务器 (http://localhost:3000)
npm run build        # 生产构建
npm run start        # 启动生产服务器
npm run lint         # ESLint检查
```

### 代码质量
```bash
cd apps/web
npm run lint         # 运行ESLint检查
```

### 重要提示
- Next.js 16 使用新的 App Router，确保阅读 `node_modules/next/dist/docs/` 中的相关指南
- 注意与旧版 Next.js 的 API 变更差异

## 技术栈与架构

### 前端
- **框架**: Next.js 16.2.1 + React 19.2.4
- **语言**: TypeScript (严格模式)
- **样式**: Tailwind CSS 4 + shadcn/ui
- **图标**: Lucide React
- **工具**: class-variance-authority, clsx, tailwind-merge

### 后端规划
- **API**: Next.js API Routes
- **数据库**: PostgreSQL + Prisma (尚未实现)
- **AI**: Deepseek API (尚未集成)

### 项目结构
```
educraft2.0/
├── apps/web/                 # Next.js Web应用
│   ├── src/
│   │   ├── app/             # App Router页面
│   │   │   ├── layout.tsx   # 根布局
│   │   │   └── page.tsx     # 首页
│   │   ├── components/      # React组件
│   │   │   ├── ui/          # shadcn/ui基础组件
│   │   │   └── chat/        # 对话相关组件
│   │   └── lib/             # 工具函数
│   ├── public/              # 静态资源
│   └── package.json
├── docs/                     # 项目文档
│   ├── ARCHITECTURE.md      # 技术架构设计
│   └── PHASE1_PLAN.md       # Phase 1开发计划
└── PROJECT_CHARTER.md        # 项目章程
```

## 核心架构概念

### 对话系统架构

对话系统是当前阶段的核心，包含以下关键概念：

**ConversationContext (对话上下文)**:
- 存储课程设计相关的元数据 (学科、年级、主题、课时)
- 在对话过程中逐步构建和更新
- 用于生成更精准的课程内容

**Message Flow (消息流)**:
1. 用户输入 → 前端验证
2. 调用 `/api/chat` (待实现)
3. AI处理 + 上下文更新
4. 流式响应返回
5. UI更新显示

### 组件架构

```
ChatInterface (核心容器)
├── Header (顶部栏)
│   ├── Logo + 标题
│   └── 上下文标签 (学科/年级)
├── MessageList (消息列表)
│   └── MessageBubble × N
│       ├── Avatar (用户/AI头像)
│       ├── Card (消息卡片)
│       └── Content/Loading状态
└── InputArea (输入区域)
    ├── Input (文本输入)
    └── Send Button (发送按钮)
```

## 开发规范

### 组件开发
- 使用 TypeScript 严格模式
- 所有UI组件使用 shadcn/ui 基础组件构建
- 使用 "use client" 指令标记客户端组件
- Props 接口必须明确定义

### 代码组织
- 每个功能组件放在独立目录
- UI组件使用 `components/ui/` 目录
- 业务组件使用功能目录分类 (如 `components/chat/`)
- 共享工具函数放在 `lib/` 目录

### 状态管理
- 当前使用 React useState (useState:28)
- 未来考虑引入 Zustand 或 Jotai 进行全局状态管理
- 对话上下文应支持持久化

## API 设计规范

### 待实现的 API 端点

**POST /api/chat**
```typescript
Request: {
  message: string;
  context?: ConversationContext;
  history?: Message[];
}

Response: {
  content: string;
  context?: Partial<ConversationContext>;
}
```

**错误处理**:
- 网络错误应在前端友好展示
- AI调用失败应提供重试机制
- 超时设置合理 (建议30秒)

## 当前开发阶段

**Phase 1: Week 1** - 环境搭建 + 对话界面 (进行中)

已完成:
- ✅ Next.js 16 项目初始化
- ✅ shadcn/ui 配置
- ✅ 基础对话界面组件
- ✅ 项目文档结构

待完成:
- ⏳ API路由实现 (`/api/chat`)
- ⏳ Deepseek API集成
- ⏳ 流式响应实现
- ⏳ 错误处理与重试机制
- ⏳ 单元测试与E2E测试

## 质量标准

### 代码质量
- ESLint 配置使用 `eslint-config-next`
- TypeScript 严格模式
- 所有组件必须有类型定义

### 性能目标
- AI响应时间 < 3秒
- 首屏加载 < 2秒
- 流式响应首字节 < 500ms

### 用户体验
- 界面响应式适配 (桌面/移动)
- 加载状态清晰可见
- 错误提示友好具体
- 支持键盘快捷键 (Enter发送)

## 开发工作流

1. **功能开发**: 创建功能分支 → 开发 → 自测
2. **代码审查**: 提交PR → Code Review → 修改
3. **测试验证**: 手动测试 → 自动化测试
4. **合并发布**: 合并主分支 → 部署

## 重要文件说明

| 文件 | 用途 |
|------|------|
| `PROJECT_CHARTER.md` | 项目章程、目标、团队分工 |
| `docs/ARCHITECTURE.md` | 技术架构设计、API规范、数据模型 |
| `docs/PHASE1_PLAN.md` | Phase 1详细开发计划和任务清单 |
| `apps/web/src/components/chat/chat-interface.tsx` | 对话界面主组件 |

## 环境变量

当前尚未配置环境变量。未来需要：

```env
# Deepseek API
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_API_URL=https://api.deepseek.com

# 数据库 (Phase 2)
DATABASE_URL=postgresql://...

# 可选配置
NODE_ENV=development
```

## 故障排查

### 常见问题

1. **shadcn/ui组件不显示**: 确保 `components.json` 配置正确，检查Tailwind CSS配置
2. **TypeScript错误**: 删除 `.next` 缓存目录重新构建
3. **热更新不工作**: 重启开发服务器

### 调试技巧
- 使用 `console.log` 或 Chrome DevTools 调试
- 检查 Network 面板查看API请求
- 使用 React DevTools 查看组件状态

## Ralph 自主开发工作流

本项目使用 Ralph 自主 AI agent loop 进行开发。Ralph 会自动执行 PRD 中的用户故事。

### Ralph 核心概念

**每次迭代 = 全新上下文**
- 每次迭代启动新的 AI 实例（Claude Code）
- 唯一的"记忆"是：
  - Git 历史（之前迭代的提交）
  - `progress.txt`（学习笔记和上下文）
  - `prd.json`（哪些故事已完成）

**小任务原则**
每个用户故事应该足够小，能在一个上下文窗口内完成。

**反馈循环**
- TypeScript 检查捕获类型错误
- 测试验证行为
- CI 必须保持绿色

### 使用 Ralph 工作流

#### 1. 查看 PRD 状态
```bash
# 查看哪些故事已完成
cat prd.json | jq '.userStories[] | {id, title, passes}'

# 查看之前的学习笔记
cat progress.txt

# 查看最近的提交历史
git log --oneline -10
```

#### 2. 手动执行单个故事（推荐）
如果你想手动完成某个用户故事：

1. 读取 `prd.json` 找到 `passes: false` 的最高优先级故事
2. 按照验收标准完成开发
3. 运行质量检查：
   ```bash
   cd apps/web && npm run lint
   ```
4. 提交代码：
   ```bash
   git add .
   git commit -m "feat: 完成故事标题"
   ```
5. 更新 `prd.json`，将该故事的 `passes` 改为 `true`
6. 在 `progress.txt` 中记录学习笔记

#### 3. 运行 Ralph 自动循环（高级）
⚠️ **警告**: Ralph 会创建新分支并自动提交代码，建议先在测试分支尝试。

```bash
# 查看将创建的分支名称
cat prd.json | jq '.branchName'

# 运行 Ralph（默认10次迭代）
./scripts/ralph/ralph.sh --tool claude 10

# 或者指定更多迭代
./scripts/ralph/ralph.sh --tool claude 20
```

Ralph 会：
1. 创建特性分支（来自 PRD 的 `branchName`）
2. 选择 `passes: false` 的最高优先级故事
3. 实现该故事
4. 运行质量检查
5. 如果检查通过，提交代码
6. 更新 `prd.json` 标记故事为 `passes: true`
7. 将学习笔记追加到 `progress.txt`
8. 重复直到所有故事通过或达到最大迭代次数

#### 4. 更新 AGENTS.md

每次迭代后，更新相关的 `AGENTS.md` 文件，记录：
- 发现的模式（"这个代码库使用 X 做 Y"）
- 常见陷阱（"修改 W 时不要忘记更新 Z"）
- 有用的上下文（"设置面板在组件 X 中"）

### Ralph 技能

项目已安装两个 Claude Code skills：

- **`/prd`** - 生成产品需求文档
  - 触发词: "create a prd", "write prd for", "plan this feature"
  - 输出: `tasks/prd-[feature-name].md`

- **`/ralph`** - 将 PRD 转换为 prd.json 格式
  - 触发词: "convert this prd", "turn into ralph format", "create prd.json"
  - 输出: `prd.json`

### 当前 PRD 状态

**功能**: Phase 1 - 对话核心
**分支**: `feature/phase1-chat-core`
**用户故事**: 8 个（0 个已完成）

```bash
# 查看详细状态
cat prd.json | jq '.userStories[] | select(.passes == false) | {id, title, priority}'
```

## 下一步行动

### 手动开发模式（推荐新手）
1. 选择 `prd.json` 中优先级最高且 `passes: false` 的故事
2. 按照验收标准完成开发
3. 更新 `prd.json` 和 `progress.txt`

### Ralph 自动模式（高级）
```bash
# 确保在 main 分支且没有未提交的更改
git status
git checkout main

# 运行 Ralph
./scripts/ralph/ralph.sh --tool claude 10
```

---

*最后更新: 2026-03-23*
*当前版本: v2.0*
*状态: Phase 1 Week 1 - Ralph 已配置*
