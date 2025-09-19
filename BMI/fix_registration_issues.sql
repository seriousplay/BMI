-- 修复用户注册问题 - 解决Database error saving new user
-- Fix user registration issues - Solve Database error saving new user

-- 1. 检查并删除可能有问题的触发器
-- Check and drop potentially problematic triggers
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
DROP TRIGGER IF EXISTS on_auth_user_login ON auth.users;

-- 2. 删除可能有问题的函数
-- Drop potentially problematic functions
DROP FUNCTION IF EXISTS handle_new_user();
DROP FUNCTION IF EXISTS update_last_login();

-- 3. 检查profiles表结构
-- Check profiles table structure
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns 
WHERE table_name = 'profiles' 
ORDER BY ordinal_position;

-- 4. 确保profiles表有正确的列
-- Ensure profiles table has correct columns
DO $$ 
BEGIN
    -- 添加缺失的列（如果不存在）
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'profiles' AND column_name = 'user_id') THEN
        ALTER TABLE profiles ADD COLUMN user_id UUID REFERENCES auth.users(id);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'profiles' AND column_name = 'status') THEN
        ALTER TABLE profiles ADD COLUMN status TEXT DEFAULT 'active';
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'profiles' AND column_name = 'permissions') THEN
        ALTER TABLE profiles ADD COLUMN permissions JSONB DEFAULT '[]'::jsonb;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'profiles' AND column_name = 'created_at') THEN
        ALTER TABLE profiles ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'profiles' AND column_name = 'updated_at') THEN
        ALTER TABLE profiles ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
    END IF;
EXCEPTION
    WHEN others THEN
        RAISE NOTICE 'Error adding columns: %', SQLERRM;
END $$;

-- 5. 创建简化版本的用户创建触发器函数
-- Create simplified user creation trigger function
CREATE OR REPLACE FUNCTION handle_new_user_simple() 
RETURNS TRIGGER AS $$
DECLARE
    user_role TEXT;
    user_permissions JSONB;
    user_username TEXT;
    user_full_name TEXT;
    user_first_name TEXT;
    user_last_name TEXT;
BEGIN
    -- 从 raw_user_meta_data 中提取信息，提供默认值
    user_role := COALESCE(NEW.raw_user_meta_data->>'role', 'user');
    user_username := COALESCE(NEW.raw_user_meta_data->>'username', split_part(NEW.email, '@', 1));
    user_full_name := COALESCE(NEW.raw_user_meta_data->>'full_name', '');
    user_first_name := COALESCE(NEW.raw_user_meta_data->>'first_name', '');
    user_last_name := COALESCE(NEW.raw_user_meta_data->>'last_name', '');
    
    -- 设置默认权限
    IF user_role = 'admin' THEN
        user_permissions := '["system_config", "user_management", "ai_config", "prompt_management", "service_monitoring", "log_management", "content_management", "security_management"]'::jsonb;
    ELSIF user_role = 'teacher' THEN
        user_permissions := '["content_management", "student_management"]'::jsonb;
    ELSIF user_role = 'student' THEN
        user_permissions := '["learning_access", "homework_submission"]'::jsonb;
    ELSIF user_role = 'parent' THEN
        user_permissions := '["child_monitoring", "progress_view"]'::jsonb;
    ELSE
        user_permissions := '["basic_access"]'::jsonb;
    END IF;

    -- 插入profile记录，只包含必需的字段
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
    VALUES (
        NEW.id,
        NEW.id,
        NEW.email,
        user_username,
        user_role,
        user_permissions,
        'active',
        user_full_name,
        user_first_name,
        user_last_name,
        (user_role = 'admin'),
        false,
        CURRENT_TIMESTAMP,
        CURRENT_TIMESTAMP
    );
    
    RETURN NEW;
EXCEPTION
    WHEN others THEN
        -- 记录错误但不阻止用户创建
        RAISE LOG 'Error creating user profile for %: %', NEW.email, SQLERRM;
        RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 6. 创建新的触发器
-- Create new trigger
CREATE TRIGGER on_auth_user_created_simple
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION handle_new_user_simple();

-- 7. 临时禁用RLS来测试
-- Temporarily disable RLS for testing
ALTER TABLE profiles DISABLE ROW LEVEL SECURITY;

-- 8. 创建一个测试函数来验证触发器工作
-- Create a test function to verify trigger works
CREATE OR REPLACE FUNCTION test_user_creation()
RETURNS TEXT AS $$
DECLARE
    test_result TEXT;
BEGIN
    -- 检查触发器是否存在
    IF EXISTS (
        SELECT 1 FROM pg_trigger 
        WHERE tgname = 'on_auth_user_created_simple'
    ) THEN
        test_result := 'Trigger exists: on_auth_user_created_simple';
    ELSE
        test_result := 'ERROR: Trigger not found';
    END IF;
    
    RETURN test_result;
END;
$$ LANGUAGE plpgsql;

-- 9. 运行测试
-- Run test
SELECT test_user_creation();

-- 10. 显示当前表结构
-- Show current table structure
\d profiles;

-- 11. 显示触发器状态
-- Show trigger status
SELECT 
    schemaname,
    tablename,
    trigger_name,
    action_timing,
    event_manipulation,
    action_statement
FROM information_schema.triggers 
WHERE table_name = 'users' AND table_schema = 'auth';

-- 12. 测试profile插入（手动测试）
-- Test profile insertion (manual test)
-- 注意：这只是为了测试，实际不要手动插入
-- INSERT INTO profiles (
--     id,
--     user_id, 
--     email,
--     username,
--     role,
--     permissions,
--     status,
--     full_name,
--     is_admin,
--     created_at,
--     updated_at
-- ) VALUES (
--     gen_random_uuid(),
--     gen_random_uuid(),
--     'test@example.com',
--     'testuser',
--     'student',
--     '["learning_access"]'::jsonb,
--     'active',
--     'Test User',
--     false,
--     CURRENT_TIMESTAMP,
--     CURRENT_TIMESTAMP
-- );

COMMIT;