# 北冥智学数据库设计文档

## 🎯 设计概览

北冥智学数据库采用关系型设计，基于PostgreSQL 14+，支持JSONB字段存储灵活数据结构，为AI驱动的个性化学习平台提供强大的数据支撑。

### 核心设计原则
1. **数据一致性**: 严格的外键约束和ACID事务保证
2. **性能优化**: 合理的索引设计和查询优化
3. **扩展性**: 支持水平分片和读写分离
4. **灵活性**: JSONB字段支持动态数据结构
5. **安全性**: 数据加密和访问控制

## 📊 数据库架构

### 表分类

```
北冥智学数据库
├── 用户系统 (User System)
│   ├── users - 用户基础信息
│   ├── user_profiles - 用户详细档案
│   └── user_sessions - 用户会话管理
├── 课程系统 (Course System)
│   ├── courses - 课程信息
│   ├── lessons - 课时信息
│   ├── content_items - 内容项
│   └── knowledge_points - 知识点
├── 学习系统 (Learning System)
│   ├── learning_sessions - 学习会话
│   ├── progress_records - 进度记录
│   ├── assessments - 评估测试
│   └── learning_goals - 学习目标
└── AI系统 (AI System)
    ├── ai_sessions - AI对话会话
    ├── ai_messages - AI消息
    ├── ai_personalities - AI人格配置
    └── ai_model_configs - AI模型配置
```

## 📋 详细表结构

### 1. 用户系统 (User System)

#### users - 用户基础信息表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | UUID | PK | 用户唯一标识 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱地址 |
| phone | VARCHAR(20) | UNIQUE | 手机号码 |
| hashed_password | VARCHAR(255) | NOT NULL | 加密密码 |
| full_name | VARCHAR(100) | NOT NULL | 真实姓名 |
| nickname | VARCHAR(50) | - | 昵称 |
| avatar_url | VARCHAR(500) | - | 头像URL |
| gender | VARCHAR(10) | - | 性别 |
| birth_date | VARCHAR(10) | - | 出生日期 |
| role | UserRole | NOT NULL | 用户角色 |
| status | UserStatus | NOT NULL | 用户状态 |
| grade_level | GradeLevel | - | 年级水平 |
| school_name | VARCHAR(200) | - | 学校名称 |
| preferences | JSONB | - | 用户偏好设置 |
| learning_profile | JSONB | - | 学习档案 |
| is_email_verified | BOOLEAN | NOT NULL | 邮箱验证状态 |
| is_phone_verified | BOOLEAN | NOT NULL | 手机验证状态 |
| last_login_at | TIMESTAMP | - | 最后登录时间 |
| login_count | INTEGER | NOT NULL | 登录次数 |

**枚举定义:**
```sql
-- 用户角色
CREATE TYPE UserRole AS ENUM (
    'student',      -- 学生
    'teacher',      -- 教师
    'parent',       -- 家长
    'admin',        -- 管理员
    'super_admin'   -- 超级管理员
);

-- 用户状态
CREATE TYPE UserStatus AS ENUM (
    'active',       -- 活跃
    'inactive',     -- 非活跃
    'suspended',    -- 暂停
    'banned'        -- 封禁
);

-- 年级水平
CREATE TYPE GradeLevel AS ENUM (
    'grade_1', 'grade_2', 'grade_3', 'grade_4', 'grade_5', 'grade_6',
    'grade_7', 'grade_8', 'grade_9', 'grade_10', 'grade_11', 'grade_12'
);
```

**索引设计:**
```sql
-- 主要查询索引
CREATE INDEX idx_user_role_status ON users (role, status);
CREATE INDEX idx_user_grade_school ON users (grade_level, school_name);
CREATE INDEX idx_user_created_at ON users (created_at);

-- 唯一约束索引
CREATE UNIQUE INDEX idx_user_username ON users (username);
CREATE UNIQUE INDEX idx_user_email ON users (email);
CREATE UNIQUE INDEX idx_user_phone ON users (phone) WHERE phone IS NOT NULL;
```

### 2. 课程系统 (Course System)

#### courses - 课程信息表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | UUID | PK | 课程唯一标识 |
| title | VARCHAR(200) | NOT NULL | 课程标题 |
| subtitle | VARCHAR(500) | - | 课程副标题 |
| description | TEXT | - | 课程描述 |
| cover_image_url | VARCHAR(500) | - | 封面图片URL |
| subject | Subject | NOT NULL | 学科 |
| grade_level | GradeLevel | NOT NULL | 适用年级 |
| difficulty_level | DifficultyLevel | NOT NULL | 难度等级 |
| status | CourseStatus | NOT NULL | 课程状态 |
| duration_minutes | INTEGER | - | 预计学习时长 |
| lesson_count | INTEGER | NOT NULL | 课时数量 |
| tags | TEXT[] | - | 标签 |
| keywords | TEXT[] | - | 关键词 |
| learning_objectives | JSONB | - | 学习目标 |
| prerequisites | JSONB | - | 前置要求 |
| content_structure | JSONB | - | 内容结构 |
| average_rating | FLOAT | NOT NULL | 平均评分 |
| rating_count | INTEGER | NOT NULL | 评分数量 |
| enrollment_count | INTEGER | NOT NULL | 注册学习人数 |
| completion_rate | FLOAT | NOT NULL | 完成率 |
| creator_id | UUID | FK(users.id) | 创建者ID |

