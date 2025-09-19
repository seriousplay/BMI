#!/usr/bin/env python3
"""
创建Supabase数据库表的脚本
Create Supabase database tables script
"""

import os
import requests
import json

# Supabase配置
SUPABASE_URL = "https://cedbpohshlpcvkuuikwt.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY"
# 注意：在生产环境中，需要使用service_role key来执行DDL操作

# 创建PBL项目表的SQL
CREATE_PBL_PROJECTS_SQL = """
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

-- 启用RLS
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

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_pbl_projects_lead_teacher ON public.pbl_projects(lead_teacher_id);
CREATE INDEX IF NOT EXISTS idx_pbl_projects_status ON public.pbl_projects(status);
CREATE INDEX IF NOT EXISTS idx_pbl_projects_dates ON public.pbl_projects(start_date, end_date);

-- 创建更新时间触发器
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
"""

def execute_sql_via_rest_api(sql_query):
    """通过REST API执行SQL查询"""
    try:
        # 使用Supabase REST API的rpc功能
        url = f"{SUPABASE_URL}/rest/v1/rpc/exec_sql"
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "sql": sql_query
        }
        
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            print("✅ SQL executed successfully")
            return True
        else:
            print(f"❌ SQL execution failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error executing SQL: {e}")
        return False

def check_table_exists():
    """检查表是否存在"""
    try:
        url = f"{SUPABASE_URL}/rest/v1/pbl_projects"
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
        }
        
        # 尝试查询表，如果表不存在会返回404
        response = requests.get(f"{url}?select=id&limit=1", headers=headers)
        
        if response.status_code == 200:
            print("✅ pbl_projects表已存在")
            return True
        elif response.status_code == 404:
            print("❌ pbl_projects表不存在")
            return False
        else:
            print(f"🤔 未知状态: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 检查表存在性时出错: {e}")
        return False

def create_test_project():
    """创建一个测试项目"""
    try:
        url = f"{SUPABASE_URL}/rest/v1/pbl_projects"
        headers = {
            "apikey": SUPABASE_ANON_KEY,
            "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        
        test_project = {
            "title": "测试项目 - 环保科技创新",
            "description": "这是一个测试项目，用于验证PBL系统功能",
            "driving_question": "如何利用科技手段解决环境污染问题？",
            "lead_teacher_id": "00000000-0000-0000-0000-000000000000",  # 临时测试ID
            "target_grades": [7, 8, 9],
            "subject_integration": ["科学", "技术", "数学"],
            "learning_objectives": [
                {
                    "objective": "理解环境污染的成因",
                    "level": "理解"
                },
                {
                    "objective": "设计科技解决方案",
                    "level": "创造"
                }
            ],
            "tags": ["环保", "科技", "创新"],
            "difficulty_level": 3
        }
        
        response = requests.post(url, headers=headers, json=test_project)
        
        if response.status_code == 201:
            print("✅ 测试项目创建成功")
            print(f"Project data: {response.json()}")
            return True
        else:
            print(f"❌ 测试项目创建失败: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 创建测试项目时出错: {e}")
        return False

def main():
    print("🚀 开始创建Supabase数据库表...")
    
    # 1. 检查表是否已存在
    print("\n1. 检查表是否存在...")
    table_exists = check_table_exists()
    
    if table_exists:
        print("✅ 表已存在，跳过创建步骤")
    else:
        print("\n2. 创建数据库表...")
        print("⚠️ 注意：由于权限限制，可能无法通过REST API创建表")
        print("   请手动在Supabase控制台的SQL编辑器中执行SQL")
        print("\n📋 SQL脚本:")
        print("-" * 50)
        print(CREATE_PBL_PROJECTS_SQL)
        print("-" * 50)
        
        # 尝试执行（可能会因权限问题失败）
        # success = execute_sql_via_rest_api(CREATE_PBL_PROJECTS_SQL)
        # if not success:
        #     print("❌ 自动创建失败，请手动执行上述SQL")
    
    # 3. 再次检查表
    print("\n3. 再次检查表状态...")
    final_check = check_table_exists()
    
    if final_check:
        print("\n4. 创建测试项目...")
        create_test_project()
    
    print("\n🎉 脚本执行完成!")

if __name__ == "__main__":
    main()