/**
 * 北冥智学 - 管理员认证服务
 * Bei Ming Intelligence - Admin Authentication Service
 * 
 * 专门为管理员提供认证和权限管理功能
 * 基于 Supabase 认证系统
 */

import { supabase, auth } from '@/lib/supabase'
import type { User } from '@supabase/supabase-js'
import { userManagementService } from './userManagementService'

// 管理员用户接口
export interface AdminUser {
  id: string
  username: string
  email: string
  role: string
  permissions: string[]
  created_at: string
  last_login?: string
  full_name?: string
  first_name?: string
  last_name?: string
  is_admin?: boolean
  is_super_admin?: boolean
  admin_level?: string
}

// 登录请求接口
export interface AdminLoginRequest {
  email: string
  password: string
}

// 登录响应接口
export interface AdminLoginResponse {
  access_token: string
  token_type: string
  user: AdminUser
}

// 权限更新接口
export interface PermissionUpdateRequest {
  user_id: number
  permissions: string[]
}

// 权限信息接口
export interface Permission {
  key: string
  name: string
  description: string
}

// 系统信息接口
export interface SystemInfo {
  system: string
  version: string
  python_version: string
  services: Record<string, string>
  timestamp: string
}

class AdminAuthService {
  /**
   * 转换 Supabase 用户为 AdminUser
   */
  private convertSupabaseUserToAdminUser(user: User): AdminUser {
    const metadata = user.user_metadata || {}
    
    return {
      id: user.id,
      username: metadata.username || metadata.email?.split('@')[0] || 'admin',
      email: user.email || '',
      role: metadata.role || 'admin',
      permissions: metadata.permissions || [],
      created_at: user.created_at,
      last_login: user.last_sign_in_at || undefined,
      full_name: metadata.full_name,
      first_name: metadata.first_name,
      last_name: metadata.last_name,
      is_admin: metadata.is_admin || false,
      is_super_admin: metadata.is_super_admin || false,
      admin_level: metadata.admin_level
    }
  }

  /**
   * 检查用户是否为管理员
   */
  private isAdminUser(user: User): boolean {
    const metadata = user.user_metadata || {}
    return metadata.is_admin === true || metadata.role === 'admin' || metadata.role === 'super_admin'
  }

  /**
   * 管理员登录
   */
  async login(credentials: AdminLoginRequest): Promise<AdminLoginResponse> {
    try {
      const { data, error } = await supabase.auth.signInWithPassword({
        email: credentials.email,
        password: credentials.password
      })

      if (error) {
        console.error('管理员登录失败:', error)
        if (error.message.includes('Invalid login credentials')) {
          throw new Error('邮箱或密码错误')
        }
        throw new Error(error.message || '登录失败，请稍后重试')
      }

      if (!data.user) {
        throw new Error('登录失败：无法获取用户信息')
      }

      // 检查是否为管理员
      if (!this.isAdminUser(data.user)) {
        await supabase.auth.signOut()
        throw new Error('您没有管理员权限')
      }

      const adminUser = this.convertSupabaseUserToAdminUser(data.user)
      
      return {
        access_token: data.session?.access_token || '',
        token_type: 'bearer',
        user: adminUser
      }
    } catch (error) {
      console.error('管理员登录失败:', error)
      throw error
    }
  }

  /**
   * 注销登录
   */
  async logout(): Promise<void> {
    try {
      const { error } = await supabase.auth.signOut()
      if (error) {
        console.error('注销失败:', error)
      }
    } catch (error) {
      console.error('注销过程中发生错误:', error)
    }
  }

  /**
   * 获取管理员资料
   */
  async getProfile(): Promise<AdminUser> {
    try {
      const { data: { user }, error } = await supabase.auth.getUser()

      if (error) {
        console.error('获取用户信息失败:', error)
        throw new Error('认证已过期，请重新登录')
      }

      if (!user) {
        throw new Error('未找到用户信息，请重新登录')
      }

      if (!this.isAdminUser(user)) {
        throw new Error('您没有管理员权限')
      }

      return this.convertSupabaseUserToAdminUser(user)
    } catch (error) {
      console.error('获取管理员资料失败:', error)
      throw error
    }
  }

