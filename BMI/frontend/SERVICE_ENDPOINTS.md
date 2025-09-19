# 前端服务端点配置

## 🎯 API端点映射

### 当前运行的服务

| 服务 | 端口 | 状态 | 用途 |
|------|------|------|------|
| 🎨 前端主应用 | 5175 | ✅ | Vue.js用户界面 |
| 🤖 AI代理服务 | 8002 | ✅ | LLM API代理 |
| 📚 核心后端 | 8001 | ✅ | 业务逻辑API |
| 🔐 注册服务 | 8003 | ✅ | 用户认证 |
| 🔐 Supabase认证 | 8004 | ✅ | 数据库认证 |

### 前端调用配置

```javascript
// AI服务配置 (src/services/aiService.ts)
const AI_PROXY_URL = 'http://localhost:8002'    // AI代理服务
const AI_CORE_URL = 'http://localhost:8001'     // 核心AI服务

// 认证服务配置 (.env)
VITE_API_BASE_URL=http://localhost:8003         // 用户管理API

// Supabase配置 (.env)
VITE_SUPABASE_URL=https://cedbpohshlpcvkuuikwt.supabase.co
```

### API端点详情

#### 🤖 AI功能端点
```bash
# AI对话和教学助手
POST http://localhost:8002/chat                 # AI聊天接口
GET  http://localhost:8002/health               # 健康检查

# AI教学场景 (通过代理调用)
POST /api/ai/lesson-planning                    # 课程规划
POST /api/ai/student-diagnosis                  # 学生诊断  
POST /api/ai/differentiation                    # 差异化教学
POST /api/ai/assessment-design                  # 评估设计
```

#### 📚 核心业务端点
```bash
# 学习进度和推荐
GET  http://localhost:8001/health               # 健康检查
GET  http://localhost:8001/api/progress         # 学习进度
GET  http://localhost:8001/api/recommendations  # 智能推荐
POST http://localhost:8001/api/analysis         # 学习分析
```

#### 🔐 认证端点
```bash
# 用户管理
POST http://localhost:8003/register             # 用户注册
POST http://localhost:8003/login                # 用户登录
GET  http://localhost:8003/users                # 用户列表
GET  http://localhost:8003/health               # 健康检查

# Supabase认证
POST http://localhost:8004/auth/login           # Supabase登录
GET  http://localhost:8004/health               # 健康检查
```

## 🔧 开发使用说明

### 启动所有服务
```bash
# 1. 启动AI代理服务
python3 ai-proxy-server.py

# 2. 启动核心后端服务  
python3 demo_server.py

# 3. 启动注册服务
python3 demo_registration.py

# 4. 启动前端开发服务器
cd frontend && npm run dev
```

### 测试服务连通性
```bash
# 测试AI服务
curl http://localhost:8002/health

# 测试核心服务
curl http://localhost:8001/health

# 测试认证服务
curl http://localhost:8003/health

# 测试前端服务
open http://localhost:5175
```