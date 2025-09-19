-- 启用管理员访问所有用户的RLS策略
-- Enable RLS policies for admin access to all users

-- 1. 重新启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- 2. 删除所有现有的RLS策略（重新开始）
DROP POLICY IF EXISTS "Allow authenticated users to insert own profile" ON profiles;
DROP POLICY IF EXISTS "Users can view own profile" ON profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON profiles;
DROP POLICY IF EXISTS "Admins can view all profiles" ON profiles;
DROP POLICY IF EXISTS "Admins can manage all profiles" ON profiles;

-- 3. 确保admin@beiming.ai用户被标记为管理员
UPDATE profiles 
SET is_admin = true,
    role = 'admin',
    admin_level = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
WHERE email = 'admin@beiming.ai';

-- 4. 创建管理员可以查看所有用户的策略
CREATE POLICY "Admins can view all profiles" ON profiles
    FOR SELECT 
    USING (
        -- 如果当前用户是管理员，可以查看所有记录
        EXISTS (
            SELECT 1 FROM profiles admin_profile
            WHERE admin_profile.id = auth.uid() 
            AND admin_profile.is_admin = true
        )
        OR
        -- 或者用户可以查看自己的记录
        auth.uid() = id
    );

-- 5. 创建用户可以查看自己记录的策略
CREATE POLICY "Users can view own profile" ON profiles
    FOR SELECT 
    USING (auth.uid() = id);

-- 6. 创建用户可以插入自己记录的策略
CREATE POLICY "Users can insert own profile" ON profiles
    FOR INSERT 
    WITH CHECK (auth.uid() = id);

-- 7. 创建用户可以更新自己记录的策略
CREATE POLICY "Users can update own profile" ON profiles
    FOR UPDATE 
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- 8. 创建管理员可以管理所有记录的策略
CREATE POLICY "Admins can manage all profiles" ON profiles
    FOR ALL 
    USING (
        EXISTS (
            SELECT 1 FROM profiles admin_profile
            WHERE admin_profile.id = auth.uid() 
            AND admin_profile.is_admin = true
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM profiles admin_profile
            WHERE admin_profile.id = auth.uid() 
            AND admin_profile.is_admin = true
        )
    );

-- 9. 创建函数检查用户是否为管理员
CREATE OR REPLACE FUNCTION is_admin_user(user_id UUID DEFAULT auth.uid())
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM profiles 
        WHERE id = user_id 
        AND is_admin = true
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 10. 验证管理员设置
SELECT 
    email,
    username,
    role,
    is_admin,
    permissions
FROM profiles 
WHERE is_admin = true;

-- 11. 显示所有用户（测试管理员权限）
SELECT 
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 12. 测试管理员权限函数
SELECT is_admin_user() as current_user_is_admin;