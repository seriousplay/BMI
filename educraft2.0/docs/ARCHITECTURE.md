# EduCraft AI 2.0 - 技术架构设计

**版本**: 1.0.0  
**日期**: 2026-03-23  
**状态**: 设计阶段  

---

## 1. 架构总览

### 1.1 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         客户端层                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Web App    │  │  Mobile PWA  │  │  Desktop App │          │
│  │  (Next.js)   │  │   (PWA)      │  │  (Electron)  │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼─────────────────┼─────────────────┼──────────────────┘
          │                 │                 │
          └─────────────────┼─────────────────┘
                            │ HTTPS/WSS
┌───────────────────────────┼─────────────────────────────────────┐
│                      API Gateway                                │
│                    (Next.js Edge)                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   路由层    │  │  认证中间件  │  │  限流/缓存  │             │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘             │
└─────────┼────────────────┼────────────────┼─────────────────────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
┌──────────────────────────┼──────────────────────────────────────┐
│                     服务层                                      │
│                                                                 │
│  ┌───────────────────────┐  ┌───────────────────────┐          │
│  │     业务服务          │  │      AI服务           │          │
│  │  ┌─────────────────┐  │  │  ┌─────────────────┐  │          │
│  │  │   课程服务      │  │  │  │   LLM服务       │  │          │
│  │  │  - 课程CRUD     │  │  │  │  - Deepseek     │  │          │
│  │  │  - 版本控制     │  │  │  │  - 备用模型     │  │          │
│  │  │  - 协作编辑     │  │  │  └─────────────────┘  │          │
│  │  └─────────────────┘  │  │                       │          │
│  │  ┌─────────────────┐  │  │  ┌─────────────────┐  │          │
│  │  │   用户服务      │  │  │  │   Skill引擎     │  │          │
│  │  │  - 认证授权     │  │  │  │  - 技能注册     │  │          │
│  │  │  - 用户管理     │  │  │  │  - 技能执行     │  │          │
│  │  └─────────────────┘  │  │  │  - Prompt管理   │  │          │
│  │  ┌─────────────────┐  │  │  └─────────────────┘  │          │
│  │  │   社区服务      │  │  │                       │          │
│  │  │  - 发布发现     │  │  │  ┌─────────────────┐  │          │
│  │  │  - Fork机制     │  │  │  │   对话管理      │  │          │
│  │  │  - 互动功能     │  │  │  │  - 上下文保持   │  │          │
│  │  └─────────────────┘  │  │  │  - 会话管理     │  │          │
│  │                       │  │  └─────────────────┘  │          │
│  │  ┌─────────────────┐  │  └───────────────────────┘          │
│  │  │   文件服务      │  │                                     │
│  │  │  - 上传下载     │  │                                     │
│  │  │  - 预览处理     │  │                                     │
│  │  │  - 版本存储     │  │                                     │
│  │  └─────────────────┘  │                                     │
│  └───────────────────────┘                                     │
└─────────────────────────────────────────────────────────────────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
┌──────────────────────────┼──────────────────────────────────────┐
│                      数据层                                     │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  PostgreSQL  │  │    Redis     │  │ Elasticsearch│          │
│  │   (主数据)   │  │   (缓存)     │  │   (搜索)     │          │
│  │              │  │              │  │              │          │
│  │  - 用户      │  │  - 会话缓存  │  │  - 课程搜索  │          │
│  │  - 课程      │  │  - 热点数据  │  │  - 全文检索  │          │
│  │  - 对话      │  │  - 限流计数  │  │  - 推荐算法  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐                            │
│  │  对象存储    │  │  向量数据库  │                            │
│  │   (OSS/S3)   │  │  (Pinecone)  │                            │
│  │              │  │              │                            │
│  │  - 文件存储  │  │  - 语义搜索  │                            │
│  │  - 静态资源  │  │  - 相似推荐  │                            │
│  └──────────────┘  └──────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. 技术栈选型

### 2.1 前端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Next.js | 14.x | 全栈框架 |
| React | 18.x | UI框架 |
| TypeScript | 5.x | 类型安全 |
| Tailwind CSS | 3.x | 样式系统 |
| shadcn/ui | latest | 组件库 |
| Zustand | 4.x | 状态管理 |
| React Query | 5.x | 数据获取 |
| Socket.io-client | 4.x | 实时通信 |

