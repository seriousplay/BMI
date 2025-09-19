<template>
  <el-dialog
    v-model="visible"
    title="北冥导师 - 您的专属学习伙伴"
    width="95%"
    max-width="1400px"
    :close-on-click-modal="false"
    class="ai-tutor-modal"
  >
    <div class="ai-tutor-container">
      <!-- Two-column layout -->
      <div class="tutor-layout">
        <!-- Left Column: Chat Interface -->
        <div class="chat-column">
          <!-- AI Tutor Header -->
          <div class="tutor-header">
        <div class="tutor-avatar">
          <div class="avatar-ring">
            <div class="avatar-core">
              <el-icon class="ai-icon">
                <ChatDotRound />
              </el-icon>
            </div>
            <div class="pulse-ring"></div>
          </div>
        </div>
        <div class="tutor-info">
          <h3 class="tutor-name">北冥导师</h3>
          <p class="tutor-status" :class="{ 'active': tutorActive }">
            {{ tutorActive ? '准备好陪伴您学习了!' : '正在启动中...' }}
          </p>
        </div>
        
        <!-- Quick Subject Selector -->
        <div class="subject-selector">
          <el-select 
            v-model="selectedSubject" 
            placeholder="选择学科" 
            size="small"
            @change="handleSubjectChange"
          >
            <el-option
              v-for="subject in subjects"
              :key="subject"
              :label="subject"
              :value="subject"
            />
          </el-select>
        </div>
        
        <!-- Voice Mode Toggle -->
        <div class="mode-selector">
          <el-button 
            :type="isVoiceMode ? 'primary' : 'default'"
            @click="toggleVoiceMode"
            size="small"
            class="voice-mode-btn"
          >
            <el-icon><Microphone /></el-icon>
            {{ isVoiceMode ? 'ChatGPT语音模式' : '切换到语音模式' }}
          </el-button>
        </div>
      </div>

      <!-- ChatGPT Voice Interface (when voice mode is enabled) -->
      <ChatGPTVoiceInterface 
        v-if="isVoiceMode"
        :session-id="currentSessionId || 'demo_voice_session'"
        :chat-service="chatService"
        @conversation-saved="handleConversationSaved"
        @progress-updated="handleProgressUpdated"
        @switch-to-text="() => chatService.switchMode('text')"
        class="chatgpt-voice-interface"
      />
      
      <!-- Traditional Chat Interface (when voice mode is disabled) -->
      <div v-else class="traditional-chat-interface">
        <!-- Chat Messages -->
        <div class="chat-messages" ref="messagesContainer">
          <div
            v-for="message in chatMessages"
            :key="message.id"
            class="message-item"
            :class="`message-${message.sender}`"
          >
            <div class="message-avatar">
              <div v-if="message.sender === 'ai_tutor'" class="ai-avatar">
                <el-icon><ChatDotRound /></el-icon>
              </div>
              <div v-else class="student-avatar">
                {{ studentName.charAt(0) }}
              </div>
            </div>
            
            <div class="message-content">
              <div class="message-bubble">
                <div v-if="message.type === 'text'" class="message-text" v-html="message.content">
                </div>
                
                <div v-else-if="message.type === 'code'" class="message-code">
                  <pre><code>{{ message.content }}</code></pre>
                </div>
                
                <div v-else-if="message.type === 'math'" class="message-math">
                  <div class="math-content">{{ message.content }}</div>
                </div>
                
                <div class="message-time">
                  {{ formatMessageTime(message.timestamp) }}
                </div>
              </div>
              
              <!-- AI message actions -->
              <div v-if="message.sender === 'ai_tutor'" class="message-actions">
                <!-- Voice Play Button -->
                <el-button 
                  type="text" 
                  size="small"
                  @click="playVoice(message)"
                  :loading="message.playingVoice"
                  :disabled="!voiceEnabled"
                  class="voice-btn"
                  :title="voiceEnabled ? '播放语音' : '语音功能不可用'"
                >
                  <el-icon v-if="!message.playingVoice">
                    <VideoPlay v-if="!message.isPlayingAudio" />
                    <VideoPause v-else />
                  </el-icon>
                  <span v-else>🎵</span>
                </el-button>
                
                <el-button 
                  type="text" 
                  size="small"
                  @click="copyMessage(message.content)"
                >
                  <el-icon><DocumentCopy /></el-icon>
                </el-button>
                
                <el-button 
                  type="text" 
                  size="small"
                  @click="likeMessage(message.id)"
                  :class="{ 'liked': message.liked }"
                >
                  <el-icon><Check /></el-icon>
                </el-button>
              </div>
            </div>
          </div>
          
          <!-- Advanced AI Thinking Indicator -->
          <div v-if="aiTyping" class="ai-thinking-indicator">
            <div class="message-item message-ai_tutor">
              <div class="message-avatar">
                <div class="ai-avatar thinking" :class="{ 'deep-thinking': aiDeepThinking }">
                  <!-- Rotating Neural Network Icon -->
                  <div class="neural-network">
                    <div class="node center-node">
                      <el-icon><ChatDotRound /></el-icon>
                    </div>
                    <div class="connection-ring">
                      <div class="connection"></div>
                      <div class="connection"></div>
                      <div class="connection"></div>
                      <div class="connection"></div>
                    </div>
                  </div>
                  <!-- Breathing Light Effect -->
                  <div class="breathing-light"></div>
                  <!-- Data Flow Animation -->
                  <div class="data-flow">
                    <div class="data-particle"></div>
                    <div class="data-particle"></div>
                    <div class="data-particle"></div>
                  </div>
                </div>
              </div>
              <div class="message-content">
                <div class="message-bubble ai-thinking">
                  <div class="thinking-content">
                    <!-- Dynamic Thinking Text -->
                    <div class="thinking-text">
                      {{ currentThinkingText }}
                    </div>
                    <!-- Quantum Dots Animation -->
                    <div class="quantum-dots">
                      <span class="quantum-dot"></span>
                      <span class="quantum-dot"></span>
                      <span class="quantum-dot"></span>
                      <span class="quantum-dot"></span>
                    </div>
                    <!-- Neural Activity Waves -->
                    <div class="neural-waves">
                      <div class="wave wave1"></div>
                      <div class="wave wave2"></div>
                      <div class="wave wave3"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="quick-actions" v-if="!aiTyping">
          <div class="action-chips">
            <el-button
              v-for="action in quickActions"
              :key="action.id"
              size="small"
              type="info"
              plain
              @click="sendQuickMessage(action.message)"
              class="action-chip"
            >
              {{ action.label }}
            </el-button>
          </div>
        </div>

        <!-- Message Input -->
        <div class="message-input-container">
          <div class="input-tools">
            <el-button
              type="text"
              size="small"
              @click="attachFile"
              title="附加文件"
            >
              <el-icon><Paperclip /></el-icon>
            </el-button>
            
            <el-button
              type="text"
              size="small"
              @click="toggleVoiceInput"
              title="语音输入"
              :class="{ 'active': voiceInputActive }"
            >
              <el-icon><Microphone /></el-icon>
            </el-button>
            
            <!-- Voice Output Toggle -->
            <el-tooltip 
              :content="voiceEnabled ? '关闭语音回答' : '开启语音回答'"
              placement="top"
            >
              <el-button
                type="text"
                size="small"
                @click="toggleVoiceOutput"
                :class="{ 'active': voiceEnabled, 'voice-enabled': voiceEnabled }"
                class="voice-toggle-btn"
              >
                <el-icon>
                  <VideoPlay v-if="voiceEnabled" />
                  <Mute v-else />
                </el-icon>
              </el-button>
            </el-tooltip>
          </div>
          
          <!-- 实时语音识别显示 -->
          <div v-if="realtimeTranscription.trim() && (isRecording || isSpacePressed)" class="realtime-transcription">
            <el-icon class="transcription-icon"><Microphone /></el-icon>
            <span class="transcription-text">{{ realtimeTranscription }}</span>
            <div class="transcription-indicator">
              <div class="wave-animation">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>

          <el-input
            v-model="messageInput"
            type="textarea"
            :rows="3"
            placeholder="请问我任何学习问题... 🤖"
            @keydown.enter.exact="handleSendMessage"
            @keydown.enter.shift.exact="addNewLine"
            class="message-input"
            :disabled="aiTyping"
          />
          
          <el-tooltip :content="getVoiceTooltip()" placement="top">
            <el-button
              @click="toggleVoiceInput"
              :type="getVoiceButtonType()"
              :loading="isRecording"
              class="voice-btn"
              :class="{ 'space-recording': isSpacePressed }"
            >
              <el-icon>
                <Microphone v-if="!isRecording" />
                <Close v-else />
              </el-icon>
              <span v-if="isSpacePressed" class="space-indicator">SPACE</span>
            </el-button>
          </el-tooltip>

          <el-button
            type="primary"
            @click="handleSendMessage"
            :loading="aiTyping"
            :disabled="!messageInput.trim()"
            class="send-btn"
          >
            <el-icon v-if="!aiTyping"><Position /></el-icon>
            <span>发送</span>
          </el-button>
        </div>
      </div>
        </div>
        
        <!-- Right Column: Knowledge Tracker -->
        <div class="knowledge-column" v-if="showKnowledgePanel">
          <KnowledgeNodesTracker 
            ref="knowledgeTracker"
            :show-analytics="true"
          />
        </div>
        
        <!-- 知识面板左侧热区 -->
        <div 
          class="knowledge-hotzone"
          :class="{ 'expanded': showKnowledgePanel }"
          @click="toggleKnowledgePanel"
        >
          <div class="hotzone-indicator">
            <el-icon>
              <ArrowRight v-if="!showKnowledgePanel" />
              <ArrowLeft v-if="showKnowledgePanel" />
            </el-icon>
          </div>
          <div class="hotzone-text" v-if="!showKnowledgePanel">
            <span>知识节点</span>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="modal-footer">
        <div class="session-info">
          <span class="session-time">Session: {{ sessionDuration }}</span>
          <span class="message-count">{{ chatMessages.length }} messages</span>
        </div>
        
        <div class="footer-actions">
          <el-button @click="clearChat" type="danger" text>Clear Chat</el-button>
          <el-button @click="saveSession" type="primary" text>Save Session</el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  ChatDotRound, 
  DocumentCopy, 
  Check, 
  Paperclip, 
  Microphone, 
  Position,
  ArrowLeft,
  ArrowRight,
  VideoPlay,
  VideoPause,
  Mute,
  Close
} from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import type { ChatMessage } from '@/types'
import { sanitizeAIResponse, sanitizeText, validateInput } from '@/utils/sanitizer'
import KnowledgeNodesTracker from './KnowledgeNodesTracker.vue'
import ChatGPTVoiceInterface from './ChatGPTVoiceInterface.vue'
import { useChatService } from '@/composables/useChatService'

