import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Layout components
import DefaultLayout from '@/components/layout/DefaultLayout.vue'
import AuthLayout from '@/components/layout/AuthLayout.vue'
import DashboardLayout from '@/components/layout/DashboardLayout.vue'

const routes: RouteRecordRaw[] = [
  // Auth routes
  {
    path: '/auth',
    component: AuthLayout,
    children: [
      {
        path: 'login',
        name: 'Login',
        component: () => import('@/views/auth/LoginView.vue'),
        meta: { requiresGuest: true }
      },
      {
        path: 'register',
        name: 'Register',
        component: () => import('@/views/auth/RegisterView.vue'),
        meta: { requiresGuest: true }
      },
      {
        path: 'forgot-password',
        name: 'ForgotPassword',
        component: () => import('@/views/auth/ForgotPasswordView.vue'),
        meta: { requiresGuest: true }
      },
      {
        path: 'admin-login',
        name: 'AdminLogin',
        component: () => import('@/views/admin/AdminLoginView.vue'),
        meta: { requiresGuest: true }
      }
    ]
  },

  // Student routes
  {
    path: '/student',
    component: DashboardLayout,
    meta: { requiresAuth: true, role: 'student' },
    children: [
      {
        path: '',
        name: 'StudentDashboard',
        component: () => import('@/views/student/DashboardView.vue')
      },
      {
        path: 'courses',
        name: 'StudentCourses',
        component: () => import('@/views/student/CoursesView.vue')
      },
      {
        path: 'courses/:id',
        name: 'CourseDetail',
        component: () => import('@/views/student/CourseDetailView.vue'),
        props: true
      },
      {
        path: 'ai-tutor',
        name: 'AITutor',
        component: () => import('@/views/student/AITutorView.vue')
      },
      {
        path: 'progress',
        name: 'StudentProgress',
        component: () => import('@/views/student/ProgressView.vue')
      },
      {
        path: 'assignments',
        name: 'StudentAssignments',
        component: () => import('@/views/student/AssignmentsView.vue')
      },
      {
        path: 'achievements',
        name: 'StudentAchievements',
        component: () => import('@/views/student/AchievementsView.vue')
      },
      {
        path: 'learning-progress',
        name: 'LearningProgress',
        component: () => import('@/views/student/LearningProgressView.vue')
      },
      {
        path: 'smart-learning',
        name: 'SmartLearning',
        component: () => import('@/views/student/SmartLearningView.vue')
      },
      {
        path: 'integration-test',
        name: 'IntegrationTest',
        component: () => import('@/views/test/IntegrationTestView.vue')
      },
      {
        path: 'test-registration',
        name: 'TestRegistration',
        component: () => import('@/views/TestRegistrationView.vue')
      }
    ]
  },

  // Teacher routes
  {
    path: '/teacher',
    component: DashboardLayout,
    meta: { requiresAuth: true, role: 'teacher' },
    children: [
      {
        path: '',
        name: 'TeacherWorkbench',
        component: () => import('@/views/teacher/TeacherWorkbench.vue'),
        meta: { title: '工作台' }
      },
      {
        path: 'monitoring',
        name: 'MonitoringCenter',
        component: () => import('@/views/teacher/MonitoringCenter.vue'),
        meta: { title: '实时监控' }
      },
      {
        path: 'teaching-studio',
        name: 'TeachingStudio', 
        component: () => import('@/views/teacher/TeachingStudio.vue'),
        meta: { title: '教学工作室' }
      },
      {
        path: 'collaboration',
        name: 'CollaborationHub',
        component: () => import('@/views/teacher/CollaborationHub.vue'),
        meta: { title: '项目制学习' }
      },
      {
        path: 'insights',
        name: 'InsightsCenter',
        component: () => import('@/views/teacher/InsightsCenter.vue'),
        meta: { title: '数据洞察' }
      },
      // Legacy routes for backward compatibility
      {
        path: 'classes',
        name: 'TeacherClasses',
        redirect: '/teacher/monitoring'
      },
      {
        path: 'classes/:id',
        name: 'ClassDetail',
        component: () => import('@/views/teacher/ClassDetailView.vue'),
        props: true
      },
      {
        path: 'students',
        name: 'TeacherStudents',
        redirect: '/teacher/monitoring'
      },
      {
        path: 'course-design',
        name: 'CourseDesign',
        redirect: '/teacher/teaching-studio'
      },
      {
        path: 'assignments',
        name: 'TeacherAssignments',
        redirect: '/teacher/teaching-studio'
      },
      {
        path: 'analytics',
        name: 'TeacherAnalytics',
        redirect: '/teacher/insights'
      },
      {
        path: 'cross-curricular',
        name: 'CrossCurricularProjects',
        redirect: '/teacher/collaboration'
      },
      {
        path: 'ai-assistant',
        name: 'AITeachingAssistant',
        redirect: '/teacher/teaching-studio'
      }
    ]
  },

  // Parent routes
  {
    path: '/parent',
    component: DashboardLayout,
    meta: { requiresAuth: true, role: 'parent' },
    children: [
      {
        path: '',
        name: 'ParentDashboard',
        component: () => import('@/views/parent/DashboardView.vue')
      },
      {
        path: 'children',
        name: 'ParentChildren',
        component: () => import('@/views/parent/ChildrenView.vue')
      },
      {
        path: 'reports',
        name: 'ParentReports',
        component: () => import('@/views/parent/ReportsView.vue')
      },
      {
        path: 'communication',
        name: 'ParentCommunication',
        component: () => import('@/views/parent/CommunicationView.vue')
      },
      {
        path: 'calendar',
        name: 'ParentCalendar',
        component: () => import('@/views/parent/CalendarView.vue')
      }
    ]
  },

  // Admin routes
  {
    path: '/admin',
    component: DashboardLayout,
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/DashboardView.vue'),
        meta: { title: '管理员仪表板' }
      },
      {
        path: 'system-config',
        name: 'SystemConfig',
        component: () => import('@/views/admin/SystemConfigView.vue'),
        meta: { title: '系统配置', permission: 'system_config' }
      },
      {
        path: 'ai-config',
        name: 'AIConfig',
        component: () => import('@/views/admin/AIConfigView.vue'),
        meta: { title: 'AI配置', permission: 'ai_config' }
      },
      {
        path: 'prompt-management',
        name: 'PromptManagement',
        component: () => import('@/views/admin/PromptManagementView.vue'),
        meta: { title: 'Prompt管理', permission: 'prompt_management' }
      },
      {
        path: 'user-management',
        name: 'UserManagement',
        component: () => import('@/views/admin/UserManagementView.vue'),
        meta: { title: '用户管理', permission: 'user_management' }
      },
      {
        path: 'service-monitor',
        name: 'ServiceMonitor',
        component: () => import('@/views/admin/ServiceMonitorView.vue'),
        meta: { title: '服务监控', permission: 'service_monitoring' }
      },
      {
        path: 'log-management',
        name: 'LogManagement',
        component: () => import('@/views/admin/LogManagementView.vue'),
        meta: { title: '日志管理', permission: 'log_management' }
      },
      {
        path: 'content-management',
        name: 'ContentManagement',
        component: () => import('@/views/admin/ContentManagementView.vue'),
        meta: { title: '内容管理', permission: 'content_management' }
      },
      {
        path: 'security-management',
        name: 'SecurityManagement',
        component: () => import('@/views/admin/SecurityManagementView.vue'),
        meta: { title: '安全管理', permission: 'security_management' }
      }
    ]
  },

  // Common routes
  {
    path: '/',
    component: DefaultLayout,
    children: [
      {
        path: '',
        name: 'Home',
        component: () => import('@/views/common/HomeView.vue')
      },
      {
        path: 'catalog',
        name: 'CourseCatalog',
        component: () => import('@/views/common/CourseCatalogView.vue')
      },
      {
        path: 'about',
        name: 'About',
        component: () => import('@/views/common/AboutView.vue')
      }
    ]
  },

  // Catch-all route
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/common/NotFoundView.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// Navigation guards
router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()
  
  // Initialize auth state if not already done
  if (!authStore.initialized) {
    await authStore.initializeAuth()
  }

  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiresGuest = to.matched.some(record => record.meta.requiresGuest)
  const requiredRole = to.matched.find(record => record.meta.role)?.meta.role as string

  // Redirect authenticated users away from auth pages
  if (requiresGuest && authStore.isAuthenticated) {
    const role = authStore.user?.role
    next(role ? `/${role}` : '/')
    return
  }

  // Redirect unauthenticated users to login
  if (requiresAuth && !authStore.isAuthenticated) {
    next('/auth/login')
    return
  }

  // Check role-based access
  if (requiredRole && authStore.user?.role !== requiredRole) {
    // Redirect to appropriate dashboard based on user's actual role
    const userRole = authStore.user?.role
    if (userRole && ['student', 'teacher', 'parent', 'admin'].includes(userRole)) {
      next(`/${userRole}`)
    } else {
      next('/')
    }
    return
  }

  // Check permission-based access for admin routes
  const requiredPermission = to.matched.find(record => record.meta.permission)?.meta.permission as string
  if (requiredPermission && authStore.user?.role === 'admin') {
    // TODO: Check if user has the required permission
    // For now, allow access if user is admin
    // In production, implement proper permission checking
  }

  next()
})

export default router