import { apiClient } from './client'
import { API_ENDPOINTS } from './endpoints'
import type { ChatMessage } from '@/types'

export interface ChatRequest {
  message: string
  context?: {
    subject?: string
    session_id?: string
    user_level?: string
  }
}

export interface ChatResponse {
  content: string
  message_id: string
  provider: string
  tokens_used: number
  response_time: number
}

const aiApi = {
  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    const response = await apiClient.post<ChatResponse>(API_ENDPOINTS.AGENTS.CHAT, request)
    return response.data
  },

  async getChatHistory(sessionId?: string): Promise<ChatMessage[]> {
    const response = await apiClient.get<ChatMessage[]>(API_ENDPOINTS.AGENTS.HISTORY, {
      params: { session_id: sessionId }
    })
    return response.data || []
  },

  async createChatSession(subject?: string): Promise<{ session_id: string }> {
    const response = await apiClient.post<{ session_id: string }>(API_ENDPOINTS.AGENTS.SESSIONS, {
      subject
    })
    return response.data
  },

  async getRecommendations(limit = 5): Promise<any[]> {
    const response = await apiClient.get(API_ENDPOINTS.RECOMMENDATIONS, {
      params: { limit }
    })
    return response.data || []
  }
}

export { aiApi }
export default aiApi