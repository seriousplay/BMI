<template>
  <div class="enhanced-ai-chat">
    <!-- 聊天头部 -->
    <div class="chat-header">
      <div class="header-left">
        <el-button type="text" size="small" @click="goBack" class="back-button">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <div class="ai-avatar">
          <div class="avatar-icon">
            <el-icon><Robot /></el-icon>
          </div>
          <div class="status-indicator" :class="{ connected: isConnected }"></div>
        </div>
        <div class="ai-info">
          <h3>北冥智学AI助手</h3>
          <p class="ai-status">
            {{ isConnected ? '已连接' : '连接中...' }} • 
            当前模型: {{ currentModel?.name || 'GPT-4' }}
          </p>
        </div>
      </div>
      <div class="chat-controls">
        <el-dropdown @command="switchModel">
          <el-button type="text" size="small">
            <el-icon><Setting /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item 
                v-for="model in availableModels" 
                :key="model.id"
                :command="model.id"
                :disabled="!model.available"
              >
                {{ model.name }}
                <span class="model-cost">(¥{{ model.costPerToken * 1000 }}/1k tokens)</span>
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="text" size="small" @click="clearHistory">
          <el-icon><Delete /></el-icon>
        </el-button>
      </div>
    </div>

    <!-- 场景选择器 -->
    <div class="scenario-selector" v-if="!selectedScenario">
      <div class="selector-title">选择对话场景</div>
      <div class="scenario-grid">
        <div 
          v-for="scenario in teachingScenarios" 
          :key="scenario.id"
          class="scenario-card"
          @click="selectScenario(scenario)"
        >
          <div class="scenario-icon">
            <el-icon><component :is="getScenarioIcon(scenario.id)" /></el-icon>
          </div>
          <div class="scenario-content">
            <h4>{{ scenario.name }}</h4>
            <p>{{ scenario.description }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 聊天消息区域 -->
    <div class="messages-container" ref="messagesContainer" v-else>
      <div class="scenario-banner">
        <el-tag type="primary">{{ selectedScenario.name }}</el-tag>
        <el-button type="text" size="small" @click="changeScenario">
          <el-icon><ArrowLeft /></el-icon>
          切换场景
        </el-button>
      </div>

      <div class="messages-list">
        <div 
          v-for="message in conversationHistory" 
          :key="message.id"
          class="message-item"
          :class="`message-${message.role}`"
        >
          <div class="message-avatar">
            <el-avatar v-if="message.role === 'user'" size="small">
              <el-icon><User /></el-icon>
            </el-avatar>
            <div v-else class="ai-avatar-small">
              <el-icon><Robot /></el-icon>
            </div>
          </div>
          
          <div class="message-content">
            <div class="message-header">
              <span class="message-role">
                {{ message.role === 'user' ? '我' : 'AI助手' }}
              </span>
              <span class="message-time">
                {{ formatTime(message.timestamp) }}
              </span>
              <span v-if="message.tokens" class="message-tokens">
                {{ message.tokens }} tokens
              </span>
            </div>
            
            <div class="message-text" v-html="formatMessageContent(message.content)"></div>
            
            <!-- 附件显示 -->
            <div v-if="message.metadata?.attachments" class="message-attachments">
              <div 
                v-for="attachment in message.metadata.attachments" 
                :key="attachment.id"
                class="attachment-item"
              >
                <el-image 
                  v-if="attachment.type === 'image'"
                  :src="attachment.url"
                  :preview-src-list="[attachment.url]"
                  class="attachment-image"
                />
                <div v-else class="attachment-file">
                  <el-icon><Document /></el-icon>
                  <span>{{ attachment.name }}</span>
                </div>
              </div>
            </div>

            <!-- AI响应的建议和资源 -->
            <div v-if="message.role === 'assistant' && message.metadata" class="ai-extras">
              <div v-if="message.metadata.suggestions?.length" class="suggestions">
                <h5>💡 建议</h5>
                <ul>
                  <li v-for="suggestion in message.metadata.suggestions" :key="suggestion">
                    {{ suggestion }}
                  </li>
                </ul>
              </div>
              
              <div v-if="message.metadata.resources?.length" class="resources">
                <h5>📚 相关资源</h5>
                <div class="resource-list">
                  <el-link 
                    v-for="resource in message.metadata.resources" 
                    :key="resource.url"
                    :href="resource.url"
                    type="primary"
                    class="resource-link"
                  >
                    {{ resource.title }}
                  </el-link>
                </div>
              </div>
            </div>

            <!-- 消息操作 -->
            <div class="message-actions">
              <el-button 
                v-if="message.role === 'assistant'"
                type="text" 
                size="small" 
                @click="likeMessage(message)"
              >
                <el-icon><Like /></el-icon>
                {{ message.metadata?.liked ? '已赞' : '点赞' }}
              </el-button>
              <el-button type="text" size="small" @click="copyMessage(message)">
                <el-icon><DocumentCopy /></el-icon>
                复制
              </el-button>
              <el-button type="text" size="small" @click="regenerateResponse(message)">
                <el-icon><Refresh /></el-icon>
                重新生成
              </el-button>
            </div>
          </div>
        </div>

        <!-- 打字指示器 -->
        <div v-if="isTyping" class="typing-indicator">
          <div class="message-avatar">
            <div class="ai-avatar-small">
              <el-icon><Robot /></el-icon>
            </div>
          </div>
          <div class="typing-dots">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area" v-if="selectedScenario">
      <div class="input-toolbar">
        <el-upload
          ref="fileUpload"
          :before-upload="handleFileUpload"
          :show-file-list="false"
          accept="image/*,.pdf,.doc,.docx,.txt"
          :disabled="isProcessing"
        >
          <el-button type="text" size="small" :disabled="isProcessing">
            <el-icon><Paperclip /></el-icon>
            附件
          </el-button>
        </el-upload>

        <el-button 
          type="text" 
          size="small" 
          @click="toggleVoiceInput"
          :class="{ active: isRecording }"
          :disabled="isProcessing"
        >
          <el-icon><Microphone /></el-icon>
          {{ isRecording ? '停止录音' : '语音输入' }}
        </el-button>

        <el-button type="text" size="small" @click="insertTemplate" :disabled="isProcessing">
          <el-icon><Document /></el-icon>
          模板
        </el-button>
      </div>

      <!-- 附件预览 -->
      <div v-if="pendingAttachments.length" class="pending-attachments">
        <div 
          v-for="(attachment, index) in pendingAttachments" 
          :key="index"
          class="pending-attachment"
        >
          <el-image 
            v-if="attachment.type === 'image'"
            :src="attachment.preview"
            class="attachment-preview"
          />
          <div v-else class="file-preview">
            <el-icon><Document /></el-icon>
            <span>{{ attachment.name }}</span>
          </div>
          <el-button 
            type="text" 
            size="small" 
            @click="removePendingAttachment(index)"
          >
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="input-container">
        <el-input
          ref="messageInput"
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          :placeholder="getInputPlaceholder()"
          @keydown.ctrl.enter="sendMessage"
          @keydown.meta.enter="sendMessage"
          :disabled="isProcessing"
          resize="none"
        />
        
        <div class="input-actions">
          <div class="input-info">
            <span class="char-count">{{ inputMessage.length }}/2000</span>
            <span class="tokens-estimate">预估tokens: {{ estimatedTokens }}</span>
          </div>
          <el-button 
            type="primary" 
            @click="sendMessage"
            :loading="isProcessing"
            :disabled="!canSend"
          >
            <el-icon><Promotion /></el-icon>
            发送 (Ctrl+Enter)
          </el-button>
        </div>
      </div>
    </div>

    <!-- 语音识别模态框 -->
    <el-dialog v-model="voiceDialogVisible" title="语音输入" width="400px">
      <div class="voice-input-content">
        <div class="voice-visualizer" :class="{ recording: isRecording }">
          <div class="wave-circle"></div>
          <div class="wave-circle"></div>
          <div class="wave-circle"></div>
        </div>
        
        <div class="voice-status">
          {{ isRecording ? '正在录音...' : '点击开始录音' }}
        </div>
        
        <div v-if="transcribedText" class="transcribed-text">
          <h4>识别结果：</h4>
          <p>{{ transcribedText }}</p>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="stopVoiceInput">取消</el-button>
        <el-button 
          v-if="!isRecording" 
          type="primary" 
          @click="startRecording"
        >
          开始录音
        </el-button>
        <el-button 
          v-else 
          type="danger" 
          @click="stopRecording"
        >
          停止录音
        </el-button>
        <el-button 
          v-if="transcribedText" 
          type="success" 
          @click="useTranscribedText"
        >
          使用文本
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, nextTick, watch } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'
import {
  Robot, User, Setting, Delete, ArrowLeft, Document, Like, 
  DocumentCopy, Refresh, Paperclip, Microphone, Close, 
  Promotion, VideoCamera, Reading, Operation, Edit
} from '@element-plus/icons-vue'

