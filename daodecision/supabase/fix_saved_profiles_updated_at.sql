-- 修复 saved_profiles 表的 updated_at 字段和触发器
-- 执行时间: 2024-01-04

-- 1. 检查并添加 updated_at 字段（如果不存在）
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_name = 'saved_profiles'
        AND column_name = 'updated_at'
    ) THEN
        ALTER TABLE saved_profiles
        ADD COLUMN updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL;

        RAISE NOTICE 'Added updated_at column to saved_profiles';
    ELSE
        RAISE NOTICE 'updated_at column already exists in saved_profiles';
    END IF;
END $$;

-- 2. 删除旧触发器（如果存在）
DROP TRIGGER IF EXISTS trigger_update_saved_profiles_updated_at ON saved_profiles;

-- 3. 删除旧函数（如果存在）
DROP FUNCTION IF EXISTS update_saved_profiles_updated_at();

-- 4. 创建新的触发器函数
CREATE OR REPLACE FUNCTION update_saved_profiles_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 5. 创建触发器
CREATE TRIGGER trigger_update_saved_profiles_updated_at
BEFORE UPDATE ON saved_profiles
FOR EACH ROW
EXECUTE FUNCTION update_saved_profiles_updated_at();

-- 6. 验证
SELECT
    table_name,
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 'saved_profiles'
AND column_name = 'updated_at';
