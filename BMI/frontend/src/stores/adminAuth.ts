import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import router from '@/router'

// 管理员用户类型定义
export interface AdminUser {
  id: number
  username: string
  email: string
  role: string
  permissions: string[]
  created_at: string
  last_login?: string
}

// 登录凭据类型
export interface AdminLoginCredentials {
  username: string
  password: string
}

// 登录响应类型
export interface AdminAuthResponse {
  access_token: string
  token_type: string
  user: AdminUser
}

export const useAdminAuthStore = defineStore('adminAuth', () => {
  // State
  const user = ref<AdminUser | null>(null)
  const token = ref<string | null>(null)
  const loading = ref(false)
  const initialized = ref(false)

  // 管理员认证服务的基础URL
  const ADMIN_AUTH_BASE_URL = 'http://localhost:8013'

  // Getters
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userRole = computed(() => user.value?.role)
  const userName = computed(() => user.value?.username || '')
  const userPermissions = computed(() => user.value?.permissions || [])

  // 权限检查函数
  const hasPermission = (permission: string): boolean => {
    if (!user.value) return false
    return user.value.permissions.includes(permission) || user.value.permissions.includes('*')
  }

  const canManageUsers = computed(() => hasPermission('user_management'))
  const canConfigureSystem = computed(() => hasPermission('system_config'))
  const canManageContent = computed(() => hasPermission('content_management'))

  // Actions
  const initializeAuth = async () => {
    if (initialized.value) return
    
    try {
      // 从 localStorage 恢复状态
      const savedToken = localStorage.getItem('bmi_admin_token')
      const savedUser = localStorage.getItem('bmi_admin_user')
      
      if (savedToken && savedUser) {
        token.value = savedToken
        user.value = JSON.parse(savedUser)
        
        // 验证 token 是否仍然有效
        await verifyToken()
      }
    } catch (error) {
      console.error('Admin auth initialization failed:', error)
      await logout()
    }
    
    initialized.value = true
  }

  const login = async (credentials: AdminLoginCredentials): Promise<void> => {
    loading.value = true
    try {
      const response = await axios.post<AdminAuthResponse>(
        `${ADMIN_AUTH_BASE_URL}/login`,
        credentials,
        {
          headers: {
            'Content-Type': 'application/json'
          }
        }
      )
      
      const { access_token, user: adminUser } = response.data
      
      // 设置状态
      token.value = access_token
      user.value = adminUser
      
      // 保存到 localStorage
      localStorage.setItem('bmi_admin_token', access_token)
      localStorage.setItem('bmi_admin_user', JSON.stringify(adminUser))
      
      // 重定向到管理员仪表板
      await router.push('/admin/dashboard')
    } catch (error: any) {
      console.error('Admin login failed:', error)
      
      // 提取错误信息
      let errorMessage = '登录失败，请重试'
      if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail
      } else if (error.message) {
        errorMessage = error.message
      }
      
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const verifyToken = async (): Promise<void> => {
    if (!token.value) throw new Error('No token available')
    
    try {
      const response = await axios.get<AdminUser>(
        `${ADMIN_AUTH_BASE_URL}/profile`,
        {
          headers: {
            'Authorization': `Bearer ${token.value}`
          }
        }
      )
      
      user.value = response.data
      localStorage.setItem('bmi_admin_user', JSON.stringify(response.data))
    } catch (error) {
      console.error('Token verification failed:', error)
      throw error
    }
  }

  const logout = async (): Promise<void> => {
    try {
      // 可以在这里调用后端的登出接口
      // await axios.post(`${ADMIN_AUTH_BASE_URL}/logout`, {}, {
      //   headers: { 'Authorization': `Bearer ${token.value}` }
      // })
    } catch (error) {
      console.error('Logout API failed:', error)
    } finally {
      // 清理状态
      user.value = null
      token.value = null
      
      // 清理 localStorage
      localStorage.removeItem('bmi_admin_token')
      localStorage.removeItem('bmi_admin_user')
      
      // 重定向到管理员登录页
      await router.push('/admin/login')
    }
  }

  const getSystemInfo = async () => {
    if (!token.value) throw new Error('Not authenticated')
    
    try {
      const response = await axios.get(
        `${ADMIN_AUTH_BASE_URL}/system/info`,
        {
          headers: {
            'Authorization': `Bearer ${token.value}`
          }
        }
      )
      
      return response.data
    } catch (error) {
      console.error('Failed to get system info:', error)
      throw error
    }
  }

  const getAvailablePermissions = async () => {
    if (!token.value) throw new Error('Not authenticated')
    
    try {
      const response = await axios.get(
        `${ADMIN_AUTH_BASE_URL}/permissions`,
        {
          headers: {
            'Authorization': `Bearer ${token.value}`
          }
        }
      )
      
      return response.data
    } catch (error) {
      console.error('Failed to get permissions:', error)
      throw error
    }
  }

  const getAdminUsers = async () => {
    if (!token.value) throw new Error('Not authenticated')
    
    try {
      const response = await axios.get<AdminUser[]>(
        `${ADMIN_AUTH_BASE_URL}/users`,
        {
          headers: {
            'Authorization': `Bearer ${token.value}`
          }
        }
      )
      
      return response.data
    } catch (error) {
      console.error('Failed to get admin users:', error)
      throw error
    }
  }

  return {
    // State
    user,
    token,
    loading,
    initialized,
    
    // Getters
    isAuthenticated,
    userRole,
    userName,
    userPermissions,
    canManageUsers,
    canConfigureSystem,
    canManageContent,
    
    // Actions
    initializeAuth,
    login,
    logout,
    verifyToken,
    hasPermission,
    getSystemInfo,
    getAvailablePermissions,
    getAdminUsers
  }
})