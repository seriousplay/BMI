-- 简化的profiles表修复脚本
-- Simplified profiles table fix script

-- 1. 扩展profiles表字段
-- Add necessary columns to profiles table
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS email VARCHAR;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS username VARCHAR;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS role VARCHAR DEFAULT 'user';
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS permissions JSONB DEFAULT '[]';
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS status VARCHAR DEFAULT 'active';
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS full_name VARCHAR;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS first_name VARCHAR;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS last_name VARCHAR;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS is_admin BOOLEAN DEFAULT false;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS is_super_admin BOOLEAN DEFAULT false;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS admin_level VARCHAR;
ALTER TABLE profiles ADD COLUMN IF NOT EXISTS last_login_at TIMESTAMP WITH TIME ZONE;

-- 2. 删除现有的RLS策略（如果存在）
-- Drop existing RLS policies if they exist
DROP POLICY IF EXISTS "Users can insert own profile" ON profiles;
DROP POLICY IF EXISTS "Users can view own profile" ON profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON profiles;
DROP POLICY IF EXISTS "Admins can view all profiles" ON profiles;
DROP POLICY IF EXISTS "Admins can manage all profiles" ON profiles;
DROP POLICY IF EXISTS "Enable read access for all users" ON profiles;
DROP POLICY IF EXISTS "Enable insert for authenticated users only" ON profiles;
DROP POLICY IF EXISTS "Enable update for users based on email" ON profiles;

-- 3. 启用RLS
-- Enable RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- 4. 创建简化的RLS策略
-- Create simplified RLS policies

-- 允许认证用户插入自己的记录
CREATE POLICY "Users can insert own profile" ON profiles
    FOR INSERT 
    WITH CHECK (auth.uid() = id);

-- 允许用户查看自己的记录
CREATE POLICY "Users can view own profile" ON profiles
    FOR SELECT 
    USING (auth.uid() = id);

-- 允许用户更新自己的记录
CREATE POLICY "Users can update own profile" ON profiles
    FOR UPDATE 
    USING (auth.uid() = id);

-- 临时策略：允许所有认证用户查看profiles（稍后会改进）
CREATE POLICY "Temp: Allow authenticated users to view profiles" ON profiles
    FOR SELECT 
    USING (auth.uid() IS NOT NULL);

-- 临时策略：允许所有认证用户管理profiles（稍后会改进）
CREATE POLICY "Temp: Allow authenticated users to manage profiles" ON profiles
    FOR ALL 
    USING (auth.uid() IS NOT NULL)
    WITH CHECK (auth.uid() IS NOT NULL);

-- 5. 创建索引
-- Create indexes
CREATE INDEX IF NOT EXISTS idx_profiles_email ON profiles(email);
CREATE INDEX IF NOT EXISTS idx_profiles_username ON profiles(username);
CREATE INDEX IF NOT EXISTS idx_profiles_role ON profiles(role);
CREATE INDEX IF NOT EXISTS idx_profiles_status ON profiles(status);
CREATE INDEX IF NOT EXISTS idx_profiles_is_admin ON profiles(is_admin);

-- 6. 创建触发器自动更新updated_at字段
-- Create trigger to automatically update updated_at field
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

DROP TRIGGER IF EXISTS update_profiles_updated_at ON profiles;
CREATE TRIGGER update_profiles_updated_at
    BEFORE UPDATE ON profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 7. 显示表结构确认
-- Show table structure for confirmation
SELECT column_name, data_type, is_nullable, column_default 
FROM information_schema.columns 
WHERE table_name = 'profiles' 
ORDER BY ordinal_position;