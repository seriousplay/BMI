-- 天道决策2.0 数据库迁移
-- 创建决策追踪、灵性档案、智能预警相关表
-- 日期: 2024-12-26

-- ============================================
-- 表1: decision_follow_ups (决策追踪表)
-- ============================================
CREATE TABLE IF NOT EXISTS decision_follow_ups (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  divination_id UUID REFERENCES divination_records(id) ON DELETE CASCADE,
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  
  -- 提醒日期（时间戳）
  reminder_dates JSONB NOT NULL DEFAULT '{}'::jsonb,
  
  -- 实际结果
  actual_outcome TEXT CHECK (actual_outcome IN ('positive', 'negative', 'pending', 'unknown')),
  outcome_date TIMESTAMPTZ,
  
  -- 用户反思
  user_reflection JSONB,
  
  -- AI评估
  ai_evaluation JSONB,
  
  -- 关联预警（注意：外键稍后添加）
  related_alert UUID,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  
  -- 约束
  CONSTRAINT divination_user_unique UNIQUE(divination_id, user_id)
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_decision_follow_ups_user_id ON decision_follow_ups(user_id);
CREATE INDEX IF NOT EXISTS idx_decision_follow_ups_divination_id ON decision_follow_ups(divination_id);
CREATE INDEX IF NOT EXISTS idx_decision_follow_ups_created_at ON decision_follow_ups(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_decision_follow_ups_outcome ON decision_follow_ups(actual_outcome);

-- ============================================
-- 表2: spiritual_profiles (数字灵性档案表)
-- ============================================
CREATE TABLE IF NOT EXISTS spiritual_profiles (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE UNIQUE,
  
  -- 决策模式分析
  decision_patterns JSONB NOT NULL DEFAULT '{}'::jsonb,
  
  -- 命运周期洞察
  destiny_cycles JSONB NOT NULL DEFAULT '{}'::jsonb,
  
  -- AI个性化参数
  ai_personality JSONB NOT NULL DEFAULT '{}'::jsonb,
  
  -- 元数据
  last_updated TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  learning_score INTEGER DEFAULT 0 CHECK (learning_score >= 0 AND learning_score <= 100)
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_spiritual_profiles_user_id ON spiritual_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_spiritual_profiles_learning_score ON spiritual_profiles(learning_score DESC);

-- ============================================
-- 表3: smart_alerts (智能预警表)
-- ============================================
CREATE TABLE IF NOT EXISTS smart_alerts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  
  -- 预警类型和优先级
  type TEXT NOT NULL CHECK (type IN ('opportunity', 'warning', 'reminder', 'transition')),
  priority TEXT NOT NULL CHECK (priority IN ('high', 'medium', 'low')),
  
  -- 预警内容
  title TEXT,
  description TEXT,
  suggested_actions TEXT[],
  
  -- 上下文信息
  related_decade INTEGER,
  related_year INTEGER,
  time_window JSONB,
  
  -- 来源和置信度
  source TEXT CHECK (source IN ('dadian', 'liunian', 'pattern', 'ai')),
  confidence INTEGER CHECK (confidence >= 0 AND confidence <= 100),
  
  -- 状态
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'acknowledged', 'acted', 'dismissed')),
  acknowledged_at TIMESTAMPTZ,
  acted_at TIMESTAMPTZ,
  action_result TEXT,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_smart_alerts_user_id ON smart_alerts(user_id);
CREATE INDEX IF NOT EXISTS idx_smart_alerts_status ON smart_alerts(status);
CREATE INDEX IF NOT EXISTS idx_smart_alerts_priority ON smart_alerts(priority);
CREATE INDEX IF NOT EXISTS idx_smart_alerts_type ON smart_alerts(type);
CREATE INDEX IF NOT EXISTS idx_smart_alerts_created_at ON smart_alerts(created_at DESC);

-- ============================================
-- 表4: community_posts (案例精选表)
-- ============================================
CREATE TABLE IF NOT EXISTS community_posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  
  -- 匿名作者
  author_anonymous_id TEXT NOT NULL,
  
  -- 内容（已脱敏）
  question TEXT NOT NULL,
  scenario TEXT CHECK (scenario IN ('career', 'wealth', 'relationship', 'health', 'general')),
  hexagram TEXT NOT NULL,
  outcome TEXT NOT NULL,
  lessons TEXT[] NOT NULL,
  
  -- 互动
  likes INTEGER DEFAULT 0,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  tags TEXT[] DEFAULT ARRAY[]::TEXT[],
  is_approved BOOLEAN DEFAULT FALSE
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_community_posts_approved ON community_posts(is_approved);
CREATE INDEX IF NOT EXISTS idx_community_posts_likes ON community_posts(likes DESC);
CREATE INDEX IF NOT EXISTS idx_community_posts_scenario ON community_posts(scenario);
CREATE INDEX IF NOT EXISTS idx_community_posts_hexagram ON community_posts(hexagram);
CREATE INDEX IF NOT EXISTS idx_community_posts_created_at ON community_posts(created_at DESC);

-- ============================================
-- 行安全策略 (Row Level Security)
-- ============================================

-- decision_follow_ups RLS
ALTER TABLE decision_follow_ups ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的追踪记录"
ON decision_follow_ups FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的追踪记录"
ON decision_follow_ups FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的追踪记录"
ON decision_follow_ups FOR UPDATE
USING (auth.uid() = user_id);

-- spiritual_profiles RLS
ALTER TABLE spiritual_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的灵性档案"
ON spiritual_profiles FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的灵性档案"
ON spiritual_profiles FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的灵性档案"
ON spiritual_profiles FOR UPDATE
USING (auth.uid() = user_id);

-- smart_alerts RLS
ALTER TABLE smart_alerts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的预警"
ON smart_alerts FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的预警"
ON smart_alerts FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的预警"
ON smart_alerts FOR UPDATE
USING (auth.uid() = user_id);

-- community_posts RLS
ALTER TABLE community_posts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "所有人可以查看已审核的案例"
ON community_posts FOR SELECT
USING (is_approved = TRUE);

CREATE POLICY "所有登录用户可以投稿案例"
ON community_posts FOR INSERT
WITH CHECK (auth.role() = 'authenticated');

-- ============================================
-- 触发器和函数
-- ============================================

-- 自动更新 spiritual_profiles 的 last_updated 时间戳
CREATE OR REPLACE FUNCTION update_spiritual_profile_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.last_updated = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_spiritual_profile_updated_at
BEFORE UPDATE ON spiritual_profiles
FOR EACH ROW
EXECUTE FUNCTION update_spiritual_profile_updated_at();

-- ============================================
-- 迁移说明
-- ============================================
-- 此迁移文件创建了天道决策2.0所需的所有表结构
-- 
-- 新增表：
-- 1. decision_follow_ups - 决策追踪，记录占卜后的反馈
-- 2. spiritual_profiles - 数字灵性档案，存储用户决策模式和AI个性化
-- 3. smart_alerts - 智能预警，基于大运流年的时机提醒
-- 4. community_posts - 案例精选库，用户分享的占卜案例
--
-- 安全性：
-- - 所有表都启用了行级安全（RLS）
-- - 用户只能访问自己的数据
-- - 社区内容需要审核后才公开
--
-- 索引：
-- - 为常用查询字段创建了索引
-- - 优化了关联查询性能
-- 
-- 下一步：
-- 1. 运行此迁移脚本到Supabase
-- 2. 测试CRUD操作
-- 3. 集成到前端应用
