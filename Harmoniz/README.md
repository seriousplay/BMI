# Harmoniz 应用

Harmoniz 是一款基于 PERMA 模型的心理健康和幸福感追踪应用。通过这款应用，用户可以监测自己的积极情绪、专注程度、人际关系、生活意义和成就感，从而全面提升心理健康水平。

## 技术栈

### 前端 (React Native)
- React Native
- Redux + Redux Thunk
- React Navigation
- Axios
- Firebase (推送通知)
- React Native Permissions
- React Native Vector Icons

### 后端 (Node.js)
- Node.js + Express
- PostgreSQL + Sequelize ORM
- JWT 认证
- Bcrypt (密码加密)

### 部署
- Docker + Docker Compose
- Redis (缓存)

## 安装和设置

### 前置条件
- Node.js (v16+)
- npm 或 yarn
- Docker 和 Docker Compose
- PostgreSQL (可选，如果不使用 Docker)

### 步骤

1. 克隆仓库
```bash
https://github.com/yourusername/harmoniz.git
cd harmoniz
```

2. 设置后端环境
```bash
# 复制环境变量示例文件
cp server/.env.example server/.env

# 编辑 .env 文件，设置数据库和其他配置
# 可以使用任何文本编辑器编辑此文件
```

3. 设置前端环境
```bash
# 移动到移动应用目录
cd client/mobile

# 安装依赖
npm install
# 或使用 yarn
# yarn install
```

## 运行应用

### 使用 Docker Compose (推荐)
```bash
# 在项目根目录下运行
 docker-compose up --build
```

### 手动运行

#### 后端
```bash
# 移动到后端目录
cd server

# 安装依赖
npm install

# 运行数据库迁移
npm run migrate

# 种子数据 (可选)
npm run seed

# 启动服务器
npm run dev
```

#### 前端
```bash
# 移动到移动应用目录
cd client/mobile

# 启动 Metro  bundler
npm start

# 在另一个终端中运行 iOS 应用
npm run ios

# 或运行 Android 应用
npm run android
```

## 项目结构

```
Harmoniz/
├── client/
│   └── mobile/
│       ├── src/
│       │   ├── redux/
│       │   │   ├── actions/
│       │   │   │   └── permaActions.js
│       │   │   ├── reducers/
│       │   │   │   └── permaReducer.js
│       │   │   └── store.js
│       │   ├── screens/
│       │   │   ├── LoginScreen.js
│       │   │   ├── RegisterScreen.js
│       │   │   ├── HomeScreen.js
│       │   │   ├── GoalSettingScreen.js
│       │   │   ├── CommunityScreen.js
│       │   │   └── ProfileScreen.js
│       │   ├── utils/
│       │   │   ├── notification.js
│       │   │   └── share.js
│       │   └── App.js
│       └── package.json
├── server/
│   ├── src/
│   │   ├── config/
│   │   │   └── database.js
│   │   ├── controllers/
│   │   │   ├── authController.js
│   │   │   └── permaController.js
│   │   ├── middleware/
│   │   │   └── auth.js
│   │   ├── models/
│   │   │   ├── User.js
│   │   │   └── Perma.js
│   │   ├── routes/
│   │   │   ├── authRoutes.js
│   │   │   └── permaRoutes.js
│   │   └── app.js
│   ├── package.json
│   └── .env.example
├── docker-compose.yml
└── README.md
```

## API 文档

### 认证 API
- `POST /api/auth/register` - 注册新用户
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息
- `PUT /api/auth/update` - 更新用户信息
- `PUT /api/auth/change-password` - 修改密码
- `POST /api/auth/logout` - 用户登出

### PERMA API
- `GET /api/perma` - 获取用户 PERMA 数据
- `POST /api/perma` - 更新用户 PERMA 数据
- `GET /api/perma/report` - 生成 PERMA 报告

## 核心功能

### 1. PERMA 平衡管理
- 基于 PERMA 模型的生活平衡评估
- 个性化目标设置与追踪
- 生成可视化平衡报告
- 任务推荐系统

### 2. 社交互动
- 成就分享到社交媒体
- 社区论坛
- 导师支持系统
- 团体挑战机制
- 游戏化激励 (徽章、积分)

### 3. 移动应用功能
- 推送通知提醒
- 离线数据同步
- 简洁直观的用户界面
- 安全的数据存储

## 安全考虑
1. 数据加密: 敏感数据 (如密码) 加密存储
2. API 安全: 所有 API 使用 HTTPS，实现速率限制
3. 认证安全: JWT 令牌管理，定期轮换密钥
4. 输入验证: 所有用户输入进行严格验证
5. 错误处理: 不暴露敏感错误信息给客户端

## 许可证

此项目采用 MIT 许可证。详情请见 [LICENSE](LICENSE) 文件。

---

希望你喜欢使用 Harmoniz 应用！如果你有任何问题或建议，请随时联系我们。