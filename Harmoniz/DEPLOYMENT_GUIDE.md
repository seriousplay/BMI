# Harmoniz 应用测试和部署指南

## 测试指南

### 后端测试

#### 单元测试和集成测试
后端使用 Jest 作为测试框架，测试涵盖模型、控制器和 API 端点。

```bash
# 进入后端目录
cd server

# 运行所有测试
npm test

# 运行特定测试文件
npm test tests/controllers/authController.test.js
```

#### API 端点测试
使用 Supertest 测试 API 端点功能：

```bash
# 确保后端服务器正在运行
npm run dev

# 在另一个终端中运行 API 测试
npm test tests/api/auth.test.js
```

### 前端测试

#### 组件测试
前端使用 Jest 和 React Test Renderer 测试 React Native 组件：

```bash
# 进入移动应用目录
cd client/mobile

# 运行所有测试
npm test

# 运行特定测试文件
npm test src/screens/LoginScreen.test.js
```

#### 端到端测试 (可选)
推荐使用 Detox 进行 React Native 端到端测试：

```bash
# 安装 Detox
npm install -g detox-cli
npm install detox detox-react-native react-native-testing-library --save-dev

# 配置 Detox (参考 Detox 官方文档)

detox init -r jest

detox build -c ios.sim.debug
detox test -c ios.sim.debug
```

## 部署指南

### 准备工作

1. **配置环境变量**
   ```bash
   # 复制环境变量示例文件
   cp server/.env.example server/.env
   
   # 编辑 .env 文件，设置必要的环境变量
   # 特别是数据库连接信息、JWT 密钥和 Firebase 配置
   ```

2. **确保安装了 Docker 和 Docker Compose**
   - [Docker 安装指南](https://docs.docker.com/get-docker/)
   - [Docker Compose 安装指南](https://docs.docker.com/compose/install/)

### 使用 Docker Compose 部署

```bash
# 在项目根目录下运行

docker-compose up --build
```

这个命令会：
1. 构建后端服务镜像
2. 启动后端服务 (端口 5000)
3. 启动 PostgreSQL 数据库 (端口 5432)
4. 启动 Redis 缓存 (端口 6379)

### 部署脚本使用方法

部署脚本支持以下选项：

- `-u, --up`: 启动所有服务
- `-d, --down`: 停止所有服务
- `-r, --restart`: 重启所有服务
- `-b, --build`: 构建服务镜像并启动
- `-m, --migrate`: 运行数据库迁移
- `-s, --seed`: 运行数据库种子数据
- `-h, --help`: 显示帮助信息
- `--no-check`: 跳过Docker和Docker Compose依赖检查（仅支持查看帮助信息）

### 如何使用部署脚本

如果您想查看帮助信息但没有安装Docker，可以使用以下命令：

```bash
./deploy.sh --no-check --help
```

对于其他命令，您需要先安装Docker和Docker Compose。安装指南：
- Docker: https://docs.docker.com/get-docker/
- Docker Compose: https://docs.docker.com/compose/install/

### 数据库迁移和种子数据

```bash
# 运行数据库迁移

docker-compose exec backend npm run migrate

# 可选：添加种子数据

docker-compose exec backend npm run seed
```

### 验证部署

1. **检查后端服务是否正常运行**
   ```bash
   curl http://localhost:5000/api
   # 应该返回 {"message":"Harmoniz API is running!"}
   ```

2. **检查数据库连接**
   ```bash
   # 使用 psql 连接到数据库
   docker-compose exec postgres psql -U harmoniz -d harmoniz
   
   # 查看表结构
   \dt
   ```

### 前端部署

#### iOS 部署
1. 使用 Xcode 打开 `client/mobile/ios/Harmoniz.xcworkspace`
2. 配置签名和证书
3. 构建并归档应用
4. 提交到 App Store Connect

#### Android 部署
1. 使用 Android Studio 打开 `client/mobile/android` 目录
2. 配置签名密钥
3. 构建 APK 或 App Bundle
4. 提交到 Google Play Console

### 生产环境部署建议

1. **使用 HTTPS**
   - 在生产环境中，使用 Nginx 或其他反向代理服务器配置 HTTPS
   - 获取并配置 SSL 证书

2. **数据库优化**
   - 为生产环境配置适当的数据库连接池
   - 定期备份数据库

3. **监控和日志**
   - 配置 Prometheus 和 Grafana 监控系统
   - 设置 ELK Stack 收集和分析日志

4. **自动扩展**
   - 在云环境中配置自动扩展组
   - 使用 Kubernetes 进行容器编排

## 常见问题

1. **Docker 容器无法启动**
   - 检查端口是否被占用
   - 检查环境变量配置是否正确
   - 查看容器日志: `docker-compose logs -f`

2. **数据库连接失败**
   - 检查数据库服务是否正常运行
   - 确认数据库凭证是否正确
   - 检查防火墙设置

3. **前端构建失败**
   - 确保安装了所有依赖: `npm install`
   - 清除缓存: `npm start -- --reset-cache`

---

希望这份指南能帮助您顺利测试和部署 Harmoniz 应用！如有任何问题，请随时联系我们。