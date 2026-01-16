-- 修复RLS策略 - 406错误通常是因为RLS配置问题
-- 此脚本会删除并重新创建正确的RLS策略

-- ============================================
-- 删除旧策略（如果存在）
-- ============================================

DROP POLICY IF EXISTS "用户只能查看自己的大运分析" ON decade_analyses;
DROP POLICY IF EXISTS "用户只能创建自己的大运分析" ON decade_analyses;
DROP POLICY IF EXISTS "用户只能更新自己的大运分析" ON decade_analyses;
DROP POLICY IF EXISTS "用户只能删除自己的大运分析" ON decade_analyses;

-- ============================================
-- 重新创建RLS策略（使用更宽松的配置用于调试）
-- ============================================

-- 临时禁用RLS以测试
ALTER TABLE decade_analyses DISABLE ROW LEVEL SECURITY;

-- 或者使用更宽松的策略
ALTER TABLE decade_analyses ENABLE ROW LEVEL SECURITY;

-- 允许认证用户读取自己的数据
CREATE POLICY "Allow authenticated users to read own decade_analyses"
ON decade_analyses FOR SELECT
TO authenticated
USING (auth.uid() = user_id);

-- 允许认证用户插入自己的数据
CREATE POLICY "Allow authenticated users to insert own decade_analyses"
ON decade_analyses FOR INSERT
TO authenticated
WITH CHECK (auth.uid() = user_id);

-- 允许认证用户更新自己的数据
CREATE POLICY "Allow authenticated users to update own decade_analyses"
ON decade_analyses FOR UPDATE
TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);

-- 允许认证用户删除自己的数据
CREATE POLICY "Allow authenticated users to delete own decade_analyses"
ON decade_analyses FOR DELETE
TO authenticated
USING (auth.uid() = user_id);

-- ============================================
-- 对其他表也应用相同的修复
-- ============================================

-- saved_profiles
DROP POLICY IF EXISTS "用户只能查看自己的档案" ON saved_profiles;
DROP POLICY IF EXISTS "用户只能创建自己的档案" ON saved_profiles;
DROP POLICY IF EXISTS "用户只能更新自己的档案" ON saved_profiles;
DROP POLICY IF EXISTS "用户只能删除自己的档案" ON saved_profiles;

ALTER TABLE saved_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow authenticated users to read own saved_profiles"
ON saved_profiles FOR SELECT TO authenticated
USING (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to insert own saved_profiles"
ON saved_profiles FOR INSERT TO authenticated
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to update own saved_profiles"
ON saved_profiles FOR UPDATE TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to delete own saved_profiles"
ON saved_profiles FOR DELETE TO authenticated
USING (auth.uid() = user_id);

-- life_events
DROP POLICY IF EXISTS "用户只能查看自己的人生大事" ON life_events;
DROP POLICY IF EXISTS "用户只能创建自己的人生大事" ON life_events;
DROP POLICY IF EXISTS "用户只能更新自己的人生大事" ON life_events;
DROP POLICY IF EXISTS "用户只能删除自己的人生大事" ON life_events;

ALTER TABLE life_events ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow authenticated users to read own life_events"
ON life_events FOR SELECT TO authenticated
USING (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to insert own life_events"
ON life_events FOR INSERT TO authenticated
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to update own life_events"
ON life_events FOR UPDATE TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to delete own life_events"
ON life_events FOR DELETE TO authenticated
USING (auth.uid() = user_id);

-- divination_records
DROP POLICY IF EXISTS "用户只能查看自己的占卜记录" ON divination_records;
DROP POLICY IF EXISTS "用户只能创建自己的占卜记录" ON divination_records;
DROP POLICY IF EXISTS "用户只能更新自己的占卜记录" ON divination_records;
DROP POLICY IF EXISTS "用户只能删除自己的占卜记录" ON divination_records;

ALTER TABLE divination_records ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow authenticated users to read own divination_records"
ON divination_records FOR SELECT TO authenticated
USING (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to insert own divination_records"
ON divination_records FOR INSERT TO authenticated
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to update own divination_records"
ON divination_records FOR UPDATE TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Allow authenticated users to delete own divination_records"
ON divination_records FOR DELETE TO authenticated
USING (auth.uid() = user_id);

-- ============================================
-- 验证查询
-- ============================================

-- 检查所有RLS策略
SELECT
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd
FROM pg_policies
WHERE tablename IN ('saved_profiles', 'life_events', 'divination_records', 'decade_analyses')
ORDER BY tablename, policyname;

-- 检查表的RLS状态
SELECT
    schemaname,
    tablename,
    rowsecurity
FROM pg_tables
WHERE tablename IN ('saved_profiles', 'life_events', 'divination_records', 'decade_analyses');