// 引入AI服务
import { aiService } from '@/services/aiService'
import type { AIModel, ChatMessage, TeachingScenario } from '@/services/aiService'

// 组件属性
interface Props {
  teacherId?: string
  initialScenario?: string
}

const props = withDefaults(defineProps<Props>(), {
  teacherId: '',
  initialScenario: ''
})

// 组件事件
const emit = defineEmits<{
  'back': []
  'response': [response: any]
}>()

// 响应式数据
const isConnected = ref(false)
const selectedScenario = ref<TeachingScenario | null>(null)
const conversationHistory = ref<ChatMessage[]>([])
const inputMessage = ref('')
const isProcessing = ref(false)
const isTyping = ref(false)
const isRecording = ref(false)
const voiceDialogVisible = ref(false)
const transcribedText = ref('')
const pendingAttachments = ref<any[]>([])

// AI模型相关
const currentModel = ref<AIModel>()
const availableModels = ref<AIModel[]>([])
const teachingScenarios = ref<TeachingScenario[]>([])

// 引用
const messagesContainer = ref()
const messageInput = ref()
const fileUpload = ref()

// 语音识别相关
let mediaRecorder: MediaRecorder | null = null
let audioChunks: Blob[] = []

// 计算属性
const estimatedTokens = computed(() => {
  return aiService.estimateTokens(inputMessage.value)
})

