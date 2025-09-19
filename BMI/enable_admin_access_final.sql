-- 启用管理员访问所有用户的RLS策略 - 最终版本
-- Enable RLS policies for admin access to all users - Final version

-- 1. 先删除旧函数
DROP FUNCTION IF EXISTS is_admin_user(uuid);
DROP FUNCTION IF EXISTS is_admin_user();

-- 2. 重新启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- 3. 删除所有现有的RLS策略（重新开始）
DROP POLICY IF EXISTS "Allow authenticated users to insert own profile" ON profiles;
DROP POLICY IF EXISTS "Users can view own profile" ON profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON profiles;
DROP POLICY IF EXISTS "Admins can view all profiles" ON profiles;
DROP POLICY IF EXISTS "Admins can manage all profiles" ON profiles;

-- 4. 确保admin@beiming.ai用户被标记为管理员
UPDATE profiles 
SET is_admin = true,
    role = 'admin',
    admin_level = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
WHERE email = 'admin@beiming.ai';

-- 5. 创建新的管理员检查函数
CREATE OR REPLACE FUNCTION check_user_is_admin(check_user_id UUID DEFAULT auth.uid())
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM profiles p
        WHERE p.id = check_user_id 
        AND p.is_admin = true
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 6. 创建管理员可以查看所有用户的策略
CREATE POLICY "Admins can view all profiles" ON profiles
    FOR SELECT 
    USING (
        -- 如果当前用户是管理员，可以查看所有记录
        check_user_is_admin(auth.uid())
        OR
        -- 或者用户可以查看自己的记录
        auth.uid() = id
    );

-- 7. 创建用户可以插入自己记录的策略
CREATE POLICY "Users can insert own profile" ON profiles
    FOR INSERT 
    WITH CHECK (auth.uid() = id);

-- 8. 创建用户可以更新自己记录的策略
CREATE POLICY "Users can update own profile" ON profiles
    FOR UPDATE 
    USING (
        check_user_is_admin(auth.uid()) OR auth.uid() = id
    )
    WITH CHECK (
        check_user_is_admin(auth.uid()) OR auth.uid() = id
    );

-- 9. 创建管理员可以插入任何记录的策略
CREATE POLICY "Admins can insert all profiles" ON profiles
    FOR INSERT 
    WITH CHECK (check_user_is_admin(auth.uid()));

-- 10. 创建管理员可以删除记录的策略
CREATE POLICY "Admins can delete profiles" ON profiles
    FOR DELETE 
    USING (check_user_is_admin(auth.uid()));

-- 11. 验证管理员设置
SELECT 
    'Admin users:' as info,
    email,
    username,
    role,
    is_admin,
    permissions
FROM profiles 
WHERE is_admin = true;

-- 12. 显示所有用户
SELECT 
    'All users:' as info,
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 13. 测试管理员权限函数
SELECT 
    'Current user admin status:' as info,
    check_user_is_admin() as is_admin;