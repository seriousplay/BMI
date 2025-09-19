<template>
  <div class="chatgpt-voice-interface">
    <!-- Simplified Chat Container -->
    <div class="chat-container">
      <!-- Chat Messages -->
      <div class="chat-messages" ref="messagesContainer">
        <VoiceMessage
          v-for="message in messages"
          :key="message.id"
          :type="message.sender"
          :text="message.content"
          :timestamp="new Date(message.timestamp)"
          :audioUrl="message.audioUrl"
          :duration="message.duration"
          :senderName="message.sender === 'ai' ? '北冥导师' : '学生'"
        />
        
        <!-- AI Thinking Indicator -->
        <div v-if="voiceState.isThinking" class="message-wrapper ai">
          <div class="message-avatar">
            <div class="ai-avatar thinking">
              <el-icon><ChatDotRound /></el-icon>
            </div>
          </div>
          <div class="message-content">
            <div class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      </div>

      <!-- Live Transcription Display -->
      <div v-if="voiceState.isRecording && voiceState.statusMessage" class="live-transcription">
        <div class="transcription-content">
          <el-icon class="mic-icon"><Microphone /></el-icon>
          <span class="transcription-text">{{ voiceState.statusMessage }}</span>
          <div class="audio-waves">
            <span v-for="i in 4" :key="i" class="wave"></span>
          </div>
        </div>
      </div>

      <!-- ChatGPT Style Input Area -->
      <div class="chat-input-area">
        <!-- Voice Control -->
        <div class="voice-control">
          <VoiceRecordingButton
            :isRecording="voiceState.isRecording"
            :isThinking="voiceState.isThinking"
            :disabled="voiceState.isPlaying"
            :readyText="getVoiceHintText()"
            @toggle-recording="handleToggleRecording"
          />
        </div>

        <!-- Text Input Backup -->
        <div class="text-input-backup" v-if="showTextInput">
          <el-input
            v-model="textInput"
            placeholder="或者在这里输入文字..."
            @keyup.enter="sendTextMessage"
            :disabled="voiceState.isThinking"
          >
            <template #append>
              <el-button 
                @click="sendTextMessage" 
                :disabled="!textInput.trim() || voiceState.isThinking"
              >
                发送
              </el-button>
            </template>
          </el-input>
        </div>

        <!-- Function Buttons -->
        <div class="function-buttons">
          <el-button 
            type="text" 
            @click="toggleTextInput"
            class="function-btn"
          >
            <el-icon><EditPen /></el-icon>
          </el-button>
          
          <!-- 切换到文本模式按钮 -->
          <el-button 
            type="primary" 
            @click="switchToTextMode"
            class="function-btn mode-switch-btn"
            size="small"
          >
            <el-icon><ChatDotRound /></el-icon>
            切换到文本
          </el-button>
          
          <el-button 
            type="text" 
            @click="saveConversation"
            class="function-btn"
            :disabled="messages.length === 0"
          >
            <el-icon><Document /></el-icon>
          </el-button>
          
          <el-button 
            type="text" 
            @click="clearConversation"
            class="function-btn"
            :disabled="messages.length === 0"
          >
            <el-icon><Delete /></el-icon>
          </el-button>
        </div>
      </div>
    </div>

    <!-- Progress Toast -->
    <transition name="fade">
      <div v-if="showProgressToast" class="progress-toast">
        <div class="toast-content">
          <el-icon class="success-icon"><Check /></el-icon>
          <span>{{ latestProgress }}</span>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  ChatDotRound, Microphone, EditPen, 
  Document, Delete, SuccessFilled, Check
} from '@element-plus/icons-vue'

// Import modular components
import { useVoiceService } from '@/composables/useVoiceService'
import VoiceRecordingButton from '@/components/voice/VoiceRecordingButton.vue'
import VoiceMessage from '@/components/voice/VoiceMessage.vue'

// Data Models

