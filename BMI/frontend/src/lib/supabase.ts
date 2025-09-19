import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY

if (!supabaseUrl || !supabaseAnonKey) {
  throw new Error('Missing Supabase environment variables')
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

// 类型定义
export interface UserProfile {
  first_name: string
  last_name: string
  date_of_birth?: string
  grade_level?: number
  school_id?: string
  language_preference: string
}

export interface RegisterData {
  email: string
  password: string
  role: string
  profile: UserProfile
}

export interface LoginData {
  email: string
  password: string
}

// 认证相关的辅助函数
export const auth = {
  // 注册用户
  async signUp(data: RegisterData) {
    const { email, password, role, profile } = data
    
    const { data: authData, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: {
          role,
          full_name: `${profile.first_name} ${profile.last_name}`,
          first_name: profile.first_name,
          last_name: profile.last_name,
          grade_level: profile.grade_level,
          language_preference: profile.language_preference
        }
      }
    })

    if (error) throw error
    return authData
  },

  // 登录用户
  async signIn(data: LoginData) {
    const { email, password } = data
    
    const { data: authData, error } = await supabase.auth.signInWithPassword({
      email,
      password
    })

    if (error) throw error
    return authData
  },

  // 登出用户
  async signOut() {
    const { error } = await supabase.auth.signOut()
    if (error) throw error
  },

  // 获取当前用户
  async getCurrentUser() {
    const { data: { user }, error } = await supabase.auth.getUser()
    if (error) throw error
    return user
  },

  // 获取当前会话
  async getSession() {
    const { data: { session }, error } = await supabase.auth.getSession()
    if (error) throw error
    return session
  }
}