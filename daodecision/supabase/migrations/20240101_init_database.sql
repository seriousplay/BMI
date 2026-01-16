-- 天道决策 - 数据库初始化脚本
-- 创建所有必需的表
-- 日期: 2024-01-01

-- ============================================
-- 启用UUID扩展
-- ============================================
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- 表1: saved_profiles (用户档案表)
-- ============================================
CREATE TABLE IF NOT EXISTS saved_profiles (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  
  -- 基本信息
  name TEXT NOT NULL,
  gender TEXT NOT NULL CHECK (gender IN ('male', 'female')),
  
  -- 出生信息
  birth_date DATE NOT NULL,
  birth_time TIME,
  
  -- 地理位置
  location_name TEXT NOT NULL,
  longitude NUMERIC,
  latitude NUMERIC,
  timezone_offset INTEGER,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_saved_profiles_user_id ON saved_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_saved_profiles_created_at ON saved_profiles(created_at DESC);

-- 更新时间戳触发器
CREATE OR REPLACE FUNCTION update_saved_profiles_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_saved_profiles_updated_at
BEFORE UPDATE ON saved_profiles
FOR EACH ROW
EXECUTE FUNCTION update_saved_profiles_updated_at();

-- ============================================
-- 表2: life_events (人生大事表)
-- ============================================
CREATE TABLE IF NOT EXISTS life_events (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  
  -- 事件信息
  year INTEGER NOT NULL,
  title TEXT NOT NULL,
  description TEXT,
  
  -- 影响和分类
  impact TEXT CHECK (impact IN ('positive', 'negative', 'neutral')),
  type TEXT CHECK (type IN ('career', 'wealth', 'relationship', 'health', 'education', 'family', 'other')),
  category TEXT,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_life_events_user_id ON life_events(user_id);
CREATE INDEX IF NOT EXISTS idx_life_events_year ON life_events(year);

-- 更新时间戳触发器
CREATE OR REPLACE FUNCTION update_life_events_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_life_events_updated_at
BEFORE UPDATE ON life_events
FOR EACH ROW
EXECUTE FUNCTION update_life_events_updated_at();

-- ============================================
-- 表3: divination_records (占卜记录表)
-- ============================================
CREATE TABLE IF NOT EXISTS divination_records (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  
  -- 占卜信息
  question TEXT NOT NULL,
  scenario TEXT NOT NULL CHECK (scenario IN ('career', 'wealth', 'relationship', 'health', 'general')),
  hexagram_name TEXT NOT NULL,
  lines TEXT[] NOT NULL,
  
  -- AI解读
  interpretation_summary TEXT,
  full_interpretation TEXT,
  alignment_score NUMERIC CHECK (alignment_score >= 0 AND alignment_score <= 100),
  
  -- 用户反馈
  user_note TEXT,
  pdf_url TEXT,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_divination_records_user_id ON divination_records(user_id);
CREATE INDEX IF NOT EXISTS idx_divination_records_created_at ON divination_records(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_divination_records_scenario ON divination_records(scenario);

-- 更新时间戳触发器
CREATE OR REPLACE FUNCTION update_divination_records_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_divination_records_updated_at
BEFORE UPDATE ON divination_records
FOR EACH ROW
EXECUTE FUNCTION update_divination_records_updated_at();

-- ============================================
-- 表4: decade_analyses (大运分析表)
-- ============================================
CREATE TABLE IF NOT EXISTS decade_analyses (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  
  -- 大运信息
  start_year INTEGER NOT NULL,
  summary TEXT,
  
  -- 分析维度
  social_context TEXT,
  energy_field TEXT,
  consciousness TEXT,
  
  -- 元数据
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  
  -- 约束
  CONSTRAINT user_decade_unique UNIQUE(user_id, start_year)
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_decade_analyses_user_id ON decade_analyses(user_id);
CREATE INDEX IF NOT EXISTS idx_decade_analyses_start_year ON decade_analyses(start_year);

-- 更新时间戳触发器
CREATE OR REPLACE FUNCTION update_decade_analyses_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_decade_analyses_updated_at
BEFORE UPDATE ON decade_analyses
FOR EACH ROW
EXECUTE FUNCTION update_decade_analyses_updated_at();

-- ============================================
-- 行安全策略 (Row Level Security)
-- ============================================

-- saved_profiles RLS
ALTER TABLE saved_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的档案"
ON saved_profiles FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的档案"
ON saved_profiles FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的档案"
ON saved_profiles FOR UPDATE
USING (auth.uid() = user_id);

CREATE POLICY "用户只能删除自己的档案"
ON saved_profiles FOR DELETE
USING (auth.uid() = user_id);

-- life_events RLS
ALTER TABLE life_events ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的人生大事"
ON life_events FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的人生大事"
ON life_events FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的人生大事"
ON life_events FOR UPDATE
USING (auth.uid() = user_id);

CREATE POLICY "用户只能删除自己的人生大事"
ON life_events FOR DELETE
USING (auth.uid() = user_id);

-- divination_records RLS
ALTER TABLE divination_records ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的占卜记录"
ON divination_records FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的占卜记录"
ON divination_records FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的占卜记录"
ON divination_records FOR UPDATE
USING (auth.uid() = user_id);

CREATE POLICY "用户只能删除自己的占卜记录"
ON divination_records FOR DELETE
USING (auth.uid() = user_id);

-- decade_analyses RLS
ALTER TABLE decade_analyses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "用户只能查看自己的大运分析"
ON decade_analyses FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "用户只能创建自己的大运分析"
ON decade_analyses FOR INSERT
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户只能更新自己的大运分析"
ON decade_analyses FOR UPDATE
USING (auth.uid() = user_id);

CREATE POLICY "用户只能删除自己的大运分析"
ON decade_analyses FOR DELETE
USING (auth.uid() = user_id);

-- ============================================
-- 迁移说明
-- ============================================
-- 此迁移文件创建了天道决策的所有基础表结构
-- 
-- 新增表：
-- 1. saved_profiles - 用户档案，存储生辰八字等信息
-- 2. life_events - 人生大事，记录重要事件
-- 3. divination_records - 占卜记录，存储所有占卜历史
-- 4. decade_analyses - 大运分析，存储大运推演结果
--
-- 安全性：
-- - 所有表都启用了行级安全（RLS）
-- - 用户只能访问自己的数据
--
-- 索引：
-- - 为常用查询字段创建了索引
-- - 优化了关联查询性能
-- 
-- 下一步：
-- 1. 运行此迁移脚本到Supabase
-- 2. 运行后续的v2特性迁移（20241226_add_v2_features.sql）
-- 3. 测试CRUD操作
-- 4. 集成到前端应用
