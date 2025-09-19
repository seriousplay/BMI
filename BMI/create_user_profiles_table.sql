-- 创建用户档案表用于管理员用户管理功能
-- Create user profiles table for admin user management functionality

-- 创建用户档案表
CREATE TABLE IF NOT EXISTS public.user_profiles (
    id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
    email TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'student',
    permissions TEXT[] DEFAULT '{}',
    username TEXT,
    full_name TEXT,
    first_name TEXT,
    last_name TEXT,
    is_admin BOOLEAN DEFAULT FALSE,
    is_super_admin BOOLEAN DEFAULT FALSE,
    admin_level TEXT,
    avatar_url TEXT,
    phone TEXT,
    bio TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 创建索引
CREATE INDEX IF NOT EXISTS user_profiles_email_idx ON public.user_profiles(email);
CREATE INDEX IF NOT EXISTS user_profiles_role_idx ON public.user_profiles(role);
CREATE INDEX IF NOT EXISTS user_profiles_is_admin_idx ON public.user_profiles(is_admin);

-- 启用行级安全策略 (RLS)
ALTER TABLE public.user_profiles ENABLE ROW LEVEL SECURITY;

-- 创建RLS策略
-- 1. 管理员可以查看所有用户
CREATE POLICY "Admins can view all users" ON public.user_profiles
    FOR SELECT USING (
        auth.uid() IN (
            SELECT id FROM public.user_profiles 
            WHERE is_admin = true OR is_super_admin = true
        )
    );

-- 2. 用户可以查看自己的档案
CREATE POLICY "Users can view own profile" ON public.user_profiles
    FOR SELECT USING (auth.uid() = id);

-- 3. 超级管理员可以插入新用户档案
CREATE POLICY "Super admins can insert profiles" ON public.user_profiles
    FOR INSERT WITH CHECK (
        auth.uid() IN (
            SELECT id FROM public.user_profiles 
            WHERE is_super_admin = true
        )
    );

-- 4. 管理员可以更新用户档案（除了超级管理员权限）
CREATE POLICY "Admins can update profiles" ON public.user_profiles
    FOR UPDATE USING (
        auth.uid() IN (
            SELECT id FROM public.user_profiles 
            WHERE is_admin = true OR is_super_admin = true
        )
    ) WITH CHECK (
        -- 防止普通管理员将用户提升为超级管理员
        CASE 
            WHEN auth.uid() IN (
                SELECT id FROM public.user_profiles 
                WHERE is_super_admin = true
            ) THEN true
            ELSE NOT (NEW.is_super_admin = true AND OLD.is_super_admin = false)
        END
    );

-- 5. 用户可以更新自己的基本信息（不包括权限相关字段）
CREATE POLICY "Users can update own basic info" ON public.user_profiles
    FOR UPDATE USING (auth.uid() = id)
    WITH CHECK (
        auth.uid() = id AND
        NEW.role = OLD.role AND
        NEW.permissions = OLD.permissions AND
        NEW.is_admin = OLD.is_admin AND
        NEW.is_super_admin = OLD.is_super_admin AND
        NEW.admin_level = OLD.admin_level
    );

-- 6. 超级管理员可以删除用户档案
CREATE POLICY "Super admins can delete profiles" ON public.user_profiles
    FOR DELETE USING (
        auth.uid() IN (
            SELECT id FROM public.user_profiles 
            WHERE is_super_admin = true
        ) AND
        -- 防止删除自己
        id != auth.uid()
    );

-- 创建函数：自动创建用户档案
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.user_profiles (
        id,
        email,
        role,
        username,
        full_name,
        first_name,
        last_name,
        is_admin,
        is_super_admin,
        admin_level
    )
    VALUES (
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'role', 'student'),
        COALESCE(NEW.raw_user_meta_data->>'username', split_part(NEW.email, '@', 1)),
        COALESCE(NEW.raw_user_meta_data->>'full_name', ''),
        COALESCE(NEW.raw_user_meta_data->>'first_name', ''),
        COALESCE(NEW.raw_user_meta_data->>'last_name', ''),
        COALESCE((NEW.raw_user_meta_data->>'is_admin')::boolean, false),
        COALESCE((NEW.raw_user_meta_data->>'is_super_admin')::boolean, false),
        COALESCE(NEW.raw_user_meta_data->>'admin_level', NEW.raw_user_meta_data->>'role', 'student')
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 创建触发器：在用户注册时自动创建档案
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- 创建函数：更新时间戳
CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建触发器：自动更新updated_at字段
CREATE TRIGGER handle_updated_at
    BEFORE UPDATE ON public.user_profiles
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

-- 插入初始管理员数据（如果不存在）
INSERT INTO public.user_profiles (
    id,
    email,
    role,
    permissions,
    username,
    full_name,
    first_name,
    last_name,
    is_admin,
    is_super_admin,
    admin_level
) VALUES
-- 这些ID需要替换为实际的用户ID，可以从auth.users表中获取
-- 这里先创建占位符记录
(
    '00000000-0000-0000-0000-000000000001'::uuid,
    'admin@beiming.ai',
    'admin',
    ARRAY['system_config', 'user_management', 'ai_config', 'prompt_management', 'service_monitoring', 'log_management'],
    'admin',
    '系统管理员',
    '系统',
    '管理员',
    true,
    false,
    'admin'
),
(
    '00000000-0000-0000-0000-000000000002'::uuid,
    'superadmin@beiming.ai',
    'super_admin',
    ARRAY['*'],
    'superadmin',
    '超级管理员',
    '超级',
    '管理员',
    true,
    true,
    'super_admin'
)
ON CONFLICT (id) DO NOTHING;

-- 添加注释
COMMENT ON TABLE public.user_profiles IS '用户档案表，存储用户的详细信息和权限';
COMMENT ON COLUMN public.user_profiles.id IS '用户ID，关联auth.users表';
COMMENT ON COLUMN public.user_profiles.email IS '用户邮箱';
COMMENT ON COLUMN public.user_profiles.role IS '用户角色：student, teacher, parent, admin, super_admin';
COMMENT ON COLUMN public.user_profiles.permissions IS '用户权限数组';
COMMENT ON COLUMN public.user_profiles.is_admin IS '是否为管理员';
COMMENT ON COLUMN public.user_profiles.is_super_admin IS '是否为超级管理员';
COMMENT ON COLUMN public.user_profiles.admin_level IS '管理员级别';