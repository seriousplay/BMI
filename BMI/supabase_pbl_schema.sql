-- 北冥智学 项目制学习 (PBL) 数据库表结构
-- Bei Ming Intelligence Project-Based Learning Database Schema

-- 项目状态枚举
CREATE TYPE project_status AS ENUM ('draft', 'planning', 'active', 'paused', 'completed', 'archived');
CREATE TYPE project_phase_status AS ENUM ('pending', 'active', 'completed', 'overdue');
CREATE TYPE assessment_type AS ENUM ('formative', 'summative', 'peer', 'self');

-- 1. 项目制学习项目表 (PBL Projects)
CREATE TABLE public.pbl_projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    description TEXT,
    driving_question TEXT,
    
    -- 基本信息
    lead_teacher_id UUID NOT NULL REFERENCES public.users(id),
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
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- 索引
    UNIQUE(id)
);

-- 2. 项目阶段表 (Project Phases)
CREATE TABLE public.project_phases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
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

-- 3. 项目里程碑表 (Project Milestones)
CREATE TABLE public.project_milestones (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    phase_id UUID REFERENCES public.project_phases(id) ON DELETE SET NULL,
    
    title VARCHAR(300) NOT NULL,
    description TEXT,
    
    -- 时间
    due_date DATE NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- 评估标准
    success_criteria JSONB DEFAULT '[]'::jsonb,
    assessment_methods TEXT[],
    
    -- 状态
    is_completed BOOLEAN DEFAULT FALSE,
    completion_percentage INTEGER DEFAULT 0 CHECK (completion_percentage BETWEEN 0 AND 100),
    
    -- 时间戳
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. 项目参与者表 (Project Participants)
CREATE TABLE public.project_participants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    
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

-- 5. 项目评估表 (Project Assessments)
CREATE TABLE public.project_assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    phase_id UUID REFERENCES public.project_phases(id) ON DELETE SET NULL,
    
    title VARCHAR(300) NOT NULL,
    description TEXT,
    type assessment_type NOT NULL,
    
    -- 评估配置
    rubric JSONB DEFAULT '{}'::jsonb,
    total_points INTEGER DEFAULT 100,
    weight_percentage DECIMAL(5,2) DEFAULT 100.00,
    
    -- 时间安排
    available_from TIMESTAMP WITH TIME ZONE,
    due_date TIMESTAMP WITH TIME ZONE,
    late_submission_allowed BOOLEAN DEFAULT TRUE,
    
    -- 设置
    allow_multiple_attempts BOOLEAN DEFAULT FALSE,
    show_results_immediately BOOLEAN DEFAULT TRUE,
    peer_assessment_enabled BOOLEAN DEFAULT FALSE,
    
    -- 状态
    is_published BOOLEAN DEFAULT FALSE,
    
    -- 时间戳
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 6. 项目健康监控表 (Project Health Metrics)
CREATE TABLE public.project_health_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    
    -- 参与度指标
    overall_health_score INTEGER DEFAULT 100 CHECK (overall_health_score BETWEEN 0 AND 100),
    engagement_level DECIMAL(5,2) DEFAULT 100.00,
    participation_rate DECIMAL(5,2) DEFAULT 100.00,
    
    -- 进度指标
    timeline_adherence DECIMAL(5,2) DEFAULT 100.00,
    milestone_completion_rate DECIMAL(5,2) DEFAULT 0.00,
    quality_score DECIMAL(5,2) DEFAULT 100.00,
    
    -- 协作指标
    team_collaboration_score DECIMAL(5,2) DEFAULT 100.00,
    communication_frequency INTEGER DEFAULT 0,
    conflict_incidents INTEGER DEFAULT 0,
    
    -- 风险警报
    risk_alerts JSONB DEFAULT '[]'::jsonb,
    improvement_suggestions JSONB DEFAULT '[]'::jsonb,
    
    -- 记录时间
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 7. 项目AI洞察表 (Project AI Insights)
CREATE TABLE public.project_ai_insights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID NOT NULL REFERENCES public.pbl_projects(id) ON DELETE CASCADE,
    
    insight_type VARCHAR(50) NOT NULL, -- 'recommendation', 'warning', 'optimization', 'prediction'
    title VARCHAR(500) NOT NULL,
    description TEXT,
    
    -- AI分析结果
    confidence_score DECIMAL(5,2) DEFAULT 0.00 CHECK (confidence_score BETWEEN 0.00 AND 100.00),
    impact_level VARCHAR(20) DEFAULT 'medium', -- 'low', 'medium', 'high'
    urgency_level INTEGER DEFAULT 5 CHECK (urgency_level BETWEEN 1 AND 10),
    
    -- 建议和数据
    actionable_suggestions JSONB DEFAULT '[]'::jsonb,
    supporting_data JSONB DEFAULT '{}'::jsonb,
    
    -- 状态
    is_acknowledged BOOLEAN DEFAULT FALSE,
    is_resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    
    -- 时间戳
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE
);

