# 北冥智学 - 完整服务配置与端点映射

> Bei Ming Intelligence - Complete Services Configuration & Endpoint Mapping

## 🌐 服务架构总览

北冥智学平台采用微服务架构，包含前端界面、AI智能服务、后端API、认证服务等多个组件。

### 📊 服务状态仪表板

| 服务类型 | 端口 | 状态 | 服务名称 | 主要功能 |
|---------|------|------|---------|---------|
| 🎨 Frontend | 5175 | ✅ | 主前端应用 | Vue.js用户界面 |
| 🎨 Frontend | 5173 | ✅ | 备用前端 | 开发环境备份 |
| 🎨 Frontend | 5174 | ✅ | 测试前端 | 功能测试环境 |
| 🤖 AI Core | 8002 | ✅ | AI API代理服务 | LLM调用代理 |
| 📚 Backend | 8001 | ✅ | 北冥智学演示服务器 | 核心后端服务 |
| 🔐 Auth | 8003 | ✅ | 用户注册服务 | 用户管理API |
| 🔐 Auth | 8004 | ✅ | Supabase认证服务 | 数据库认证 |
| 🔐 Auth | 8006 | ⚠️ | Supabase适配服务 | 认证适配层 |
| 🔐 Auth | 8009 | ⚠️ | Supabase兼容服务 | 兼容性认证 |
| 📊 Analytics | 8005 | ❌ | 分析服务 | 数据分析 |
| 📊 Analytics | 8007 | ❌ | 报告服务 | 学习报告 |
| 🛠️ Utils | 8010 | ❌ | 工具服务 | 辅助功能 |
| 🎤 Voice | 8011 | ✅ | STT语音识别服务 | Speech-to-Text |
| 🔊 Voice | 8012 | ✅ | TTS语音合成服务 | Text-to-Speech |

## 🎯 核心服务详解

### 1. 前端服务 (Frontend Services)

#### 🌟 主前端应用 - Port 5175
- **URL**: `http://localhost:5175`
- **框架**: Vue.js 3 + TypeScript + Element Plus
- **功能**: 
  - 学生仪表板
  - 教师工作台
  - 家长监控台
  - AI教学助手界面
- **状态**: ✅ 正常运行
- **配置文件**: `frontend/.env`

#### 🔧 开发环境 - Port 5173/5174
- **用途**: 开发调试、功能测试
- **状态**: ✅ 备用环境

### 2. AI智能服务 (AI Services)

#### 🤖 AI API代理服务 - Port 8002
- **URL**: `http://localhost:8002`
- **健康检查**: `/health`
- **核心端点**:
  ```bash
  POST /chat           # AI对话接口
  GET  /health         # 服务健康检查
  POST /test/{provider} # 提供商测试
  ```
- **支持的AI提供商**:
  - 🇨🇳 阿里通义千问 (qianwen)
  - 🧠 DeepSeek (deepseek)
  - 🤖 OpenAI GPT-4 (gpt-4)
  - 🎭 Anthropic Claude-3 (claude-3)
- **功能特性**:
  - CORS跨域支持
  - 自动提供商切换
  - 错误重试机制
  - 完整日志记录
- **状态**: ✅ 核心服务，完全正常

### 3. 后端核心服务 (Backend Core Services)

#### 📚 北冥智学演示服务器 - Port 8001
- **URL**: `http://localhost:8001`
- **健康检查**: `/health`
- **服务描述**: "北冥智学演示服务器"
- **核心功能**:
  - AI对话演示
  - 智能推荐系统
  - 用户管理演示
  - 教师功能演示
  - 学习进度追踪
- **API端点**:
  ```bash
  GET  /health                    # 健康检查
  POST /api/ai/chat              # AI对话
  GET  /api/recommendations      # 智能推荐
  GET  /api/progress            # 学习进度
  POST /api/analysis            # 学习分析
  ```
- **状态**: ✅ 核心服务，功能完整

### 4. 认证服务集群 (Authentication Services)

#### 🔐 用户注册服务 - Port 8003
- **URL**: `http://localhost:8003`
- **服务描述**: "BMI Registration Demo"
- **已注册用户**: 2个
- **API端点**:
  ```bash
  POST /register              # 用户注册
  POST /login                 # 用户登录
  GET  /users                 # 用户列表
  GET  /health                # 健康检查
  ```
- **状态**: ✅ 正常运行

#### 🔐 Supabase认证服务 - Port 8004
- **URL**: `http://localhost:8004`
- **服务描述**: "BMI Supabase Auth Service"
- **Supabase状态**: 已连接
- **功能**: 数据库认证集成
- **状态**: ✅ 正常运行

#### ⚠️ Supabase适配服务 - Port 8006
- **URL**: `http://localhost:8006`
- **服务描述**: "BMI Supabase Auth Service - Adapted"
- **问题**: JWT过期错误
- **状态**: ⚠️ 需要token更新

#### ⚠️ Supabase兼容服务 - Port 8009
- **URL**: `http://localhost:8009`
- **服务描述**: "Supabase Compatible Auth Service"
- **问题**: JWT过期错误
- **状态**: ⚠️ 需要配置修复

### 5. 数据分析服务 (Analytics Services)

#### 📊 分析服务 - Port 8005/8007/8010
- **状态**: ❌ 当前未启动
- **计划功能**:
  - 学习数据分析
  - 成绩报告生成
  - 行为模式识别
  - 个性化建议

## 🔧 API端点完整映射

### 前端到后端映射关系

