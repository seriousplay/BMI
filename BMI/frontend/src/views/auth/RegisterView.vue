<template>
  <div class="register-view">
    <div class="auth-form">
      <div class="form-header">
        <h2 class="form-title">加入北冥智学</h2>
        <p class="form-subtitle">创建您的个性化学习账户</p>
      </div>

      <el-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="registerRules"
        @submit.prevent="handleRegister"
        class="register-form"
        size="large"
      >
        <!-- Role selection with improved accessibility -->
        <el-form-item prop="role" class="role-selection">
          <div class="role-selection-title">选择您的角色：</div>
          <div class="role-cards">
            <div 
              v-for="role in roles" 
              :key="role.value"
              class="role-card"
              :class="{ 'active': registerForm.role === role.value }"
              @click="registerForm.role = role.value"
              @keydown.enter="registerForm.role = role.value"
              @keydown.space="registerForm.role = role.value"
              tabindex="0"
              role="button"
              :aria-pressed="registerForm.role === role.value"
              :aria-label="`Select ${role.label} role: ${role.description}`"
            >
              <el-icon class="role-icon">
                <component :is="role.icon" />
              </el-icon>
              <span class="role-label">{{ role.label }}</span>
              <p class="role-description">{{ role.description }}</p>
            </div>
          </div>
        </el-form-item>

        <div class="form-row">
          <el-form-item prop="profile.first_name">
            <el-input
              v-model="registerForm.profile.first_name"
              placeholder="名"
              clearable
            />
          </el-form-item>
          <el-form-item prop="profile.last_name">
            <el-input
              v-model="registerForm.profile.last_name"
              placeholder="姓"
              clearable
            />
          </el-form-item>
        </div>

        <el-form-item prop="email">
          <el-input
            id="email"
            name="email"
            v-model="registerForm.email"
            type="email"
            placeholder="邮箱地址"
            :prefix-icon="Message"
            clearable
            autocomplete="email"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            id="password"
            name="password"
            v-model="registerForm.password"
            type="password"
            placeholder="密码"
            :prefix-icon="Lock"
            show-password
            clearable
            autocomplete="new-password"
          />
          <div class="password-strength">
            <div class="strength-bar">
              <div 
                class="strength-fill" 
                :class="`strength-${passwordStrength.level}`"
                :style="{ width: passwordStrength.percentage + '%' }"
              ></div>
            </div>
            <span class="strength-text">{{ passwordStrength.text }}</span>
            <div v-if="registerForm.password && passwordStrength.tips" class="strength-tips">
              {{ passwordStrength.tips }}
            </div>
          </div>
        </el-form-item>

        <el-form-item prop="confirmPassword">
          <el-input
            id="confirmPassword"
            name="confirmPassword"
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="确认密码"
            :prefix-icon="Lock"
            show-password
            clearable
            autocomplete="new-password"
          />
        </el-form-item>

        <!-- Additional fields based on role -->
        <div v-if="registerForm.role === 'student'" class="role-specific-fields">
          <el-form-item prop="profile.grade_level">
            <el-select v-model="registerForm.profile.grade_level" placeholder="年级" style="width: 100%">
              <el-option v-for="grade in grades" :key="grade" :label="`${grade}年级`" :value="grade" />
            </el-select>
          </el-form-item>
        </div>

        <div v-if="registerForm.role === 'teacher'" class="role-specific-fields">
          <el-form-item prop="subjects">
            <el-select 
              v-model="subjects" 
              multiple 
              placeholder="教学科目" 
              style="width: 100%"
              collapse-tags
              collapse-tags-tooltip
            >
              <el-option v-for="subject in availableSubjects" :key="subject" :label="subject" :value="subject" />
            </el-select>
          </el-form-item>
        </div>

        <!-- Terms and Privacy -->
        <el-form-item prop="agreeToTerms">
          <el-checkbox 
            id="agreeToTerms" 
            name="agreeToTerms" 
            v-model="registerForm.agreeToTerms"
          >
