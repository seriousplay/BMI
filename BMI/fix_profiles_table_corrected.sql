-- 修复profiles表结构和RLS策略（修正版）
-- Fix profiles table structure and RLS policies (Corrected)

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

-- 3. 启用RLS（如果尚未启用）
-- Enable RLS if not already enabled
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- 4. 创建新的RLS策略
-- Create new RLS policies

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

-- 允许管理员查看所有记录
CREATE POLICY "Admins can view all profiles" ON profiles
    FOR SELECT 
    USING (
        EXISTS (
            SELECT 1 FROM auth.users 
            WHERE auth.users.id = auth.uid() 
            AND (
                auth.users.user_metadata->>'role' = 'admin'
                OR auth.users.user_metadata->>'is_admin' = 'true'
                OR auth.users.user_metadata->>'is_super_admin' = 'true'
            )
        )
    );

-- 允许管理员管理所有记录（插入、更新、删除）
CREATE POLICY "Admins can manage all profiles" ON profiles
    FOR ALL 
    USING (
        EXISTS (
            SELECT 1 FROM auth.users 
            WHERE auth.users.id = auth.uid() 
            AND (
                auth.users.user_metadata->>'role' = 'admin'
                OR auth.users.user_metadata->>'is_admin' = 'true'
                OR auth.users.user_metadata->>'is_super_admin' = 'true'
            )
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM auth.users 
            WHERE auth.users.id = auth.uid() 
            AND (
                auth.users.user_metadata->>'role' = 'admin'
                OR auth.users.user_metadata->>'is_admin' = 'true'
                OR auth.users.user_metadata->>'is_super_admin' = 'true'
            )
        )
    );

-- 5. 创建索引以提高查询性能
-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_profiles_email ON profiles(email);
CREATE INDEX IF NOT EXISTS idx_profiles_username ON profiles(username);
CREATE INDEX IF NOT EXISTS idx_profiles_role ON profiles(role);
CREATE INDEX IF NOT EXISTS idx_profiles_status ON profiles(status);
CREATE INDEX IF NOT EXISTS idx_profiles_is_admin ON profiles(is_admin);

-- 6. 添加约束（修正版）
-- Add constraints (Corrected)
-- 首先删除可能存在的约束，然后重新创建
DO $$ 
BEGIN
    -- 尝试删除约束，如果不存在则忽略错误
    BEGIN
        ALTER TABLE profiles DROP CONSTRAINT IF EXISTS unique_email;
    EXCEPTION WHEN OTHERS THEN
        -- 忽略错误
    END;
    
    BEGIN
        ALTER TABLE profiles DROP CONSTRAINT IF EXISTS unique_username;
    EXCEPTION WHEN OTHERS THEN
        -- 忽略错误
    END;
    
    -- 添加唯一约束
    BEGIN
        ALTER TABLE profiles ADD CONSTRAINT unique_email UNIQUE (email);
    EXCEPTION WHEN duplicate_table THEN
        -- 约束已存在，忽略
    END;
    
    BEGIN
        ALTER TABLE profiles ADD CONSTRAINT unique_username UNIQUE (username);
    EXCEPTION WHEN duplicate_table THEN
        -- 约束已存在，忽略
    END;
END $$;

-- 7. 创建触发器自动更新updated_at字段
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

-- 8. 显示表结构确认
-- Show table structure for confirmation
SELECT column_name, data_type, is_nullable, column_default 
FROM information_schema.columns 
WHERE table_name = 'profiles' 
ORDER BY ordinal_position;