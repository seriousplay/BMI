/**
 * 用户CRUD服务 - 完整的用户管理操作
 * User CRUD Service - Complete user management operations
 */

import { supabase } from '@/lib/supabase'
import { userManagementService, type UserProfile, type CreateUserRequest, type UpdateUserRequest } from './userManagementService'
import { registrationService } from './registrationService'

export interface UserSearchParams {
  keyword?: string
  role?: string
  status?: 'active' | 'inactive' | 'suspended'
  page?: number
  pageSize?: number
}

export interface UserListResponse {
  users: UserProfile[]
  total: number
  page: number
  pageSize: number
  totalPages: number
}

export interface UserOperationResult {
  success: boolean
  message: string
  data?: any
  errors: string[]
}

class UserCrudService {
  /**
   * 获取用户列表（支持分页和筛选）
   */
  async getUserList(params: UserSearchParams = {}): Promise<UserListResponse> {
    try {
      console.log('🔍 [UserCrudService] 获取用户列表，参数:', params)
      
      const {
        keyword = '',
        role = '',
        status = '',
        page = 1,
        pageSize = 20
      } = params

      // 构建查询
      let query = supabase
        .from('profiles')
        .select(`
          id,
          email,
          username,
          role,
          permissions,
          status,
          full_name,
          first_name,
          last_name,
          is_admin,
          is_super_admin,
          admin_level,
          last_login_at,
          created_at,
          updated_at
        `, { count: 'exact' })

      // 关键词搜索
      if (keyword) {
        query = query.or(`email.ilike.%${keyword}%,username.ilike.%${keyword}%,full_name.ilike.%${keyword}%`)
      }

      // 角色筛选
      if (role) {
        query = query.eq('role', role)
      }

      // 状态筛选
      if (status) {
        query = query.eq('status', status)
      }

      // 分页
      const offset = (page - 1) * pageSize
      query = query
        .range(offset, offset + pageSize - 1)
        .order('created_at', { ascending: false })

      const { data: profiles, error, count } = await query

      if (error) {
        console.error('❌ [UserCrudService] 查询失败:', error)
        // fallback到基础服务
        const fallbackUsers = await userManagementService.getAllUsers()
        return {
          users: fallbackUsers,
          total: fallbackUsers.length,
          page: 1,
          pageSize: fallbackUsers.length,
          totalPages: 1
        }
      }

      if (!profiles) {
        return {
          users: [],
          total: 0,
          page,
          pageSize,
          totalPages: 0
        }
      }

      // 转换数据格式
      const users: UserProfile[] = profiles.map(profile => ({
        id: profile.id,
        email: profile.email || '',
        role: profile.role || 'user',
        permissions: Array.isArray(profile.permissions) ? profile.permissions : [],
        metadata: {
          username: profile.username || '',
          full_name: profile.full_name || '',
          first_name: profile.first_name || '',
          last_name: profile.last_name || '',
          is_admin: profile.is_admin || false,
          is_super_admin: profile.is_super_admin || false,
          admin_level: profile.admin_level || null
        },
        created_at: profile.created_at || new Date().toISOString(),
        last_sign_in_at: profile.last_login_at,
        updated_at: profile.updated_at || new Date().toISOString()
      }))

      const total = count || 0
      const totalPages = Math.ceil(total / pageSize)

      console.log(`✅ [UserCrudService] 获取 ${users.length}/${total} 个用户`)

      return {
        users,
        total,
        page,
        pageSize,
        totalPages
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 获取用户列表异常:', error)
      
      // 异常时返回基础数据
      const fallbackUsers = await userManagementService.getAllUsers()
      return {
        users: fallbackUsers,
        total: fallbackUsers.length,
        page: 1,
        pageSize: fallbackUsers.length,
        totalPages: 1
      }
    }
  }

  /**
   * 创建新用户
   */
  async createUser(userData: CreateUserRequest): Promise<UserOperationResult> {
    try {
      console.log('➕ [UserCrudService] 创建用户:', userData.email)

      // 使用注册服务创建用户
      const registrationData = {
        email: userData.email,
        password: userData.password,
        username: userData.metadata.username,
        fullName: userData.metadata.full_name,
        firstName: userData.metadata.first_name,
        lastName: userData.metadata.last_name,
        role: userData.role,
        permissions: userData.permissions
      }

      const result = await registrationService.registerUser(registrationData)

      return {
        success: result.success,
        message: result.message,
        data: {
          user: result.user,
          profile: result.profile
        },
        errors: result.errors
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 创建用户异常:', error)
      return {
        success: false,
        message: `创建用户失败: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 更新用户信息
   */
  async updateUser(userId: string, updates: UpdateUserRequest): Promise<UserOperationResult> {
    try {
      console.log('📝 [UserCrudService] 更新用户:', userId, updates)

      await userManagementService.updateUser(userId, updates)

      return {
        success: true,
        message: '用户信息更新成功',
        errors: []
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 更新用户异常:', error)
      return {
        success: false,
        message: `更新用户失败: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 删除用户（软删除）
   */
  async deleteUser(userId: string): Promise<UserOperationResult> {
    try {
      console.log('🗑️  [UserCrudService] 删除用户:', userId)

      // 软删除 - 更新状态而不是物理删除
      const { error } = await supabase
        .from('profiles')
        .update({
          status: 'deleted',
          updated_at: new Date().toISOString()
        })
        .eq('id', userId)

      if (error) {
        throw error
      }

      return {
        success: true,
        message: '用户已删除',
        errors: []
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 删除用户异常:', error)
      return {
        success: false,
        message: `删除用户失败: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 恢复已删除的用户
   */
  async restoreUser(userId: string): Promise<UserOperationResult> {
    try {
      console.log('🔄 [UserCrudService] 恢复用户:', userId)

      const { error } = await supabase
        .from('profiles')
        .update({
          status: 'active',
          updated_at: new Date().toISOString()
        })
        .eq('id', userId)

      if (error) {
        throw error
      }

      return {
        success: true,
        message: '用户已恢复',
        errors: []
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 恢复用户异常:', error)
      return {
        success: false,
        message: `恢复用户失败: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 批量操作用户
   */
  async batchUpdateUsers(userIds: string[], updates: Partial<UpdateUserRequest>): Promise<UserOperationResult> {
    try {
      console.log('📦 [UserCrudService] 批量更新用户:', userIds.length, updates)

      const updateData: any = {
        updated_at: new Date().toISOString()
      }

      if (updates.role) updateData.role = updates.role
      if (updates.permissions) updateData.permissions = updates.permissions
      if (updates.metadata?.username) updateData.username = updates.metadata.username

      const { error } = await supabase
        .from('profiles')
        .update(updateData)
        .in('id', userIds)

      if (error) {
        throw error
      }

      return {
        success: true,
        message: `成功更新 ${userIds.length} 个用户`,
        errors: []
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 批量更新异常:', error)
      return {
        success: false,
        message: `批量更新失败: ${error}`,
        errors: [String(error)]
      }
    }
  }

  /**
   * 获取用户统计信息
   */
  async getUserStats(): Promise<{
    total: number
    byRole: Record<string, number>
    byStatus: Record<string, number>
    recentRegistrations: number
  }> {
    try {
      console.log('📊 [UserCrudService] 获取用户统计...')

      // 总用户数
      const { count: total } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true })

      // 按角色统计
      const { data: roleStats } = await supabase
        .from('profiles')
        .select('role')

      // 按状态统计
      const { data: statusStats } = await supabase
        .from('profiles')
        .select('status')

      // 最近7天注册
      const sevenDaysAgo = new Date()
      sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7)
      
      const { count: recentRegistrations } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true })
        .gte('created_at', sevenDaysAgo.toISOString())

      // 处理统计数据
      const byRole: Record<string, number> = {}
      const byStatus: Record<string, number> = {}

      roleStats?.forEach(item => {
        byRole[item.role] = (byRole[item.role] || 0) + 1
      })

      statusStats?.forEach(item => {
        byStatus[item.status || 'active'] = (byStatus[item.status || 'active'] || 0) + 1
      })

      return {
        total: total || 0,
        byRole,
        byStatus,
        recentRegistrations: recentRegistrations || 0
      }

    } catch (error) {
      console.error('💥 [UserCrudService] 获取统计异常:', error)
      return {
        total: 0,
        byRole: {},
        byStatus: {},
        recentRegistrations: 0
      }
    }
  }
}

// 创建服务实例
export const userCrudService = new UserCrudService()

export default userCrudService