const canSend = computed(() => {
  return inputMessage.value.trim().length > 0 && 
         !isProcessing.value && 
         inputMessage.value.length <= 2000
})

// 方法
const initializeChat = async () => {
  try {
    // 获取可用模型
    availableModels.value = aiService.getAvailableModels()
    currentModel.value = aiService.getCurrentModel()
    
    // 获取教学场景
    teachingScenarios.value = aiService.getTeachingScenarios()
    
    // 检查连接状态
    isConnected.value = aiService.getConnectionStatus()
    
    // 如果有初始场景，自动选择
    if (props.initialScenario) {
      const scenario = teachingScenarios.value.find(s => s.id === props.initialScenario)
      if (scenario) {
        selectScenario(scenario)
      }
    }
  } catch (error) {
    console.error('初始化聊天失败:', error)
    ElMessage.error('AI聊天初始化失败')
  }
}

const selectScenario = (scenario: TeachingScenario) => {
  selectedScenario.value = scenario
  aiService.setScenario(scenario)
  conversationHistory.value = aiService.getConversationHistory()
  
  // 发送欢迎消息
  sendWelcomeMessage(scenario)
}

const changeScenario = () => {
  selectedScenario.value = null
  aiService.clearConversation()
  conversationHistory.value = []
}

const sendWelcomeMessage = (scenario: TeachingScenario) => {
  const welcomeMessages = {
    lesson_planning: '您好！我是您的课程规划助手。我可以帮您设计课程计划、安排教学活动、制定评估方案。请告诉我您想要规划的课程主题和目标学生群体。',
    student_diagnosis: '您好！我是学习诊断专家。我可以帮您分析学生的学习困难、识别问题根源、制定干预策略。请分享学生的具体情况或学习数据。',
    differentiation: '您好！我是差异化教学顾问。我可以帮您设计满足不同学习需求的教学策略。请告诉我您的班级情况和希望解决的教学挑战。'
  }

  const welcomeMessage: ChatMessage = {
    id: `welcome-${Date.now()}`,
    role: 'assistant',
    content: welcomeMessages[scenario.id as keyof typeof welcomeMessages] || 
             '您好！我是AI教学助手，很高兴为您提供帮助。请告诉我您需要什么协助？',
    timestamp: new Date(),
    metadata: {
      isWelcome: true,
      suggestions: [
        '我想设计一个新的课程单元',
        '分析学生的学习问题',
        '获取教学策略建议',
        '制定评估方案'
      ]
    }
  }

  conversationHistory.value.push(welcomeMessage)
  scrollToBottom()
}

