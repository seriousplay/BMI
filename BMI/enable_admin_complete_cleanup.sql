-- 启用管理员访问 - 完全清理版本
-- Enable admin access - Complete cleanup version

-- 1. 级联删除所有依赖对象
DROP VIEW IF EXISTS user_profiles_view CASCADE;
DROP FUNCTION IF EXISTS is_admin_user(uuid) CASCADE;
DROP FUNCTION IF EXISTS is_admin_user() CASCADE;
DROP FUNCTION IF EXISTS check_user_is_admin(uuid) CASCADE;

-- 2. 重新启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- 3. 删除所有现有的RLS策略
DROP POLICY IF EXISTS "Allow authenticated users to insert own profile" ON profiles;
DROP POLICY IF EXISTS "Users can view own profile" ON profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON profiles;
DROP POLICY IF EXISTS "Admins can view all profiles" ON profiles;
DROP POLICY IF EXISTS "Admins can manage all profiles" ON profiles;
DROP POLICY IF EXISTS "Users can insert own profile" ON profiles;
DROP POLICY IF EXISTS "Admins can insert all profiles" ON profiles;
DROP POLICY IF EXISTS "Admins can delete profiles" ON profiles;

-- 4. 确保admin@beiming.ai用户被标记为管理员
UPDATE profiles 
SET is_admin = true,
    role = 'admin',
    admin_level = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
WHERE email = 'admin@beiming.ai';

-- 5. 创建简单的RLS策略 - 管理员可以看到所有用户
CREATE POLICY "Enable read access for admins" ON profiles
    FOR SELECT 
    USING (
        -- 管理员可以查看所有记录
        EXISTS (
            SELECT 1 FROM profiles admin_check
            WHERE admin_check.id = auth.uid() 
            AND admin_check.is_admin = true
        )
        OR
        -- 用户可以查看自己的记录
        auth.uid() = id
    );

-- 6. 允许认证用户插入自己的记录
CREATE POLICY "Enable insert for authenticated users" ON profiles
    FOR INSERT 
    WITH CHECK (auth.uid() = id);

-- 7. 允许用户更新自己的记录，管理员可以更新所有记录
CREATE POLICY "Enable update for users and admins" ON profiles
    FOR UPDATE 
    USING (
        EXISTS (
            SELECT 1 FROM profiles admin_check
            WHERE admin_check.id = auth.uid() 
            AND admin_check.is_admin = true
        )
        OR
        auth.uid() = id
    )
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM profiles admin_check
            WHERE admin_check.id = auth.uid() 
            AND admin_check.is_admin = true
        )
        OR
        auth.uid() = id
    );

-- 8. 允许管理员删除记录
CREATE POLICY "Enable delete for admins" ON profiles
    FOR DELETE 
    USING (
        EXISTS (
            SELECT 1 FROM profiles admin_check
            WHERE admin_check.id = auth.uid() 
            AND admin_check.is_admin = true
        )
    );

-- 9. 验证当前设置
SELECT 
    'Current admin users:' as status,
    email,
    username,
    role,
    is_admin
FROM profiles 
WHERE is_admin = true;

-- 10. 显示所有用户
SELECT 
    'All users in database:' as status,
    count(*) as user_count
FROM profiles;

-- 11. 显示用户详细信息
SELECT 
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 12. 检查RLS策略状态
SELECT 
    'RLS policies:' as status,
    policyname,
    cmd
FROM pg_policies 
WHERE tablename = 'profiles';