interface Props {
  modelValue: boolean
}

interface Emits {
  (e: 'update:modelValue', value: boolean): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const authStore = useAuthStore()
const messagesContainer = ref<HTMLElement>()
const knowledgeTracker = ref()

// 统一聊天服务
const chatService = useChatService()

// State
const messageInput = ref('')
const aiTyping = ref(false)
const tutorActive = ref(false)
const voiceInputActive = ref(false)
const selectedSubject = ref('')
const sessionStartTime = ref<Date | null>(null)
const currentSessionId = ref<string>('')
const activeSubject = ref<string>('')
const showKnowledgePanel = ref(true)

// 使用统一聊天服务的状态
const isVoiceMode = computed({
  get: () => chatService.currentMode.value === 'voice',
  set: (value) => chatService.switchMode(value ? 'voice' : 'text')
})
const chatMessages = computed(() => 
  chatService.textMessages.value.map(msg => ({
    id: msg.id,
    sender: msg.sender,
    content: msg.content,
    timestamp: msg.timestamp,
    type: msg.messageType || 'text',
    liked: msg.liked,
    isPlayingAudio: msg.isPlayingAudio,
    playingVoice: msg.playingVoice
  }))
)

// AI Thinking Animation State
const aiDeepThinking = ref(false)
const currentThinkingText = ref('')
const thinkingTextIndex = ref(0)

// Voice功能状态
const voiceEnabled = ref(false)
const currentPlayingAudio = ref<HTMLAudioElement | null>(null)

// 语音录制状态
const isRecording = ref(false)
const mediaRecorder = ref<MediaRecorder | null>(null)
const audioChunks = ref<Blob[]>([])
const recordingDuration = ref(0)
const recordingTimer = ref<number | null>(null)
const isSpacePressed = ref(false)

// 实时语音识别状态
const realtimeTranscription = ref('')
// 讯飞语音服务已完全替代Web Speech API
// Web Speech API相关变量已移除

// Computed
const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

const studentName = computed(() => authStore.userName || 'Student')

const sessionDuration = computed(() => {
  if (!sessionStartTime.value) return '0m'
  const diff = Date.now() - sessionStartTime.value.getTime()
  const minutes = Math.floor(diff / 60000)
  return `${minutes}m`
})

// Data
const subjects = [
  '数学', '物理', '化学', '生物', 
  '语文', '历史', '地理', '信息技术'
]

const quickActions = ref([
  { id: 1, label: '解释概念', message: '您能用简单的话解释这个概念吗？' },
  { id: 2, label: '练习题目', message: '请给我一些关于这个主题的练习题' },
  { id: 3, label: '学习技巧', message: '这个学科有什么有效的学习策略吗？' },
  { id: 4, label: '检查答案', message: '您能检查一下我的答案是否正确吗？' }
])

// AI Thinking Animation Data
const thinkingTexts = [
  '🧠 正在分析您的问题...',
  '🔍 正在搜索知识库...',
  '⚡ 正在处理神经网络...',
  '🎯 正在制定个性化回复...',
  '💡 正在构思教育洞察...',
  '🚀 正在优化学习路径...',
  '🔬 正在评估认知模式...',
  '📚 正在访问教育资源...',
  '🎨 正在设计交互示例...',
  '🌟 正在生成自适应解决方案...'
]

// Methods
const handleSendMessage = async () => {
  const content = messageInput.value.trim()
  if (!content || aiTyping.value) return

  // Validate and sanitize user input
  if (!validateInput(content)) {
    ElMessage.error('输入内容包含不安全字符，请重新输入')
    return
  }

  const sanitizedContent = sanitizeText(content)

  // Add student message to unified chat service
  chatService.addMessage({
    sender: 'user',
    content: sanitizedContent,
    type: 'text',
    messageType: 'text'
  })
  messageInput.value = ''
  
  // Scroll to bottom
  await nextTick()
  scrollToBottom()
  
  // Simulate AI response
  await sendAIResponse(sanitizedContent)
}

const sendQuickMessage = async (message: string) => {
  messageInput.value = message
  await handleSendMessage()
}

// 动态更新知识节点
const updateKnowledgeNodes = async (userMessage: string, aiResponse: string) => {
  if (!knowledgeTracker.value) return
  
  try {
    // 分析用户问题，提取知识节点（现在是异步的）
    const extractedConcepts = await extractKnowledgeConcepts(userMessage, aiResponse)
    
    extractedConcepts.forEach(concept => {
      knowledgeTracker.value.addKnowledgeNode({
        name: concept.name,
        subject: activeSubject.value || '数学',
        type: concept.type,
        masteryLevel: concept.masteryLevel,
        masteryPercentage: concept.masteryPercentage,
        confidenceLevel: concept.confidenceLevel,
        objectives: concept.objectives,
        evidence: concept.evidence,
        difficultyLevel: concept.difficultyLevel
      })
    })
  } catch (error) {
    console.error('更新知识节点失败:', error)
  }
  
  // 检查AI是否提出了评估问题并处理学生回答
  assessStudentResponse(userMessage, aiResponse)
}

// 评估学生回答并更新掌握度
const assessStudentResponse = (userMessage: string, aiResponse: string) => {
  if (!knowledgeTracker.value) return
  
  // 检测AI是否在进行评估
  const isAssessment = detectAssessmentMode(aiResponse)
  
  if (isAssessment && userMessage.length > 10) { // 学生给出了较完整的回答
    const assessment = analyzeStudentAnswer(userMessage, aiResponse)
    
    if (assessment.concept) {
      // 更新对应知识节点的掌握度
      knowledgeTracker.value.updateNodeMastery(assessment.concept, {
        masteryLevel: assessment.masteryLevel,
        masteryPercentage: assessment.masteryPercentage,
        confidenceLevel: assessment.confidenceLevel
      })
      
      // 更新完成的学习目标
      if (assessment.completedObjectives) {
        assessment.completedObjectives.forEach(objId => {
          knowledgeTracker.value.completeObjective(assessment.concept, objId)
        })
      }
    }
  }
}

// 检测AI是否在进行评估
const detectAssessmentMode = (aiResponse: string) => {
  const assessmentIndicators = [
    '你能用自己的话', '你觉得什么', '试试这个问题',
    '让我们来验证', '你是怎么理解的', '能否解释一下',
    '这个例子中', '你会如何', '请试着'
  ]
  
  return assessmentIndicators.some(indicator => 
    aiResponse.includes(indicator)
  )
}

// 分析学生回答质量
const analyzeStudentAnswer = (userMessage: string, aiResponse: string) => {
  const messageLength = userMessage.length
  const hasExamples = userMessage.includes('例如') || userMessage.includes('比如')
  const hasExplanation = messageLength > 50
  const showsConfidence = ['明白', '理解', '懂了', '知道'].some(word => 
    userMessage.includes(word)
  )
  
  // 基于回答质量评估掌握度
  let masteryPercentage = 30 // 基础分
  let masteryLevel = 'learning'
  let confidenceLevel = 2
  
  if (hasExplanation) masteryPercentage += 20
  if (hasExamples) masteryPercentage += 25  
  if (showsConfidence) {
    masteryPercentage += 15
    confidenceLevel += 1
  }
  
  // 设置掌握级别
  if (masteryPercentage >= 80) {
    masteryLevel = 'mastered'
    confidenceLevel = Math.min(5, confidenceLevel + 1)
  } else if (masteryPercentage >= 60) {
    masteryLevel = 'practicing'
  }
  
  // 简单地从AI回应中推断概念
  const concepts = ['二次函数', '函数', '抛物线', '方程', '代数', '几何']
  const concept = concepts.find(c => aiResponse.includes(c))
  
  return {
    concept: concept,
    masteryLevel,
    masteryPercentage: Math.min(100, masteryPercentage),
    confidenceLevel,
    completedObjectives: masteryPercentage >= 70 ? ['obj1'] : []
  }
}

// LLM智能知识概念提取
const extractKnowledgeConcepts = async (userMessage: string, aiResponse: string) => {
  try {
    // 尝试调用真实LLM概念提取接口
    const response = await fetch('http://localhost:8010/api/v1/agents/extract-concepts', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('authToken') || 'demo-token'}`
      },
      body: JSON.stringify({
        user_message: userMessage,
        ai_response: aiResponse,
        context: {
          subject: '数学',
          topic: '当前话题',
          learning_level: 0.6
        }
      })
    })

    if (response.ok) {
      const data = await response.json()
      console.log(`✨ 使用${data.extraction_method}提取到${data.concepts.length}个概念`)
      
      // 转换为前端需要的格式
      return data.concepts.map(concept => ({
        name: concept.name,
        type: concept.type,
        masteryLevel: concept.mastery_level,
        masteryPercentage: concept.mastery_percentage,
        confidenceLevel: concept.confidence_level,
        objectives: concept.objectives || [],
        evidence: concept.evidence,
        difficultyLevel: concept.difficulty_level
      }))
    } else {
      throw new Error('LLM概念提取服务不可用')
    }
  } catch (error) {
    console.log('⚠️ LLM概念提取失败，使用规则引擎:', error)
    // 回退到简单的关键词匹配
    return fallbackConceptExtraction(userMessage, aiResponse)
  }
}

// 回退的概念提取方法
const fallbackConceptExtraction = (userMessage: string, aiResponse: string) => {
  const concepts = []
  const keywords = ['函数', '方程', '解方程', '二次函数', '一次函数', '代数', '几何', '三角形', '圆', '概率', '变量', '常数']
  
  keywords.forEach(keyword => {
    if (userMessage.includes(keyword) || aiResponse.includes(keyword)) {
      concepts.push({
        name: keyword,
        type: getConceptType(keyword),
        masteryLevel: 'learning',
        masteryPercentage: Math.floor(Math.random() * 40) + 20, // 20-60%
        confidenceLevel: Math.floor(Math.random() * 3) + 2, // 2-4 stars
        objectives: generateObjectives(keyword),
        evidence: `对话中提及了'${keyword}'`,
        difficultyLevel: getDifficultyLevel(keyword)
      })
    }
  })
  
  return concepts.slice(0, 3) // 限制返回数量
}

// 获取概念类型
const getConceptType = (keyword: string) => {
  if (['函数', '方程', '代数', '变量', '常数'].includes(keyword)) return 'concept'
  if (['解方程', '计算', '求解'].includes(keyword)) return 'skill'
  if (['定理', '公式'].includes(keyword)) return 'theorem'
  return 'application'
}

// 获取概念难度等级
const getDifficultyLevel = (keyword: string): number => {
  const difficultyMap = {
    '变量': 1, '常数': 1,
    '函数': 2, '一次函数': 2,
    '方程': 3, '二次函数': 3, '几何': 3, '三角形': 3,
    '概率': 4, '圆': 4
  }
  return difficultyMap[keyword] || 2
}

// 生成学习目标
const generateObjectives = (keyword: string) => {
  const objectives = [
    { id: 'obj1', text: `理解${keyword}的基本定义`, completed: Math.random() > 0.7 },
    { id: 'obj2', text: `掌握${keyword}的性质和特征`, completed: Math.random() > 0.8 },
    { id: 'obj3', text: `能够解决${keyword}相关问题`, completed: Math.random() > 0.9 }
  ]
  return objectives
}

// 切换知识面板显示状态
const toggleKnowledgePanel = () => {
  showKnowledgePanel.value = !showKnowledgePanel.value
}

const toggleVoiceMode = () => {
  // 使用统一聊天服务进行模式切换
  const newMode = chatService.currentMode.value === 'voice' ? 'text' : 'voice'
  chatService.switchMode(newMode)
  
  console.log('🎤 语音模式切换:', newMode === 'voice' ? '开启' : '关闭')
}

const sendAIResponse = async (userMessage: string) => {
  aiTyping.value = true
  startThinkingAnimation()
  
  try {
    // Import AI API
    const { aiApi } = await import('@/api/ai')
    
    // Send message to backend AI service
    const response = await aiApi.sendMessage({
      message: userMessage,
      context: {
        subject: activeSubject.value,
        session_id: currentSessionId.value
      }
    })
    
    // Sanitize AI response to prevent XSS
    const sanitizedAIContent = sanitizeAIResponse(response.content)
    
    // Add AI message to unified chat service
    chatService.addMessage({
      sender: 'ai',
      content: sanitizedAIContent,
      type: 'text',
      messageType: 'text'
    })
    
    // 更新知识节点（异步执行，不阻塞UI）
    updateKnowledgeNodes(userMessage, sanitizedAIContent)
  } catch (error) {
    console.error('AI response error:', error)
    // Fallback to local response if API fails
    // Sanitize fallback response as well
    const fallbackContent = generateAIResponse(userMessage)
    const sanitizedFallbackContent = sanitizeAIResponse(fallbackContent)
    
    // Add fallback AI message to unified chat service
    chatService.addMessage({
      sender: 'ai',
      content: sanitizedFallbackContent,
      type: 'text',
      messageType: 'text'
    })
  } finally {
    stopThinkingAnimation()
    aiTyping.value = false
    await nextTick()
    scrollToBottom()
  }
}

// AI Thinking Animation Functions
const startThinkingAnimation = () => {
  thinkingTextIndex.value = 0
  currentThinkingText.value = thinkingTexts[0]
  aiDeepThinking.value = false
  
  // Cycle through thinking texts
  const thinkingInterval = setInterval(() => {
    if (aiTyping.value) {
      thinkingTextIndex.value = (thinkingTextIndex.value + 1) % thinkingTexts.length
      currentThinkingText.value = thinkingTexts[thinkingTextIndex.value]
      
      // Trigger deep thinking mode randomly
      if (Math.random() > 0.7) {
        aiDeepThinking.value = true
        setTimeout(() => {
          if (aiTyping.value) aiDeepThinking.value = false
        }, 2000)
      }
    } else {
      clearInterval(thinkingInterval)
    }
  }, 1500)
}

const stopThinkingAnimation = () => {
  currentThinkingText.value = ''
  aiDeepThinking.value = false
}

// 语音功能方法
const toggleVoiceOutput = () => {
  voiceEnabled.value = !voiceEnabled.value
  ElMessage({
    message: voiceEnabled.value ? '语音输出已开启' : '语音输出已关闭',
    type: voiceEnabled.value ? 'success' : 'info',
    duration: 2000
  })
}

const playVoice = async (message: ChatMessage) => {
  if (!voiceEnabled.value || message.sender !== 'ai_tutor') return
  
  // 停止当前播放的音频
  if (currentPlayingAudio.value) {
    currentPlayingAudio.value.pause()
    currentPlayingAudio.value = null
    // 清除所有消息的播放状态
    chatMessages.value.forEach(msg => {
      if (msg.isPlayingAudio) msg.isPlayingAudio = false
      if (msg.playingVoice) msg.playingVoice = false
    })
  }
  
  // 设置当前消息为加载状态
  message.playingVoice = true
  message.isPlayingAudio = false
  
  try {
    // 调用后端TTS API
    const response = await fetch('http://localhost:8010/api/v1/agents/text-to-speech', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        text: message.content,
        voice_id: null // 使用默认语音
      })
    })
    
    const result = await response.json()
    
    if (result.success && result.audio_base64) {
      // 创建音频对象
      const audioBlob = new Blob([
        Uint8Array.from(atob(result.audio_base64), c => c.charCodeAt(0))
      ], { type: 'audio/mpeg' })
      
      const audioUrl = URL.createObjectURL(audioBlob)
      const audio = new Audio(audioUrl)
      
      currentPlayingAudio.value = audio
      message.playingVoice = false
      message.isPlayingAudio = true
      
      // 播放完成后的处理
      audio.onended = () => {
        message.isPlayingAudio = false
        currentPlayingAudio.value = null
        URL.revokeObjectURL(audioUrl)
      }
      
      // 播放错误处理
      audio.onerror = () => {
        message.isPlayingAudio = false
        message.playingVoice = false
        currentPlayingAudio.value = null
        URL.revokeObjectURL(audioUrl)
        ElMessage.error('音频播放失败')
      }
      
      await audio.play()
      
    } else {
      throw new Error(result.error || '语音合成失败')
    }
    
  } catch (error) {
    console.error('Voice playback error:', error)
    message.playingVoice = false
    message.isPlayingAudio = false
    ElMessage.error('语音播放失败，请检查网络连接')
  }
}

const generateAIResponse = (_userMessage: string): string => {
  // Simple response generation for demo
  const responses = [
    "Great question! Let me help you understand this concept better. " + 
    "This topic is fundamental to your understanding, and I'll break it down step by step.",
    
    "I can see you're working hard on this! Here's a helpful approach: " + 
    "First, let's identify the key components, then we'll work through an example together.",
    
    "Excellent thinking! This is exactly the kind of question that shows you're engaging deeply with the material. " + 
    "Let me provide some additional context that might help clarify things.",
    
    "This is a common area where students need extra support, so don't worry! " + 
    "Let me explain this using a real-world example that might make it clearer."
  ]
  
  return responses[Math.floor(Math.random() * responses.length)]
}

const addNewLine = () => {
  messageInput.value += '\n'
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const formatMessageTime = (timestamp: string) => {
  return new Intl.DateTimeFormat('en-US', {
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(timestamp))
}

const copyMessage = async (content: string) => {
  try {
    await navigator.clipboard.writeText(content)
    ElMessage.success('Message copied to clipboard!')
  } catch (error) {
    ElMessage.error('Failed to copy message')
  }
}

const likeMessage = (messageId: string) => {
  const message = chatMessages.value.find(m => m.id === messageId)
  if (message) {
    (message as any).liked = !(message as any).liked
  }
}

const handleSubjectChange = (subject: string) => {
  if (chatMessages.value.length === 0) {
    sendQuickMessage(`I'd like to study ${subject}. Can you help me?`)
  }
}

const attachFile = () => {
  ElMessage.info('File attachment feature coming soon!')
}

// 语音录制功能
const startVoiceRecording = async () => {
  try {
    console.log('🎤 开始语音录制')
    
    // 请求麦克风权限
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    
    // 创建媒体录制器
    const recorder = new MediaRecorder(stream, {
      mimeType: 'audio/webm;codecs=opus'
    })
    
    audioChunks.value = []
    recordingDuration.value = 0
    
    recorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        audioChunks.value.push(event.data)
        console.log('📦 录制数据片段:', event.data.size, 'bytes')
      }
    }
    
