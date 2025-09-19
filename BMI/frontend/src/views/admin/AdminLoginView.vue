<template>
  <div class="admin-login-container">
    <div class="login-box">
      <div class="header">
        <el-icon class="admin-icon">
          <Setting />
        </el-icon>
        <h2>北冥智学管理中心</h2>
        <p>Bei Ming Intelligence Admin Center</p>
      </div>

      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        class="login-form"
        @submit.prevent="handleLogin"
      >
        <el-form-item prop="email">
          <el-input
            v-model="loginForm.email"
            placeholder="管理员邮箱"
            prefix-icon="User"
            size="large"
            type="email"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="密码"
            prefix-icon="Lock"
            size="large"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            :loading="loading"
            type="primary"
            class="login-button"
            size="large"
            @click="handleLogin"
          >
            <span v-if="!loading">登录管理中心</span>
            <span v-else>正在验证...</span>
          </el-button>
        </el-form-item>
      </el-form>

      <div class="footer">
        <div class="service-status">
          <el-tag :type="serviceHealthy ? 'success' : 'danger'" size="small">
            {{ serviceHealthy ? '认证服务正常' : '认证服务异常' }}
          </el-tag>
        </div>
        <div class="default-credentials">
          <el-text size="small" type="info">
            管理员: admin@beiming.ai / admin123<br>
            超级管理员: superadmin@beiming.ai / superadmin123
          </el-text>
        </div>
      </div>
    </div>

    <!-- 背景装饰 -->
    <div class="background-pattern"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElForm } from 'element-plus'
import { Setting, User, Lock } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { adminAuthService, type AdminLoginRequest } from '@/services/adminAuthService'

const router = useRouter()
const authStore = useAuthStore()
const loginFormRef = ref<InstanceType<typeof ElForm>>()

// 表单数据
const loginForm = reactive<AdminLoginRequest>({
  email: '',
  password: ''
})

// 表单验证规则
const loginRules = {
  email: [
    { required: true, message: '请输入管理员邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ]
}

// 状态
const loading = ref(false)
const serviceHealthy = ref(false)

// 登录处理
const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    // 验证表单
    await loginFormRef.value.validate()
    
    loading.value = true

    // 使用auth store进行登录，它会验证管理员权限
    await authStore.login({
      username: loginForm.email, // Auth store expects username field
      password: loginForm.password
    })

    // 验证用户是否为管理员
    if (!authStore.user || (authStore.user.role !== 'admin' && authStore.user.role !== 'super_admin')) {
      await authStore.logout()
      throw new Error('您没有管理员权限')
    }
    
    ElMessage.success('登录成功，欢迎回来！')
    
    // Auth store will automatically redirect to /admin due to router guards
    
  } catch (error) {
    console.error('登录失败:', error)
    ElMessage.error(error instanceof Error ? error.message : '登录失败')
  } finally {
    loading.value = false
  }
}

// 检查服务健康状态
const checkServiceHealth = async () => {
  try {
    serviceHealthy.value = await adminAuthService.checkHealth()
  } catch (error) {
    serviceHealthy.value = false
  }
}

// 页面挂载时检查服务状态
onMounted(() => {
  checkServiceHealth()
  
  // 定期检查服务状态
  setInterval(checkServiceHealth, 30000)
})
</script>

<style scoped>
.admin-login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

.background-pattern {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    radial-gradient(circle at 25% 25%, rgba(255, 255, 255, 0.1) 2px, transparent 2px),
    radial-gradient(circle at 75% 75%, rgba(255, 255, 255, 0.1) 2px, transparent 2px);
  background-size: 60px 60px;
  z-index: 0;
}

.login-box {
  width: 100%;
  max-width: 400px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 40px;
  box-shadow: 
    0 20px 60px rgba(0, 0, 0, 0.2),
    0 0 40px rgba(255, 255, 255, 0.1) inset;
  position: relative;
  z-index: 1;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.admin-icon {
  font-size: 48px;
  color: #667eea;
  margin-bottom: 16px;
}

.header h2 {
  color: #2c3e50;
  margin: 0 0 8px 0;
  font-weight: 600;
  font-size: 24px;
}

.header p {
  color: #7f8c8d;
  margin: 0;
  font-size: 14px;
  font-weight: 300;
}

.login-form {
  margin-bottom: 20px;
}

.login-form .el-form-item {
  margin-bottom: 20px;
}

.login-button {
  width: 100%;
  height: 48px;
  font-size: 16px;
  font-weight: 500;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  transition: all 0.3s ease;
}

.login-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
}

.footer {
  border-top: 1px solid #e8ecf0;
  padding-top: 20px;
  text-align: center;
}

.service-status {
  margin-bottom: 12px;
}

.default-credentials {
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #667eea;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-box {
    margin: 20px;
    padding: 30px 20px;
  }
  
  .header h2 {
    font-size: 20px;
  }
  
  .admin-icon {
    font-size: 36px;
  }
}

/* 动画效果 */
.login-box {
  animation: slideInUp 0.6s ease-out;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 表单聚焦效果 */
.login-form :deep(.el-input__wrapper) {
  transition: all 0.3s ease;
}

.login-form :deep(.el-input__wrapper:hover),
.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
}
</style>