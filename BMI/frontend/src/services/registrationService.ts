/**
 * 用户注册服务 - 集成Supabase Auth和profiles表同步
 * User Registration Service - Integrate Supabase Auth and profiles table sync
 */

import { supabase } from '@/lib/supabase'
import { profileSyncService } from './profileSyncService'

export interface RegistrationData {
  email: string
  password: string
  username: string
  fullName: string
  firstName: string
  lastName: string
  role?: string
  permissions?: string[]
}

export interface RegistrationResult {
  success: boolean
  message: string
  user?: any
  profile?: any
  errors: string[]
}

class RegistrationService {
  /**
   * 注册新用户并自动创建profile
   */
  async registerUser(registrationData: RegistrationData): Promise<RegistrationResult> {
    try {
      console.log('🚀 [RegistrationService] 开始注册用户:', registrationData.email)

      // 1. 准备用户元数据
      const userMetadata = {
        username: registrationData.username,
        full_name: registrationData.fullName,
        first_name: registrationData.firstName,
        last_name: registrationData.lastName,
        role: registrationData.role || 'user',
        permissions: registrationData.permissions || [],
        is_admin: registrationData.role === 'admin',
        is_super_admin: false
      }

      console.log('📋 [RegistrationService] 用户元数据:', userMetadata)

      // 2. 使用Supabase Auth注册用户
      const { data: authData, error: authError } = await supabase.auth.signUp({
        email: registrationData.email,
        password: registrationData.password,
        options: {
          data: userMetadata
        }
      })

      if (authError) {
        console.error('❌ [RegistrationService] Auth注册失败:', authError)
        return {
          success: false,
          message: `注册失败: ${authError.message}`,
          errors: [authError.message]
        }
      }

      console.log('✅ [RegistrationService] Auth注册成功')

      // 3. 如果有用户数据，手动创建profile记录（作为触发器的备份）
      if (authData.user) {
        console.log('📝 [RegistrationService] 创建profile记录...')
        
        const profileResult = await this.createProfileRecord(authData.user, registrationData)
        
        if (!profileResult.success) {
          console.warn('⚠️  [RegistrationService] Profile创建失败，但Auth注册成功')
          // 注册成功但profile创建失败时的处理
        }

        return {
          success: true,
          message: '用户注册成功',
          user: authData.user,
          profile: profileResult.profile,
          errors: profileResult.success ? [] : [`Profile创建警告: ${profileResult.message}`]
        }
      }

      return {
        success: true,
        message: '用户注册成功，等待邮箱验证',
        user: authData.user,
        errors: []
      }

    } catch (error) {
      console.error('💥 [RegistrationService] 注册异常:', error)
      return {
        success: false,
        message: `注册异常: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 手动创建profile记录
   */
  private async createProfileRecord(user: any, registrationData: RegistrationData): Promise<{
    success: boolean
    message: string
    profile?: any
  }> {
    try {
      const profileData = {
        id: user.id,
        user_id: user.id,
        email: user.email,
        username: registrationData.username,
        role: registrationData.role || 'user',
        permissions: registrationData.permissions || [],
        status: 'active',
        full_name: registrationData.fullName,
        first_name: registrationData.firstName,
        last_name: registrationData.lastName,
        is_admin: registrationData.role === 'admin',
        is_super_admin: false,
        admin_level: registrationData.role === 'admin' ? 'admin' : null,
        last_login_at: user.last_sign_in_at
      }

      const { data: profile, error } = await supabase
        .from('profiles')
        .insert(profileData)
        .select()
        .single()

      if (error) {
        console.error('❌ [RegistrationService] Profile创建失败:', error)
        return {
          success: false,
          message: error.message
        }
      }

      console.log('✅ [RegistrationService] Profile创建成功')
      return {
        success: true,
        message: 'Profile创建成功',
        profile
      }

    } catch (error) {
      console.error('💥 [RegistrationService] Profile创建异常:', error)
      return {
        success: false,
        message: String(error)
      }
    }
  }

  /**
   * 检查邮箱是否已存在
   */
  async checkEmailExists(email: string): Promise<boolean> {
    try {
      // 检查auth.users表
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
   * 检查用户名是否已存在
   */
  async checkUsernameExists(username: string): Promise<boolean> {
    try {
      const { data, error } = await supabase
        .from('profiles')
        .select('username')
        .eq('username', username)
        .single()

      return !error && !!data
    } catch (error) {
      console.error('检查用户名时出错:', error)
      return false
    }
  }

  /**
   * 验证注册数据
   */
  validateRegistrationData(data: RegistrationData): {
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

  /**
   * 根据角色获取默认权限
   */
  getDefaultPermissions(role: string): string[] {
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
}

// 创建服务实例
export const registrationService = new RegistrationService()

export default registrationService