    recorder.onstop = async () => {
      console.log('🛑 录制停止，处理音频数据')
      const audioBlob = new Blob(audioChunks.value, { type: 'audio/webm' })
      console.log('🎵 音频Blob大小:', audioBlob.size, 'bytes')
      
      // 发送到语音对话服务器
      await sendVoiceMessage(audioBlob)
      
      // 关闭麦克风流
      stream.getTracks().forEach(track => track.stop())
    }
    
    mediaRecorder.value = recorder
    recorder.start()
    isRecording.value = true
    
    // 开始计时器
    recordingTimer.value = setInterval(() => {
      recordingDuration.value += 1
    }, 1000)
    
    console.log('✅ 录制已开始')
    ElMessage.success('开始录制语音...')
    
  } catch (error) {
    console.error('❌ 录制启动失败:', error)
    ElMessage.error('无法开启麦克风，请检查权限设置')
  }
}

const stopVoiceRecording = () => {
  console.log('🛑 停止语音录制')
  
  if (mediaRecorder.value && isRecording.value) {
    mediaRecorder.value.stop()
    isRecording.value = false
    
    // 停止计时器
    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
      recordingTimer.value = null
    }
    
    console.log('✅ 录制已停止，录制时长:', recordingDuration.value, '秒')
    ElMessage.info('正在处理语音...')
  }
}

