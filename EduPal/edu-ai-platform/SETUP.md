# EduAI平台 - 开发环境设置指南

## 项目概述

EduAI平台是一个基于现代前端技术栈构建的智能教育平台，提供个性化学习体验和AI驱动的教育服务。

## 技术栈

- **前端框架**: React 18 + TypeScript
- **构建工具**: Vite 5.0
- **UI 框架**: Ant Design 5.12 + TailwindCSS 3.3
- **状态管理**: Zustand 4.4
- **路由管理**: React Router v6
- **代码质量**: ESLint + Prettier + TypeScript 严格模式
- **包管理器**: pnpm (推荐)

## 环境要求

### 必需软件版本

- **Node.js**: >= 18.0.0 (推荐使用 LTS 版本)
- **pnpm**: >= 8.0.0 (推荐包管理器)
- **Git**: 最新版本

### 可选工具

- **VS Code**: 推荐的开发编辑器
- **Chrome DevTools**: 用于调试和性能分析

## 快速开始

### 1. 环境检查

确保你已安装所需的软件版本：

\`\`\`bash
# 检查 Node.js 版本
node --version  # 应该 >= v18.0.0

# 检查 pnpm 版本（如果没有安装，请先安装）
pnpm --version  # 应该 >= 8.0.0

# 如果没有安装 pnpm，请运行：
npm install -g pnpm
\`\`\`

### 2. 项目安装

\`\`\`bash
# 克隆项目（如果需要）
# git clone <repository-url>

# 进入项目目录
cd edu-ai-platform

# 安装依赖
pnpm install

# 或者如果你使用 npm
# npm install
\`\`\`

### 3. 开发服务器

\`\`\`bash
# 启动开发服务器
pnpm dev

# 服务器将在 http://localhost:3000 启动
\`\`\`

### 4. 可用脚本

\`\`\`bash
# 开发模式
pnpm dev

# 类型检查
pnpm type-check

# 代码检查
pnpm lint

# 自动修复代码问题
pnpm lint:fix

# 代码格式化
pnpm format

# 构建生产版本
pnpm build

# 预览构建结果
pnpm preview

# 清理缓存和构建文件
pnpm clean
\`\`\`

## 项目结构

\`\`\`
edu-ai-platform/
├── src/                          # 源代码目录
│   ├── app/                      # 应用核心配置
│   ├── components/               # 通用组件
│   │   ├── ui/                   # 基础UI组件
│   │   ├── layout/               # 布局组件
│   │   └── common/               # 通用业务组件
│   ├── features/                 # 功能模块
│   │   ├── auth/                 # 认证模块
│   │   ├── dashboard/            # 仪表板
│   │   ├── courses/              # 课程管理
│   │   ├── students/             # 学生管理
│   │   └── teachers/             # 教师管理
│   ├── hooks/                    # 自定义 Hooks
│   ├── lib/                      # 核心库和配置
│   ├── services/                 # API 服务
│   ├── store/                    # Zustand 状态管理
│   ├── types/                    # TypeScript 类型定义
│   ├── utils/                    # 工具函数
│   ├── assets/                   # 静态资源
│   ├── styles/                   # 样式文件
│   ├── main.tsx                  # 应用入口
│   └── App.tsx                   # 根组件
├── docs/                         # 项目文档
├── public/                       # 静态文件
├── index.html                    # HTML 模板
├── package.json                  # 项目配置和依赖
├── tsconfig.json                 # TypeScript 配置
├── vite.config.ts                # Vite 配置
├── tailwind.config.js            # TailwindCSS 配置
├── .eslintrc.js                  # ESLint 配置
├── .prettierrc                   # Prettier 配置
├── .gitignore                    # Git 忽略文件
└── README.md                     # 项目说明
\`\`\`

## 开发规范

### 代码规范

1. **TypeScript**: 启用严格模式，使用类型安全的代码
2. **ESLint**: 遵循配置的代码规则
3. **Prettier**: 统一代码格式
4. **命名规范**:
   - 组件使用 PascalCase: \`UserProfile.tsx\`
   - 文件和变量使用 camelCase: \`userService.ts\`
   - 常量使用 UPPER_CASE: \`API_BASE_URL\`

### Git 提交规范

使用 Conventional Commits 规范：

\`\`\`
feat: 新功能
fix: 修复问题
docs: 文档更新
style: 代码格式调整
refactor: 代码重构
test: 测试相关
chore: 构建工具或依赖更新
\`\`\`

示例：
\`\`\`bash
git commit -m "feat: 添加用户登录功能"
git commit -m "fix: 修复课程列表显示问题"
\`\`\`

## 配置说明

### Path Alias 配置

项目配置了路径别名，可以使用以下导入方式：

\`\`\`typescript
import Button from '@/components/ui/Button'
import { userService } from '@/services/userService'
import { useAuth } from '@/hooks/useAuth'
import { UserStore } from '@/store/userStore'
import { User } from '@/types/user'
\`\`\`

### 环境变量

创建 \`.env.local\` 文件配置环境变量：

\`\`\`env
# API 配置
VITE_API_BASE_URL=http://localhost:8000/api
VITE_API_TIMEOUT=10000

# 应用配置
VITE_APP_TITLE=EduAI平台
VITE_APP_VERSION=1.0.0

# 第三方服务
VITE_ANALYTICS_ID=your-analytics-id
\`\`\`

## 常见问题

### Q: 启动时遇到端口冲突怎么办？

A: 修改 \`vite.config.ts\` 中的端口号，或者使用以下命令指定端口：
\`\`\`bash
pnpm dev --port 3001
\`\`\`

### Q: TypeScript 类型错误如何解决？

A: 
1. 运行 \`pnpm type-check\` 检查类型错误
2. 确保安装了所有必要的 \`@types\` 包
3. 检查 \`tsconfig.json\` 配置是否正确

### Q: TailwindCSS 样式不生效？

A: 
1. 确保在 \`src/styles/globals.css\` 中导入了 TailwindCSS
2. 检查 \`tailwind.config.js\` 的 content 配置
3. 重启开发服务器

### Q: Ant Design 样式冲突？

A: 项目已配置 \`preflight: false\` 防止样式冲突，如仍有问题，可以使用 CSS Modules 或者调整样式优先级。

## VS Code 推荐扩展

安装以下扩展以获得最佳开发体验：

\`\`\`json
{
  "recommendations": [
    "bradlc.vscode-tailwindcss",
    "esbenp.prettier-vscode",
    "dbaeumer.vscode-eslint",
    "ms-vscode.vscode-typescript-next",
    "formulahendry.auto-rename-tag",
    "christian-kohler.path-intellisense",
    "ms-vscode.vscode-json"
  ]
}
\`\`\`

## 部署说明

### 构建生产版本

\`\`\`bash
# 构建
pnpm build

# 构建文件将输出到 dist/ 目录
\`\`\`

### 预览构建结果

\`\`\`bash
# 本地预览
pnpm preview
\`\`\`

### 部署到服务器

构建完成后，将 \`dist/\` 目录下的所有文件部署到你的 Web 服务器即可。

## 支持与贡献

如果遇到问题或需要帮助，请：

1. 查看项目文档
2. 搜索已有的 Issue
3. 创建新的 Issue 描述问题
4. 遵循代码贡献规范提交 PR

---

**祝你编码愉快！** 🚀