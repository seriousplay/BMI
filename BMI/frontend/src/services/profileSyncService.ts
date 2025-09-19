/**
 * Profile同步服务 - 处理auth.users和profiles表的数据同步
 * Profile Sync Service - Handle data synchronization between auth.users and profiles table
 */

import { supabase } from '@/lib/supabase'
import type { UserProfile } from './userManagementService'

export interface SyncResult {
  success: boolean
  message: string
  syncedUsers: number
  errors: string[]
}

class ProfileSyncService {
  /**
   * 同步当前认证用户到profiles表
   */
  async syncCurrentUser(): Promise<SyncResult> {
    try {
      console.log('🔄 [ProfileSyncService] 开始同步当前用户...')
      
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) {
        return {
          success: false,
          message: '未找到当前认证用户',
          syncedUsers: 0,
          errors: ['No authenticated user found']
        }
      }

      console.log('👤 [ProfileSyncService] 当前用户:', user.email)

      // 尝试在profiles表中创建或更新记录
      const profileData = {
        id: user.id,
        user_id: user.id,
        email: user.email,
        username: user.user_metadata?.username || user.email?.split('@')[0] || 'user',
        role: user.user_metadata?.role || 'user',
        permissions: user.user_metadata?.permissions || [],
        status: 'active',
        full_name: user.user_metadata?.full_name || '',
        first_name: user.user_metadata?.first_name || '',
        last_name: user.user_metadata?.last_name || '',
        is_admin: user.user_metadata?.is_admin || false,
        is_super_admin: user.user_metadata?.is_super_admin || false,
        admin_level: user.user_metadata?.admin_level,
        last_login_at: user.last_sign_in_at
      }

      const { error } = await supabase
        .from('profiles')
        .upsert(profileData)

      if (error) {
        console.error('❌ [ProfileSyncService] 同步失败:', error)
        return {
          success: false,
          message: `同步失败: ${error.message}`,
          syncedUsers: 0,
          errors: [error.message]
        }
      }

      console.log('✅ [ProfileSyncService] 同步成功')
      return {
        success: true,
        message: '用户同步成功',
        syncedUsers: 1,
        errors: []
      }

    } catch (error) {
      console.error('💥 [ProfileSyncService] 同步异常:', error)
      return {
        success: false,
        message: `同步异常: ${error}`,
        syncedUsers: 0,
        errors: [String(error)]
      }
    }
  }

  /**
   * 验证profiles表中的数据
   */
  async validateProfiles(): Promise<{
    accessible: boolean
    recordCount: number
    errors: string[]
  }> {
    try {
      console.log('🔍 [ProfileSyncService] 验证profiles表...')

      const { data: profiles, error } = await supabase
        .from('profiles')
        .select('id, email, username, role')
        .limit(10)

      if (error) {
        console.error('❌ [ProfileSyncService] 验证失败:', error)
        return {
          accessible: false,
          recordCount: 0,
          errors: [error.message]
        }
      }

      console.log(`✅ [ProfileSyncService] 验证成功，找到 ${profiles?.length || 0} 条记录`)
      return {
        accessible: true,
        recordCount: profiles?.length || 0,
        errors: []
      }

    } catch (error) {
      console.error('💥 [ProfileSyncService] 验证异常:', error)
      return {
        accessible: false,
        recordCount: 0,
        errors: [String(error)]
      }
    }
  }

  /**
   * 尝试修复RLS策略问题
   */
  async diagnosticRLS(): Promise<{
    canRead: boolean
    canWrite: boolean
    canUpdate: boolean
    issues: string[]
    suggestions: string[]
  }> {
    const issues: string[] = []
    const suggestions: string[] = []
    let canRead = false
    let canWrite = false
    let canUpdate = false

    try {
      console.log('🩺 [ProfileSyncService] RLS诊断...')

      // 测试读取权限
      try {
        const { error: readError } = await supabase
          .from('profiles')
          .select('id')
          .limit(1)

        if (readError) {
          issues.push(`读取权限问题: ${readError.message}`)
          suggestions.push('检查SELECT策略是否允许当前用户访问')
        } else {
          canRead = true
        }
      } catch (e) {
        issues.push(`读取测试异常: ${e}`)
      }

      // 测试写入权限
      try {
        const { data: { user } } = await supabase.auth.getUser()
        if (user) {
          const { error: writeError } = await supabase
            .from('profiles')
            .insert({
              id: `test-${Date.now()}`,
              user_id: user.id,
              email: `test-${Date.now()}@example.com`,
              username: `test-${Date.now()}`,
              full_name: 'Test User'
            })

          if (writeError) {
            issues.push(`写入权限问题: ${writeError.message}`)
            suggestions.push('检查INSERT策略是否允许用户创建记录')
          } else {
            canWrite = true
            // 清理测试数据
            await supabase
              .from('profiles')
              .delete()
              .eq('id', `test-${Date.now()}`)
          }
        }
      } catch (e) {
        issues.push(`写入测试异常: ${e}`)
      }

      return {
        canRead,
        canWrite,
        canUpdate,
        issues,
        suggestions
      }

    } catch (error) {
      return {
        canRead: false,
        canWrite: false,
        canUpdate: false,
        issues: [`诊断异常: ${error}`],
        suggestions: ['联系系统管理员检查数据库配置']
      }
    }
  }

  /**
   * 获取同步状态摘要
   */
  async getSyncStatus(): Promise<{
    profilesAccessible: boolean
    currentUserSynced: boolean
    totalProfiles: number
    lastSyncTime?: string
  }> {
    try {
      const validation = await this.validateProfiles()
      
      let currentUserSynced = false
      const { data: { user } } = await supabase.auth.getUser()
      
      if (user && validation.accessible) {
        const { data: userProfile } = await supabase
          .from('profiles')
          .select('id')
          .eq('id', user.id)
          .single()
        
        currentUserSynced = !!userProfile
      }

      return {
        profilesAccessible: validation.accessible,
        currentUserSynced,
        totalProfiles: validation.recordCount,
        lastSyncTime: new Date().toISOString()
      }

    } catch (error) {
      console.error('💥 [ProfileSyncService] 状态获取异常:', error)
      return {
        profilesAccessible: false,
        currentUserSynced: false,
        totalProfiles: 0
      }
    }
  }
}

// 创建服务实例
export const profileSyncService = new ProfileSyncService()

export default profileSyncService