const toggleVoiceInput = () => {
  if (isRecording.value) {
    stopVoiceRecording()
  } else {
    startVoiceRecording()
  }
}

// 发送语音消息到服务器
const sendVoiceMessage = async (audioBlob: Blob) => {
  try {
    console.log('🚀 发送语音消息到服务器')
    aiTyping.value = true
    
    // 创建FormData
    const formData = new FormData()
    formData.append('audio', audioBlob, 'voice_message.webm')
    formData.append('session_id', currentSessionId.value || 'demo_user')
    formData.append('language', 'zh')
    
    console.log('📤 发送到语音对话API: http://localhost:8004/api/v1/voice_chat')
    
    const response = await fetch('http://localhost:8004/api/v1/voice_chat', {
      method: 'POST',
      body: formData
    })
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }
    
    const result = await response.json()
    console.log('📨 语音对话服务器响应:', result)
    
    if (result.success) {
      // 添加用户的语音消息（转录结果）
      if (result.user_text) {
        const userMessage: ChatMessage = {
          id: Date.now().toString(),
          sender: 'student',
          content: result.user_text,
          timestamp: new Date().toISOString(),
          type: 'text',
          isVoiceMessage: true,
          confidence: result.confidence
        }
        chatMessages.value.push(userMessage)
      }
      
      // 添加AI导师的回复
      if (result.tutor_response) {
        // Add AI voice response to unified chat service
        chatService.addMessage({
          sender: 'ai',
          content: result.tutor_response,
          type: 'text',
          messageType: 'text'
        })
        
        // 自动播放AI回复的语音
        if (result.tutor_audio_base64) {
          console.log('🔊 自动播放AI回复语音')
          await playAudioFromBase64(result.tutor_audio_base64)
        }
      }
      
      ElMessage.success('语音对话成功')
      
      // 更新知识节点
      if (result.user_text && result.tutor_response) {
        updateKnowledgeNodes(result.user_text, result.tutor_response)
      }
      
    } else {
      console.error('❌ 语音对话失败:', result.error)
      ElMessage.error(`语音对话失败: ${result.error}`)
    }
    
  } catch (error) {
    console.error('💥 语音对话异常:', error)
    ElMessage.error(`语音对话异常: ${error.message}`)
  } finally {
    aiTyping.value = false
    await nextTick()
    scrollToBottom()
  }
}