### 3. AI系统 (AI System)

#### ai_model_configs - AI模型配置表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | UUID | PK | 配置唯一标识 |
| provider | AIProvider | NOT NULL | AI提供商 |
| model_name | VARCHAR(100) | NOT NULL | 模型名称 |
| model_version | VARCHAR(50) | - | 模型版本 |
| api_endpoint | VARCHAR(500) | NOT NULL | API端点 |
| api_key_name | VARCHAR(100) | NOT NULL | API密钥名称 |
| default_temperature | FLOAT | NOT NULL | 默认温度参数 |
| default_max_tokens | INTEGER | NOT NULL | 默认最大token数 |
| capabilities | JSONB | - | 模型能力 |
| supported_languages | TEXT[] | - | 支持语言 |
| is_enabled | BOOLEAN | NOT NULL | 是否启用 |
| priority | INTEGER | NOT NULL | 优先级 |
| cost_per_1k_tokens | FLOAT | - | 每1K token成本 |
| rate_limit_rpm | INTEGER | - | 每分钟请求限制 |
| rate_limit_tpm | INTEGER | - | 每分钟token限制 |
| usage_count | INTEGER | NOT NULL | 使用次数 |
| success_rate | FLOAT | NOT NULL | 成功率 |

**AI提供商枚举:**
```sql
CREATE TYPE AIProvider AS ENUM (
    'qwen',         -- 通义千问 (阿里云) - 优先级最高
    'deepseek',     -- DeepSeek
    'zhipu',        -- 智谱AI
    'baidu',        -- 百度文心一言
    'openai',       -- OpenAI GPT (备用)
    'anthropic',    -- Anthropic Claude (备用)
    'moonshot'      -- 月之暗面
);
```

## 🔧 数据库优化策略

### 1. 索引优化

**复合索引设计:**
```sql
-- 用户查询优化
CREATE INDEX idx_user_role_status_grade ON users (role, status, grade_level);

-- 课程搜索优化  
CREATE INDEX idx_course_subject_grade_difficulty ON courses (subject, grade_level, difficulty_level);

-- 学习记录查询优化
CREATE INDEX idx_learning_user_course_time ON learning_sessions (user_id, course_id, start_time);

-- AI会话查询优化
CREATE INDEX idx_ai_session_user_type_active ON ai_sessions (user_id, session_type, is_active);
```

**部分索引:**
```sql
-- 只为活跃用户创建索引
CREATE INDEX idx_active_users_login ON users (last_login_at) WHERE status = 'active';

-- 只为已发布课程创建索引
CREATE INDEX idx_published_courses_rating ON courses (average_rating) WHERE status = 'published';
```

### 2. 分区策略

**时间分区 (学习记录):**
```sql
-- 按月分区学习会话表
CREATE TABLE learning_sessions_y2025m01 PARTITION OF learning_sessions
FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');

-- 按月分区AI消息表
CREATE TABLE ai_messages_y2025m01 PARTITION OF ai_messages  
FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');
```

**范围分区 (用户数据):**
```sql
-- 按用户ID分区（支持水平扩展）
CREATE TABLE users_partition_1 PARTITION OF users
FOR VALUES WITH (MODULUS 4, REMAINDER 0);
```

### 3. 查询优化

**预计算统计:**
```sql
-- 课程统计信息
CREATE MATERIALIZED VIEW course_stats AS
SELECT 
    course_id,
    COUNT(*) as total_learners,
    AVG(progress_percentage) as avg_progress,
    COUNT(*) FILTER (WHERE progress_percentage = 100) as completed_count
FROM learning_sessions
GROUP BY course_id;

-- 用户学习统计
CREATE MATERIALIZED VIEW user_learning_stats AS  
SELECT
    user_id,
    COUNT(DISTINCT course_id) as courses_enrolled,
    SUM(duration_seconds) as total_learning_time,
    AVG(performance_score) as avg_performance
FROM learning_sessions
GROUP BY user_id;
```

## 🛡️ 数据安全策略

### 1. 数据加密

