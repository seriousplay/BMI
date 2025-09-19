-- 北冥智学 PBL项目表创建脚本
-- Bei Ming Intelligence PBL Project Table Creation Script
-- 请在Supabase SQL编辑器中执行此脚本

-- 创建项目状态枚举
DO $$ BEGIN
    CREATE TYPE project_status AS ENUM ('draft', 'planning', 'active', 'paused', 'completed', 'archived');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- 创建PBL项目表
CREATE TABLE IF NOT EXISTS public.pbl_projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(500) NOT NULL,
    description TEXT,
    driving_question TEXT,
    
    -- 基本信息
    lead_teacher_id UUID NOT NULL,
    target_grades INTEGER[],
    subject_integration TEXT[],
    
    -- 项目时间线
    start_date DATE,
    end_date DATE,
    estimated_duration INTEGER, -- 预计周数
    
    -- 学习目标
    learning_objectives JSONB DEFAULT '[]'::jsonb,
    
    -- 项目状态和元数据
    status project_status DEFAULT 'draft',
    tags TEXT[],
    difficulty_level INTEGER DEFAULT 1 CHECK (difficulty_level BETWEEN 1 AND 5),
    
    -- AI相关
    ai_insights JSONB DEFAULT '{}'::jsonb,
    template_id UUID, -- 如果基于模板创建
    
    -- 时间戳
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 启用RLS (Row Level Security)
ALTER TABLE public.pbl_projects ENABLE ROW LEVEL SECURITY;

-- 创建RLS策略
DROP POLICY IF EXISTS "Users can view their own projects" ON public.pbl_projects;
CREATE POLICY "Users can view their own projects" ON public.pbl_projects
    FOR SELECT USING (lead_teacher_id = auth.uid());

DROP POLICY IF EXISTS "Users can create projects" ON public.pbl_projects;
CREATE POLICY "Users can create projects" ON public.pbl_projects
    FOR INSERT WITH CHECK (lead_teacher_id = auth.uid());

DROP POLICY IF EXISTS "Users can update their own projects" ON public.pbl_projects;
CREATE POLICY "Users can update their own projects" ON public.pbl_projects
    FOR UPDATE USING (lead_teacher_id = auth.uid());

DROP POLICY IF EXISTS "Users can delete their own projects" ON public.pbl_projects;
CREATE POLICY "Users can delete their own projects" ON public.pbl_projects
    FOR DELETE USING (lead_teacher_id = auth.uid());

-- 创建索引提高查询性能
CREATE INDEX IF NOT EXISTS idx_pbl_projects_lead_teacher ON public.pbl_projects(lead_teacher_id);
CREATE INDEX IF NOT EXISTS idx_pbl_projects_status ON public.pbl_projects(status);
CREATE INDEX IF NOT EXISTS idx_pbl_projects_dates ON public.pbl_projects(start_date, end_date);

-- 创建更新时间戳触发器
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

DROP TRIGGER IF EXISTS update_pbl_projects_updated_at ON public.pbl_projects;
CREATE TRIGGER update_pbl_projects_updated_at 
    BEFORE UPDATE ON public.pbl_projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 插入一些测试数据（可选）
-- 注意：你需要替换lead_teacher_id为真实的用户ID
/*
INSERT INTO public.pbl_projects (
    title, 
    description, 
    driving_question, 
    lead_teacher_id, 
    target_grades, 
    subject_integration, 
    learning_objectives,
    tags
) VALUES (
    '环保科技创新项目',
    '学生通过科技手段探索环境保护解决方案',
    '如何利用科技创新解决环境污染问题？',
    '00000000-0000-0000-0000-000000000000', -- 替换为真实用户ID
    ARRAY[7, 8, 9],
    ARRAY['科学', '技术', '数学', '环境'],
    '[
        {"objective": "理解环境污染的成因和影响", "level": "理解"},
        {"objective": "设计科技解决方案", "level": "创造"},
        {"objective": "评估解决方案的可行性", "level": "评价"}
    ]'::jsonb,
    ARRAY['环保', '科技', '创新', 'STEM']
);
*/

-- 验证表创建
SELECT 'PBL项目表创建成功！' as message;
SELECT table_name, column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'pbl_projects' 
ORDER BY ordinal_position;