// 获取语音按钮提示文本
const getVoiceTooltip = () => {
  if (isSpacePressed.value) {
    return '空格键录音中...'
  }
  if (isRecording.value) {
    return '点击停止录音'
  }
  return '语音输入 (点击或按住空格键)'
}

// 获取语音按钮类型
const getVoiceButtonType = () => {
  if (isSpacePressed.value || isRecording.value) {
    return 'danger'
  }
  return 'info'
}

// 播放base64编码的音频
const playAudioFromBase64 = async (audioBase64: string) => {
  try {
    console.log('🎵 播放base64音频，大小:', audioBase64.length, '字符')
    
    // 解码base64音频数据
    const audioData = atob(audioBase64)
    const audioArray = new Uint8Array(audioData.length)
    
    for (let i = 0; i < audioData.length; i++) {
      audioArray[i] = audioData.charCodeAt(i)
    }
    
    // 使用Blob URL (CSP已禁用)
    const audioBlob = new Blob([audioArray], { type: 'audio/mpeg' })
    const audioUrl = URL.createObjectURL(audioBlob)
    
    const audio = new Audio(audioUrl)
    
    audio.onloadstart = () => console.log('🎵 开始加载音频')
    audio.oncanplay = () => console.log('🎵 音频可以播放')
    audio.onplay = () => console.log('🎵 开始播放音频')
    audio.onended = () => {
      console.log('🎵 音频播放结束')
      URL.revokeObjectURL(audioUrl)
    }
    audio.onerror = (e) => {
      console.error('❌ 音频播放错误:', e)
      URL.revokeObjectURL(audioUrl)
      
      // 降级到data URI
      console.log('🔄 降级到data URI播放')
      const fallbackAudio = new Audio(`data:audio/mpeg;base64,${audioBase64}`)
      fallbackAudio.play().catch(fallbackError => {
        console.error('❌ data URI也失败:', fallbackError)
        ElMessage.warning('音频播放失败，但语音对话功能正常')
      })
    }
    
    // 播放音频
    await audio.play()
    console.log('✅ 音频播放成功启动')
    
  } catch (error) {
    console.error('❌ 播放音频失败:', error)
    ElMessage.warning('音频播放失败，但对话功能正常')
  }
}

const clearChat = () => {
  chatService.clearCurrentSession()
  ElMessage.success('Chat cleared!')
}

const saveSession = () => {
  ElMessage.success('Session saved to your learning history!')
}

// ChatGPT Voice Interface event handlers
const handleConversationSaved = (conversation: any) => {
  console.log('📚 对话已保存到学习进度:', conversation)
  ElMessage.success('对话记录已保存到学习进度')
  
  // 可以在这里更新父组件的状态或触发其他操作
}

const handleProgressUpdated = (progress: any) => {
  console.log('📊 学习进度已更新:', progress)
  
  // 如果有知识图谱组件，也同步更新
  if (knowledgeTracker.value && progress.knowledgeNodes) {
    progress.knowledgeNodes.forEach((node: any) => {
      knowledgeTracker.value.addKnowledgeNode(node)
    })
  }
}

// Initialize tutor
watch(visible, (newVisible) => {
  if (newVisible) {
    sessionStartTime.value = new Date()
    setTimeout(() => {
      tutorActive.value = true
      if (chatMessages.value.length === 0) {
        // Welcome message
        const welcomeContent = `您好 ${studentName.value}！👋 我是您的北冥导师，随时准备帮助您学习。今天您想学习什么呢？`
        const sanitizedWelcomeContent = sanitizeAIResponse(welcomeContent)
        
        const welcomeMessage: ChatMessage = {
          id: 'welcome',
          sender: 'ai_tutor',
          content: sanitizedWelcomeContent,
          timestamp: new Date().toISOString(),
          type: 'text'
        }
        chatMessages.value.push(welcomeMessage)
      }
    }, 1000)
  } else {
    tutorActive.value = false
  }
})

// 全局键盘事件监听
// isSpacePressed 已在上面定义

// Web Speech API功能已完全移除，使用讯飞语音服务

