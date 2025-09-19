// 简单测试脚本，验证userManagementService功能
import { userManagementService } from './src/services/userManagementService.js'

console.log('🧪 测试userManagementService...')

async function testUserService() {
  try {
    console.log('📋 获取用户列表...')
    const users = await userManagementService.getAllUsers()
    
    console.log(`✅ 成功获取 ${users.length} 个用户:`)
    users.forEach((user, index) => {
      console.log(`${index + 1}. ${user.email} (${user.role}) - ${user.metadata.full_name}`)
    })
    
    return users
  } catch (error) {
    console.error('❌ 测试失败:', error)
    return []
  }
}

testUserService()