// Props
interface Props {
  sessionId?: string
  chatService?: any  // 统一聊天服务
}

interface Emits {
  (e: 'conversation-saved', data: any): void
  (e: 'progress-updated', data: any): void
  (e: 'switch-to-text'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

// 如果传入了统一聊天服务，使用它；否则使用本地语音服务
const useUnifiedChat = !!props.chatService

// Use the voice service composable
const {
  voiceState,
  config,
  messages: localMessages,
  startRecording,
  stopRecording,
  playMessage,
  clearMessages,
  sendTextMessage: sendVoiceTextMessage
} = useVoiceService()

// 统一消息管理：如果有统一聊天服务，使用它的消息；否则使用本地消息
const messages = computed(() => {
  if (useUnifiedChat && props.chatService) {
    // 从统一服务中获取语音类型的消息
    return props.chatService.voiceMessages.value
  }
  return localMessages.value
})

// Local state
const messagesContainer = ref<HTMLElement>()
const textInput = ref('')
const showTextInput = ref(false)
const showProgressToast = ref(false)
const latestProgress = ref('')

// Computed properties
const isVoiceChatVisible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

// Methods
const handleToggleRecording = async () => {
  if (voiceState.value.isRecording) {
    await stopRecording()
    // 录音结束后，如果使用统一聊天服务，同步消息
    if (useUnifiedChat && props.chatService) {
      // 等待一小段时间确保语音处理完成
      setTimeout(() => {
        syncVoiceMessagesToUnified()
      }, 1000)
    }
  } else {
    await startRecording()
  }
}

const getVoiceHintText = () => {
  if (voiceState.value.isThinking) return 'AI导师思考中...'
  if (voiceState.value.isRecording) return '录音中，松开停止'
  if (voiceState.value.isPlaying) return '播放中，点击录音可中断'
  return '按住语音按钮说话'
}

const toggleTextInput = () => {
  showTextInput.value = !showTextInput.value
}

const sendTextMessage = async () => {
  if (!textInput.value.trim() || voiceState.value.isThinking) return
  
  if (useUnifiedChat && props.chatService) {
    // 使用统一聊天服务发送消息
    props.chatService.addMessage({
      sender: 'user',
      content: textInput.value.trim(),
      type: 'voice',
      messageType: 'text'
    })
    
    // TODO: 这里需要调用AI服务获取回复
    // 暂时添加一个模拟回复
    setTimeout(() => {
      props.chatService.addMessage({
        sender: 'ai',
        content: '我收到了您的文字消息：' + textInput.value.trim(),
        type: 'voice',
        messageType: 'text'
      })
    }, 1000)
  } else {
    await sendVoiceTextMessage(textInput.value.trim())
  }
  
  textInput.value = ''
}

// 同步语音消息到统一服务
const syncVoiceMessagesToUnified = () => {
  if (useUnifiedChat && props.chatService) {
    console.log('🔄 同步语音消息到统一聊天服务', localMessages.value.length)
    props.chatService.syncVoiceMessages(localMessages.value)
  }
}

// 切换到文本模式
const switchToTextMode = () => {
  console.log('🔄 从语音模式切换到文本模式')
  
  // 如果使用统一聊天服务，同步当前语音消息
  if (useUnifiedChat && props.chatService) {
    // 将当前语音消息同步到统一服务
    syncVoiceMessagesToUnified()
    // 切换模式
    props.chatService.switchMode('text')
  }
  
  // 发出切换事件
  emit('switch-to-text')
}

const saveConversation = async () => {
  try {
    const conversation = {
      timestamp: new Date().toISOString(),
      messages: messages.value
    }
    
    const blob = new Blob([JSON.stringify(conversation, null, 2)], { 
      type: 'application/json' 
    })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `conversation_${new Date().toISOString().split('T')[0]}.json`
    link.click()
    URL.revokeObjectURL(url)
    
    ElMessage.success('对话已保存')
  } catch (error) {
    console.error('保存对话失败:', error)
    ElMessage.error('保存失败，请重试')
  }
}

const clearConversation = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有对话记录吗？此操作不可撤销。',
      '确认清空',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    if (useUnifiedChat && props.chatService) {
      props.chatService.clearCurrentSession()
    } else {
      clearMessages()
    }
    
    ElMessage.success('对话记录已清空')
  } catch {
    // User cancelled
  }
}

