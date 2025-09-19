# 北冥智学 Supabase 整合指南

## 📋 概述

本指南详细说明如何将Supabase整合到北冥智学项目中，实现数据持久化、用户认证和实时功能。

## 🏗 架构设计

采用**混合架构**（方案A）：
```
Frontend (Vue3 + Supabase Client)
    ↓
FastAPI (业务逻辑 + AI功能)
    ↓ 
Supabase (数据库 + 认证 + 实时)
```

## 🛠 安装和配置

### 1. 依赖安装

**后端依赖：**
```bash
pip install supabase
```

**前端依赖：**
```bash
npm install @supabase/supabase-js
```

### 2. 环境配置

**后端 `.env` 文件：**
```env
# Supabase配置
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
```

**前端 `.env` 文件：**
```env
# Supabase配置
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
```

### 3. 创建Supabase项目

1. 访问 [supabase.com](https://supabase.com)
2. 创建新项目
3. 获取项目URL和API密钥
4. 在SQL编辑器中执行 `supabase_schema.sql` 脚本

## 🗄 数据库结构

### 核心表结构

1. **users** - 用户基础信息
2. **profiles** - 用户详细档案
3. **schools** - 学校信息
4. **classes** - 班级管理
5. **courses** - 课程设计
6. **assignments** - 作业管理
7. **submissions** - 作业提交
8. **learning_progress** - 学习进度
9. **analytics** - 数据分析

### 用户角色系统

- **teacher** - 教师
- **student** - 学生  
- **parent** - 家长
- **admin** - 系统管理员

## 🔐 认证系统

### Supabase Auth配置

1. **启用认证提供者**：
   - Email/Password
   - 手机号验证
   - 第三方登录（微信、QQ等）

2. **配置邮件模板**：
   - 注册确认邮件
   - 密码重置邮件
   - 邮箱变更确认

3. **设置重定向URL**：
   - 开发环境：`http://localhost:5173`
   - 生产环境：`https://your-domain.com`

### RLS (行级安全) 策略

- 用户只能访问自己的数据
- 教师只能管理自己的班级和课程
- 学生只能查看自己参加的班级
- 严格的数据隔离和权限控制

## 💻 后端集成

### 1. Supabase配置模块

```python
# supabase_config.py
from supabase import create_client, Client
import os

class SupabaseConfig:
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.anon_key = os.getenv("SUPABASE_ANON_KEY")
        self.service_key = os.getenv("SUPABASE_SERVICE_KEY")
    
    def get_client(self) -> Client:
        return create_client(self.url, self.anon_key)
    
    def get_admin_client(self) -> Client:
        return create_client(self.url, self.service_key)
```

### 2. FastAPI路由集成

```python
from supabase_config import get_supabase_admin_client

@app.post("/api/classes")
async def create_class(class_data: ClassCreate):
    supabase = get_supabase_admin_client()
    result = supabase.table('classes').insert(class_data.dict()).execute()
    return result.data
```

### 3. 认证中间件

```python
from fastapi import Depends, HTTPException
from supabase import Client

async def get_current_user(supabase: Client = Depends(get_supabase_client)):
    # 验证JWT token
    # 返回当前用户信息
    pass
```

## 🎨 前端集成

### 1. Supabase客户端配置

```typescript
// src/lib/supabase.ts
import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY

export const supabase = createClient(supabaseUrl, supabaseAnonKey)
```

### 2. Vue Composables

```typescript
// src/composables/useAuth.ts
import { ref } from 'vue'
import { supabase } from '@/lib/supabase'

export function useAuth() {
  const user = ref(null)
  const loading = ref(false)
  
  const signIn = async (email: string, password: string) => {
    loading.value = true
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password
    })
    loading.value = false
    if (error) throw error
    user.value = data.user
  }
  
  return { user, loading, signIn }
}
```

### 3. 状态管理 (Pinia)

```typescript
// src/stores/auth.ts
import { defineStore } from 'pinia'
import { supabase } from '@/lib/supabase'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const session = ref(null)
  
  const initialize = async () => {
    const { data } = await supabase.auth.getSession()
    session.value = data.session
    user.value = data.session?.user ?? null
  }
  
  return { user, session, initialize }
})
```

## 📊 实时功能

### 1. 实时订阅

```typescript
// 订阅班级更新
supabase
  .channel('class-changes')
  .on('postgres_changes', {
    event: '*',
    schema: 'public',
    table: 'classes'
  }, (payload) => {
    console.log('班级更新:', payload)
    // 更新UI
  })
  .subscribe()
```

### 2. 学习进度实时同步

```typescript
// 监听学生学习进度变化
supabase
  .channel('learning-progress')
  .on('postgres_changes', {
    event: 'UPDATE',
    schema: 'public',
    table: 'learning_progress',
    filter: `class_id=eq.${classId}`
  }, (payload) => {
    // 实时更新进度显示
    updateProgressDisplay(payload.new)
  })
  .subscribe()
```

## 🔄 数据迁移策略

### 1. 从模拟数据迁移

1. **备份现有模拟数据**
2. **创建迁移脚本**：
   ```python
   # migrate_data.py
   async def migrate_mock_to_supabase():
       # 读取现有模拟数据
       # 转换为Supabase格式
       # 批量插入数据
   ```
3. **验证数据完整性**
4. **切换到生产模式**

### 2. 渐进式迁移

- **阶段1**：用户认证系统
- **阶段2**：核心数据（班级、课程）
- **阶段3**：作业和提交系统
- **阶段4**：分析和实时功能

## 🚀 部署配置

### 1. 环境变量设置

**开发环境：**
```bash
export SUPABASE_URL="https://xxx.supabase.co"
export SUPABASE_ANON_KEY="eyJxxx..."
```

**生产环境：**
- 使用加密的环境变量
- 配置CDN和缓存策略
- 设置监控和日志

### 2. 数据库优化

- 创建必要的索引
- 配置连接池
- 设置备份策略
- 监控性能指标

## 🛡 安全最佳实践

### 1. 行级安全 (RLS)
- 为所有表启用RLS
- 创建细粒度权限策略
- 定期审核权限配置

### 2. API密钥管理
- 使用不同环境的不同密钥
- 定期轮换service role密钥
- 限制客户端密钥权限

### 3. 数据验证
- 客户端和服务端双重验证
- 使用Pydantic模型验证
- 防止SQL注入和XSS攻击

## 📈 性能优化

### 1. 查询优化
```sql
-- 创建复合索引
CREATE INDEX idx_learning_progress_composite 
ON learning_progress(student_id, class_id, subject);

-- 使用部分索引
CREATE INDEX idx_active_assignments 
ON assignments(class_id) WHERE status = 'active';
```

### 2. 缓存策略
- 使用Redis缓存频繁查询的数据
- 实现查询结果缓存
- 配置适当的缓存过期时间

### 3. 连接池配置
```python
# 优化连接池参数
SUPABASE_MAX_CONNECTIONS = 20
SUPABASE_CONNECTION_TIMEOUT = 30
```

## 🔧 开发工具

### 1. Supabase CLI
```bash
# 安装CLI
npm install -g supabase

# 本地开发
supabase start
supabase db reset
```

### 2. 数据库管理
- 使用Supabase Dashboard进行可视化管理
- 使用TablePlus或DBeaver连接数据库
- 配置自动备份和恢复

## 📝 测试策略

### 1. 单元测试
```python
import pytest
from supabase_config import get_supabase_client

def test_create_class():
    client = get_supabase_client()
    # 测试班级创建逻辑
```

### 2. 集成测试
```typescript
// 测试前端Supabase集成
describe('Supabase Integration', () => {
  it('should authenticate user', async () => {
    // 测试用户认证流程
  })
})
```

## 🎯 下一步行动计划

### 立即行动
1. ✅ 创建Supabase项目
2. ✅ 执行数据库schema脚本
3. ✅ 配置环境变量
4. 🔄 实现用户认证系统

### 短期目标 (1周内)
- 完成核心数据表集成
- 实现基础CRUD操作
- 配置RLS安全策略
- 迁移现有模拟数据

### 中期目标 (2-4周)
- 实现实时功能
- 优化查询性能
- 完善权限系统
- 添加数据分析功能

### 长期目标 (1-3个月)
- 完整的生产环境部署
- 高可用性配置
- 监控和日志系统
- 自动化备份策略

## 📞 支持和资源

- **Supabase官方文档**: https://supabase.com/docs
- **Supabase Discord社区**: https://discord.supabase.com
- **项目仓库**: https://github.com/your-repo/BMI

---

> 🎉 **恭喜！** 现在你有了完整的Supabase整合方案。按照这个指南一步步实施，就能成功将北冥智学从演示版本升级为具备真正数据持久化的生产级应用。