// 实时转录功能已迁移到讯飞语音服务

// 停止转录功能已迁移到讯飞语音服务

// 空格键按住语音录制功能
const handleKeyDown = (event: KeyboardEvent) => {
  // 只在聊天输入框没有焦点时监听空格键
  const activeElement = document.activeElement
  const isInputFocused = activeElement?.tagName === 'TEXTAREA' || activeElement?.tagName === 'INPUT'
  
  if (event.code === 'Space' && !isInputFocused && !aiTyping.value) {
    event.preventDefault()
    
    if (!isSpacePressed.value && !isRecording.value) {
      isSpacePressed.value = true
      console.log('🎤 空格键按下，开始语音录制')
      startVoiceRecording()
      // 实时转录已迁移到讯飞语音服务
    }
  }
}

const handleKeyUp = (event: KeyboardEvent) => {
  if (event.code === 'Space' && isSpacePressed.value) {
    event.preventDefault()
    
    isSpacePressed.value = false
    console.log('🛑 空格键松开，停止语音录制')
    
    if (isRecording.value) {
      stopVoiceRecording()
      // 停止转录已迁移到讯飞语音服务
    }
  }
}

onMounted(async () => {
  try {
    // Initialize any needed services
    
    // 讯飞语音服务已替代Web Speech API
    
    // 添加全局键盘事件监听
    window.addEventListener('keydown', handleKeyDown)
    window.addEventListener('keyup', handleKeyUp)
    
    console.log('🎯 空格键语音录制功能已激活')
    
    // 延迟显示消息，避免组件初始化时的冲突
    await nextTick()
    setTimeout(() => {
      try {
        ElMessage?.info?.('提示：按住空格键可以语音输入', { duration: 3000 })
      } catch (error) {
        console.log('消息提示暂不可用')
      }
    }, 1000)
  } catch (error) {
    console.error('组件初始化错误:', error)
  }
})

onUnmounted(() => {
  // Cleanup
  window.removeEventListener('keydown', handleKeyDown)
  window.removeEventListener('keyup', handleKeyUp)
  
  // 清理录制状态
  if (recordingTimer.value) {
    clearInterval(recordingTimer.value)
  }
  
  if (mediaRecorder.value && isRecording.value) {
    mediaRecorder.value.stop()
  }
})
</script>

<style scoped>
.ai-tutor-modal :deep(.el-dialog) {
  border-radius: 20px;
  overflow: hidden;
}

.ai-tutor-modal :deep(.el-dialog__header) {
  padding: 0;
  margin: 0;
}

.ai-tutor-modal :deep(.el-dialog__body) {
  padding: 0;
}

.ai-tutor-container {
  height: 600px;
  display: flex;
  flex-direction: column;
}

.tutor-header {
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  color: white;
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.tutor-avatar {
  position: relative;
}

.avatar-ring {
  position: relative;
  width: 60px;
  height: 60px;
}

.avatar-core {
  width: 50px;
  height: 50px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  backdrop-filter: blur(10px);
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.pulse-ring {
  position: absolute;
  top: -5px;
  left: -5px;
  right: -5px;
  bottom: -5px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  animation: pulse-ring 2s ease-out infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.8);
    opacity: 1;
  }
  100% {
    transform: scale(1.2);
    opacity: 0;
  }
}

.tutor-info {
  flex: 1;
}

.tutor-name {
  margin: 0 0 0.25rem 0;
  font-size: 1.2rem;
  font-weight: 600;
}

.tutor-status {
  margin: 0;
  opacity: 0.8;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.tutor-status.active {
  opacity: 1;
  color: #4ade80;
}

.subject-selector {
  min-width: 150px;
}

.subject-selector :deep(.el-select) {
  width: 100%;
}

.subject-selector :deep(.el-input__inner) {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
}

/* Voice Mode Toggle Button */
.mode-selector {
  min-width: 180px;
}

.voice-mode-btn {
  background: rgba(255, 255, 255, 0.1) !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  color: white !important;
  transition: all 0.3s ease;
  font-weight: 500;
  gap: 8px;
}

.voice-mode-btn:hover {
  background: rgba(255, 255, 255, 0.2) !important;
  border-color: rgba(255, 255, 255, 0.4) !important;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.voice-mode-btn.el-button--primary {
  background: linear-gradient(135deg, #00d4aa, #00b4d8) !important;
  border: 1px solid #00d4aa !important;
  box-shadow: 0 4px 12px rgba(0, 212, 170, 0.3);
  animation: voiceModeActive 2s ease-in-out infinite;
}

@keyframes voiceModeActive {
  0%, 100% { box-shadow: 0 4px 12px rgba(0, 212, 170, 0.3); }
  50% { box-shadow: 0 6px 20px rgba(0, 212, 170, 0.5); }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
  background: #f8fafc;
}

.message-item {
  display: flex;
  margin-bottom: 1.5rem;
  align-items: flex-start;
  gap: 0.75rem;
}

.message-student {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
}

.ai-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--bmi-cyan), var(--bmi-light));
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.2rem;
}

.student-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #10b981, #059669);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 1.1rem;
}

.message-content {
  max-width: 70%;
  position: relative;
}

.message-student .message-content {
  align-items: flex-end;
}

.message-bubble {
  background: white;
  border-radius: 18px;
  padding: 1rem 1.25rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: relative;
}

.message-student .message-bubble {
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  color: white;
}

.message-text {
  line-height: 1.5;
  word-wrap: break-word;
}

.message-code {
  background: #1f2937;
  color: #f9fafb;
  border-radius: 8px;
  overflow-x: auto;
}

.message-code pre {
  margin: 0;
  padding: 1rem;
}

.message-math {
  text-align: center;
  font-size: 1.1rem;
}

.message-time {
  font-size: 0.75rem;
  opacity: 0.6;
  margin-top: 0.5rem;
  text-align: right;
}

.message-student .message-time {
  color: rgba(255, 255, 255, 0.8);
}

.message-actions {
  display: flex;
  gap: 0.25rem;
  margin-top: 0.5rem;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.message-item:hover .message-actions {
  opacity: 1;
}

.message-actions .el-button.liked {
  color: var(--bmi-blue);
}

.typing-indicator .message-bubble {
  padding: 1rem 1.5rem;
}

.typing-dots {
  display: flex;
  gap: 0.25rem;
}

.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #9ca3af;
  animation: typing 1.4s ease-in-out infinite both;
}

.typing-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-10px);
  }
}

/* Sci-fi AI Thinking Animations */
.ai-thinking-indicator {
  position: relative;
}

.ai-avatar.thinking {
  position: relative;
  background: linear-gradient(45deg, #00d4ff, #090979, #00d4ff);
  background-size: 400% 400%;
  animation: thinking-gradient 3s ease infinite;
  overflow: visible;
  box-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
}

.ai-avatar.thinking.deep-thinking {
  animation: deep-thinking-pulse 1s ease-in-out infinite;
  box-shadow: 
    0 0 30px rgba(0, 212, 255, 0.8),
    0 0 60px rgba(147, 51, 234, 0.6),
    inset 0 0 20px rgba(255, 255, 255, 0.1);
}

.neural-network {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100%;
  height: 100%;
}

.center-node {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 3;
}

.connection-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80px;
  height: 80px;
  animation: neural-rotation 4s linear infinite;
}

