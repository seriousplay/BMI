import { AppConfig } from '@/types'

// 环境变量配置
export const config: AppConfig = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3003/api',
  apiTimeout: Number(import.meta.env.VITE_API_TIMEOUT) || 10000,
  appName: import.meta.env.VITE_APP_TITLE || 'EduAI平台',
  version: import.meta.env.VITE_APP_VERSION || '1.0.0',
  environment: (import.meta.env.MODE as 'development' | 'staging' | 'production') || 'development',
}

// API 端点配置
export const apiEndpoints = {
  auth: {
    login: '/auth/login',
    logout: '/auth/logout',
    register: '/auth/register',
    refresh: '/auth/refresh',
    profile: '/auth/profile',
  },
  users: {
    list: '/users',
    detail: (id: string) => `/users/${id}`,
    create: '/users',
    update: (id: string) => `/users/${id}`,
    delete: (id: string) => `/users/${id}`,
  },
  courses: {
    list: '/courses',
    detail: (id: string) => `/courses/${id}`,
    create: '/courses',
    update: (id: string) => `/courses/${id}`,
    delete: (id: string) => `/courses/${id}`,
    enroll: (id: string) => `/courses/${id}/enroll`,
  },
  enrollments: {
    list: '/enrollments',
    detail: (id: string) => `/enrollments/${id}`,
    create: '/enrollments',
    update: (id: string) => `/enrollments/${id}`,
    delete: (id: string) => `/enrollments/${id}`,
  },
  dashboard: {
    stats: '/dashboard/stats',
    charts: '/dashboard/charts',
  },
} as const

// 应用常量
export const APP_CONSTANTS = {
  // 分页配置
  PAGINATION: {
    DEFAULT_PAGE_SIZE: 10,
    PAGE_SIZE_OPTIONS: [10, 20, 50, 100],
  },
  
  // 文件上传配置
  FILE_UPLOAD: {
    MAX_SIZE: 10 * 1024 * 1024, // 10MB
    ALLOWED_IMAGE_TYPES: ['image/jpeg', 'image/png', 'image/webp'],
    ALLOWED_DOCUMENT_TYPES: ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
  },
  
  // 本地存储键
  STORAGE_KEYS: {
    ACCESS_TOKEN: 'edu_ai_access_token',
    REFRESH_TOKEN: 'edu_ai_refresh_token',
    USER_INFO: 'edu_ai_user_info',
    THEME_CONFIG: 'edu_ai_theme_config',
    LANGUAGE: 'edu_ai_language',
  },
  
  // 路由路径
  ROUTES: {
    HOME: '/',
    LOGIN: '/login',
    REGISTER: '/register',
    DASHBOARD: '/dashboard',
    COURSES: '/courses',
    COURSE_DETAIL: '/courses/:id',
    STUDENTS: '/students',
    TEACHERS: '/teachers',
    PROFILE: '/profile',
    SETTINGS: '/settings',
  },
  
  // 消息配置
  MESSAGES: {
    SUCCESS: {
      LOGIN: '登录成功',
      LOGOUT: '退出成功',
      SAVE: '保存成功',
      DELETE: '删除成功',
      CREATE: '创建成功',
      UPDATE: '更新成功',
    },
    ERROR: {
      LOGIN_FAILED: '登录失败，请检查用户名和密码',
      NETWORK_ERROR: '网络连接异常，请稍后重试',
      PERMISSION_DENIED: '权限不足，无法执行此操作',
      UNKNOWN_ERROR: '未知错误，请联系管理员',
    },
  },
  
  // 课程相关常量
  COURSE: {
    LEVELS: [
      { value: 'beginner', label: '初级' },
      { value: 'intermediate', label: '中级' },
      { value: 'advanced', label: '高级' },
    ],
    CATEGORIES: [
      { value: 'programming', label: '编程开发' },
      { value: 'design', label: '设计创意' },
      { value: 'business', label: '商业管理' },
      { value: 'language', label: '语言学习' },
      { value: 'science', label: '科学技术' },
      { value: 'art', label: '艺术人文' },
    ],
    STATUSES: [
      { value: 'draft', label: '草稿' },
      { value: 'published', label: '已发布' },
      { value: 'archived', label: '已归档' },
    ],
  },
  
  // 用户相关常量
  USER: {
    ROLES: [
      { value: 'admin', label: '管理员' },
      { value: 'teacher', label: '教师' },
      { value: 'student', label: '学生' },
    ],
    STATUSES: [
      { value: 'active', label: '活跃' },
      { value: 'inactive', label: '不活跃' },
      { value: 'suspended', label: '已暂停' },
    ],
  },
  
  // 主题配置
  THEME: {
    DEFAULT_PRIMARY_COLOR: '#0ea5e9',
    DEFAULT_BORDER_RADIUS: 6,
  },
  
  // 时间格式
  DATE_FORMATS: {
    DATE: 'YYYY-MM-DD',
    DATETIME: 'YYYY-MM-DD HH:mm:ss',
    TIME: 'HH:mm:ss',
    MONTH: 'YYYY-MM',
    YEAR: 'YYYY',
  },
} as const

// 开发环境配置
export const isDevelopment = config.environment === 'development'
export const isProduction = config.environment === 'production'

// 功能开关配置
export const FEATURE_FLAGS = {
  ENABLE_DARK_MODE: true,
  ENABLE_NOTIFICATIONS: true,
  ENABLE_ANALYTICS: isProduction,
  ENABLE_DEBUG_TOOLS: isDevelopment,
  ENABLE_PWA: false,
} as const

// 性能配置
export const PERFORMANCE = {
  API_CACHE_DURATION: 5 * 60 * 1000, // 5分钟
  DEBOUNCE_DELAY: 300, // 300ms
  THROTTLE_DELAY: 1000, // 1秒
} as const