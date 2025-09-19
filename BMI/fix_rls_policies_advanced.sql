-- 高级RLS策略修复 - 基于profiles表内的角色信息
-- Advanced RLS policy fix - Based on role information in profiles table

-- 1. 删除现有的临时策略
-- Drop existing temporary policies
DROP POLICY IF EXISTS "Temp: Allow authenticated users to view profiles" ON profiles;
DROP POLICY IF EXISTS "Temp: Allow authenticated users to manage profiles" ON profiles;
DROP POLICY IF EXISTS "Users can insert own profile" ON profiles;
DROP POLICY IF EXISTS "Users can view own profile" ON profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON profiles;

-- 2. 创建基于profiles表角色的高级策略
-- Create advanced policies based on profiles table roles

-- 允许任何认证用户插入自己的记录
CREATE POLICY "Allow authenticated users to insert own profile" ON profiles
    FOR INSERT 
    WITH CHECK (auth.uid() = id);

-- 允许用户查看自己的记录
CREATE POLICY "Users can view own profile" ON profiles
    FOR SELECT 
    USING (auth.uid() = id);

-- 允许用户更新自己的记录
CREATE POLICY "Users can update own profile" ON profiles
    FOR UPDATE 
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- 允许管理员查看所有记录（基于profiles表中的is_admin字段）
CREATE POLICY "Admins can view all profiles" ON profiles
    FOR SELECT 
    USING (
        -- 如果当前用户在profiles表中标记为管理员
        EXISTS (
            SELECT 1 FROM profiles admin_profile
            WHERE admin_profile.id = auth.uid() 
            AND admin_profile.is_admin = true
        )
        OR
        -- 或者如果是查看自己的记录
        auth.uid() = id
    );

-- 允许管理员管理所有记录（插入、更新、删除）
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

-- 3. 创建一个函数来检查用户是否为管理员
-- Create a function to check if a user is admin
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

-- 4. 创建一个视图来安全地获取用户信息
-- Create a view to safely get user information
CREATE OR REPLACE VIEW user_profiles_view AS
SELECT 
    p.id,
    p.email,
    p.username,
    p.role,
    p.permissions,
    p.status,
    p.full_name,
    p.first_name,
    p.last_name,
    p.is_admin,
    p.is_super_admin,
    p.admin_level,
    p.last_login_at,
    p.created_at,
    p.updated_at
FROM profiles p
WHERE 
    -- 用户可以看到自己的记录
    p.id = auth.uid()
    OR
    -- 管理员可以看到所有记录
    is_admin_user();

-- 5. 为视图创建RLS策略
-- Create RLS policy for the view
ALTER VIEW user_profiles_view OWNER TO postgres;

-- 6. 创建触发器函数，在用户注册时自动创建profile
-- Create trigger function to automatically create profile on user registration
CREATE OR REPLACE FUNCTION handle_new_user() 
RETURNS TRIGGER AS $$
BEGIN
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
        is_super_admin
    )
    VALUES (
        NEW.id,
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'username', split_part(NEW.email, '@', 1)),
        COALESCE(NEW.raw_user_meta_data->>'role', 'user'),
        COALESCE((NEW.raw_user_meta_data->>'permissions')::jsonb, '[]'::jsonb),
        'active',
        COALESCE(NEW.raw_user_meta_data->>'full_name', ''),
        COALESCE(NEW.raw_user_meta_data->>'first_name', ''),
        COALESCE(NEW.raw_user_meta_data->>'last_name', ''),
        COALESCE((NEW.raw_user_meta_data->>'is_admin')::boolean, false),
        COALESCE((NEW.raw_user_meta_data->>'is_super_admin')::boolean, false)
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 7. 创建触发器
-- Create trigger
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE PROCEDURE handle_new_user();

-- 8. 创建函数来更新最后登录时间
-- Create function to update last login time
CREATE OR REPLACE FUNCTION update_last_login()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.last_sign_in_at IS DISTINCT FROM OLD.last_sign_in_at THEN
        UPDATE profiles 
        SET last_login_at = NEW.last_sign_in_at,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = NEW.id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 9. 创建登录触发器
-- Create login trigger
DROP TRIGGER IF EXISTS on_auth_user_login ON auth.users;
CREATE TRIGGER on_auth_user_login
    AFTER UPDATE ON auth.users
    FOR EACH ROW EXECUTE PROCEDURE update_last_login();

-- 10. 手动为现有的管理员用户设置is_admin标志
-- Manually set is_admin flag for existing admin user
UPDATE profiles 
SET is_admin = true,
    role = 'admin',
    admin_level = 'admin',
    permissions = '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb
WHERE email = 'admin@beiming.ai';

-- 11. 显示当前策略状态
-- Show current policy status
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd,
    qual,
    with_check
FROM pg_policies 
WHERE tablename = 'profiles';

-- 12. 验证管理员权限
-- Verify admin permissions
SELECT 
    email,
    username,
    role,
    is_admin,
    permissions
FROM profiles 
WHERE is_admin = true;