```javascript
// 前端配置 (frontend/.env)
VITE_API_BASE_URL=http://localhost:8003        # 用户认证API
VITE_SUPABASE_URL=https://cedbpohshlpcvkuuikwt.supabase.co

// AI服务配置 (aiService.ts)
const proxyUrl = 'http://localhost:8002'       # AI代理服务
const baseUrl = 'http://localhost:8001/api/ai' # 核心AI服务
```

### 完整API路由表

#### 🤖 AI功能路由
```bash
# AI对话和智能功能
POST   /api/ai/chat                    # AI对话接口
POST   /api/ai/lesson-planning         # 课程规划
POST   /api/ai/student-diagnosis       # 学生诊断
POST   /api/ai/differentiation         # 差异化教学
POST   /api/ai/assessment-design       # 评估设计
POST   /api/ai/curriculum-integration  # 课程整合
POST   /api/ai/parent-communication    # 家长沟通

# 智能推荐
GET    /api/recommendations            # 获取推荐
POST   /api/recommendations/feedback   # 推荐反馈
```

#### 📚 学习功能路由
```bash
# 学习进度
GET    /api/progress                   # 获取学习进度
POST   /api/progress/update            # 更新进度
GET    /api/progress/analytics         # 进度分析

# 课程管理
GET    /api/courses                    # 课程列表
POST   /api/courses                    # 创建课程
GET    /api/courses/{id}               # 课程详情
PUT    /api/courses/{id}               # 更新课程

# 作业管理
GET    /api/assignments                # 作业列表
POST   /api/assignments               # 创建作业
GET    /api/assignments/{id}          # 作业详情
```

#### 🔐 认证功能路由
```bash
# 用户认证
POST   /register                      # 用户注册
POST   /login                         # 用户登录
POST   /logout                        # 用户登出
GET    /profile                       # 用户资料

# Supabase集成
POST   /auth/supabase/login           # Supabase登录
POST   /auth/supabase/register        # Supabase注册
GET    /auth/supabase/profile         # Supabase资料
```

## 🛠️ 开发和部署配置

### 环境变量配置

#### 前端环境变量 (frontend/.env)
```bash
# 基础配置
VITE_APP_NAME=北冥智学
VITE_APP_VERSION=1.0.0
VITE_APP_DESCRIPTION=AI驱动的K12个性化学习平台

# API配置
VITE_API_BASE_URL=http://localhost:8003
VITE_API_TIMEOUT=10000

# Supabase配置
VITE_SUPABASE_URL=https://cedbpohshlpcvkuuikwt.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# AI LLM配置
VITE_DEFAULT_LLM_PROVIDER=qianwen
VITE_AI_TEMPERATURE=0.7
VITE_AI_MAX_TOKENS=2048

# LLM API密钥
VITE_ALIYUN_API_KEY=sk-f10b8c11c8dc4b57a1942285944608ee
VITE_DASHSCOPE_API_KEY=sk-f10b8c11c8dc4b57a1942285944608ee
VITE_DEEPSEEK_API_KEY=sk-db384454793f4282be3ebd0201f89a30
```

### 服务启动命令

#### 前端服务
```bash
cd frontend
npm run dev                    # 启动开发服务器 (端口5175)
```

#### 后端服务
```bash
# AI代理服务
python3 ai-proxy-server.py    # 启动AI代理 (端口8002)

# 核心后端服务
python3 demo_server.py        # 启动演示服务器 (端口8001)

# 认证服务
python3 demo_registration.py  # 启动注册服务 (端口8003)
python3 supabase_auth_server.py # 启动Supabase认证 (端口8004)
```

## 📊 性能监控和健康检查

### 健康检查端点
```bash
# 检查所有服务状态
curl http://localhost:8001/health  # 核心服务
curl http://localhost:8002/health  # AI代理
curl http://localhost:8003/health  # 注册服务
curl http://localhost:8004/health  # Supabase认证
```

### 服务监控脚本
```bash
#!/bin/bash
# 服务健康检查脚本
services=(
  "8001:核心服务"
  "8002:AI代理"
  "8003:注册服务"
  "8004:Supabase认证"
  "5175:前端界面"
)

for service in "${services[@]}"; do
  port="${service%%:*}"
  name="${service##*:}"
  if curl -s http://localhost:$port/health > /dev/null; then
    echo "✅ $name (端口$port) - 正常"
  else
    echo "❌ $name (端口$port) - 异常"
  fi
done
```

## 🚀 快速启动指南

### 1. 完整系统启动
```bash
# 1. 启动后端服务
python3 ai-proxy-server.py &     # AI代理服务
python3 demo_server.py &         # 核心服务
python3 demo_registration.py &   # 注册服务

# 2. 启动前端服务
cd frontend && npm run dev

# 3. 验证服务
open http://localhost:5175        # 打开前端界面
```

### 2. 开发环境配置
```bash
# 安装前端依赖
cd frontend
npm install

# 安装后端依赖
pip install fastapi uvicorn requests python-multipart
```

## 📝 更新日志

### 2025-09-18 当前状态
- ✅ AI代理服务完全正常，支持千问、DeepSeek等多个LLM
- ✅ 前端界面运行正常，支持完整的AI教学助手功能
- ✅ 核心后端服务提供完整的学习进度和推荐功能
- ✅ 基础认证服务正常运行
- ⚠️ 部分Supabase认证服务需要token更新
- 📋 分析服务等待后续开发

### 待办事项
- [ ] 修复Supabase JWT过期问题
- [ ] 启动数据分析服务(8005/8007/8010)
- [ ] 完善API文档和测试
- [ ] 添加服务监控和日志
- [ ] 优化服务器性能和安全性

---

*本文档实时更新，反映北冥智学平台最新的服务配置状态*