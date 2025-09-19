/**
 * API端点统一管理
 * 所有前端API调用都应使用此文件中定义的端点
 */

export const API_ENDPOINTS = {
  // 认证模块
  AUTH: {
    LOGIN: '/login',
    REGISTER: '/register',
    LOGOUT: '/auth/logout',
    ME: '/auth/me',
    REFRESH: '/auth/refresh',
    CHANGE_PASSWORD: '/auth/change-password',
    FORGOT_PASSWORD: '/auth/forgot-password',
    RESET_PASSWORD: '/auth/reset-password',
    PROFILE: '/auth/profile'
  },

  // AI代理模块
  AGENTS: {
    CHAT: '/api/v1/agents/chat',
    SESSIONS: '/api/v1/agents/sessions',
    HISTORY: '/api/v1/agents/history'
  },

  // 推荐系统
  RECOMMENDATIONS: '/recommendations',

  // 学习模块
  LEARNING: {
    DASHBOARD: '/learning/dashboard'
  },

  // 教师模块
  TEACHER: {
    CLASSES: '/teacher/classes',
    ASSIGNMENTS: '/teacher/assignments'
  },

  // 系统模块
  SYSTEM: {
    INFO: '/system/info',
    STATS: '/stats'
  },

  // 健康检查 (无版本前缀)
  HEALTH: '/health'
} as const

// 类型定义，确保类型安全
export type AuthEndpoints = typeof API_ENDPOINTS.AUTH
export type AgentEndpoints = typeof API_ENDPOINTS.AGENTS
export type LearningEndpoints = typeof API_ENDPOINTS.LEARNING
export type TeacherEndpoints = typeof API_ENDPOINTS.TEACHER
export type SystemEndpoints = typeof API_ENDPOINTS.SYSTEM

// 辅助函数，用于动态端点
export const buildEndpoint = {
  // 用户相关动态端点
  userProfile: (userId: string) => `/users/${userId}/profile`,
  
  // 聊天相关动态端点
  chatSession: (sessionId: string) => `/agents/sessions/${sessionId}`,
  chatHistory: (sessionId: string) => `/agents/sessions/${sessionId}/messages`,
  
  // 课程相关动态端点
  course: (courseId: string) => `/courses/${courseId}`,
  courseProgress: (courseId: string) => `/courses/${courseId}/progress`,
  
  // 班级相关动态端点
  teacherClass: (classId: string) => `/teacher/classes/${classId}`,
  classStudents: (classId: string) => `/teacher/classes/${classId}/students`,
  
  // 作业相关动态端点
  assignment: (assignmentId: string) => `/teacher/assignments/${assignmentId}`,
  assignmentSubmissions: (assignmentId: string) => `/teacher/assignments/${assignmentId}/submissions`
} as const

export default API_ENDPOINTS