### 2.2 后端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Next.js API | 14.x | API服务 |
| Prisma | 5.x | ORM |
| PostgreSQL | 15.x | 主数据库 |
| Redis | 7.x | 缓存 |
| tRPC | 11.x | 类型安全API |
| Zod | 3.x | 数据验证 |
| JWT | latest | 认证 |

### 2.3 AI技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Deepseek API | v1 | 主LLM |
| OpenAI API | v1 | 备用模型 |
| LangChain | 0.1.x | LLM编排 |
| Vector DB | - | 语义存储 |

### 2.4 基础设施

| 技术 | 用途 |
|------|------|
| Vercel | 前端部署 |
| Railway/Render | 后端部署 |
| Supabase | PostgreSQL托管 |
| Upstash | Redis托管 |
| Cloudflare R2 | 对象存储 |
| Sentry | 错误监控 |

---

## 3. 核心服务设计

### 3.1 对话服务

```typescript
// 对话服务接口
interface ConversationService {
  // 创建对话
  create(userId: string, context?: ConversationContext): Promise<Conversation>;
  
  // 发送消息
  sendMessage(
    conversationId: string,
    message: string,
    options?: MessageOptions
  ): Promise<AIResponse>;
  
  // 流式响应
  sendMessageStream(
    conversationId: string,
    message: string,
    onChunk: (chunk: string) => void
  ): Promise<void>;
  
  // 获取历史
  getHistory(conversationId: string): Promise<Message[]>;
  
  // 上下文管理
  updateContext(
    conversationId: string,
    context: Partial<ConversationContext>
  ): Promise<void>;
}

// 对话上下文
interface ConversationContext {
  courseId?: string;           // 关联课程
  subject?: string;            // 学科
  grade?: string;              // 年级
  topic?: string;              // 主题
  objectives?: string[];       // 教学目标
  currentPhase?: string;       // 当前阶段
  userPreferences?: UserPrefs; // 用户偏好
}
```

### 3.2 课程服务

```typescript
// 课程服务接口
interface CourseService {
  // CRUD
  create(data: CreateCourseDTO): Promise<Course>;
  get(id: string): Promise<Course>;
  update(id: string, data: UpdateCourseDTO): Promise<Course>;
  delete(id: string): Promise<void>;
  
  // 版本管理
  createVersion(id: string, message: string): Promise<Version>;
  rollback(id: string, versionId: string): Promise<Course>;
  getVersions(id: string): Promise<Version[]>;
  compareVersions(v1: string, v2: string): Promise<Diff>;
  
  // AI生成
  generateOutline(params: OutlineParams): Promise<Outline>;
  generateContent(params: ContentParams): Promise<Content>;
  refine(id: string, instruction: string): Promise<Course>;
  
  // 协作
  addCollaborator(id: string, userId: string): Promise<void>;
  removeCollaborator(id: string, userId: string): Promise<void>;
}
```

### 3.3 AI服务

```typescript
// AI服务接口
interface AIService {
  // 文本生成
  generateText(
    prompt: string,
    options?: GenerationOptions
  ): Promise<string>;
  
  // 流式生成
  generateTextStream(
    prompt: string,
    onChunk: (chunk: string) => void,
    options?: GenerationOptions
  ): Promise<void>;
  
  // 结构化生成
  generateStructured<T>(
    prompt: string,
    schema: ZodSchema<T>,
    options?: GenerationOptions
  ): Promise<T>;
  
  // Skill执行
  executeSkill(
    skillCode: string,
    inputs: Record<string, any>
  ): Promise<SkillResult>;
}

// 生成选项
interface GenerationOptions {
  model?: string;
  temperature?: number;
  maxTokens?: number;
  systemPrompt?: string;
  context?: Message[];
}
```

---

## 4. 数据模型

### 4.1 核心实体关系