const sendMessage = async () => {
  if (!canSend.value) return

  const messageContent = inputMessage.value.trim()
  const attachments = [...pendingAttachments.value]
  
  // 清空输入
  inputMessage.value = ''
  pendingAttachments.value = []
  isProcessing.value = true
  
  try {
    // 构建上下文
    const context = {
      teacherId: props.teacherId,
      scenario: selectedScenario.value?.id,
      attachments: attachments.length > 0 ? attachments : undefined,
      conversationLength: conversationHistory.value.length
    }

    // 发送消息到AI服务
    const response = await aiService.sendMessage(messageContent, context)
    
    // 更新对话历史
    conversationHistory.value = aiService.getConversationHistory()
    
    // 滚动到底部
    await nextTick()
    scrollToBottom()
    
    // 语音播放（如果启用）
    if (response.metadata?.enableTTS) {
      playResponseAudio(response.content)
    }

    // 向父组件发送响应
    emit('response', response)

  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('消息发送失败，请重试')
  } finally {
    isProcessing.value = false
  }
}

const switchModel = (modelId: string) => {
  aiService.setModel(modelId)
  currentModel.value = aiService.getCurrentModel()
}

const clearHistory = () => {
  aiService.clearConversation()
  conversationHistory.value = []
  if (selectedScenario.value) {
    sendWelcomeMessage(selectedScenario.value)
  }
}

const goBack = () => {
  emit('back')
}

const handleFileUpload = (file: File) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    
    reader.onload = (e) => {
      const attachment = {
        id: Date.now().toString(),
        name: file.name,
        type: file.type.startsWith('image/') ? 'image' : 'file',
        size: file.size,
        preview: e.target?.result as string,
        file: file
      }
      
      pendingAttachments.value.push(attachment)
      ElMessage.success(`已添加附件: ${file.name}`)
      resolve(false) // 阻止自动上传
    }
    
    reader.onerror = () => {
      ElMessage.error('文件读取失败')
      reject(false)
    }
    
    if (file.type.startsWith('image/')) {
      reader.readAsDataURL(file)
    } else {
      reader.readAsText(file)
    }
  })
}

const removePendingAttachment = (index: number) => {
  pendingAttachments.value.splice(index, 1)
}

const toggleVoiceInput = () => {
  voiceDialogVisible.value = true
}

const startRecording = async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    mediaRecorder = new MediaRecorder(stream)
    audioChunks = []
    
    mediaRecorder.ondataavailable = (event) => {
      audioChunks.push(event.data)
    }
    
    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(audioChunks, { type: 'audio/wav' })
      try {
        const text = await aiService.speechToText(audioBlob)
        transcribedText.value = text
      } catch (error) {
        ElMessage.error('语音识别失败')
      }
    }
    
    mediaRecorder.start()
    isRecording.value = true
    
  } catch (error) {
    ElMessage.error('无法访问麦克风')
  }
}

const stopRecording = () => {
  if (mediaRecorder && isRecording.value) {
    mediaRecorder.stop()
    mediaRecorder.stream.getTracks().forEach(track => track.stop())
    isRecording.value = false
  }
}

const stopVoiceInput = () => {
  if (isRecording.value) {
    stopRecording()
  }
  voiceDialogVisible.value = false
  transcribedText.value = ''
}

const useTranscribedText = () => {
  inputMessage.value = transcribedText.value
  stopVoiceInput()
  messageInput.value?.focus()
}