我同意遵守
            <a href="#" @click.prevent="showTerms = true" class="link">服务条款</a>
            和
            <a href="#" @click.prevent="showPrivacy = true" class="link">隐私政策</a>
          </el-checkbox>
        </el-form-item>

        <!-- Register button -->
        <el-form-item>
          <el-button
            type="primary"
            native-type="submit"
            :loading="authStore.loading"
            :disabled="!registerForm.agreeToTerms"
            class="register-btn"
            block
          >
            <span v-if="!authStore.loading">Create Account</span>
            <span v-else>Creating Account...</span>
          </el-button>
        </el-form-item>

        <!-- Login link -->
        <div class="form-footer">
          <p>
            Already have an account?
            <router-link to="/auth/login" class="login-link">
              Sign in here
            </router-link>
          </p>
        </div>
      </el-form>
    </div>

    <!-- Terms Modal -->
    <el-dialog v-model="showTerms" title="Terms of Service" width="80%" max-width="600px">
      <div class="terms-content">
        <h3>Terms of Service for Bei Ming Intelligence</h3>
        <p>By using BMI platform, you agree to our terms of service...</p>
        <!-- Add actual terms content -->
      </div>
    </el-dialog>

    <!-- Privacy Modal -->
    <el-dialog v-model="showPrivacy" title="Privacy Policy" width="80%" max-width="600px">
      <div class="privacy-content">
        <h3>Privacy Policy for Bei Ming Intelligence</h3>
        <p>Your privacy is important to us...</p>
        <!-- Add actual privacy policy content -->
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage, type FormInstance } from 'element-plus'
import { User, Message, Lock, UserFilled, School, Monitor } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import type { RegisterData, UserRole } from '@/types'

const authStore = useAuthStore()
const registerFormRef = ref<FormInstance>()
const subjects = ref<string[]>([])
const showTerms = ref(false)
const showPrivacy = ref(false)

const roles = [
  {
    value: 'student' as UserRole,
    label: 'Student',
    description: 'Access personalized learning content',
    icon: UserFilled
  },
  {
    value: 'teacher' as UserRole,
    label: 'Teacher',
    description: 'Create and manage courses',
    icon: School
  },
  {
    value: 'parent' as UserRole,
    label: 'Parent',
    description: 'Monitor your child\'s progress',
    icon: Monitor
  }
]

const grades = [6, 7, 8, 9, 10, 11, 12]
const availableSubjects = [
  'Mathematics', 'Science', 'English', 'History', 'Geography',
  'Physics', 'Chemistry', 'Biology', 'Computer Science', 'Art'
]

// Local form interface with confirmPassword and agreeToTerms
interface RegisterFormData {
  email: string
  password: string
  confirmPassword: string
  role: string
  profile: {
    first_name: string
    last_name: string
    language_preference: string
    grade_level?: number
  }
  agreeToTerms: boolean
}

const registerForm = reactive<RegisterFormData>({
  email: '',
  password: '',
  confirmPassword: '',
  role: 'student',
  profile: {
    first_name: '',
    last_name: '',
    language_preference: 'en'
  },
  agreeToTerms: false
})