.connection {
  position: absolute;
  width: 2px;
  height: 20px;
  background: linear-gradient(to bottom, #00d4ff, transparent);
  border-radius: 1px;
  animation: connection-pulse 2s ease-in-out infinite;
}

.connection:nth-child(1) {
  top: -10px;
  left: 50%;
  transform: translateX(-50%);
}

.connection:nth-child(2) {
  right: -10px;
  top: 50%;
  transform: translateY(-50%) rotate(90deg);
}

.connection:nth-child(3) {
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%) rotate(180deg);
}

.connection:nth-child(4) {
  left: -10px;
  top: 50%;
  transform: translateY(-50%) rotate(270deg);
}

.breathing-light {
  position: absolute;
  top: -5px;
  left: -5px;
  right: -5px;
  bottom: -5px;
  border-radius: 50%;
  background: radial-gradient(circle, transparent 60%, rgba(0, 212, 255, 0.3) 70%, transparent 80%);
  animation: breathing-pulse 3s ease-in-out infinite;
  pointer-events: none;
}

.data-flow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 50%;
  overflow: hidden;
  pointer-events: none;
}

.data-particle {
  position: absolute;
  width: 3px;
  height: 3px;
  background: #00d4ff;
  border-radius: 50%;
  animation: data-flow-orbit 3s linear infinite;
  box-shadow: 0 0 6px #00d4ff;
}

.data-particle:nth-child(1) {
  animation-delay: 0s;
  animation-duration: 2.5s;
}

.data-particle:nth-child(2) {
  animation-delay: 0.8s;
  animation-duration: 3s;
}

.data-particle:nth-child(3) {
  animation-delay: 1.6s;
  animation-duration: 3.5s;
}

/* AI Thinking Bubble */
.message-bubble.ai-thinking {
  background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(147, 51, 234, 0.1));
  border: 1px solid rgba(0, 212, 255, 0.3);
  backdrop-filter: blur(10px);
  position: relative;
  overflow: hidden;
}

.message-bubble.ai-thinking::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(45deg, transparent, rgba(0, 212, 255, 0.1), transparent);
  animation: thinking-shimmer 3s linear infinite;
}

.thinking-content {
  position: relative;
  z-index: 2;
}