**字段级加密:**
```sql
-- 敏感数据加密存储
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 加密用户敏感信息
UPDATE users SET 
    phone = pgp_sym_encrypt(phone, 'encryption_key'),
    birth_date = pgp_sym_encrypt(birth_date, 'encryption_key');
```

### 2. 访问控制

**行级安全 (RLS):**
```sql
-- 启用行级安全
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- 用户只能访问自己的数据
CREATE POLICY user_isolation ON users
    FOR ALL TO app_user
    USING (id = current_setting('app.current_user_id')::uuid);

-- 教师可以访问自己学生的数据
CREATE POLICY teacher_student_access ON learning_sessions
    FOR SELECT TO app_teacher
    USING (user_id IN (
        SELECT student_id FROM teacher_students 
        WHERE teacher_id = current_setting('app.current_user_id')::uuid
    ));
```

### 3. 审计日志

**操作审计:**
```sql
-- 创建审计日志表
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    table_name VARCHAR(50) NOT NULL,
    operation VARCHAR(10) NOT NULL,
    user_id UUID,
    old_values JSONB,
    new_values JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 触发器函数
CREATE OR REPLACE FUNCTION audit_trigger_function()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit_log (table_name, operation, user_id, old_values, new_values)
    VALUES (
        TG_TABLE_NAME,
        TG_OP,
        current_setting('app.current_user_id', true)::uuid,
        CASE WHEN TG_OP = 'DELETE' THEN row_to_json(OLD) ELSE NULL END,
        CASE WHEN TG_OP = 'INSERT' THEN row_to_json(NEW) ELSE row_to_json(NEW) END
    );
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;
```

## 📈 性能监控

### 1. 关键指标

**数据库性能指标:**
- 连接数使用率: < 80%
- 缓存命中率: > 95%
- 平均查询时间: < 100ms
- 慢查询数量: < 1%

**业务指标:**
- 用户注册增长率
- 课程完成率
- AI对话响应时间
- 学习时长统计

### 2. 监控查询

```sql
-- 慢查询监控
SELECT query, calls, total_time, mean_time, rows
FROM pg_stat_statements
WHERE mean_time > 100
ORDER BY mean_time DESC
LIMIT 10;

-- 表大小监控
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- 索引使用率监控
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;
```

## 🚀 扩展规划

### 1. 读写分离

```python
# 数据库连接配置
DATABASE_CONFIG = {
    "master": {
        "url": "postgresql://master_host:5432/beiming",
        "pool_size": 20,
        "max_overflow": 30
    },
    "slaves": [
        {
            "url": "postgresql://slave1_host:5432/beiming", 
            "pool_size": 15,
            "max_overflow": 20
        },
        {
            "url": "postgresql://slave2_host:5432/beiming",
            "pool_size": 15, 
            "max_overflow": 20
        }
    ]
}
```

### 2. 分片策略

**水平分片 (用户维度):**
```sql
-- 按用户ID哈希分片
CREATE TABLE users_shard_1 (
    LIKE users INCLUDING ALL,
    CHECK (hashtext(id::text) % 4 = 0)
);

CREATE TABLE users_shard_2 (
    LIKE users INCLUDING ALL,
    CHECK (hashtext(id::text) % 4 = 1)
);
```

### 3. 缓存策略

**Redis缓存分层:**
```python
CACHE_STRATEGY = {
    "user_session": {"ttl": 3600, "prefix": "sess:"},      # 用户会话
    "course_info": {"ttl": 7200, "prefix": "course:"},     # 课程信息  
    "ai_response": {"ttl": 1800, "prefix": "ai:"},         # AI响应
    "user_profile": {"ttl": 3600, "prefix": "profile:"},   # 用户档案
    "learning_progress": {"ttl": 900, "prefix": "progress:"} # 学习进度
}
```

---

## 📝 数据库使用示例

### 创建用户
```sql
INSERT INTO users (
    username, email, hashed_password, full_name, role, status
) VALUES (
    'student001', 'student@example.com', 'hashed_pwd', '张小明', 'student', 'active'
);
```

### 查询用户学习进度
```sql
SELECT 
    u.full_name,
    c.title as course_title,
    ls.progress_percentage,
    ls.performance_score
FROM users u
JOIN learning_sessions ls ON u.id = ls.user_id  
JOIN courses c ON ls.course_id = c.id
WHERE u.id = $1 AND ls.status = 'in_progress';
```

### AI对话记录查询
```sql
SELECT 
    s.title as session_title,
    m.role,
    m.content,
    m.created_at
FROM ai_sessions s
JOIN ai_messages m ON s.id = m.session_id
WHERE s.user_id = $1 AND s.is_active = true
ORDER BY m.sequence_number;
```

这个数据库设计为北冥智学提供了完整、高效、安全的数据存储解决方案，支持平台的各项核心功能和未来扩展需求。