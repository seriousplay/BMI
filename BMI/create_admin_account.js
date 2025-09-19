/**
 * 在 Supabase 中创建管理员账户
 * Create Admin Account in Supabase
 */

import { createClient } from '@supabase/supabase-js'

// Supabase 配置
const supabaseUrl = 'https://cedbpohshlpcvkuuikwt.supabase.co'
const supabaseAnonKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY'

const supabase = createClient(supabaseUrl, supabaseAnonKey)

async function createAdminAccount() {
  console.log('🚀 开始创建管理员账户...')
  
  try {
    // 管理员账户信息
    const adminData = {
      email: 'admin@beiming.ai',
      password: 'admin123',
      options: {
        data: {
          role: 'admin',
          full_name: '系统管理员',
          first_name: '系统',
          last_name: '管理员',
          username: 'admin',
          permissions: [
            'system_config',
            'user_management', 
            'ai_config',
            'prompt_management',
            'service_monitoring',
            'log_management',
            'content_management',
            'security_management'
          ],
          is_admin: true,
          created_by: 'system'
        }
      }
    }
    
    // 注册管理员账户
    console.log('📧 注册邮箱:', adminData.email)
    const { data, error } = await supabase.auth.signUp(adminData)
    
    if (error) {
      if (error.message.includes('already registered')) {
        console.log('⚠️  账户已存在，尝试登录验证...')
        
        // 尝试登录验证账户是否可用
        const { data: loginData, error: loginError } = await supabase.auth.signInWithPassword({
          email: adminData.email,
          password: adminData.password
        })
        
        if (loginError) {
          console.error('❌ 登录失败:', loginError.message)
          return false
        }
        
        console.log('✅ 管理员账户已存在且可正常登录')
        console.log('👤 用户信息:', {
          id: loginData.user.id,
          email: loginData.user.email,
          role: loginData.user.user_metadata?.role,
          created_at: loginData.user.created_at
        })
        
        // 登出
        await supabase.auth.signOut()
        return true
      } else {
        console.error('❌ 创建账户失败:', error.message)
        return false
      }
    }
    
    if (data.user) {
      console.log('✅ 管理员账户创建成功！')
      console.log('👤 用户信息:', {
        id: data.user.id,
        email: data.user.email,
        role: data.user.user_metadata?.role,
        created_at: data.user.created_at
      })
      
      if (data.session) {
        console.log('🔐 已自动登录，token 已生成')
        // 登出以清理会话
        await supabase.auth.signOut()
      }
      
      return true
    }
    
    return false
    
  } catch (error) {
    console.error('💥 创建过程中发生错误:', error)
    return false
  }
}

// 验证管理员登录
async function testAdminLogin() {
  console.log('\n🧪 测试管理员登录...')
  
  try {
    const { data, error } = await supabase.auth.signInWithPassword({
      email: 'admin@beiming.ai',
      password: 'admin123'
    })
    
    if (error) {
      console.error('❌ 登录测试失败:', error.message)
      return false
    }
    
    if (data.user && data.session) {
      console.log('✅ 登录测试成功！')
      console.log('📋 会话信息:', {
        access_token: data.session.access_token.substring(0, 20) + '...',
        expires_at: new Date(data.session.expires_at * 1000).toLocaleString(),
        user: {
          id: data.user.id,
          email: data.user.email,
          role: data.user.user_metadata?.role
        }
      })
      
      // 清理会话
      await supabase.auth.signOut()
      return true
    }
    
    return false
    
  } catch (error) {
    console.error('💥 登录测试中发生错误:', error)
    return false
  }
}

// 主函数
async function main() {
  console.log('🎯 北冥智学管理员账户设置')
  console.log('=' .repeat(50))
  
  // 创建管理员账户
  const createSuccess = await createAdminAccount()
  
  if (createSuccess) {
    // 测试登录
    const loginSuccess = await testAdminLogin()
    
    if (loginSuccess) {
      console.log('\n🎉 管理员账户设置完成！')
      console.log('📝 登录信息:')
      console.log('   邮箱: admin@beiming.ai')
      console.log('   密码: admin123')
      console.log('   角色: admin')
      console.log('   前端登录地址: http://localhost:5173/auth/login')
    } else {
      console.log('\n⚠️  账户创建成功但登录测试失败')
    }
  } else {
    console.log('\n❌ 管理员账户设置失败')
  }
}

// 运行脚本
main().catch(console.error)