const playResponseAudio = async (text: string) => {
  try {
    const audioBlob = await aiService.textToSpeech(text)
    const audioUrl = URL.createObjectURL(audioBlob)
    const audio = new Audio(audioUrl)
    audio.play()
  } catch (error) {
    console.error('语音播放失败:', error)
  }
}

const likeMessage = (message: ChatMessage) => {
  if (!message.metadata) {
    message.metadata = {}
  }
  message.metadata.liked = !message.metadata.liked
  
  if (message.metadata.liked) {
    ElMessage.success('已标记为有用')
  }
}

const copyMessage = (message: ChatMessage) => {
  navigator.clipboard.writeText(message.content)
  ElMessage.success('已复制到剪贴板')
}

const regenerateResponse = async (message: ChatMessage) => {
  if (message.role !== 'assistant') return
  
  // 找到对应的用户消息
  const messageIndex = conversationHistory.value.findIndex(m => m.id === message.id)
  if (messageIndex === -1) return
  
  const userMessage = conversationHistory.value[messageIndex - 1]
  if (!userMessage || userMessage.role !== 'user') return
  
  // 删除AI响应
  conversationHistory.value.splice(messageIndex, 1)
  
  // 重新发送用户消息
  isProcessing.value = true
  try {
    const response = await aiService.sendMessage(userMessage.content)
    conversationHistory.value = aiService.getConversationHistory()
    await nextTick()
    scrollToBottom()
  } catch (error) {
    ElMessage.error('重新生成失败')
  } finally {
    isProcessing.value = false
  }
}

const insertTemplate = () => {
  const templates = {
    lesson_planning: '请帮我制定一个关于【主题】的课程计划，目标学生为【年级】，课程时长【时间】分钟。',
    student_diagnosis: '学生【姓名】在【科目】方面遇到困难，具体表现为【具体问题】，请帮我分析原因并制定干预方案。',
    differentiation: '我的班级有【人数】名学生，其中【情况描述】，请为我设计差异化教学策略。'
  }
  
  const template = templates[selectedScenario.value?.id as keyof typeof templates]
  if (template) {
    inputMessage.value = template
    messageInput.value?.focus()
  }
}

const formatMessageContent = (content: string) => {
  // 简单的markdown渲染
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>')
}

const formatTime = (timestamp: Date) => {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getScenarioIcon = (scenarioId: string) => {
  const icons = {
    lesson_planning: 'Document',
    student_diagnosis: 'Reading',
    differentiation: 'Operation'
  }
  return icons[scenarioId as keyof typeof icons] || 'Document'
}

const getInputPlaceholder = () => {
  const placeholders = {
    lesson_planning: '描述您的课程规划需求，我来帮您设计...',
    student_diagnosis: '告诉我学生的具体情况，我来帮您分析...',
    differentiation: '分享您的教学挑战，我来提供差异化策略...'
  }
  
  return placeholders[selectedScenario.value?.id as keyof typeof placeholders] || 
         '请输入您的问题或需求...'
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    nextTick(() => {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    })
  }
}

// 监听对话历史变化
watch(conversationHistory, () => {
  nextTick(() => {
    scrollToBottom()
  })
}, { deep: true })

// 生命周期
onMounted(() => {
  initializeChat()
})
</script>

<style scoped>
.enhanced-ai-chat {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #f5f7fa;
  border-radius: 12px;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.back-button {
  padding: 8px 12px !important;
  font-size: 14px;
  color: #409eff;
}

.back-button:hover {
  background-color: #ecf5ff;
}

.chat-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.ai-avatar {
  position: relative;
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
}

.status-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ddd;
  border: 2px solid white;
}

.status-indicator.connected {
  background: #67c23a;
}

.ai-info {
  flex: 1;
}

.ai-info h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.ai-status {
  margin: 4px 0 0 0;
  font-size: 12px;
  color: #666;
}

.chat-controls {
  display: flex;
  gap: 8px;
}

.model-cost {
  font-size: 11px;
  color: #999;
  margin-left: 8px;
}

.scenario-selector {
  padding: 24px;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.selector-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 24px;
}

.scenario-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  max-width: 600px;
}

