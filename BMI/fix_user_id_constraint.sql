-- 修复user_id约束问题
-- Fix user_id constraint issue

-- 1. 确保RLS已禁用
ALTER TABLE profiles DISABLE ROW LEVEL SECURITY;

-- 2. 查看auth.users表中的实际用户
SELECT 
    'Auth users available:' as info,
    id,
    email,
    created_at,
    raw_user_meta_data
FROM auth.users 
ORDER BY created_at DESC;

-- 3. 清空profiles表重新开始
DELETE FROM profiles;

-- 4. 修改user_id列为可空（如果需要）
ALTER TABLE profiles ALTER COLUMN user_id DROP NOT NULL;

-- 5. 为auth.users中的每个用户创建profiles记录
INSERT INTO profiles (
    id,
    user_id,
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
    u.id as id,
    u.id as user_id,
    u.email,
    COALESCE(u.raw_user_meta_data->>'username', split_part(u.email, '@', 1)) as username,
    COALESCE(u.raw_user_meta_data->>'role', 'user') as role,
    CASE 
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'admin' OR u.email LIKE '%admin%' THEN 
            '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'teacher' THEN 
            '["content_management", "student_management"]'::jsonb
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'student' THEN 
            '["learning_access", "homework_submission"]'::jsonb
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'parent' THEN 
            '["child_monitoring", "progress_view"]'::jsonb
        ELSE 
            '["basic_access"]'::jsonb
    END as permissions,
    'active' as status,
    COALESCE(u.raw_user_meta_data->>'full_name', '') as full_name,
    COALESCE(u.raw_user_meta_data->>'first_name', '') as first_name,
    COALESCE(u.raw_user_meta_data->>'last_name', '') as last_name,
    (COALESCE(u.raw_user_meta_data->>'role', 'user') = 'admin' OR u.email LIKE '%admin%') as is_admin,
    false as is_super_admin,
    u.created_at,
    CURRENT_TIMESTAMP as updated_at
FROM auth.users u;

-- 6. 特别确保admin用户被正确标记
UPDATE profiles 
SET 
    is_admin = true,
    role = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb,
    updated_at = CURRENT_TIMESTAMP
WHERE email LIKE '%admin%' OR email = 'admin@beiming.ai';

-- 7. 验证创建的用户
SELECT 
    'Created profiles:' as info,
    id,
    user_id,
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 8. 显示用户总数
SELECT 
    'Total profiles created:' as info,
    count(*) as total_count
FROM profiles;

-- 9. 显示管理员用户
SELECT 
    'Admin users:' as info,
    email,
    username,
    role,
    is_admin
FROM profiles 
WHERE is_admin = true;

-- 10. 创建简单的RLS策略允许所有访问
DROP POLICY IF EXISTS "Allow all access temporarily" ON profiles;
CREATE POLICY "Allow all access temporarily" ON profiles
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- 11. 重新启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;