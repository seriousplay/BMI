<template>
  <div class="login-view">
    <div class="auth-form">
      <div class="form-header">
        <h2 class="form-title">欢迎回来</h2>
        <p class="form-subtitle">登录您的北冥智学账户</p>
      </div>

      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        @submit.prevent="handleLogin"
        class="login-form"
        size="large"
      >
        <el-form-item prop="username">
          <el-input
            id="loginUsername"
            name="username"
            v-model="loginForm.username"
            type="text"
            placeholder="用户名或邮箱"
            :prefix-icon="Message"
            clearable
            autocomplete="email"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            id="loginPassword"
            name="password"
            v-model="loginForm.password"
            type="password"
            placeholder="密码"
            :prefix-icon="Lock"
            show-password
            clearable
            autocomplete="current-password"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <div class="form-options">
          <el-checkbox v-model="rememberMe">记住我</el-checkbox>
          <router-link to="/auth/forgot-password" class="forgot-link">
            忘记密码？
          </router-link>
        </div>

        <el-form-item>
          <el-button
            type="primary"
            native-type="submit"
            :loading="authStore.loading"
            class="login-btn"
            block
          >
            <span v-if="!authStore.loading">登录</span>
            <span v-else>登录中...</span>
          </el-button>
        </el-form-item>


        <!-- Sign up link -->
        <div class="form-footer">
          <p>
            还没有账户？
            <router-link to="/auth/register" class="register-link">
              立即注册
            </router-link>
          </p>
        </div>

      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance } from 'element-plus'
import { Message, Lock } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import type { LoginCredentials } from '@/types'

const router = useRouter()
const authStore = useAuthStore()

const loginFormRef = ref<FormInstance>()
const rememberMe = ref(false)

const loginForm = reactive<LoginCredentials>({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名或邮箱', trigger: 'blur' },
    { min: 3, message: '用户名至少需要3个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少需要6个字符', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  const valid = await loginFormRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    await authStore.login(loginForm)
    ElMessage.success('登录成功！')
  } catch (error: any) {
    console.error('Login failed:', error)
    ElMessage.error(error.message || '登录失败，请重试。')
  }
}


</script>

<style scoped>
.login-view {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.auth-form {
  width: 100%;
  max-width: 400px;
}

.form-header {
  text-align: center;
  margin-bottom: 2rem;
}

.form-title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 0.5rem 0;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.form-subtitle {
  color: var(--bmi-text-secondary);
  margin: 0;
  font-size: 1rem;
  font-weight: 500;
}

.login-form {
  margin-bottom: 1rem;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 1rem 0;
  padding: 0.5rem 0;
}

.forgot-link {
  color: var(--bmi-blue);
  text-decoration: none;
  font-size: 0.9rem;
}

.forgot-link:hover {
  text-decoration: underline;
}

.login-btn {
  height: 48px;
  font-size: 1rem;
  font-weight: 600;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  border: none;
  border-radius: 12px;
}

.login-btn:hover {
  background: linear-gradient(135deg, #5a6fd8, #6b4190);
  transform: translateY(-1px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.form-footer {
  text-align: center;
  margin-top: 2rem;
}

.form-footer p {
  color: var(--bmi-text-secondary);
  margin: 0;
  font-weight: 500;
}

.register-link {
  color: var(--bmi-blue);
  text-decoration: none;
  font-weight: 600;
}

.register-link:hover {
  text-decoration: underline;
}

/* Responsive design */
@media (max-width: 480px) {
  .auth-form {
    padding: 0 1rem;
  }
  
  .form-title {
    font-size: 1.75rem;
  }
  
  .social-buttons {
    flex-direction: column;
  }
  
  .demo-buttons {
    flex-direction: column;
  }
}

/* Form validation styles - 适配新的无边框设计 */
:deep(.el-form-item.is-error .el-input__wrapper) {
  background: rgba(254, 226, 226, 0.8);
  box-shadow: 0 2px 8px rgba(245, 101, 101, 0.15);
}

:deep(.el-form-item.is-error .el-input__wrapper:hover) {
  background: rgba(254, 226, 226, 0.9);
  box-shadow: 0 4px 12px rgba(245, 101, 101, 0.2);
}

:deep(.el-form-item.is-success .el-input__wrapper) {
  background: rgba(240, 253, 244, 0.8);
  box-shadow: 0 2px 8px rgba(72, 187, 120, 0.15);
}

:deep(.el-form-item.is-success .el-input__wrapper:hover) {
  background: rgba(240, 253, 244, 0.9);
  box-shadow: 0 4px 12px rgba(72, 187, 120, 0.2);
}

/* Custom input styles - 现代无边框设计 */
:deep(.el-input__wrapper) {
  background: rgba(248, 250, 252, 0.8);
  border: none;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  transition: all 0.3s ease;
  padding: 4px 16px;
  backdrop-filter: blur(10px);
}

:deep(.el-input__inner) {
  height: 48px;
  border: none;
  background: transparent;
  font-size: 15px;
  font-weight: 500;
  color: #2d3748;
  padding-left: 8px;
}

:deep(.el-input__inner::placeholder) {
  color: #a0aec0;
  font-weight: 400;
}

:deep(.el-input__wrapper:hover) {
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  transform: translateY(-1px);
}

:deep(.el-input.is-focus .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.95);
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.15);
  transform: translateY(-2px);
}

:deep(.el-input__prefix) {
  color: #667eea;
  margin-right: 8px;
}

:deep(.el-input__suffix) {
  color: #a0aec0;
}
</style>