// 从消息中提取概念并更新知识点
const extractConceptsFromMessage = async (messageContent: string) => {
  try {
    // 检查消息内容是否有效
    if (!messageContent || messageContent.trim().length < 10) {
      console.log('🧠 消息内容太短，跳过概念提取:', messageContent)
      return
    }
    
    console.log('🧠 开始从语音消息提取概念:', messageContent.substring(0, 100) + '...')
    
    // 构建完整的对话上下文，包括最近几条消息
    const recentMessages = messages.value.slice(-3) // 取最近3条消息
    const conversationText = recentMessages
      .map(msg => `${msg.sender === 'user' ? '学生' : 'AI导师'}: ${msg.content}`)
      .join('\n')
    
    // 检查对话内容是否为空或太短
    if (!conversationText || conversationText.trim().length < 10) {
      console.log('🧠 对话内容太短，跳过概念提取:', conversationText)
      return
    }
    
    console.log('🧠 发送概念提取请求，对话内容长度:', conversationText.length)
    
    const response = await fetch('http://localhost:8010/api/v1/agents/extract-concepts', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        conversation: conversationText, // 使用完整对话而不只是单条消息
        context: {
          subject: '数学',
          grade: '初中',
          current_topic: '二次方程' // 根据对话内容可以动态调整
        }
      })
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const result = await response.json()
    console.log('✅ 概念提取成功:', result)
    
    if (result.concepts && result.concepts.length > 0) {
      // 发射进度更新事件，让父组件更新知识点追踪器
      emit('progress-updated', {
        knowledgeNodes: result.concepts.map((concept: any) => ({
          name: concept.name,
          subject: concept.subject || '数学',
          type: concept.type || 'concept',
          masteryLevel: concept.mastery_level || 'learning',
          masteryPercentage: concept.mastery_percentage || 30,
          confidenceLevel: concept.confidence_level || 3,
          objectives: concept.objectives || [
            { id: 'obj1', text: `理解${concept.name}的基本概念`, completed: false },
            { id: 'obj2', text: `掌握${concept.name}的应用`, completed: false }
          ]
        }))
      })
      
      // 显示进度提示
      showProgressToast.value = true
      latestProgress.value = `发现了${result.concepts.length}个新概念`
      setTimeout(() => {
        showProgressToast.value = false
      }, 3000)
    } else {
      console.log('🧠 未发现新概念')
    }
    
  } catch (error) {
    console.error('❌ 概念提取失败:', error)
    // 使用本地备用概念提取
    const fallbackConcepts = extractConceptsLocally(messageContent)
    if (fallbackConcepts.length > 0) {
      console.log('🔄 使用本地概念提取器:', fallbackConcepts)
      emit('progress-updated', {
        knowledgeNodes: fallbackConcepts
      })
      
      showProgressToast.value = true
      latestProgress.value = `发现了${fallbackConcepts.length}个相关概念`
      setTimeout(() => {
        showProgressToast.value = false
      }, 3000)
    }
  }
}