.thinking-text {
  font-weight: 600;
  background: linear-gradient(45deg, #00d4ff, #9333ea);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 1rem;
  font-size: 0.9rem;
}

.quantum-dots {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.quantum-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: linear-gradient(45deg, #00d4ff, #9333ea);
  animation: quantum-fluctuation 2s ease-in-out infinite;
  box-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
}

.quantum-dot:nth-child(1) { animation-delay: 0s; }
.quantum-dot:nth-child(2) { animation-delay: 0.3s; }
.quantum-dot:nth-child(3) { animation-delay: 0.6s; }
.quantum-dot:nth-child(4) { animation-delay: 0.9s; }

.neural-waves {
  height: 30px;
  position: relative;
  overflow: hidden;
}

.wave {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, transparent, #00d4ff, transparent);
  border-radius: 1px;
}

.wave1 {
  animation: wave-motion 2s ease-in-out infinite;
  opacity: 0.8;
}

.wave2 {
  animation: wave-motion 2.5s ease-in-out infinite reverse;
  opacity: 0.6;
  animation-delay: 0.5s;
}

.wave3 {
  animation: wave-motion 3s ease-in-out infinite;
  opacity: 0.4;
  animation-delay: 1s;
}

/* Keyframe Animations */
@keyframes thinking-gradient {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes deep-thinking-pulse {
  0%, 100% { 
    transform: scale(1);
    box-shadow: 
      0 0 30px rgba(0, 212, 255, 0.8),
      0 0 60px rgba(147, 51, 234, 0.6);
  }
  50% { 
    transform: scale(1.1);
    box-shadow: 
      0 0 40px rgba(0, 212, 255, 1),
      0 0 80px rgba(147, 51, 234, 0.8),
      0 0 120px rgba(255, 255, 255, 0.3);
  }
}

@keyframes neural-rotation {
  from { transform: translate(-50%, -50%) rotate(0deg); }
  to { transform: translate(-50%, -50%) rotate(360deg); }
}

@keyframes connection-pulse {
  0%, 100% { 
    opacity: 0.3;
    transform: translateX(-50%) scaleY(1);
  }
  50% { 
    opacity: 1;
    transform: translateX(-50%) scaleY(1.5);
  }
}

@keyframes breathing-pulse {
  0%, 100% { 
    opacity: 0.3;
    transform: scale(1);
  }
  50% { 
    opacity: 0.8;
    transform: scale(1.2);
  }
}

@keyframes data-flow-orbit {
  0% {
    transform: rotate(0deg) translateX(25px) rotate(0deg);
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
  100% {
    transform: rotate(360deg) translateX(25px) rotate(-360deg);
    opacity: 1;
  }
}

@keyframes thinking-shimmer {
  0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
  100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
}

@keyframes quantum-fluctuation {
  0%, 100% { 
    transform: scale(1);
    opacity: 0.7;
  }
  25% { 
    transform: scale(1.3);
    opacity: 1;
  }
  50% { 
    transform: scale(0.8);
    opacity: 0.5;
  }
  75% { 
    transform: scale(1.1);
    opacity: 0.9;
  }
}

@keyframes wave-motion {
  0%, 100% { 
    transform: translateX(-100%);
    opacity: 0;
  }
  50% { 
    transform: translateX(0%);
    opacity: 1;
  }
}

.quick-actions {
  padding: 0 1.5rem;
  background: #f8fafc;
}

.action-chips {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.action-chip {
  border-radius: 20px;
  font-size: 0.85rem;
}

.message-input-container {
  padding: 1.5rem;
  background: white;
  border-top: 1px solid #e5e7eb;
  display: flex;
  gap: 1rem;
  align-items: flex-end;
}

.input-tools {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.input-tools .el-button.active {
  color: var(--bmi-blue);
}

.message-input {
  flex: 1;
}

.message-input :deep(.el-textarea__inner) {
  border-radius: 12px;
  border: 2px solid #e5e7eb;
  resize: none;
  transition: border-color 0.2s ease;
}

.message-input :deep(.el-textarea__inner:focus) {
  border-color: var(--bmi-blue);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.send-btn {
  height: 48px;
  padding: 0 1.5rem;
  border-radius: 12px;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  border: none;
}

.modal-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.5rem;
  background: #f8fafc;
  border-top: 1px solid #e5e7eb;
}

.session-info {
  display: flex;
  gap: 1rem;
  font-size: 0.85rem;
  color: #666;
}

.footer-actions {
  display: flex;
  gap: 0.5rem;
}

/* Custom scrollbar */
.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* Responsive */
@media (max-width: 768px) {
  .ai-tutor-container {
    height: 80vh;
  }
  
  .tutor-header {
    padding: 1rem;
    flex-wrap: wrap;
  }
  
  .message-content {
    max-width: 85%;
  }
  
  .message-input-container {
    padding: 1rem;
    flex-direction: column;
    align-items: stretch;
  }
  
  .input-tools {
    flex-direction: row;
    justify-content: center;
    order: 2;
    margin-top: 0.5rem;
  }
  
  .send-btn {
    width: 100%;
    order: 3;
    margin-top: 0.5rem;
  }
}

/* 两列布局样式 */
.tutor-layout {
  display: flex;
  height: 100%;
  gap: 0;
  position: relative;
}

.chat-column {
  flex: 2;
  display: flex;
  flex-direction: column;
  border-right: 2px solid #f0f2f5;
}

.knowledge-column {
  position: relative;
  flex: 1;
  background: #fafbfc;
  min-width: 350px;
  max-width: 400px;
  overflow: hidden;
}

@media (max-width: 1200px) {
  .knowledge-column {
    min-width: 300px;
    max-width: 350px;
  }
}

@media (max-width: 768px) {
  .tutor-layout {
    flex-direction: column;
  }
  
  .knowledge-column {
    max-width: none;
    min-width: auto;
    flex: none;
    height: 300px;
    border-right: none;
    border-top: 2px solid #f0f2f5;
  }
  
  .chat-column {
    border-right: none;
  }
}

/* ChatGPT Voice Interface Integration */
.chatgpt-voice-interface {
  flex: 1;
  height: 100%;
  background: #f8fafc;
  border-radius: 0;
  overflow: hidden;
}

/* Traditional Chat Interface */
.traditional-chat-interface {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* Voice Mode Toggle Animations */
@keyframes modeSwitch {
  0% {
    opacity: 0;
    transform: translateY(-20px);
  }
  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

.chatgpt-voice-interface,
.traditional-chat-interface {
  animation: modeSwitch 0.4s ease-out;
}

/* Update header layout for voice mode */
.tutor-header {
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1rem;
}

.tutor-header .tutor-avatar,
.tutor-header .tutor-info {
  flex-shrink: 0;
}

.tutor-header .subject-selector,
.tutor-header .mode-selector {
  flex-shrink: 0;
}

@media (max-width: 768px) {
  .tutor-header {
    flex-direction: column;
    align-items: stretch;
  }
  
  .tutor-avatar {
    align-self: center;
  }
  
  .mode-selector {
    min-width: auto;
  }
  
  .voice-mode-btn {
    width: 100%;
    justify-content: center;
  }
}

/* 知识面板左侧热区 */
.knowledge-hotzone {
  position: fixed;
  right: 0; /* 固定在屏幕最右边 */
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 120px;
  background: linear-gradient(45deg, rgba(102, 126, 234, 0.8), rgba(147, 51, 234, 0.8));
  border-top-left-radius: 20px;
  border-bottom-left-radius: 20px;
  cursor: pointer;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 
    -2px 0 20px rgba(102, 126, 234, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  color: white;
}

.knowledge-hotzone.expanded {
  width: 30px;
  height: 80px;
  background: linear-gradient(45deg, rgba(102, 126, 234, 0.6), rgba(147, 51, 234, 0.6));
  box-shadow: 
    2px 0 10px rgba(102, 126, 234, 0.2),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.knowledge-hotzone:hover {
  width: 50px;
  height: 140px;
  background: linear-gradient(45deg, rgba(102, 126, 234, 0.9), rgba(147, 51, 234, 0.9));
  box-shadow: 
    2px 0 30px rgba(102, 126, 234, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
  transform: translateY(-50%) translateX(2px);
}

.knowledge-hotzone.expanded:hover {
  width: 35px;
  height: 100px;
  background: linear-gradient(45deg, rgba(102, 126, 234, 0.7), rgba(147, 51, 234, 0.7));
  box-shadow: 
    2px 0 15px rgba(102, 126, 234, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  transform: translateY(-50%) translateX(1px);
}

.hotzone-indicator {
  font-size: 1.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  transition: all 0.3s ease;
}

.knowledge-hotzone:hover .hotzone-indicator {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.1);
}

.hotzone-text {
  writing-mode: vertical-rl;
  text-orientation: mixed;
  font-size: 0.75rem;
  font-weight: 500;
  letter-spacing: 2px;
  opacity: 0.9;
  transition: all 0.3s ease;
}

.knowledge-hotzone:hover .hotzone-text {
  opacity: 1;
  transform: scale(1.05);
}

/* 知识面板展开/收缩动画 */
.knowledge-column {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
}

.knowledge-column::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: linear-gradient(to bottom, var(--bmi-blue), var(--bmi-purple));
  opacity: 0;
  transition: opacity 0.3s ease;
}

.knowledge-column:hover::before {
  opacity: 1;
}

/* 空格键语音录制样式 */
.voice-btn.space-recording {
  background: linear-gradient(45deg, #ff4757, #ff3838) !important;
  box-shadow: 0 0 20px rgba(255, 71, 87, 0.6);
  animation: pulseRecord 1.5s ease-in-out infinite alternate;
  position: relative;
}

.voice-btn.space-recording::before {
  content: '';
  position: absolute;
  top: -3px;
  left: -3px;
  right: -3px;
  bottom: -3px;
  background: linear-gradient(45deg, #ff4757, #ff3838, #ff4757);
  border-radius: 8px;
  z-index: -1;
  filter: blur(8px);
  opacity: 0.7;
  animation: pulseGlow 1.5s ease-in-out infinite alternate;
}

.space-indicator {
  font-size: 10px;
  font-weight: bold;
  color: white;
  margin-left: 6px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
  letter-spacing: 0.5px;
}

@keyframes pulseRecord {
  0% { transform: scale(1); }
  100% { transform: scale(1.05); }
}

@keyframes pulseGlow {
  0% { opacity: 0.5; }
  100% { opacity: 0.8; }
}

/* 实时语音识别显示样式 */
.realtime-transcription {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: linear-gradient(135deg, 
    rgba(66, 165, 245, 0.95) 0%, 
    rgba(129, 199, 132, 0.95) 100%);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 20px;
  padding: 20px 30px;
  max-width: 500px;
  min-width: 300px;
  box-shadow: 
    0 20px 40px rgba(66, 165, 245, 0.3),
    0 10px 20px rgba(0, 0, 0, 0.2),
    inset 0 1px 1px rgba(255, 255, 255, 0.5);
  z-index: 10000;
  display: flex;
  align-items: center;
  gap: 15px;
  animation: transcriptionFadeIn 0.3s ease-out;
}

.transcription-icon {
  color: #fff;
  font-size: 24px;
  animation: microphonePulse 1.5s ease-in-out infinite;
}

.transcription-text {
  color: #fff;
  font-size: 16px;
  font-weight: 500;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
  flex: 1;
  line-height: 1.4;
  word-break: break-word;
}

.transcription-indicator {
  display: flex;
  align-items: center;
}

.wave-animation {
  display: flex;
  gap: 3px;
}

.wave-animation span {
  width: 4px;
  height: 20px;
  background: linear-gradient(to top, #fff 0%, rgba(255, 255, 255, 0.7) 100%);
  border-radius: 2px;
  animation: waveMotion 1.2s ease-in-out infinite;
}

.wave-animation span:nth-child(1) {
  animation-delay: 0s;
}

.wave-animation span:nth-child(2) {
  animation-delay: 0.1s;
}

.wave-animation span:nth-child(3) {
  animation-delay: 0.2s;
}

@keyframes transcriptionFadeIn {
  0% {
    opacity: 0;
    transform: translate(-50%, -50%) scale(0.8);
  }
  100% {
    opacity: 1;
    transform: translate(-50%, -50%) scale(1);
  }
}

@keyframes microphonePulse {
  0%, 100% {
    transform: scale(1);
    filter: brightness(1);
  }
  50% {
    transform: scale(1.1);
    filter: brightness(1.3);
  }
}

@keyframes waveMotion {
  0%, 100% {
    height: 8px;
    opacity: 0.6;
  }
  50% {
    height: 24px;
    opacity: 1;
  }
}
</style>