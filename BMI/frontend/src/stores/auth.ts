import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, LoginCredentials, RegisterData } from '@/types'
import { auth } from '@/lib/supabase'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)
  const token = ref<string | null>(null)
  const loading = ref(false)
  const initialized = ref(false)

  // Getters
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userRole = computed(() => user.value?.role)
  const userName = computed(() => {
    if (!user.value) return ''
    const { first_name, last_name } = user.value.profile
    return `${first_name} ${last_name}`.trim() || user.value.username
  })

  // Actions
  const initializeAuth = async () => {
    if (initialized.value) return
    
    try {
      // Get current session from Supabase
      const session = await auth.getSession()
      
      if (session?.user) {
        // Set token and build user object from Supabase user
        token.value = session.access_token
        
        const supabaseUser = session.user
        user.value = {
          id: supabaseUser.id,
          username: supabaseUser.email?.split('@')[0] || '',
          email: supabaseUser.email || '',
          role: supabaseUser.user_metadata?.role || 'student',
          profile: {
            first_name: supabaseUser.user_metadata?.first_name || '',
            last_name: supabaseUser.user_metadata?.last_name || '',
            language_preference: supabaseUser.user_metadata?.language_preference || 'en',
            grade_level: supabaseUser.user_metadata?.grade_level
          },
          created_at: supabaseUser.created_at || new Date().toISOString(),
          updated_at: supabaseUser.updated_at || new Date().toISOString()
        }
        
        // Store in localStorage
        localStorage.setItem('bmi_token', session.access_token)
        localStorage.setItem('bmi_user', JSON.stringify(user.value))
      }
    } catch (error) {
      console.error('Auth initialization failed:', error)
      await logout()
    }
    
    initialized.value = true
  }

  const login = async (credentials: LoginCredentials): Promise<void> => {
    loading.value = true
    try {
      // Use Supabase authentication directly
      const authData = await auth.signIn({
        email: credentials.username, // Assuming username is email
        password: credentials.password
      })
      
      if (authData.session?.user) {
        const supabaseUser = authData.session.user
        
        // Set token and build user object
        token.value = authData.session.access_token
        user.value = {
          id: supabaseUser.id,
          username: supabaseUser.email?.split('@')[0] || '',
          email: supabaseUser.email || '',
          role: supabaseUser.user_metadata?.role || 'student',
          profile: {
            first_name: supabaseUser.user_metadata?.first_name || '',
            last_name: supabaseUser.user_metadata?.last_name || '',
            language_preference: supabaseUser.user_metadata?.language_preference || 'en',
            grade_level: supabaseUser.user_metadata?.grade_level
          },
          created_at: supabaseUser.created_at || new Date().toISOString(),
          updated_at: supabaseUser.updated_at || new Date().toISOString()
        }
        
        // Store in localStorage
        localStorage.setItem('bmi_token', authData.session.access_token)
        localStorage.setItem('bmi_user', JSON.stringify(user.value))
        
        // Redirect based on user role
        const role = user.value.role
        await router.push(`/${role}`)
      }
    } catch (error) {
      console.error('Login failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const register = async (data: RegisterData): Promise<void> => {
    loading.value = true
    try {
      // Use Supabase authentication directly
      const authData = await auth.signUp({
        email: data.username, // Assuming username is email
        password: data.password,
        role: data.role,
        profile: data.profile
      })
      
      if (authData.session?.user) {
        const supabaseUser = authData.session.user
        
        // Set token and build user object
        token.value = authData.session.access_token
        user.value = {
          id: supabaseUser.id,
          username: supabaseUser.email?.split('@')[0] || '',
          email: supabaseUser.email || '',
          role: supabaseUser.user_metadata?.role || data.role,
          profile: {
            first_name: supabaseUser.user_metadata?.first_name || data.profile.first_name,
            last_name: supabaseUser.user_metadata?.last_name || data.profile.last_name,
            language_preference: supabaseUser.user_metadata?.language_preference || data.profile.language_preference,
            grade_level: supabaseUser.user_metadata?.grade_level || data.profile.grade_level
          },
          created_at: supabaseUser.created_at || new Date().toISOString(),
          updated_at: supabaseUser.updated_at || new Date().toISOString()
        }
        
        // Store in localStorage
        localStorage.setItem('bmi_token', authData.session.access_token)
        localStorage.setItem('bmi_user', JSON.stringify(user.value))
        
        // Redirect based on user role
        const role = user.value.role
        await router.push(`/${role}`)
      }
    } catch (error) {
      console.error('Registration failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const logout = async (): Promise<void> => {
    try {
      // Use Supabase sign out
      await auth.signOut()
    } catch (error) {
      console.error('Logout failed:', error)
    } finally {
      // Clear state regardless of API success
      user.value = null
      token.value = null
      
      // Clear localStorage
      localStorage.removeItem('bmi_token')
      localStorage.removeItem('bmi_user')
      
      // Redirect to login
      await router.push('/auth/login')
    }
  }

  const updateProfile = async (profileData: Partial<User['profile']>): Promise<void> => {
    if (!user.value) throw new Error('No user logged in')
    
    loading.value = true
    try {
      const updatedUser = await authApi.updateProfile(profileData)
      user.value = updatedUser
      
      // Update localStorage
      localStorage.setItem('bmi_user', JSON.stringify(updatedUser))
    } catch (error) {
      console.error('Profile update failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const changePassword = async (currentPassword: string, newPassword: string): Promise<void> => {
    loading.value = true
    try {
      await authApi.changePassword(currentPassword, newPassword)
    } catch (error) {
      console.error('Password change failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const forgotPassword = async (email: string): Promise<void> => {
    loading.value = true
    try {
      await authApi.forgotPassword(email)
    } catch (error) {
      console.error('Forgot password failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const resetPassword = async (token: string, newPassword: string): Promise<void> => {
    loading.value = true
    try {
      await authApi.resetPassword(token, newPassword)
    } catch (error) {
      console.error('Reset password failed:', error)
      throw error
    } finally {
      loading.value = false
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
    
    // Actions
    initializeAuth,
    login,
    register,
    logout,
    updateProfile,
    changePassword,
    forgotPassword,
    resetPassword
  }
})