// 本地备用概念提取器（规则引擎）
const extractConceptsLocally = (messageContent: string) => {
  const concepts: any[] = []
  const text = messageContent.toLowerCase()
  
  // 数学概念检测规则
  const mathConcepts = [
    { keywords: ['二次方程', '二次元方程', 'x²', 'x^2'], name: '二次方程', type: 'concept' },
    { keywords: ['一次方程', '一元一次', 'x='], name: '一次方程', type: 'concept' },
    { keywords: ['圆周率', 'π', 'pi', '3.14'], name: '圆周率', type: 'constant' },
    { keywords: ['面积', '圆的面积', '正方形面积'], name: '面积计算', type: 'skill' },
    { keywords: ['几何', '图形', '抛物线'], name: '几何图形', type: 'concept' },
    { keywords: ['变量', '未知数', 'x', 'y'], name: '变量与未知数', type: 'concept' },
    { keywords: ['公式', '定理', '法则'], name: '数学定理', type: 'theorem' },
    { keywords: ['解方程', '求解', '计算'], name: '方程求解', type: 'skill' }
  ]
  
  mathConcepts.forEach(concept => {
    if (concept.keywords.some(keyword => text.includes(keyword))) {
      concepts.push({
        name: concept.name,
        subject: '数学',
        type: concept.type,
        masteryLevel: 'learning',
        masteryPercentage: Math.floor(Math.random() * 30) + 20, // 20-50%
        confidenceLevel: Math.floor(Math.random() * 2) + 2, // 2-3分
        objectives: [
          { id: 'obj1', text: `理解${concept.name}的基本概念`, completed: false },
          { id: 'obj2', text: `掌握${concept.name}的应用`, completed: Math.random() > 0.7 }
        ]
      })
    }
  })
  
  // 去重
  const uniqueConcepts = concepts.filter((concept, index, self) => 
    index === self.findIndex(c => c.name === concept.name)
  )
  
  return uniqueConcepts.slice(0, 2) // 最多返回2个概念，避免信息过载
}


const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// Keyboard event handlers
const handleKeyDown = (event: KeyboardEvent) => {
  if (event.code === 'Space' && !event.repeat && !voiceState.value.isRecording) {
    event.preventDefault()
    if (!voiceState.value.isPlaying && !voiceState.value.isThinking) {
      handleToggleRecording()
    }
  }
}

const handleKeyUp = (event: KeyboardEvent) => {
  if (event.code === 'Space' && voiceState.value.isRecording) {
    event.preventDefault()
    handleToggleRecording()
  }
}

// Watch for new messages to scroll to bottom and extract concepts
watch(() => messages.value.length, async (newLength, oldLength) => {
  scrollToBottom()
  
  // 当有新的AI消息时，触发概念提取
  if (newLength > oldLength) {
    const latestMessage = messages.value[messages.value.length - 1]
    if (latestMessage && latestMessage.sender === 'ai') {
      await extractConceptsFromMessage(latestMessage.content)
    }
  }
})

// Watch for new local voice messages and sync to unified service
watch(() => localMessages.value.length, (newLength, oldLength) => {
  // 只有在消息增加时才同步，避免无限循环
  if (newLength > oldLength && useUnifiedChat && props.chatService) {
    console.log('🔄 检测到新的语音消息，自动同步到统一服务')
    syncVoiceMessagesToUnified()
  }
})

// Lifecycle hooks
onMounted(() => {
  // Add keyboard listeners
  document.addEventListener('keydown', handleKeyDown)
  document.addEventListener('keyup', handleKeyUp)
  
  // Add initial welcome message
  if (messages.value.length === 0) {
    // The welcome message will be added by the voice service
  }
  
  scrollToBottom()
})

onUnmounted(() => {
  // Remove keyboard listeners
  document.removeEventListener('keydown', handleKeyDown)
  document.removeEventListener('keyup', handleKeyUp)
})
</script>

<style scoped>
.chatgpt-voice-interface {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}


/* Chat Container */
.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  height: 100vh; /* 确保容器有明确的高度 */
}

.chat-messages {
  flex: 1;
  padding: 1rem;
  padding-bottom: 100px; /* 为紧凑的输入区域留出更少空间 */
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.message-wrapper {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  max-width: 80%;
}

.message-wrapper.ai {
  align-self: flex-start;
}

.message-wrapper.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
}

.ai-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.1rem;
}