// Password strength calculator with educational tips
const passwordStrength = computed(() => {
  const password = registerForm.password
  if (!password) return { level: 'weak', percentage: 0, text: '', tips: '' }
  
  const checks = {
    length: password.length >= 8,
    lowercase: /[a-z]/.test(password),
    uppercase: /[A-Z]/.test(password),
    number: /\d/.test(password),
    special: /[!@#$%^&*(),.?":{}|<>]/.test(password)
  }
  
  const score = Object.values(checks).filter(Boolean).length
  
  // Generate helpful tips
  let tips = ''
  if (!checks.length) tips = 'Try using at least 8 characters'
  else if (!checks.lowercase) tips = 'Add some lowercase letters (a-z)'
  else if (!checks.uppercase) tips = 'Add some uppercase letters (A-Z)'  
  else if (!checks.number) tips = 'Include at least one number (0-9)'
  else if (!checks.special) tips = 'Add a special character (!@#$%^&*)'
  else tips = 'Great! Your password looks secure 🎉'
  
  const levels = [
    { level: 'weak', percentage: 20, text: 'Too Weak', tips },
    { level: 'weak', percentage: 40, text: 'Weak', tips },
    { level: 'medium', percentage: 60, text: 'Good', tips },
    { level: 'strong', percentage: 80, text: 'Strong', tips },
    { level: 'strong', percentage: 100, text: 'Very Strong', tips }
  ]
  
  return levels[score] || levels[0]
})

const registerRules = {
  role: [
    { required: true, message: 'Please select your role', trigger: 'change' }
  ],
  'profile.first_name': [
    { required: true, message: 'Please enter your first name', trigger: 'blur' }
  ],
  'profile.last_name': [
    { required: true, message: 'Please enter your last name', trigger: 'blur' }
  ],
  email: [
    { required: true, message: 'Please enter your email address', trigger: 'blur' },
    { type: 'email', message: 'Please enter a valid email address', trigger: 'blur' }
  ],
  password: [
    { required: true, message: 'Please enter a password', trigger: 'blur' },
    { min: 8, message: 'Password must be at least 8 characters', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: 'Please confirm your password', trigger: 'blur' },
    {
      validator: (_rule: any, value: string, callback: any) => {
        if (value !== registerForm.password) {
          callback(new Error('Passwords do not match'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  agreeToTerms: [
    {
      validator: (_rule: any, value: boolean, callback: any) => {
        if (!value) {
          callback(new Error('You must agree to the terms and privacy policy'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ]
}

const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  const valid = await registerFormRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    // Add grade level for students
    if (registerForm.role === 'student' && registerForm.profile.grade_level) {
      // Grade level is already in the form
    }
    
    // Add subjects for teachers
    if (registerForm.role === 'teacher' && subjects.value.length > 0) {
      (registerForm as any).subjects = subjects.value
    }

    // Create RegisterData for Supabase
    const registrationData: RegisterData = {
      username: registerForm.email, // Use email as username for Supabase
      email: registerForm.email,
      password: registerForm.password,
      role: registerForm.role,
      profile: {
        first_name: registerForm.profile.first_name,
        last_name: registerForm.profile.last_name,
        language_preference: registerForm.profile.language_preference,
        grade_level: registerForm.profile.grade_level
      }
    }
    
    await authStore.register(registrationData)
    ElMessage.success('Account created successfully!')
  } catch (error: any) {
    console.error('Registration failed:', error)
    ElMessage.error(error.message || 'Registration failed. Please try again.')
  }
}
</script>

<style scoped>
.register-view {
  height: 100%;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 2rem 0;
}

.auth-form {
  width: 100%;
  max-width: 500px;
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

.role-selection {
  margin-bottom: 2rem;
}

.role-selection-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--bmi-text-primary);
  margin-bottom: 1rem;
  text-align: center;
}

.role-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
}

.role-card {
  padding: 1.5rem 1rem;
  border: 2px solid #e2e8f0;
  border-radius: 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: white;
}

.role-card:hover,
.role-card:focus {
  border-color: var(--bmi-blue);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.15);
  outline: 2px solid var(--bmi-focus);
  outline-offset: 2px;
}

.role-card.active {
  border-color: var(--bmi-blue);
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  color: white;
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(102, 126, 234, 0.3);
}

.role-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
  display: block;
}

.role-label {
  font-weight: 600;
  font-size: 1rem;
  display: block;
  margin-bottom: 0.25rem;
}

.role-description {
  font-size: 0.8rem;
  margin: 0;
  opacity: 0.8;
  line-height: 1.3;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.password-strength {
  margin-top: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.strength-bar {
  flex: 1;
  height: 4px;
  background: #e2e8f0;
  border-radius: 2px;
  overflow: hidden;
}

.strength-fill {
  height: 100%;
  transition: all 0.3s ease;
  border-radius: 2px;
}

.strength-weak {
  background: #ef4444;
}

.strength-medium {
  background: #f59e0b;
}

.strength-strong {
  background: #10b981;
}

.strength-text {
  font-size: 0.75rem;
  color: var(--bmi-text-secondary);
  min-width: 70px;
  font-weight: 500;
}

.strength-tips {
  margin-top: 0.5rem;
  font-size: 0.8rem;
  color: var(--bmi-text-secondary);
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.7);
  border-radius: 8px;
  border-left: 3px solid var(--bmi-cyan);
  font-weight: 500;
}

.role-specific-fields {
  margin: 1rem 0;
}

.register-btn {
  height: 48px;
  font-size: 1rem;
  font-weight: 600;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  border: none;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.register-btn:hover:not(.is-disabled) {
  background: linear-gradient(135deg, #5a6fd8, #6b4190);
  transform: translateY(-1px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.register-btn.is-disabled {
  opacity: 0.6;
  cursor: not-allowed;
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

.login-link, .link {
  color: var(--bmi-blue);
  text-decoration: none;
  font-weight: 600;
}

.login-link:hover, .link:hover {
  text-decoration: underline;
}

.terms-content, .privacy-content {
  line-height: 1.6;
  color: #333;
}

.terms-content h3, .privacy-content h3 {
  color: var(--bmi-blue);
  margin-bottom: 1rem;
}

/* Responsive design */
@media (max-width: 640px) {
  .auth-form {
    padding: 0 1rem;
  }
  
  .role-cards {
    grid-template-columns: 1fr;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .form-title {
    font-size: 1.75rem;
  }
}

/* Custom form styles */
:deep(.el-form-item) {
  margin-bottom: 1.5rem;
}

:deep(.el-input__inner), :deep(.el-select .el-input__inner) {
  height: 48px;
  border-radius: 12px;
  border: 2px solid #e2e8f0;
  transition: all 0.2s ease;
}

:deep(.el-input__inner:focus), :deep(.el-select:hover .el-input__inner) {
  border-color: var(--bmi-blue);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

:deep(.el-checkbox__label) {
  font-size: 0.9rem;
  color: var(--bmi-text-secondary);
  font-weight: 500;
  line-height: 1.4;
}

:deep(.el-form-item.is-error .el-input__inner) {
  border-color: #f56565;
}
</style>