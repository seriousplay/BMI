-- 北冥智学 Supabase 数据库表结构
-- Bei Ming Intelligence Supabase Database Schema

-- 启用必要的扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 用户类型枚举
CREATE TYPE user_role AS ENUM ('teacher', 'student', 'parent', 'admin');
CREATE TYPE assignment_status AS ENUM ('draft', 'active', 'ended');
CREATE TYPE course_status AS ENUM ('draft', 'published', 'archived');

-- 1. 用户表 (Users)
CREATE TABLE public.users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    role user_role NOT NULL DEFAULT 'student',
    encrypted_password VARCHAR(255),
    email_confirmed_at TIMESTAMP WITH TIME ZONE,
    invited_at TIMESTAMP WITH TIME ZONE,
    confirmation_token VARCHAR(255),
    confirmation_sent_at TIMESTAMP WITH TIME ZONE,
    recovery_token VARCHAR(255),
    recovery_sent_at TIMESTAMP WITH TIME ZONE,
    email_change_token VARCHAR(255),
    email_change VARCHAR(255),
    email_change_sent_at TIMESTAMP WITH TIME ZONE,
    last_sign_in_at TIMESTAMP WITH TIME ZONE,
    raw_app_meta_data JSONB,
    raw_user_meta_data JSONB,
    is_super_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. 用户档案表 (Profiles)
CREATE TABLE public.profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    avatar_url TEXT,
    phone VARCHAR(20),
    date_of_birth DATE,
    gender VARCHAR(10),
    address TEXT,
    school_id UUID,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. 学校表 (Schools)
