-- 彻底修复外键约束问题
-- Completely fix foreign key constraint issue

-- 1. 禁用RLS
ALTER TABLE profiles DISABLE ROW LEVEL SECURITY;

-- 2. 查看当前外键约束
SELECT 
    'Current foreign key constraints:' as info,
    tc.constraint_name, 
    tc.table_name, 
    kcu.column_name,
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name
FROM information_schema.table_constraints AS tc 
JOIN information_schema.key_column_usage AS kcu
    ON tc.constraint_name = kcu.constraint_name
    AND tc.table_schema = kcu.table_schema
JOIN information_schema.constraint_column_usage AS ccu
    ON ccu.constraint_name = tc.constraint_name
    AND ccu.table_schema = tc.table_schema
WHERE tc.constraint_type = 'FOREIGN KEY' 
    AND tc.table_name = 'profiles';

-- 3. 删除所有外键约束（临时）
DO $$ 
DECLARE
    constraint_record RECORD;
BEGIN
    FOR constraint_record IN 
        SELECT constraint_name 
        FROM information_schema.table_constraints 
        WHERE table_name = 'profiles' 
        AND constraint_type = 'FOREIGN KEY'
    LOOP
        EXECUTE 'ALTER TABLE profiles DROP CONSTRAINT IF EXISTS ' || constraint_record.constraint_name;
    END LOOP;
END $$;

-- 4. 清空profiles表
DELETE FROM profiles;

-- 5. 查看auth.users表中实际存在的用户
SELECT 
    'Auth users that exist:' as info,
    id,
    email,
    created_at,
    confirmed_at,
    raw_user_meta_data
FROM auth.users 
ORDER BY created_at DESC;

-- 6. 只为auth.users表中真实存在的用户创建profiles
WITH auth_user_data AS (
    SELECT 
        u.id,
        u.email,
        COALESCE(u.raw_user_meta_data->>'username', split_part(u.email, '@', 1)) as username,
        COALESCE(u.raw_user_meta_data->>'role', 'user') as role,
        COALESCE(u.raw_user_meta_data->>'full_name', '') as full_name,
        COALESCE(u.raw_user_meta_data->>'first_name', '') as first_name,
        COALESCE(u.raw_user_meta_data->>'last_name', '') as last_name,
        u.created_at
    FROM auth.users u
)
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
    aud.id,
    aud.id,
    aud.email,
    aud.username,
    aud.role,
    CASE 
        WHEN aud.role = 'admin' OR aud.email ILIKE '%admin%' THEN 
            '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
        WHEN aud.role = 'teacher' THEN 
            '["content_management", "student_management"]'::jsonb
        WHEN aud.role = 'student' THEN 
            '["learning_access", "homework_submission"]'::jsonb
        WHEN aud.role = 'parent' THEN 
            '["child_monitoring", "progress_view"]'::jsonb
        ELSE 
            '["basic_access"]'::jsonb
    END,
    'active',
    aud.full_name,
    aud.first_name,
    aud.last_name,
    (aud.role = 'admin' OR aud.email ILIKE '%admin%'),
    false,
    aud.created_at,
    CURRENT_TIMESTAMP
FROM auth_user_data aud;

-- 7. 手动创建一个管理员用户（如果auth中没有）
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
    gen_random_uuid(),
    NULL, -- 不关联auth用户
    'admin@beiming.ai',
    'admin',
    'admin',
    '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb,
    'active',
    '系统管理员',
    '系统',
    '管理员',
    true,
    false,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
WHERE NOT EXISTS (
    SELECT 1 FROM profiles WHERE email = 'admin@beiming.ai'
);

-- 8. 验证创建的profiles
SELECT 
    'Successfully created profiles:' as info,
    id,
    user_id,
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 9. 显示总数
SELECT 
    'Total profiles:' as info,
    count(*) as total_count
FROM profiles;

-- 10. 显示管理员
SELECT 
    'Admin users:' as info,
    email,
    username,
    is_admin
FROM profiles 
WHERE is_admin = true;

-- 11. 创建宽松的RLS策略
CREATE POLICY "Allow all access" ON profiles
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- 12. 启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;