```
User (1) ───────< (N) Course
  │                  │
  │                  ├── (N) Version
  │                  ├── (N) Collaborator
  │                  └── (N) File
  │
  ├── (N) Conversation
  │         └── (N) Message
  │
  ├── (N) Skill (created)
  │
  └── (N) Follow

Course (N) >──────< (N) Tag
Course (N) >──────< (N) User (favorite)
Course (N) >──────< (N) User (like)
Course (N) >──────< (N) Comment
```

### 4.2 核心表结构

```prisma
// schema.prisma

model User {
  id          String   @id @default(cuid())
  email       String   @unique
  name        String
  avatar      String?
  role        Role     @default(TEACHER)
  
  // 教育信息
  school      String?
  subject     String?
  grade       String?
  
  // 关联
  courses     Course[]
  conversations Conversation[]
  skills      Skill[]
  
  // 社交
  followers   Follow[] @relation("followers")
  following   Follow[] @relation("following")
  
  // 元数据
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}

model Course {
  id          String   @id @default(cuid())
  title       String
  description String?  @db.Text
  subject     String
  grade       String
  duration    Int      // 分钟
  
  // 内容
  readme      String?  @db.Text
  content     Json?    // 课程结构化内容
  
  // 可见性
  visibility  Visibility @default(PRIVATE)
  
  // 统计
  views       Int      @default(0)
  likes       Int      @default(0)
  forks       Int      @default(0)
  
  // 关联
  authorId    String
  author      User     @relation(fields: [authorId], references: [id])
  
  versions    Version[]
  files       File[]
  
  // Fork关系
  forkedFromId String?
  forkedFrom   Course?  @relation("Forks", fields: [forkedFromId], references: [id])
  forks        Course[] @relation("Forks")
  
  // 标签
  tags        Tag[]
  
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
  
  @@index([authorId])
  @@index([subject, grade])
  @@index([visibility, likes])
}

model Version {
  id          String   @id @default(cuid())
  courseId    String
  course      Course   @relation(fields: [courseId], references: [id])
  
  version     String
  message     String
  content     Json     // 完整内容快照
  
  createdAt   DateTime @default(now())
  
  @@index([courseId])
}

model File {
  id          String   @id @default(cuid())
  courseId    String
  course      Course   @relation(fields: [courseId], references: [id])
  
  name        String
  path        String
  type        String
  size        Int
  url         String
  
  createdAt   DateTime @default(now())
  
  @@index([courseId])
}

model Conversation {
  id          String   @id @default(cuid())
  userId      String
  user        User     @relation(fields: [userId], references: [id])
  
  courseId    String?
  
  title       String?
  context     Json     // 对话上下文
  
  messages    Message[]
  
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
  
  @@index([userId])
}

model Message {
  id              String   @id @default(cuid())
  conversationId  String
  conversation    Conversation @relation(fields: [conversationId], references: [id])
  
  role            MessageRole
  content         String   @db.Text
  metadata        Json?    // 技能调用、token数等
  
  createdAt       DateTime @default(now())
  
  @@index([conversationId])
}

model Skill {
  id          String   @id @default(cuid())
  code        String   @unique
  name        String
  description String
  category    SkillCategory
  
  // 配置
  inputSchema     Json
  outputSchema    Json
  promptTemplate  Json
  execution       Json
  
  // 元数据
  authorId    String?
  author      User?    @relation(fields: [authorId], references: [id])
  isOfficial  Boolean  @default(false)
  downloads   Int      @default(0)
  rating      Float    @default(0)
  
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}

enum Role {
  TEACHER
  ADMIN
}

enum Visibility {
  PRIVATE
  PUBLIC
  UNLISTED
}

enum MessageRole {
  USER
  ASSISTANT
  SYSTEM
}

enum SkillCategory {
  GENERATION
  INTERACTION
  ASSESSMENT
  SUPPORT
}
```

---

## 5. API设计

### 5.1 REST API规范

