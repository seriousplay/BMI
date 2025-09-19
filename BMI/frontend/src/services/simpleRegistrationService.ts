/**
 * 简化注册服务 - 避免数据库触发器问题
 * Simplified Registration Service - Avoid database trigger issues
 */

import { supabase } from '@/lib/supabase'

export interface SimpleRegistrationData {
  email: string
  password: string
  username: string
  fullName: string
  firstName: string
  lastName: string
  role?: string
  permissions?: string[]
}

export interface SimpleRegistrationResult {
  success: boolean
  message: string
  user?: any
  profile?: any
  errors: string[]
}

class SimpleRegistrationService {
  /**
   * 简化的用户注册 - 分步骤执行以避免触发器问题
   */
  async registerUser(registrationData: SimpleRegistrationData): Promise<SimpleRegistrationResult> {
    try {
      console.log('🚀 [SimpleRegistrationService] 开始注册用户:', registrationData.email)

      // 步骤1: 使用最简单的方式注册用户，不包含复杂的metadata
      console.log('📝 [SimpleRegistrationService] 步骤1: 创建Auth用户...')
      
      const { data: authData, error: authError } = await supabase.auth.signUp({
        email: registrationData.email,
        password: registrationData.password,
        options: {
          data: {
            username: registrationData.username
          }
        }
      })

      if (authError) {
        console.error('❌ [SimpleRegistrationService] Auth注册失败:', authError)
        return {
          success: false,
          message: `注册失败: ${authError.message}`,
          errors: [authError.message]
        }
      }

      console.log('✅ [SimpleRegistrationService] Auth注册成功')

      // 步骤2: 等待一点时间，然后手动创建profile
      if (authData.user) {
        console.log('📝 [SimpleRegistrationService] 步骤2: 手动创建Profile...')
        
        try {
          const profileResult = await this.createProfileManually(authData.user, registrationData)
          
          if (profileResult.success) {
            console.log('✅ [SimpleRegistrationService] Profile创建成功')
          } else {
            console.warn('⚠️  [SimpleRegistrationService] Profile创建失败但Auth成功')
          }

          return {
            success: true,
            message: '用户注册成功',
            user: authData.user,
            profile: profileResult.profile,
            errors: profileResult.success ? [] : [`Profile创建警告: ${profileResult.message}`]
          }

        } catch (profileError) {
          console.error('💥 [SimpleRegistrationService] Profile创建异常:', profileError)
          
          // Auth成功但Profile失败时，仍然返回成功，但带警告
          return {
            success: true,
            message: '用户注册成功，Profile创建稍后补充',
            user: authData.user,
            errors: [`Profile创建失败: ${profileError}`]
          }
        }
      }

      return {
        success: true,
        message: '用户注册成功，等待邮箱验证',
        user: authData.user,
        errors: []
      }

    } catch (error) {
      console.error('💥 [SimpleRegistrationService] 注册异常:', error)
      return {
        success: false,
        message: `注册异常: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 手动创建用户Profile记录
   */
  private async createProfileManually(user: any, registrationData: SimpleRegistrationData): Promise<{
    success: boolean
    message: string
    profile?: any
  }> {
    try {
      // 准备权限
      const permissions = this.getDefaultPermissions(registrationData.role || 'user')
      
      // 准备profile数据
      const profileData = {
        id: user.id,
        user_id: user.id,
        email: user.email,
        username: registrationData.username,
        role: registrationData.role || 'user',
        permissions: permissions,
        status: 'active',
        full_name: registrationData.fullName,
        first_name: registrationData.firstName,
        last_name: registrationData.lastName,
        is_admin: (registrationData.role === 'admin'),
        is_super_admin: false,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      }

      console.log('📋 [SimpleRegistrationService] Profile数据:', profileData)

      // 插入profile记录
      const { data: profile, error } = await supabase
        .from('profiles')
        .insert(profileData)
        .select()
        .single()

      if (error) {
        console.error('❌ [SimpleRegistrationService] Profile插入失败:', error)
        throw error
      }

      console.log('✅ [SimpleRegistrationService] Profile插入成功')
      return {
        success: true,
        message: 'Profile创建成功',
        profile
      }

    } catch (error) {
      console.error('💥 [SimpleRegistrationService] Profile创建异常:', error)
      return {
        success: false,
        message: String(error)
      }
    }
  }

  /**
   * 根据角色获取默认权限
   */
  private getDefaultPermissions(role: string): string[] {
    const permissionsMap: Record<string, string[]> = {
      student: ['learning_access', 'homework_submission'],
      teacher: ['content_management', 'student_management'],
      parent: ['child_monitoring', 'progress_view'],
      admin: [
        'system_config', 'user_management', 'ai_config',
        'prompt_management', 'service_monitoring', 'log_management',
        'content_management', 'security_management'
      ]
    }

    return permissionsMap[role] || ['basic_access']
  }

  /**
   * 检查邮箱是否已存在
   */
  async checkEmailExists(email: string): Promise<boolean> {
    try {
      const { data, error } = await supabase
        .from('profiles')
        .select('email')
        .eq('email', email)
        .single()

      return !error && !!data
    } catch (error) {
      console.error('检查邮箱时出错:', error)
      return false
    }
  }

  /**
   * 验证注册数据
   */
  validateRegistrationData(data: SimpleRegistrationData): {
    valid: boolean
    errors: string[]
  } {
    const errors: string[] = []

    // 邮箱验证
    if (!data.email || !data.email.includes('@')) {
      errors.push('请输入有效的邮箱地址')
    }

    // 密码验证
    if (!data.password || data.password.length < 6) {
      errors.push('密码长度不能少于6位')
    }

    // 用户名验证
    if (!data.username || data.username.length < 3) {
      errors.push('用户名长度不能少于3位')
    }

    // 姓名验证
    if (!data.fullName || data.fullName.trim().length === 0) {
      errors.push('请输入完整姓名')
    }

    return {
      valid: errors.length === 0,
      errors
    }
  }

  /**
   * 获取角色选项
   */
  getRoleOptions(): Array<{ value: string; label: string; description: string }> {
    return [
      {
        value: 'student',
        label: '学生',
        description: '可以访问学习内容和提交作业'
      },
      {
        value: 'teacher',
        label: '教师',
        description: '可以管理课程内容和学生'
      },
      {
        value: 'parent',
        label: '家长',
        description: '可以查看孩子的学习进度'
      },
      {
        value: 'admin',
        label: '管理员',
        description: '可以管理系统设置和所有用户'
      }
    ]
  }
}

// 创建服务实例
export const simpleRegistrationService = new SimpleRegistrationService()

export default simpleRegistrationService