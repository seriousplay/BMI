<template>
  <div class="forgot-password-view">
    <div class="auth-form">
      <div class="form-header">
        <el-icon class="header-icon">
          <Lock />
        </el-icon>
        <h2 class="form-title">Reset Password</h2>
        <p class="form-subtitle">
          Enter your email address and we'll send you a link to reset your password.
        </p>
      </div>

      <el-form
        v-if="!emailSent"
        ref="forgotFormRef"
        :model="forgotForm"
        :rules="forgotRules"
        @submit.prevent="handleForgotPassword"
        class="forgot-form"
        size="large"
      >
        <el-form-item prop="email">
          <el-input
            v-model="forgotForm.email"
            type="email"
            placeholder="Enter your email address"
            :prefix-icon="Message"
            clearable
            autocomplete="email"
            @keyup.enter="handleForgotPassword"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            native-type="submit"
            :loading="authStore.loading"
            class="submit-btn"
            block
          >
            <span v-if="!authStore.loading">Send Reset Link</span>
            <span v-else>Sending...</span>
          </el-button>
        </el-form-item>
      </el-form>

      <!-- Success state -->
      <div v-else class="success-state">
        <el-icon class="success-icon">
          <CircleCheckFilled />
        </el-icon>
        <h3 class="success-title">Check Your Email</h3>
        <p class="success-message">
          We've sent a password reset link to <strong>{{ forgotForm.email }}</strong>.
          Please check your email and follow the instructions to reset your password.
        </p>
        
        <div class="success-actions">
          <el-button @click="resendEmail" :disabled="resendDisabled" size="large">
            {{ resendDisabled ? `Resend in ${resendCountdown}s` : 'Resend Email' }}
          </el-button>
        </div>
      </div>

      <!-- Back to login -->
      <div class="form-footer">
        <router-link to="/auth/login" class="back-link">
          <el-icon><ArrowLeft /></el-icon>
          Back to Login
        </router-link>
      </div>

      <!-- Additional help -->
      <div class="help-section">
        <h4>Having trouble?</h4>
        <ul>
          <li>Check your spam or junk mail folder</li>
          <li>Make sure you entered the correct email address</li>
          <li>Contact our support team if you need additional help</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onUnmounted } from 'vue'
import { ElMessage, type FormInstance } from 'element-plus'
import { Lock, Message, CircleCheckFilled, ArrowLeft } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const forgotFormRef = ref<FormInstance>()
const emailSent = ref(false)
const resendDisabled = ref(false)
const resendCountdown = ref(0)

let resendTimer: NodeJS.Timeout | null = null

const forgotForm = reactive({
  email: ''
})

const forgotRules = {
  email: [
    { required: true, message: 'Please enter your email address', trigger: 'blur' },
    { type: 'email', message: 'Please enter a valid email address', trigger: 'blur' }
  ]
}

const handleForgotPassword = async () => {
  if (!forgotFormRef.value) return
  
  const valid = await forgotFormRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    await authStore.forgotPassword(forgotForm.email)
    emailSent.value = true
    startResendTimer()
    ElMessage.success('Password reset email sent successfully!')
  } catch (error: any) {
    console.error('Forgot password failed:', error)
    ElMessage.error(error.message || 'Failed to send reset email. Please try again.')
  }
}

const resendEmail = async () => {
  if (resendDisabled.value) return
  
  try {
    await authStore.forgotPassword(forgotForm.email)
    startResendTimer()
    ElMessage.success('Password reset email sent again!')
  } catch (error: any) {
    console.error('Resend failed:', error)
    ElMessage.error(error.message || 'Failed to resend email. Please try again.')
  }
}

const startResendTimer = () => {
  resendDisabled.value = true
  resendCountdown.value = 60
  
  resendTimer = setInterval(() => {
    resendCountdown.value--
    if (resendCountdown.value <= 0) {
      resendDisabled.value = false
      if (resendTimer) {
        clearInterval(resendTimer)
        resendTimer = null
      }
    }
  }, 1000)
}

onUnmounted(() => {
  if (resendTimer) {
    clearInterval(resendTimer)
  }
})
</script>

<style scoped>
.forgot-password-view {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.auth-form {
  width: 100%;
  max-width: 450px;
  text-align: center;
}

.form-header {
  margin-bottom: 2.5rem;
}

.header-icon {
  font-size: 3rem;
  color: var(--bmi-blue);
  margin-bottom: 1rem;
  display: inline-block;
  padding: 1rem;
  background: rgba(102, 126, 234, 0.1);
  border-radius: 50%;
}

.form-title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 1rem 0;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.form-subtitle {
  color: #666;
  margin: 0;
  font-size: 1rem;
  line-height: 1.5;
}

.forgot-form {
  margin-bottom: 2rem;
}

.submit-btn {
  height: 48px;
  font-size: 1rem;
  font-weight: 600;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  border: none;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.submit-btn:hover {
  background: linear-gradient(135deg, #5a6fd8, #6b4190);
  transform: translateY(-1px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.success-state {
  text-align: center;
  padding: 2rem 0;
}

.success-icon {
  font-size: 4rem;
  color: #10b981;
  margin-bottom: 1.5rem;
  display: inline-block;
}

.success-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 1rem 0;
}

.success-message {
  color: #666;
  line-height: 1.6;
  margin-bottom: 2rem;
}

.success-actions {
  margin-bottom: 2rem;
}

.form-footer {
  margin: 2rem 0;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--bmi-blue);
  text-decoration: none;
  font-weight: 500;
  transition: all 0.2s ease;
}

.back-link:hover {
  color: var(--bmi-purple);
  transform: translateX(-2px);
}

.help-section {
  background: rgba(102, 126, 234, 0.05);
  padding: 2rem;
  border-radius: 16px;
  text-align: left;
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.help-section h4 {
  margin: 0 0 1rem 0;
  color: #333;
  font-size: 1rem;
  font-weight: 600;
}

.help-section ul {
  margin: 0;
  padding-left: 1.5rem;
  color: #666;
}

.help-section li {
  margin-bottom: 0.5rem;
  line-height: 1.4;
}

.help-section li:last-child {
  margin-bottom: 0;
}

/* Responsive design */
@media (max-width: 480px) {
  .auth-form {
    padding: 0 1rem;
  }
  
  .form-title {
    font-size: 1.75rem;
  }
  
  .header-icon {
    font-size: 2.5rem;
    padding: 0.75rem;
  }
  
  .help-section {
    padding: 1.5rem;
    text-align: center;
  }
  
  .help-section ul {
    text-align: left;
  }
}

/* Custom input styles */
:deep(.el-input__inner) {
  height: 48px;
  border-radius: 12px;
  border: 2px solid #e2e8f0;
  transition: all 0.2s ease;
}

:deep(.el-input__inner:focus) {
  border-color: var(--bmi-blue);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

:deep(.el-input__prefix) {
  color: #a0aec0;
}

:deep(.el-form-item.is-error .el-input__inner) {
  border-color: #f56565;
}
</style>