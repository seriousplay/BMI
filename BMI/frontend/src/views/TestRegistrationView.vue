<template>
  <div class="test-registration">
    <div class="page-header">
      <h1>测试用户注册功能</h1>
      <p>测试新用户注册后管理员是否能实时看到用户信息</p>
    </div>

    <el-row :gutter="20">
      <!-- 注册表单 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>新用户注册</span>
          </template>
          
          <el-form ref="registerFormRef" :model="registerForm" :rules="registerFormRules" label-width="100px">
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="registerForm.email" placeholder="请输入邮箱" />
            </el-form-item>
            
            <el-form-item label="密码" prop="password">
              <el-input v-model="registerForm.password" type="password" placeholder="请输入密码" show-password />
            </el-form-item>
            
            <el-form-item label="用户名" prop="username">
              <el-input v-model="registerForm.username" placeholder="请输入用户名" />
            </el-form-item>
            
            <el-form-item label="完整姓名" prop="fullName">
              <el-input v-model="registerForm.fullName" placeholder="请输入完整姓名" />
            </el-form-item>
            
            <el-form-item label="名" prop="firstName">
              <el-input v-model="registerForm.firstName" placeholder="请输入名" />
            </el-form-item>
            
            <el-form-item label="姓" prop="lastName">
              <el-input v-model="registerForm.lastName" placeholder="请输入姓" />
            </el-form-item>
            
            <el-form-item label="角色" prop="role">
              <el-select v-model="registerForm.role" placeholder="请选择角色" style="width: 100%">
                <el-option 
                  v-for="role in roleOptions" 
                  :key="role.value" 
                  :label="role.label" 
                  :value="role.value"
                >
                  <span>{{ role.label }}</span>
                  <span style="float: right; color: #8492a6; font-size: 13px">{{ role.description }}</span>
                </el-option>
              </el-select>
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="handleRegister" :loading="registering">
                注册用户
              </el-button>
              <el-button @click="resetForm">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- 用户列表 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>当前用户列表</span>
              <el-button size="small" @click="refreshUsers" :loading="refreshing">
                刷新
              </el-button>
            </div>
          </template>
          
          <div v-loading="loading">
            <div v-if="users.length === 0" class="empty-state">
              <p>暂无用户数据</p>
            </div>
            
            <div v-else>
              <div v-for="user in users" :key="user.id" class="user-item">
                <div class="user-info">
                  <div class="user-header">
                    <span class="username">{{ user.metadata.username }}</span>
                    <el-tag :type="getRoleTagType(user.role)" size="small">
                      {{ getRoleLabel(user.role) }}
                    </el-tag>
                  </div>
                  <div class="user-details">
                    <p><strong>邮箱:</strong> {{ user.email }}</p>
                    <p><strong>姓名:</strong> {{ user.metadata.full_name }}</p>
                    <p><strong>注册时间:</strong> {{ formatDate(user.created_at) }}</p>
                    <p v-if="user.metadata.is_admin"><strong>🔑 管理员权限</strong></p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 测试结果 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <span>测试结果</span>
      </template>
      
      <div v-if="testResults.length > 0">
        <div v-for="(result, index) in testResults" :key="index" class="test-result">
          <el-alert 
            :title="result.title"
            :description="result.description"
            :type="result.type"
            :closable="false"
            show-icon
          />
        </div>
      </div>
      <div v-else>
        <p>尚未进行测试</p>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { simpleRegistrationService } from '@/services/simpleRegistrationService'
import { userManagementService } from '@/services/userManagementService'
import type { UserProfile } from '@/services/userManagementService'

// 响应式数据
const loading = ref(false)
const registering = ref(false)
const refreshing = ref(false)
const users = ref<UserProfile[]>([])
const testResults = ref<Array<{
  title: string
  description: string
  type: 'success' | 'warning' | 'info' | 'error'
}>>([])

// 注册表单
const registerForm = reactive({
  email: '',
  password: '',
  username: '',
  fullName: '',
  firstName: '',
  lastName: '',
  role: 'student'
})

