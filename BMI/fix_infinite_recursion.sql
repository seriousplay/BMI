-- 修复RLS策略无限递归问题
-- Fix RLS policy infinite recursion issue

-- 1. 删除所有RLS策略
DROP POLICY IF EXISTS "Enable read access for admins" ON profiles;
DROP POLICY IF EXISTS "Enable insert for authenticated users" ON profiles;
DROP POLICY IF EXISTS "Enable update for users and admins" ON profiles;
DROP POLICY IF EXISTS "Enable delete for admins" ON profiles;

-- 2. 临时禁用RLS进行测试
ALTER TABLE profiles DISABLE ROW LEVEL SECURITY;

-- 3. 验证可以正常查询所有用户
SELECT 
    'Test query - all users:' as status,
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 4. 检查用户总数
SELECT 
    'Total users count:' as status,
    count(*) as total_users
FROM profiles;

-- 5. 验证管理员用户存在
SELECT 
    'Admin users:' as status,
    email,
    username,
    is_admin
FROM profiles 
WHERE is_admin = true;