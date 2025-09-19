-- 创建初始用户数据 - 解决profiles表为空的问题
-- Create initial user data - Fix empty profiles table issue

-- 1. 确保RLS已禁用（便于插入初始数据）
ALTER TABLE profiles DISABLE ROW LEVEL SECURITY;

-- 2. 查看auth.users表中的用户
SELECT 
    'Auth users:' as info,
    id,
    email,
    created_at,
    raw_user_meta_data
FROM auth.users 
ORDER BY created_at DESC;

-- 3. 手动创建管理员用户profile（如果不存在）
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
    admin_level,
    created_at,
    updated_at
) VALUES (
    '171ca9c8-02a6-460a-b3c2-75692395531b',
    '171ca9c8-02a6-460a-b3c2-75692395531b',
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
    'admin',
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
) ON CONFLICT (id) DO UPDATE SET
    is_admin = true,
    role = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb,
    updated_at = CURRENT_TIMESTAMP;

-- 4. 为auth.users表中的所有用户创建对应的profiles记录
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
    u.id,
    u.id,
    u.email,
    COALESCE(u.raw_user_meta_data->>'username', split_part(u.email, '@', 1)),
    COALESCE(u.raw_user_meta_data->>'role', 'user'),
    CASE 
        WHEN COALESCE(u.raw_user_meta_data->>'role', 'user') = 'admin' THEN 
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
    COALESCE(u.raw_user_meta_data->>'role', 'user') = 'admin',
    false,
    u.created_at,
    CURRENT_TIMESTAMP
FROM auth.users u
WHERE NOT EXISTS (
    SELECT 1 FROM profiles p WHERE p.id = u.id
);

-- 5. 验证创建的用户
SELECT 
    'Created profiles:' as info,
    email,
    username,
    role,
    is_admin,
    created_at
FROM profiles 
ORDER BY created_at DESC;

-- 6. 显示用户总数
SELECT 
    'Total profiles count:' as info,
    count(*) as total_count
FROM profiles;

-- 7. 创建简单的RLS策略（避免递归）
CREATE POLICY "Allow all access temporarily" ON profiles
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- 8. 重新启用RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;