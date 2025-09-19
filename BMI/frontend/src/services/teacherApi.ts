// Teacher API Service for 北冥智学 Frontend
import axios from 'axios'

// Base API configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8010'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for authentication
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// Teacher API endpoints
export const teacherApi = {
  // Authentication
  login: async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password })
    return response.data
  },

  // Get current user info
  getCurrentUser: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },

  // Cross-curricular project management
  getCrossCurricularProjects: async () => {
    const response = await api.get('/api/v1/teacher/cross-curricular/projects')
    return response.data
  },

  createCrossCurricularProject: async (projectData: any) => {
    const response = await api.post('/api/v1/teacher/cross-curricular/projects', projectData)
    return response.data
  },

  // AI Teaching Assistant
  getAIAssistantSuggestions: async (scenario: string, context?: any) => {
    const response = await api.post('/api/v1/teacher/ai-assistant/suggestions', {
      scenario,
      context,
    })
    return response.data
  },

  // Student monitoring
  getStudentProgress: async (studentId: string) => {
    const response = await api.get(`/learning/progress/${studentId}`)
    return response.data
  },

  getStudentKnowledgeMap: async (studentId: string) => {
    const response = await api.get(`/learning/knowledge-map/${studentId}`)
    return response.data
  },

  // Dashboard statistics
  getDashboardStats: async () => {
    const response = await api.get('/api/v1/teacher/dashboard/stats')
    return response.data
  },

  // Learning analytics
  getLearningAnalytics: async (classId?: string) => {
    const params = classId ? { class_id: classId } : {}
    const response = await api.get('/api/v1/teacher/analytics/learning', { params })
    return response.data
  },
}

// Test backend connection
export const testBackendConnection = async (): Promise<boolean> => {
  try {
    // Test authentication endpoint
    await api.get('/auth/me')
    return true
  } catch (error) {
    console.error('Backend connection test failed:', error)
    return false
  }
}

export default teacherApi