CREATE TABLE public.schools (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    address TEXT,
    phone VARCHAR(20),
    email VARCHAR(255),
    principal_name VARCHAR(255),
    school_type VARCHAR(50), -- 小学/初中/高中
    established_year INTEGER,
    website TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. 班级表 (Classes)
CREATE TABLE public.classes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    grade VARCHAR(20) NOT NULL, -- 年级: 7年级, 8年级, 9年级等
    subject VARCHAR(50) NOT NULL, -- 学科: 数学, 语文, 英语等
    teacher_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    school_id UUID NOT NULL REFERENCES public.schools(id) ON DELETE CASCADE,
    student_count INTEGER DEFAULT 0,
    description TEXT,
    classroom_code VARCHAR(20) UNIQUE, -- 班级邀请码
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 5. 班级成员关系表 (Class Members)
CREATE TABLE public.class_members (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    class_id UUID NOT NULL REFERENCES public.classes(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE(class_id, student_id)
);

-- 6. 课程表 (Courses)
CREATE TABLE public.courses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    content JSONB, -- 课程内容，存储为JSON格式
    subject VARCHAR(50) NOT NULL,
    grade VARCHAR(20) NOT NULL,
    teacher_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    status course_status DEFAULT 'draft',
    duration INTEGER DEFAULT 45, -- 课程时长（分钟）
    difficulty_level INTEGER DEFAULT 1, -- 难度等级 1-5
    objectives JSONB, -- 学习目标
    materials JSONB, -- 教学材料
    tags TEXT[], -- 标签数组
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    cover_image_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 7. 作业表 (Assignments)
CREATE TABLE public.assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    instructions TEXT, -- 作业说明
    class_id UUID NOT NULL REFERENCES public.classes(id) ON DELETE CASCADE,
    teacher_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    course_id UUID REFERENCES public.courses(id) ON DELETE SET NULL,
    due_date TIMESTAMP WITH TIME ZONE NOT NULL,
    status assignment_status DEFAULT 'draft',
    total_points INTEGER DEFAULT 100,
    total_students INTEGER DEFAULT 0,
    submitted_count INTEGER DEFAULT 0,
    graded_count INTEGER DEFAULT 0,
    attachments JSONB, -- 附件信息
    rubric JSONB, -- 评分标准
    allow_late_submission BOOLEAN DEFAULT FALSE,
    late_penalty_percent INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 8. 作业提交表 (Submissions)
CREATE TABLE public.submissions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    assignment_id UUID NOT NULL REFERENCES public.assignments(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    content TEXT, -- 提交内容
    attachments JSONB, -- 附件信息
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_late BOOLEAN DEFAULT FALSE,
    grade INTEGER, -- 得分
    max_grade INTEGER, -- 满分
    feedback TEXT, -- 教师反馈
    graded_at TIMESTAMP WITH TIME ZONE,
    graded_by UUID REFERENCES public.users(id),
    status VARCHAR(20) DEFAULT 'submitted', -- submitted, graded, returned
    attempt_number INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(assignment_id, student_id, attempt_number)
);

-- 9. 学习进度表 (Learning Progress)
CREATE TABLE public.learning_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    class_id UUID NOT NULL REFERENCES public.classes(id) ON DELETE CASCADE,
    course_id UUID REFERENCES public.courses(id) ON DELETE SET NULL,
    subject VARCHAR(50) NOT NULL,
    progress_percent INTEGER DEFAULT 0, -- 进度百分比
    current_score NUMERIC(5,2) DEFAULT 0.00, -- 当前成绩
    average_score NUMERIC(5,2) DEFAULT 0.00, -- 平均成绩
    time_spent INTEGER DEFAULT 0, -- 学习时间（分钟）
    engagement_score INTEGER DEFAULT 0, -- 参与度评分 0-100
    last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    strengths JSONB, -- 优势领域
    weaknesses JSONB, -- 薄弱领域
    recommendations JSONB, -- AI推荐
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(student_id, class_id, subject)
);

-- 10. 分析数据表 (Analytics)
CREATE TABLE public.analytics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type VARCHAR(50) NOT NULL, -- class, course, assignment, student
    entity_id UUID NOT NULL,
    metric_type VARCHAR(50) NOT NULL, -- performance, engagement, progress
    metric_data JSONB NOT NULL, -- 分析数据
    date_range DATERANGE, -- 数据时间范围
    aggregation_level VARCHAR(20) DEFAULT 'daily', -- daily, weekly, monthly
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 创建索引以优化查询性能
CREATE INDEX idx_users_email ON public.users(email);
CREATE INDEX idx_users_role ON public.users(role);
CREATE INDEX idx_profiles_user_id ON public.profiles(user_id);
CREATE INDEX idx_classes_teacher_id ON public.classes(teacher_id);
CREATE INDEX idx_classes_school_id ON public.classes(school_id);
CREATE INDEX idx_class_members_class_id ON public.class_members(class_id);
CREATE INDEX idx_class_members_student_id ON public.class_members(student_id);
CREATE INDEX idx_courses_teacher_id ON public.courses(teacher_id);
CREATE INDEX idx_courses_subject_grade ON public.courses(subject, grade);
CREATE INDEX idx_assignments_class_id ON public.assignments(class_id);
CREATE INDEX idx_assignments_teacher_id ON public.assignments(teacher_id);
CREATE INDEX idx_submissions_assignment_id ON public.submissions(assignment_id);
CREATE INDEX idx_submissions_student_id ON public.submissions(student_id);
CREATE INDEX idx_learning_progress_student_id ON public.learning_progress(student_id);
CREATE INDEX idx_learning_progress_class_id ON public.learning_progress(class_id);
CREATE INDEX idx_analytics_entity ON public.analytics(entity_type, entity_id);

-- 设置行级安全策略 (Row Level Security)
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.schools ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.classes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.class_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.courses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.submissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.learning_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.analytics ENABLE ROW LEVEL SECURITY;

-- 创建基本的RLS策略
-- 用户只能查看和更新自己的档案
CREATE POLICY "Users can view own profile" ON public.profiles
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can update own profile" ON public.profiles
    FOR UPDATE USING (auth.uid() = user_id);

-- 教师可以查看自己的班级
CREATE POLICY "Teachers can view own classes" ON public.classes
    FOR SELECT USING (auth.uid() = teacher_id);

CREATE POLICY "Teachers can manage own classes" ON public.classes
    FOR ALL USING (auth.uid() = teacher_id);

-- 学生可以查看自己参加的班级
CREATE POLICY "Students can view joined classes" ON public.classes
    FOR SELECT USING (
        auth.uid() IN (
            SELECT student_id FROM public.class_members 
            WHERE class_id = id AND is_active = true
        )
    );

-- 教师可以管理自己班级的作业
CREATE POLICY "Teachers can manage class assignments" ON public.assignments
    FOR ALL USING (auth.uid() = teacher_id);

-- 学生可以查看和提交自己班级的作业
CREATE POLICY "Students can view class assignments" ON public.assignments
    FOR SELECT USING (
        class_id IN (
            SELECT class_id FROM public.class_members 
            WHERE student_id = auth.uid() AND is_active = true
        )
    );

-- 学生可以管理自己的作业提交
CREATE POLICY "Students can manage own submissions" ON public.submissions
    FOR ALL USING (auth.uid() = student_id);

-- 教师可以查看和评分自己班级的提交
CREATE POLICY "Teachers can view class submissions" ON public.submissions
    FOR SELECT USING (
        assignment_id IN (
            SELECT id FROM public.assignments WHERE teacher_id = auth.uid()
        )
    );

-- 创建触发器函数以自动更新 updated_at 字段
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为每个表添加更新时间戳触发器
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON public.users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_profiles_updated_at BEFORE UPDATE ON public.profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_schools_updated_at BEFORE UPDATE ON public.schools
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_classes_updated_at BEFORE UPDATE ON public.classes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_courses_updated_at BEFORE UPDATE ON public.courses
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_assignments_updated_at BEFORE UPDATE ON public.assignments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_submissions_updated_at BEFORE UPDATE ON public.submissions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_learning_progress_updated_at BEFORE UPDATE ON public.learning_progress
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_analytics_updated_at BEFORE UPDATE ON public.analytics
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 插入示例数据（开发环境使用）
-- 注意：在生产环境中应该删除这些示例数据

-- 示例学校
INSERT INTO public.schools (id, name, address, phone, school_type) VALUES
(uuid_generate_v4(), '北冥实验中学', '北京市海淀区中关村大街123号', '010-12345678', '初中'),
(uuid_generate_v4(), '智学国际学校', '上海市浦东新区张江高科技园区', '021-87654321', '九年一贯制');

-- 创建函数以生成班级邀请码
CREATE OR REPLACE FUNCTION generate_classroom_code()
RETURNS VARCHAR(20) AS $$
DECLARE
    code VARCHAR(20);
    done BOOLEAN := FALSE;
BEGIN
    WHILE NOT done LOOP
        code := UPPER(SUBSTRING(MD5(RANDOM()::TEXT) FROM 1 FOR 6));
        IF NOT EXISTS (SELECT 1 FROM public.classes WHERE classroom_code = code) THEN
            done := TRUE;
        END IF;
    END LOOP;
    RETURN code;
END;
$$ LANGUAGE plpgsql;