```yaml
# API规范

# 对话API
/conversations:
  GET:    获取对话列表
  POST:   创建对话
  
/conversations/{id}:
  GET:    获取对话详情
  DELETE: 删除对话
  
/conversations/{id}/messages:
  GET:    获取消息历史
  POST:   发送消息（流式）

# 课程API
/courses:
  GET:    获取课程列表
  POST:   创建课程
  
/courses/{id}:
  GET:    获取课程详情
  PUT:    更新课程
  DELETE: 删除课程
  
/courses/{id}/versions:
  GET:    获取版本列表
  POST:   创建版本
  
/courses/{id}/files:
  GET:    获取文件列表
  POST:   上传文件

# AI生成API
/ai/generate/outline:
  POST:   生成大纲
  
/ai/generate/content:
  POST:   生成内容
  
/ai/skills/{code}/execute:
  POST:   执行技能

# 社区API
/community/courses:
  GET:    发现课程
  
/community/courses/{id}/fork:
  POST:   Fork课程
  
/community/courses/{id}/like:
  POST:   点赞
  DELETE: 取消点赞
```

### 5.2 WebSocket事件

```typescript
// 实时事件
interface WebSocketEvents {
  // 对话
  'conversation:message': (data: { conversationId: string; message: Message }) => void;
  'conversation:typing': (data: { conversationId: string; isTyping: boolean }) => void;
  
  // 协作
  'course:collaborator-joined': (data: { courseId: string; user: User }) => void;
  'course:content-changed': (data: { courseId: string; changes: Change[] }) => void;
  
  // 通知
  'notification:new': (data: Notification) => void;
}
```

---

## 6. 安全设计

### 6.1 认证授权

```
认证方式: JWT + Refresh Token
Token过期: Access Token 15分钟, Refresh Token 7天
密码策略: bcrypt加密, 最小8位
MFA支持: 可选TOTP
```

### 6.2 数据安全

```
传输加密: HTTPS/TLS 1.3
存储加密: 敏感字段AES-256加密
备份策略: 每日自动备份, 保留30天
访问控制: RBAC权限模型
```

### 6.3 AI安全

```
内容过滤: 输入/输出敏感内容检测
Rate Limit: 每用户每分钟20次请求
成本监控: 异常用量自动告警
Prompt安全: 防止Prompt注入攻击
```

---

## 7. 性能优化

### 7.1 前端优化

```
代码分割: 路由级别懒加载
预加载: 关键资源预加载
缓存策略: SWR + 本地存储
图片优化: WebP格式 + 懒加载
```

### 7.2 后端优化

```
数据库: 索引优化 + 查询优化 + 连接池
缓存: Redis缓存热点数据
CDN: 静态资源CDN加速
压缩: Gzip/Brotli压缩响应
```

### 7.3 AI优化

```
流式输出: 减少首字节时间
上下文压缩: 智能裁剪历史消息
模型缓存: 相似请求结果缓存
降级策略: 主模型故障自动切换备用
```

---

## 8. 监控与日志

### 8.1 监控指标

```
业务指标: DAU/MAU, 课程生成数, 用户满意度
技术指标: API响应时间, 错误率, 可用性
AI指标: Token消耗, 生成成功率, 质量评分
成本指标: AI调用成本, 存储成本, 带宽成本
```

### 8.2 日志规范

```
日志级别: ERROR/WARN/INFO/DEBUG
日志格式: JSON结构化日志
日志收集: 集中化日志收集
日志保留: 30天
```

---

## 9. 部署架构

### 9.1 环境划分

```
Development: 开发环境, 本地/云端
Staging:     预发布环境, 生产数据镜像
Production:  生产环境, 高可用部署
```

### 9.2 CI/CD流程

```
代码提交 → 自动化测试 → 构建镜像 → 部署Staging → 验收测试 → 部署Production
    ↑                                                              ↓
  代码审查 ←──────────────────────────────────────────────────── 监控告警
```

---

## 10. 技术决策记录

### ADR-001: 选择Next.js作为全栈框架

**状态**: 已接受  
**日期**: 2026-03-23

**背景**: 需要统一的前后端技术栈，减少开发复杂度

**决策**: 使用Next.js 14作为全栈框架

**理由**:
- 前后端统一，代码共享
- 优秀的开发体验
- 部署简单，支持边缘计算
- 生态成熟

**替代方案**: 分离的React+Node.js（ rejected: 复杂度高）

---

**文档状态**: 初稿完成  
**下一步**: 团队评审后定稿

---

*技术架构设计: 2026-03-23*  
*架构师: 小智*  
*状态: 设计阶段，待评审*