.scenario-card {
  padding: 20px;
  background: white;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.scenario-card:hover {
  transform: translateY(-2px);
  border-color: #409eff;
  box-shadow: 0 4px 16px rgba(64,158,255,0.2);
}

.scenario-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
  margin-bottom: 12px;
}

.scenario-content h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.scenario-content p {
  margin: 0;
  font-size: 12px;
  color: #666;
  line-height: 1.4;
}

.messages-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.scenario-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  background: #f0f9ff;
  border-bottom: 1px solid #e4e7ed;
}

.messages-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.message-item {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message-avatar {
  flex-shrink: 0;
}

.ai-avatar-small {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 14px;
}

.message-content {
  flex: 1;
  max-width: calc(100% - 44px);
}

.message-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.message-role {
  font-size: 12px;
  font-weight: 600;
  color: #333;
}

.message-time {
  font-size: 11px;
  color: #999;
}

.message-tokens {
  font-size: 11px;
  color: #666;
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 10px;
}

.message-text {
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.6;
  color: #333;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  margin-bottom: 8px;
}

.message-user .message-text {
  background: #409eff;
  color: white;
}

.message-attachments {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.attachment-image {
  max-width: 200px;
  max-height: 150px;
  border-radius: 8px;
}

.attachment-file {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #f0f2f5;
  border-radius: 8px;
  font-size: 12px;
}

.ai-extras {
  margin-top: 8px;
}

.suggestions, .resources {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 8px;
}

.suggestions h5, .resources h5 {
  margin: 0 0 8px 0;
  font-size: 12px;
  font-weight: 600;
  color: #333;
}

.suggestions ul {
  margin: 0;
  padding-left: 16px;
}

.suggestions li {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.resource-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.resource-link {
  font-size: 12px;
}

.message-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.message-actions .el-button {
  font-size: 11px;
  height: 24px;
  padding: 0 8px;
}

.typing-indicator {
  display: flex;
  gap: 12px;
  align-items: center;
}

.typing-dots {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #ccc;
  animation: typing 1.4s infinite;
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

.input-area {
  background: white;
  border-top: 1px solid #e4e7ed;
  padding: 16px;
}

.input-toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.input-toolbar .el-button.active {
  color: #409eff;
  background: #ecf5ff;
}

.pending-attachments {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.pending-attachment {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  background: #f0f2f5;
  border-radius: 8px;
}

.attachment-preview {
  width: 40px;
  height: 40px;
  border-radius: 4px;
}

.file-preview {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.input-container {
  position: relative;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}

.input-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #666;
}

.char-count {
  color: #999;
}

.tokens-estimate {
  color: #666;
}

.voice-input-content {
  text-align: center;
  padding: 20px;
}

.voice-visualizer {
  width: 120px;
  height: 120px;
  margin: 0 auto 20px;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.wave-circle {
  position: absolute;
  border: 2px solid #409eff;
  border-radius: 50%;
  opacity: 0;
}

.wave-circle:nth-child(1) {
  width: 40px;
  height: 40px;
}

.wave-circle:nth-child(2) {
  width: 70px;
  height: 70px;
}

.wave-circle:nth-child(3) {
  width: 100px;
  height: 100px;
}

.voice-visualizer.recording .wave-circle {
  animation: wave 2s infinite;
}

.voice-visualizer.recording .wave-circle:nth-child(2) {
  animation-delay: 0.5s;
}

.voice-visualizer.recording .wave-circle:nth-child(3) {
  animation-delay: 1s;
}

@keyframes wave {
  0% {
    transform: scale(0.8);
    opacity: 1;
  }
  100% {
    transform: scale(1.2);
    opacity: 0;
  }
}

.voice-status {
  font-size: 16px;
  color: #333;
  margin-bottom: 20px;
}

.transcribed-text {
  text-align: left;
  background: #f0f2f5;
  padding: 16px;
  border-radius: 8px;
}

.transcribed-text h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #333;
}

.transcribed-text p {
  margin: 0;
  font-size: 14px;
  color: #666;
  line-height: 1.5;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .scenario-grid {
    grid-template-columns: 1fr;
  }
  
  .message-text {
    font-size: 14px;
  }
  
  .input-actions {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .input-info {
    justify-content: center;
  }
}
</style>