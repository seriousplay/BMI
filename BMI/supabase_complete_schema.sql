-- 北冥智学 完整数据库表结构
-- Bei Ming Intelligence Complete Database Schema
-- 在Supabase SQL编辑器中执行

-- 创建枚举类型
DO $$ BEGIN
    CREATE TYPE project_status AS ENUM ('draft', 'planning', 'active', 'paused', 'completed', 'archived');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE project_phase_status AS ENUM ('pending', 'active', 'completed', 'overdue');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- 1. PBL项目表（已存在，跳过）
-- pbl_projects 表已经创建

-- 2. 项目阶段表
CREATE TABLE IF NOT EXISTS public.project_phases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    
    name VARCHAR(200) NOT NULL,
    description TEXT,
    sequence_order INTEGER NOT NULL,
    
    -- 时间安排
    start_date DATE,
    end_date DATE,
    estimated_duration INTEGER, -- 天数
    
    -- 阶段状态
    status project_phase_status DEFAULT 'pending',
    
    -- 交付物和活动
    deliverables JSONB DEFAULT '[]'::jsonb,
    activities JSONB DEFAULT '[]'::jsonb,
    required_skills TEXT[],
    
    -- 时间戳
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. 项目参与者表
CREATE TABLE IF NOT EXISTS public.project_participants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    user_id UUID NOT NULL,
    
    role VARCHAR(50) NOT NULL, -- 'teacher', 'student', 'mentor', 'observer'
    join_date DATE DEFAULT CURRENT_DATE,
    leave_date DATE,
    
    -- 权限和设置
    permissions JSONB DEFAULT '{}'::jsonb,
    notification_settings JSONB DEFAULT '{}'::jsonb,
    
    -- 时间戳
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- 唯一约束：同一用户在同一项目中只能有一个角色
    UNIQUE(project_id, user_id)
);

-- 启用RLS
ALTER TABLE public.project_phases ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_participants ENABLE ROW LEVEL SECURITY;

-- 为project_phases创建RLS策略
DROP POLICY IF EXISTS "Users can view phases of their projects" ON public.project_phases;
CREATE POLICY "Users can view phases of their projects" ON public.project_phases
    FOR SELECT USING (
        project_id IN (
            SELECT id FROM public.pbl_projects WHERE lead_teacher_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "Users can manage phases of their projects" ON public.project_phases;
CREATE POLICY "Users can manage phases of their projects" ON public.project_phases
    FOR ALL USING (
        project_id IN (
            SELECT id FROM public.pbl_projects WHERE lead_teacher_id = auth.uid()
        )
    );

-- 为project_participants创建RLS策略
DROP POLICY IF EXISTS "Users can view participants of their projects" ON public.project_participants;
CREATE POLICY "Users can view participants of their projects" ON public.project_participants
    FOR SELECT USING (
        project_id IN (
            SELECT id FROM public.pbl_projects WHERE lead_teacher_id = auth.uid()
        )
    );

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_project_phases_project ON public.project_phases(project_id);
CREATE INDEX IF NOT EXISTS idx_project_phases_sequence ON public.project_phases(project_id, sequence_order);
CREATE INDEX IF NOT EXISTS idx_project_participants_project ON public.project_participants(project_id);
CREATE INDEX IF NOT EXISTS idx_project_participants_user ON public.project_participants(user_id);

-- 创建更新时间戳触发器
DROP TRIGGER IF EXISTS update_project_phases_updated_at ON public.project_phases;
CREATE TRIGGER update_project_phases_updated_at 
    BEFORE UPDATE ON public.project_phases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_project_participants_updated_at ON public.project_participants;
CREATE TRIGGER update_project_participants_updated_at 
    BEFORE UPDATE ON public.project_participants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 验证表创建
SELECT 'PBL数据库表结构创建完成！' as message;
SELECT 
    schemaname, 
    tablename,
    tableowner
FROM pg_tables 
WHERE tablename IN ('pbl_projects', 'project_phases', 'project_participants')
ORDER BY tablename;