  /**
   * 获取管理员用户列表
   * 从Supabase user_profiles表获取真实用户数据
   */
  async getUsers(): Promise<AdminUser[]> {
    try {
      // 检查当前用户权限
      const currentUser = await this.getProfile()
      if (!currentUser.is_super_admin && currentUser.role !== 'super_admin') {
        throw new Error('权限不足：只有超级管理员可以查看用户列表')
      }

      // 确保用户档案表存在
      await userManagementService.ensureUserProfilesTable()

      // 从数据库获取用户列表
      const userProfiles = await userManagementService.getAllUsers()
      
      // 转换为AdminUser格式
      const users: AdminUser[] = userProfiles.map(profile => ({
        id: profile.id,
        username: profile.metadata.username || profile.email.split('@')[0],
        email: profile.email,
        role: profile.role,
        permissions: profile.permissions,
        created_at: profile.created_at,
        last_login: profile.last_sign_in_at,
        full_name: profile.metadata.full_name,
        first_name: profile.metadata.first_name,
        last_name: profile.metadata.last_name,
        is_admin: profile.metadata.is_admin || false,
        is_super_admin: profile.metadata.is_super_admin || false,
        admin_level: profile.metadata.admin_level
      }))

      // 如果数据库中没有用户，返回当前登录的管理员
      if (users.length === 0) {
        console.warn('数据库中没有用户记录，返回当前用户')
        return [currentUser]
      }

      return users
    } catch (error) {
      console.error('获取用户列表失败:', error)
      
      // 如果数据库查询失败，降级到当前用户信息
      const currentUser = await this.getProfile()
      console.warn('使用降级策略：返回当前用户信息')
      return [currentUser]
    }
  }

  /**
   * 更新用户权限
   * 使用userManagementService更新Supabase数据库
   */
  async updateUserPermissions(userId: string, permissions: string[]): Promise<void> {
    try {
      // 检查当前用户权限
      const currentUser = await this.getProfile()
      if (!currentUser.is_super_admin && currentUser.role !== 'super_admin') {
        throw new Error('权限不足：只有超级管理员可以更新用户权限')
      }

      // 使用userManagementService更新用户权限
      await userManagementService.updateUser(userId, {
        permissions: permissions
      })
      
      console.log(`成功更新用户 ${userId} 权限:`, permissions)
      
    } catch (error) {
      console.error('更新用户权限失败:', error)
      throw error
    }
  }

  /**
   * 获取可用权限列表
   */
  async getAvailablePermissions(): Promise<Permission[]> {
    try {
      // 返回预定义的权限列表
      return [
        { key: 'system_config', name: '系统配置', description: '管理系统环境变量和基础配置' },
        { key: 'ai_config', name: 'AI配置', description: '管理AI模型和API配置' },
        { key: 'prompt_management', name: 'Prompt管理', description: '管理AI提示词模板' },
        { key: 'user_management', name: '用户管理', description: '管理用户权限和角色' },
        { key: 'service_monitoring', name: '服务监控', description: '监控系统服务状态' },
        { key: 'log_management', name: '日志管理', description: '查看和分析系统日志' },
        { key: 'content_management', name: '内容管理', description: '管理课程和教育内容' },
        { key: 'security_management', name: '安全管理', description: '管理安全策略和访问控制' }
      ]
    } catch (error) {
      console.error('获取权限列表失败:', error)
      throw new Error('获取权限列表失败')
    }
  }

  /**
   * 获取系统信息
   */
  async getSystemInfo(): Promise<SystemInfo> {
    try {
      // 返回模拟的系统信息
      return {
        system: '北冥智学管理系统',
        version: '1.0.0',
        python_version: '3.11+',
        services: {
          'frontend': '运行中',
          'supabase-auth': '运行中',
          'ai-service': '运行中',
          'voice-service': '运行中'
        },
        timestamp: new Date().toISOString()
      }
    } catch (error) {
      console.error('获取系统信息失败:', error)
      throw new Error('获取系统信息失败')
    }
  }

  /**
   * 检查认证状态
   */
  async isAuthenticated(): Promise<boolean> {
    try {
      const { data: { session } } = await supabase.auth.getSession()
      return !!session
    } catch (error) {
      console.error('检查认证状态失败:', error)
      return false
    }
  }

  /**
   * 检查服务健康状态
   */
  async checkHealth(): Promise<boolean> {
    try {
      // 检查 Supabase 连接状态
      const { data, error } = await supabase.auth.getSession()
      return !error
    } catch (error) {
      console.warn('健康检查失败:', error)
      return false
    }
  }

  /**
   * 获取当前会话token
   */
  async getToken(): Promise<string | null> {
    try {
      const { data: { session } } = await supabase.auth.getSession()
      return session?.access_token || null
    } catch (error) {
      console.error('获取token失败:', error)
      return null
    }
  }
}

// 创建服务实例
export const adminAuthService = new AdminAuthService()

export default adminAuthService