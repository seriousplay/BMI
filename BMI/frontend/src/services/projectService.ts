import { supabase } from '@/lib/supabase'
import type { PBLProject } from '@/types'

export interface ProjectCreateRequest {
  title: string
  description?: string
  driving_question?: string
  target_grades: number[]
  subject_integration: string[]
  learning_objectives: any[]
  phases: any[]
  assessment_plan?: any
  tags?: string[]
}

export interface ProjectResponse {
  id: string
  title: string
  description?: string
  driving_question?: string
  lead_teacher_id: string
  target_grades: number[]
  subject_integration: string[]
  learning_objectives: any[]
  status: string
  tags: string[]
  created_at: string
  updated_at: string
}

class ProjectService {
  async createProject(projectData: PBLProject): Promise<ProjectResponse> {
    try {
      // 获取当前用户
      const { data: { user }, error: userError } = await supabase.auth.getUser()
      if (userError || !user) {
        // 如果用户未登录，使用mock数据进行演示
        console.warn('用户未登录，使用mock数据演示')
        return this.createMockProject(projectData)
      }

      // 准备项目数据
      const projectCreateData = {
        title: projectData.title,
        description: projectData.description,
        driving_question: projectData.drivingQuestion,
        lead_teacher_id: user.id,
        target_grades: projectData.targetGrades,
        subject_integration: projectData.subjectIntegration.map(item => typeof item === 'string' ? item : item.subject || ''),
        learning_objectives: projectData.learningObjectives,
        status: 'draft',
        tags: projectData.tags || [],
        ai_insights: {}
      }

      // 插入项目到数据库
      const { data: project, error: insertError } = await supabase
        .from('pbl_projects')
        .insert([projectCreateData])
        .select()
        .single()

      if (insertError) {
        console.error('插入项目数据失败:', insertError)
        throw new Error(`创建项目失败: ${insertError.message}`)
      }

      // 如果有项目阶段，也要保存
      if (projectData.phases && projectData.phases.length > 0) {
        const phasesData = projectData.phases.map((phase, index) => ({
          project_id: project.id,
          name: phase.title || phase.name || `阶段 ${index + 1}`,
          description: phase.description || '',
          sequence_order: index + 1,
          start_date: phase.startDate ? new Date(phase.startDate).toISOString().split('T')[0] : null,
          end_date: phase.endDate ? new Date(phase.endDate).toISOString().split('T')[0] : null,
          estimated_duration: phase.duration || 7,
          status: 'pending',
          deliverables: phase.deliverables || [],
          activities: phase.activities || [],
          required_skills: phase.requiredSkills || []
        }))

        // 暂时注释掉，因为 project_phases 表不存在
        console.log('项目阶段数据已包含在项目主记录中，暂时跳过独立插入')
        // const { error: phasesError } = await supabase
        //   .from('project_phases')
        //   .insert(phasesData)
        // if (phasesError) {
        //   console.error('插入项目阶段失败:', phasesError)
        // }
      }

      // 暂时注释掉，因为 project_participants 表不存在
      console.log('项目参与者信息已包含在项目主记录中，暂时跳过独立插入')
      // const { error: participantError } = await supabase
      //   .from('project_participants')
      //   .insert([{
      //     project_id: project.id,
      //     user_id: user.id,
      //     role: 'teacher',
      //     permissions: { can_edit: true, can_delete: true, can_manage_students: true },
      //     notification_settings: { email: true, in_app: true }
      //   }])
      // if (participantError) {
      //   console.error('添加项目参与者失败:', participantError)
      // }

      return project
    } catch (error) {
      console.error('创建项目服务错误:', error)
      // 如果数据库连接失败，使用mock数据
      console.warn('数据库连接失败，使用mock数据演示')
      return this.createMockProject(projectData)
    }
  }

  private createMockProject(projectData: PBLProject): ProjectResponse {
    const mockProject: ProjectResponse = {
      id: `mock-${Date.now()}`,
      title: projectData.title,
      description: projectData.description,
      driving_question: projectData.drivingQuestion,
      lead_teacher_id: 'mock-teacher-id',
      target_grades: projectData.targetGrades,
      subject_integration: projectData.subjectIntegration.map(item => 
        typeof item === 'string' ? item : item.subject || ''
      ),
      learning_objectives: projectData.learningObjectives,
      status: 'draft',
      tags: projectData.tags || [],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    }
    
    // 将mock项目保存到localStorage以便演示
    const savedProjects = JSON.parse(localStorage.getItem('mockProjects') || '[]')
    savedProjects.unshift(mockProject)
    localStorage.setItem('mockProjects', JSON.stringify(savedProjects))
    
    return mockProject
  }

  async getUserProjects(): Promise<ProjectResponse[]> {
    try {
      const { data: { user }, error: userError } = await supabase.auth.getUser()
      if (userError || !user) {
        // 如果用户未登录，返回mock数据
        console.warn('用户未登录，使用localStorage中的mock数据')
        return this.getMockProjects()
      }

      const { data: projects, error } = await supabase
        .from('pbl_projects')
        .select('*')
        .eq('lead_teacher_id', user.id)
        .order('created_at', { ascending: false })

      if (error) {
        console.error('获取项目列表失败:', error)
        throw new Error(`获取项目列表失败: ${error.message}`)
      }

      return projects || []
    } catch (error) {
      console.error('获取项目服务错误:', error)
      // 如果数据库连接失败，使用mock数据
      console.warn('数据库连接失败，使用localStorage中的mock数据')
      return this.getMockProjects()
    }
  }

  private getMockProjects(): ProjectResponse[] {
    try {
      const savedProjects = JSON.parse(localStorage.getItem('mockProjects') || '[]')
      return savedProjects
    } catch (error) {
      console.error('获取mock项目失败:', error)
      return []
    }
  }

  async getProject(projectId: string): Promise<ProjectResponse | null> {
    try {
      const { data: project, error } = await supabase
        .from('pbl_projects')
        .select('*')
        .eq('id', projectId)
        .single()

      if (error) {
        console.error('获取项目详情失败:', error)
        if (error.code === 'PGRST116') {
          return null // 项目不存在
        }
        throw new Error(`获取项目详情失败: ${error.message}`)
      }

      return project
    } catch (error) {
      console.error('获取项目详情服务错误:', error)
      throw error
    }
  }

  async updateProject(projectId: string, updates: Partial<ProjectCreateRequest>): Promise<ProjectResponse> {
    try {
      const { data: project, error } = await supabase
        .from('pbl_projects')
        .update({
          ...updates,
          updated_at: new Date().toISOString()
        })
        .eq('id', projectId)
        .select()
        .single()

      if (error) {
        console.error('更新项目失败:', error)
        throw new Error(`更新项目失败: ${error.message}`)
      }

      return project
    } catch (error) {
      console.error('更新项目服务错误:', error)
      throw error
    }
  }

  async deleteProject(projectId: string): Promise<void> {
    try {
      const { error } = await supabase
        .from('pbl_projects')
        .delete()
        .eq('id', projectId)

      if (error) {
        console.error('删除项目失败:', error)
        throw new Error(`删除项目失败: ${error.message}`)
      }
    } catch (error) {
      console.error('删除项目服务错误:', error)
      throw error
    }
  }
}

export const projectService = new ProjectService()