-- 创建索引以提高查询性能
CREATE INDEX idx_pbl_projects_lead_teacher ON public.pbl_projects(lead_teacher_id);
CREATE INDEX idx_pbl_projects_status ON public.pbl_projects(status);
CREATE INDEX idx_pbl_projects_dates ON public.pbl_projects(start_date, end_date);

CREATE INDEX idx_project_phases_project ON public.project_phases(project_id);
CREATE INDEX idx_project_phases_sequence ON public.project_phases(project_id, sequence_order);

CREATE INDEX idx_project_milestones_project ON public.project_milestones(project_id);
CREATE INDEX idx_project_milestones_due_date ON public.project_milestones(due_date);

CREATE INDEX idx_project_participants_project ON public.project_participants(project_id);
CREATE INDEX idx_project_participants_user ON public.project_participants(user_id);

CREATE INDEX idx_project_assessments_project ON public.project_assessments(project_id);
CREATE INDEX idx_project_assessments_due_date ON public.project_assessments(due_date);

CREATE INDEX idx_project_health_metrics_project ON public.project_health_metrics(project_id);
CREATE INDEX idx_project_health_metrics_recorded ON public.project_health_metrics(recorded_at);

CREATE INDEX idx_project_ai_insights_project ON public.project_ai_insights(project_id);
CREATE INDEX idx_project_ai_insights_type ON public.project_ai_insights(insight_type);

-- 行级安全策略 (RLS)
ALTER TABLE public.pbl_projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_phases ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_milestones ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_participants ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_health_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_ai_insights ENABLE ROW LEVEL SECURITY;

-- 项目访问策略：用户只能看到自己参与的项目
CREATE POLICY "Users can view projects they participate in" ON public.pbl_projects
    FOR SELECT USING (
        id IN (
            SELECT project_id FROM public.project_participants 
            WHERE user_id = auth.uid()
        )
    );

CREATE POLICY "Teachers can create projects" ON public.pbl_projects
    FOR INSERT WITH CHECK (
        auth.uid() = lead_teacher_id AND
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid() AND role IN ('teacher', 'admin')
        )
    );

CREATE POLICY "Lead teachers can update their projects" ON public.pbl_projects
    FOR UPDATE USING (
        auth.uid() = lead_teacher_id
    );

-- 项目阶段策略：与项目策略一致
CREATE POLICY "Users can view phases of their projects" ON public.project_phases
    FOR SELECT USING (
        project_id IN (
            SELECT project_id FROM public.project_participants 
            WHERE user_id = auth.uid()
        )
    );

-- 触发器：自动更新updated_at字段
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_pbl_projects_updated_at BEFORE UPDATE ON public.pbl_projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_project_phases_updated_at BEFORE UPDATE ON public.project_phases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_project_milestones_updated_at BEFORE UPDATE ON public.project_milestones
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_project_participants_updated_at BEFORE UPDATE ON public.project_participants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_project_assessments_updated_at BEFORE UPDATE ON public.project_assessments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();