// 表单验证规则
const registerFormRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, message: '用户名长度不能少于3位', trigger: 'blur' }
  ],
  fullName: [
    { required: true, message: '请输入完整姓名', trigger: 'blur' }
  ],
  firstName: [
    { required: true, message: '请输入名', trigger: 'blur' }
  ],
  lastName: [
    { required: true, message: '请输入姓', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

// 角色选项
const roleOptions = simpleRegistrationService.getRoleOptions()

// 方法
const getRoleTagType = (role: string) => {
  const types = {
    admin: 'danger',
    teacher: 'warning',
    student: 'primary',
    parent: 'info'
  } as const
  return types[role as keyof typeof types] || 'info'
}

const getRoleLabel = (role: string) => {
  const labels = {
    admin: '管理员',
    teacher: '教师',
    student: '学生',
    parent: '家长'
  }
  return labels[role as keyof typeof labels] || role
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

const handleRegister = async () => {
  console.log('🧪 [TestRegistration] 开始注册测试...')
  
  registering.value = true
  
  try {
    // 验证表单
    const validation = simpleRegistrationService.validateRegistrationData(registerForm)
    if (!validation.valid) {
      ElMessage.error(validation.errors[0])
      return
    }

    // 准备注册数据
    const registrationData = {
      email: registerForm.email,
      password: registerForm.password,
      username: registerForm.username,
      fullName: registerForm.fullName,
      firstName: registerForm.firstName,
      lastName: registerForm.lastName,
      role: registerForm.role
    }

    console.log('📝 [TestRegistration] 注册数据:', registrationData)

    // 执行注册
    const result = await simpleRegistrationService.registerUser(registrationData)
    
    console.log('📊 [TestRegistration] 注册结果:', result)

    if (result.success) {
      ElMessage.success('用户注册成功！')
      
      // 添加成功测试结果
      testResults.value.push({
        title: '注册成功',
        description: `用户 ${registerForm.email} 注册成功，角色：${getRoleLabel(registerForm.role)}`,
        type: 'success'
      })

      // 重置表单
      resetForm()

      // 等待一下然后刷新用户列表
      setTimeout(() => {
        refreshUsers()
      }, 2000)

    } else {
      ElMessage.error(`注册失败: ${result.message}`)
      
      testResults.value.push({
        title: '注册失败',
        description: result.message,
        type: 'error'
      })
    }

  } catch (error) {
    console.error('💥 [TestRegistration] 注册异常:', error)
    ElMessage.error(`注册异常: ${error}`)
    
    testResults.value.push({
      title: '注册异常',
      description: String(error),
      type: 'error'
    })
  } finally {
    registering.value = false
  }
}

const refreshUsers = async () => {
  console.log('🔄 [TestRegistration] 刷新用户列表...')
  
  refreshing.value = true
  loading.value = true
  
  try {
    const userList = await userManagementService.getAllUsers()
    users.value = userList
    
    console.log(`✅ [TestRegistration] 获取到 ${userList.length} 个用户`)
    
    testResults.value.push({
      title: '用户列表刷新',
      description: `成功获取 ${userList.length} 个用户`,
      type: 'info'
    })

  } catch (error) {
    console.error('❌ [TestRegistration] 刷新用户列表失败:', error)
    ElMessage.error('刷新用户列表失败')
    
    testResults.value.push({
      title: '刷新失败',
      description: String(error),
      type: 'error'
    })
  } finally {
    refreshing.value = false
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(registerForm, {
    email: '',
    password: '',
    username: '',
    fullName: '',
    firstName: '',
    lastName: '',
    role: 'student'
  })
}

// 初始化
onMounted(() => {
  refreshUsers()
})
</script>

<style scoped>
.test-registration {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
  text-align: center;
}

.page-header h1 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.page-header p {
  color: #7f8c8d;
  font-size: 16px;
}

.user-item {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 15px;
  background: #fafafa;
}

.user-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.username {
  font-size: 16px;
  font-weight: 600;
  color: #2c3e50;
}

.user-details p {
  margin: 5px 0;
  font-size: 14px;
  color: #606266;
}

.empty-state {
  text-align: center;
  color: #909399;
  padding: 40px 0;
}

.test-result {
  margin-bottom: 15px;
}

.test-result:last-child {
  margin-bottom: 0;
}
</style>