-- 简单测试管理员权限
-- Test admin permissions

-- 1. 查看所有profiles表中的用户
SELECT 
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 2. 检查当前RLS状态
SELECT 
    schemaname,
    tablename,
    rowsecurity
FROM pg_tables 
WHERE tablename = 'profiles';

-- 3. 检查当前策略
SELECT 
    policyname,
    permissive,
    roles,
    cmd,
    qual
FROM pg_policies 
WHERE tablename = 'profiles';