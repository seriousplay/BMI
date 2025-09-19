// 测试前端用户管理服务
// Test frontend user management service

// 模拟Supabase客户端
const mockSupabase = {
  from: (table) => ({
    select: (fields) => ({
      order: (field, options) => ({
        then: (callback) => {
          console.log(`📋 查询表: ${table}, 字段: ${fields}`)
          // 模拟空的profiles表响应
          return callback({ data: [], error: null })
        }
      })
    })
  }),
  auth: {
    getUser: () => ({
      data: {
        user: {
          id: '171ca9c8-02a6-460a-b3c2-75692395531b',
          email: 'admin@beiming.ai',
          user_metadata: {
            username: 'admin',
            full_name: '系统管理员',
            first_name: '系统',
            last_name: '管理员',
            is_admin: true,
            is_super_admin: false,
            role: 'admin',
            permissions: ['system_config', 'user_management', 'ai_config']
          },
          created_at: '2025-09-18T03:22:21.571955Z',
          last_sign_in_at: '2025-09-18T04:05:37.364155796Z',
          updated_at: '2025-09-18T04:05:37.364155796Z'
        }
      }
    })
  }
}

// 模拟用户管理服务逻辑
async function testGetAllUsers() {
  console.log('🧪 测试用户管理服务...')
  
  try {
    // 查询profiles表（模拟空结果）
    const { data: profiles, error } = await mockSupabase
      .from('profiles')
      .select(`
        id,
        created_at,
        updated_at
      `)
      .order('created_at', { ascending: false })

    if (error) {
      throw error
    }

    // 转换为UserProfile格式
    const users = (profiles || []).map(profile => ({
      id: profile.id,
      email: '',
      role: 'unknown',
      permissions: [],
      metadata: {
        username: profile.id,
        full_name: '',
        first_name: '',
        last_name: '',
        is_admin: false,
        is_super_admin: false,
        admin_level: 'unknown'
      },
      created_at: profile.created_at || new Date().toISOString(),
      updated_at: profile.updated_at || new Date().toISOString()
    }))

    console.log(`📋 从profiles表获取到 ${users.length} 个用户`)

    // 如果profiles表没有数据，从当前认证用户构建
    if (users.length === 0) {
      console.log('⚠️  profiles表为空，使用当前认证用户构建')
      const { data: { user } } = await mockSupabase.auth.getUser()
      
      if (user) {
        console.log('📄 当前认证用户:', user)
        const currentUserProfile = {
          id: user.id,
          email: user.email || '未知邮箱',
          role: user.user_metadata?.role || 'admin',
          permissions: user.user_metadata?.permissions || ['system_config', 'user_management'],
          metadata: {
            username: user.user_metadata?.username || user.email?.split('@')[0] || 'admin',
            full_name: user.user_metadata?.full_name || '系统管理员',
            first_name: user.user_metadata?.first_name || '系统',
            last_name: user.user_metadata?.last_name || '管理员',
            is_admin: user.user_metadata?.is_admin || true,
            is_super_admin: user.user_metadata?.is_super_admin || false,
            admin_level: user.user_metadata?.admin_level || 'admin'
          },
          created_at: user.created_at || new Date().toISOString(),
          last_sign_in_at: user.last_sign_in_at,
          updated_at: user.updated_at || new Date().toISOString()
        }
        
        console.log('✅ 构建的用户档案:', currentUserProfile)
        return [currentUserProfile]
      }
    }

    return users
  } catch (error) {
    console.error('❌ 获取用户列表失败:', error)
    throw error
  }
}

// 运行测试
testGetAllUsers()
  .then(users => {
    console.log('\n🎉 测试结果:')
    console.log(`   📊 用户总数: ${users.length}`)
    users.forEach(user => {
      console.log(`   👤 ${user.metadata.username} (${user.email}) - ${user.role}`)
    })
  })
  .catch(error => {
    console.error('\n💥 测试失败:', error)
  })