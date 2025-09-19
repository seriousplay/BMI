# EduAI Backend API

EduAI智慧教育赋能平台的后端API服务，基于Node.js + TypeScript + Express + PostgreSQL + Redis构建。

## 📋 功能特性

- **用户认证系统**: JWT token认证，支持用户注册、登录、密码重置
- **AI工具管理**: 创建、使用、管理教育场景化AI工具
- **模板系统**: 支持工具模板创建和复用
- **使用记录**: 完整的使用日志和统计分析
- **权限控制**: 基于角色的权限管理（教师、校长、管理员）
- **缓存优化**: Redis缓存提升性能
- **监控日志**: 完整的请求日志和错误监控

## 🚀 快速开始

### 环境要求

- Node.js >= 18.0.0
- PostgreSQL >= 13
- Redis >= 6.0

### 安装步骤

1. **克隆项目并安装依赖**
```bash
cd backend
npm install
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑.env文件，填入实际配置
```

3. **初始化数据库**
```bash
# 创建数据库
createdb eduai

# 运行迁移
npm run migrate
```

4. **启动服务**
```bash
# 开发模式
npm run dev

# 生产模式
npm run build
npm start
```

## 📚 API文档

### 认证相关 `/api/v1/auth`

- `POST /register` - 用户注册
- `POST /login` - 用户登录
- `POST /refresh` - 刷新Token
- `POST /logout` - 用户登出
- `POST /forgot-password` - 忘记密码
- `POST /reset-password` - 重置密码

### 用户相关 `/api/v1/users`

- `GET /me` - 获取当前用户信息
- `PUT /me` - 更新用户信息
- `PUT /me/password` - 修改密码
- `GET /me/favorites/tools` - 获取收藏的工具

### 工具相关 `/api/v1/tools`

- `GET /` - 获取工具列表
- `POST /` - 创建工具
- `GET /:id` - 获取工具详情
- `PUT /:id` - 更新工具
- `POST /:id/use` - 使用工具
- `POST /:id/favorite` - 收藏/取消收藏

### 模板相关 `/api/v1/templates`

- `GET /` - 获取模板列表
- `POST /` - 创建模板
- `GET /:id` - 获取模板详情
- `PUT /:id` - 更新模板
- `POST /:id/use` - 使用模板

## 🏗️ 技术架构

### 目录结构
```
backend/
├── src/
│   ├── app.ts              # 应用入口
│   ├── config/             # 配置文件
│   │   ├── env.ts          # 环境变量管理
│   │   └── database.ts     # 数据库配置
│   ├── models/             # 数据模型
│   │   ├── User.ts
│   │   ├── Tool.ts
│   │   ├── Template.ts
│   │   └── UsageLog.ts
│   ├── routes/             # 路由文件
│   ├── services/           # 业务逻辑
│   │   ├── aiService.ts
│   │   ├── authService.ts
│   │   └── toolService.ts
│   ├── middleware/         # 中间件
│   ├── utils/              # 工具类
│   └── types/              # 类型定义
├── package.json
├── tsconfig.json
├── Dockerfile
└── .env.example
```

### 数据库模型

#### 用户表 (users)
- 基本信息：邮箱、姓名、角色
- 认证信息：密码哈希、验证状态
- 偏好设置：主题、语言、通知

#### 工具表 (tools)
- 工具信息：名称、描述、分类
- AI配置：提示词模板、输入模式
- 统计数据：使用次数、评分

#### 模板表 (templates)
- 模板内容：名称、描述、内容
- 变量定义：模板变量配置
- 关联关系：所属工具

#### 使用记录表 (usage_logs)
- 使用记录：输入数据、输出结果
- 统计数据：时间节省、用户反馈

## 🔧 开发指南

### 代码规范

- TypeScript严格模式
- ESLint代码检查
- 统一的错误处理
- 完整的类型定义

### 测试

```bash
# 运行测试
npm test

# 监视模式
npm run test:watch
```

### 构建部署

```bash
# 构建
npm run build

# 使用Docker
docker build -t eduai-backend .
docker run -p 3000:3000 eduai-backend
```

## 📊 监控运维

### 健康检查
- 服务状态: `GET /health`
- 数据库连接状态
- Redis连接状态
- AI服务状态

### 日志管理
- 请求日志: `logs/combined.log`
- 错误日志: `logs/error.log`
- 数据库日志: `logs/database.log`

## 🔐 安全机制

- JWT token认证
- 密码哈希存储（bcrypt）
- 请求限流保护
- 输入验证和净化
- CORS跨域控制

## 🤝 贡献指南

1. Fork项目
2. 创建特性分支: `git checkout -b feature/my-new-feature`
3. 提交更改: `git commit -am 'Add some feature'`
4. 推送分支: `git push origin feature/my-new-feature`
5. 提交Pull Request

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 📞 支持联系

如有问题或建议，请提交Issue或联系开发团队。