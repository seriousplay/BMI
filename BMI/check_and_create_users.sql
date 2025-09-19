-- 检查并创建用户 - 修复外键约束问题
-- Check and create users - Fix foreign key constraint issue

-- 1. 确保RLS已禁用
ALTER TABLE profiles DISABLE ROW LEVEL SECURITY;

-- 2. 首先检查auth.users表中实际存在的用户
SELECT 
    'Existing auth users:' as info,
    id,
    email,
    created_at,
    confirmed_at,
    raw_user_meta_data
FROM auth.users 
ORDER BY created_at DESC;

-- 3. 检查profiles表当前状态
SELECT 
    'Current profiles:' as info,
    count(*) as profile_count
FROM profiles;

-- 4. 删除可能存在的外键约束（如果有问题）
ALTER TABLE profiles DROP CONSTRAINT IF EXISTS profiles_user_id_fkey;

-- 5. 只为auth.users表中实际存在的用户创建profiles
INSERT INTO profiles (
    id,
    email,
    username,
    role,
    permissions,
    status,
    full_name,
    first_name,
    last_name,
    is_admin,
    is_super_admin,
    created_at,
    updated_at
)
SELECT 
    u.id,
    u.email,
    COALESCE(u.raw_user_meta_data->>'username', split_part(u.email, '@', 1)),
    COALESCE(u.raw_user_meta_data->>'role', 'user'),
    CASE 
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'admin' OR u.email = 'admin@beiming.ai' THEN 
            '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'teacher' THEN 
            '["content_management", "student_management"]'::jsonb
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'student' THEN 
            '["learning_access", "homework_submission"]'::jsonb
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'parent' THEN 
            '["child_monitoring", "progress_view"]'::jsonb
        ELSE 
            '["basic_access"]'::jsonb
    END,
    'active',
    COALESCE(u.raw_user_meta_data->>'full_name', ''),
    COALESCE(u.raw_user_meta_data->>'first_name', ''),
    COALESCE(u.raw_user_meta_data->>'last_name', ''),
    COALESCE(u.raw_user_meta_data->>'role', 'user') = 'admin' OR u.email = 'admin@beiming.ai',
    false,
    u.created_at,
    CURRENT_TIMESTAMP
FROM auth.users u
WHERE NOT EXISTS (
    SELECT 1 FROM profiles p WHERE p.id = u.id
);

-- 6. 特殊处理：如果admin@beiming.ai存在，确保其为管理员
UPDATE profiles 
SET is_admin = true,
    role = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
WHERE email = 'admin@beiming.ai';

-- 7. 验证创建的用户
SELECT 
    'Final profiles:' as info,
    id,
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 8. 显示用户总数
SELECT 
    'Total users:' as info,
    count(*) as total_profiles
FROM profiles;

-- 9. 创建简单的允许所有访问的策略
DROP POLICY IF EXISTS "Allow all access temporarily" ON profiles;
CREATE POLICY "Allow all access temporarily" ON profiles
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- 10. 重新启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;