.ai-avatar.thinking {
  animation: thinking-pulse 2s ease-in-out infinite;
}

.message-content {
  flex: 1;
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 0.75rem 1rem;
  background: #f0f0f0;
  border-radius: 18px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #999;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

/* Live Transcription */
.live-transcription {
  position: fixed;
  bottom: 100px; /* 调整到紧凑的输入区域上方 */
  left: 1rem;
  right: 1rem;
  z-index: 1000; /* 提高z-index确保在最上层 */
  pointer-events: none; /* 避免阻止点击事件 */
}

.transcription-content {
  background: rgba(0, 0, 0, 0.9);
  color: white;
  padding: 0.5rem 0.75rem; /* 更紧凑的padding */
  border-radius: 16px; /* 稍微小一点的圆角 */
  display: flex;
  align-items: center;
  gap: 0.5rem; /* 减少间距 */
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3); /* 增加阴影使其更突出 */
  max-width: 80%; /* 限制最大宽度 */
  margin: 0 auto; /* 居中显示 */
}

.mic-icon {
  color: #4caf50;
  font-size: 1.2rem;
}

.transcription-text {
  flex: 1;
  font-size: 0.9rem;
}

.audio-waves {
  display: flex;
  gap: 2px;
}

.audio-waves .wave {
  width: 3px;
  height: 12px;
  background: linear-gradient(to top, #4caf50, #8bc34a);
  border-radius: 1.5px;
  animation: wave-motion 1.2s ease-in-out infinite;
}

.audio-waves .wave:nth-child(1) { animation-delay: 0s; }
.audio-waves .wave:nth-child(2) { animation-delay: 0.2s; }
.audio-waves .wave:nth-child(3) { animation-delay: 0.4s; }
.audio-waves .wave:nth-child(4) { animation-delay: 0.6s; }

/* Chat Input Area */
.chat-input-area {
  position: sticky;
  bottom: 0;
  padding: 0.5rem 1rem; /* 减少padding */
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 0.5rem; /* 减少间距 */
  z-index: 100;
  min-height: 80px; /* 设置最小高度，让区域更紧凑 */
}

.voice-control {
  display: flex;
  justify-content: center;
}

.text-input-backup {
  width: 100%;
}

.function-buttons {
  display: flex;
  justify-content: center;
  gap: 0.5rem; /* 减少按钮间距 */
}

.function-btn {
  color: #666;
  padding: 0.25rem 0.5rem; /* 减少按钮padding */
  font-size: 0.9rem; /* 稍微减小字体 */
  min-height: auto; /* 去除最小高度限制 */
}

.function-btn:hover {
  color: #333;
  background: rgba(0, 0, 0, 0.05);
}

.mode-switch-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
  font-weight: 600;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.mode-switch-btn:hover {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);
}

/* Progress Toast */
.progress-toast {
  position: fixed;
  top: 20px;
  right: 20px;
  background: linear-gradient(135deg, #4caf50 0%, #8bc34a 100%);
  color: white;
  padding: 0.75rem 1rem;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
  z-index: 1000;
  animation: slideInRight 0.3s ease-out;
}

.toast-content {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.success-icon {
  font-size: 1.2rem;
}

/* Animations */
@keyframes nodeAppear {
  to {
    opacity: 1;
    transform: scale(1);
  }
}

@keyframes thinking-pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(102, 126, 234, 0.7);
  }
  50% {
    box-shadow: 0 0 0 10px rgba(102, 126, 234, 0);
  }
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

@keyframes wave-motion {
  0%, 100% {
    height: 8px;
    opacity: 0.7;
  }
  50% {
    height: 16px;
    opacity: 1;
  }
}

@keyframes slideInRight {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

/* Fade transition */
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from, .fade-leave-to {
  opacity: 0;
}

/* Custom scrollbar */
.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: #a1a1a1;
}

/* Responsive */
@media (max-width: 768px) {
  .message-wrapper {
    max-width: 90%;
  }
}
</style>