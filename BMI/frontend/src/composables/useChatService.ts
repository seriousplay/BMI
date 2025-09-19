/**
 * 统一聊天服务 Composable
 * 整合文本和语音模式的聊天数据管理
 */
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'

// 统一消息接口
export interface UnifiedMessage {
  id: string
  sender: 'user' | 'ai'
  content: string
  timestamp: string
  type: 'text' | 'voice'
  
  // 语音相关字段
  audioUrl?: string
  duration?: number
  
  // 文本相关字段
  messageType?: 'text' | 'code' | 'image'
  liked?: boolean
  isPlayingAudio?: boolean
  playingVoice?: boolean
  
  // 共用字段
  keywords?: string[]
  subject?: string
}

// 聊天模式
export type ChatMode = 'text' | 'voice'

// 聊天会话接口
export interface ChatSession {
  id: string
  title: string
  subject: string
  mode: ChatMode
  messages: UnifiedMessage[]
  createdAt: string
  updatedAt: string
}

export function useChatService() {
  // 状态管理
  const currentMode = ref<ChatMode>('text')
  const currentSession = ref<ChatSession | null>(null)
  const messages = ref<UnifiedMessage[]>([])
  const sessionHistory = ref<ChatSession[]>([])
  
  // 当前会话信息
  const currentSubject = ref<string>('')
  const studentName = ref<string>('学生')
  
  /**
   * 创建新的聊天会话
   */
  const createNewSession = (subject: string = '', mode: ChatMode = 'text'): ChatSession => {
    const now = new Date().toISOString()
    const session: ChatSession = {
      id: `session_${Date.now()}`,
      title: subject ? `${subject}学习` : '新的对话',
      subject,
      mode,
      messages: [],
      createdAt: now,
      updatedAt: now
    }
    
    currentSession.value = session
    currentSubject.value = subject
    messages.value = []
    
    return session
  }
  
  /**
   * 添加消息到当前会话
   */
  const addMessage = (message: Omit<UnifiedMessage, 'id' | 'timestamp'>): UnifiedMessage => {
    const newMessage: UnifiedMessage = {
      ...message,
      id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date().toISOString()
    }
    
    messages.value.push(newMessage)
    
    // 更新当前会话
    if (currentSession.value) {
      currentSession.value.messages = [...messages.value]
      currentSession.value.updatedAt = newMessage.timestamp
    }
    
    return newMessage
  }
  
  /**
   * 切换聊天模式
   */
  const switchMode = (newMode: ChatMode) => {
    console.log(`🔄 切换聊天模式: ${currentMode.value} -> ${newMode}`)
    
    // 保存当前会话状态
    if (currentSession.value) {
      currentSession.value.messages = [...messages.value]
      currentSession.value.mode = newMode
    }
    
    currentMode.value = newMode
    
    ElMessage.success(`已切换到${newMode === 'voice' ? '语音' : '文本'}模式`)
  }
  
  /**
   * 从语音消息转换为统一消息格式
   */
  const convertVoiceMessage = (voiceMsg: any): UnifiedMessage => {
    return {
      id: voiceMsg.id,
      sender: voiceMsg.sender,
      content: voiceMsg.content,
      timestamp: voiceMsg.timestamp,
      type: 'voice',
      audioUrl: voiceMsg.audioUrl,
      duration: voiceMsg.duration,
      keywords: voiceMsg.keywords
    }
  }
  
  /**
   * 从文本消息转换为统一消息格式
   */
  const convertTextMessage = (textMsg: any): UnifiedMessage => {
    return {
      id: textMsg.id,
      sender: textMsg.sender,
      content: textMsg.content,
      timestamp: textMsg.timestamp,
      type: 'text',
      messageType: textMsg.type || 'text',
      liked: textMsg.liked,
      isPlayingAudio: textMsg.isPlayingAudio,
      playingVoice: textMsg.playingVoice,
      keywords: textMsg.keywords
    }
  }
  
  /**
   * 同步语音消息到统一消息列表
   */
  const syncVoiceMessages = (voiceMessages: any[]) => {
    console.log('🔄 同步语音消息到统一列表', voiceMessages.length)
    
    // 清空现有消息，重新添加
    const existingTextMessages = messages.value.filter(msg => msg.type === 'text')
    const convertedVoiceMessages = voiceMessages.map(convertVoiceMessage)
    
    // 按时间戳排序合并所有消息
    const allMessages = [...existingTextMessages, ...convertedVoiceMessages]
      .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime())
    
    messages.value = allMessages
  }
  
  /**
   * 同步文本消息到统一消息列表
   */
  const syncTextMessages = (textMessages: any[]) => {
    console.log('🔄 同步文本消息到统一列表', textMessages.length)
    
    // 清空现有消息，重新添加
    const existingVoiceMessages = messages.value.filter(msg => msg.type === 'voice')
    const convertedTextMessages = textMessages.map(convertTextMessage)
    
    // 按时间戳排序合并所有消息
    const allMessages = [...existingVoiceMessages, ...convertedTextMessages]
      .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime())
    
    messages.value = allMessages
  }
  
  /**
   * 获取指定类型的消息
   */
  const getMessagesByType = (type: 'text' | 'voice') => {
    return computed(() => messages.value.filter(msg => msg.type === type))
  }
  
  /**
   * 清空当前会话
   */
  const clearCurrentSession = () => {
    messages.value = []
    if (currentSession.value) {
      currentSession.value.messages = []
    }
  }
  
  /**
   * 保存会话到历史记录
   */
  const saveSession = () => {
    if (currentSession.value && messages.value.length > 0) {
      const existingIndex = sessionHistory.value.findIndex(s => s.id === currentSession.value!.id)
      
      if (existingIndex >= 0) {
        sessionHistory.value[existingIndex] = { ...currentSession.value }
      } else {
        sessionHistory.value.push({ ...currentSession.value })
      }
      
      // 保存到本地存储
      localStorage.setItem('chatSessions', JSON.stringify(sessionHistory.value))
      ElMessage.success('会话已保存')
    }
  }
  
  /**
   * 加载会话历史
   */
  const loadSessionHistory = () => {
    try {
      const saved = localStorage.getItem('chatSessions')
      if (saved) {
        sessionHistory.value = JSON.parse(saved)
      }
    } catch (error) {
      console.error('加载会话历史失败:', error)
    }
  }
  
  /**
   * 加载指定会话
   */
  const loadSession = (sessionId: string) => {
    const session = sessionHistory.value.find(s => s.id === sessionId)
    if (session) {
      currentSession.value = { ...session }
      messages.value = [...session.messages]
      currentMode.value = session.mode
      currentSubject.value = session.subject
    }
  }
  
  // 计算属性
  const textMessages = computed(() => getMessagesByType('text').value)
  const voiceMessages = computed(() => getMessagesByType('voice').value)
  const messageCount = computed(() => messages.value.length)
  const hasMessages = computed(() => messageCount.value > 0)
  
  // 监听模式变化
  watch(currentMode, (newMode, oldMode) => {
    console.log(`模式切换: ${oldMode} -> ${newMode}`)
  })
  
  // 初始化
  loadSessionHistory()
  
  return {
    // 状态
    currentMode,
    currentSession,
    messages,
    sessionHistory,
    currentSubject,
    studentName,
    
    // 计算属性
    textMessages,
    voiceMessages,
    messageCount,
    hasMessages,
    
    // 方法
    createNewSession,
    addMessage,
    switchMode,
    syncVoiceMessages,
    syncTextMessages,
    convertVoiceMessage,
    convertTextMessage,
    getMessagesByType,
    clearCurrentSession,
    saveSession,
    loadSessionHistory,
    loadSession
  }
}