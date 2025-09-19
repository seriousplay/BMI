<template>
  <div class="ai-assistant">
    <div class="chat-container">
      <!-- 对话历史 -->
      <div class="conversation-history" ref="historyContainer">
        <div 
          v-for="message in conversationHistory"
          :key="message.id"
          class="message-bubble"
          :class="{ 'user-message': message.type === 'user', 'ai-message': message.type === 'assistant' }"
        >
          <div class="message-avatar">
            <el-avatar 
              :size="32"
              :src="message.type === 'user' ? userAvatar : aiAvatar"
            />
          </div>
          
          <div class="message-content">
            <div class="message-header">
              <span class="sender-name">
                {{ message.type === 'user' ? '你' : 'AI助手' }}
              </span>
              <span class="message-time">
                {{ formatTime(message.timestamp) }}
              </span>
            </div>
            
            <div class="message-text" v-html="formatMessageContent(message.message)"></div>
            
            <!-- AI建议列表 -->
            <div v-if="message.suggestions && message.suggestions.length > 0" class="suggestions">
              <h5>建议操作:</h5>
              <div class="suggestion-list">
                <el-button
                  v-for="(suggestion, index) in message.suggestions"
                  :key="index"
                  size="small"
                  type="primary"
                  plain
                  @click="applySuggestion(suggestion)"
                >
                  {{ suggestion }}
                </el-button>
              </div>
            </div>
            
            <!-- 消息反馈 -->
            <div v-if="message.type === 'assistant'" class="message-feedback">
              <el-button-group size="small">
                <el-button 
                  :icon="message.liked ? 'Star' : 'StarFilled'"
                  @click="toggleLike(message.id)"
                  :type="message.liked ? 'primary' : 'default'"
                />
                <el-button 
                  icon="Share"
                  @click="shareMessage(message)"
                />
                <el-button 
                  icon="CopyDocument"
                  @click="copyMessage(message.message)"
                />
              </el-button-group>
            </div>
          </div>
        </div>
        
        <!-- 输入指示器 -->
        <div v-if="isTyping" class="typing-indicator">
          <div class="message-bubble ai-message">
            <div class="message-avatar">
              <el-avatar :size="32" :src="aiAvatar" />
            </div>
            <div class="message-content">
              <div class="typing-animation">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 快速建议按钮 -->
      <div class="quick-suggestions" v-if="quickSuggestions.length > 0">
        <div class="suggestion-title">快速提问:</div>
        <div class="suggestion-buttons">
          <el-button
            v-for="suggestion in quickSuggestions"
            :key="suggestion"
            size="small"
            @click="sendQuickMessage(suggestion)"
          >
            {{ suggestion }}
          </el-button>
        </div>
      </div>
      
      <!-- 消息输入区 -->
      <div class="message-input">
        <div class="input-tools">
          <el-button-group size="small">
            <el-button @click="toggleVoiceInput" :icon="isVoiceMode ? 'Microphone' : 'Microphone'">
              {{ isVoiceMode ? '停止录音' : '语音输入' }}
            </el-button>
            <el-button @click="attachFile" icon="Paperclip">附件</el-button>
            <el-button @click="insertEmoji" icon="ChatDotRound">表情</el-button>
          </el-button-group>
        </div>
        
        <div class="input-area">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="输入你的问题或需要帮助的内容..."
            @keydown.enter.ctrl="sendMessage"
            @keydown.enter.meta="sendMessage"
            :disabled="isTyping"
          />
          
          <div class="input-actions">
            <div class="input-status">
              <span v-if="inputMessage.length > 0" class="character-count">
                {{ inputMessage.length }}/2000
              </span>
            </div>
            <el-button 
              type="primary" 
              @click="sendMessage"
              :loading="isTyping"
              :disabled="!inputMessage.trim()"
            >
              发送 (Ctrl+Enter)
            </el-button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 侧边栏信息 -->
    <div class="assistant-sidebar">
      <div class="context-panel">
        <h4>当前上下文</h4>
        <div class="context-items">
          <el-tag 
            v-for="item in contextItems"
            :key="item.id"
            :type="item.type"
            size="small"
            style="margin: 4px;"
          >
            {{ item.label }}
          </el-tag>
        </div>
      </div>
      
      <div class="assistant-capabilities">
        <h4>我能帮助你:</h4>
        <ul class="capability-list">
          <li>制定个性化学习计划</li>
          <li>解答学习过程中的疑问</li>
          <li>推荐适合的学习资源</li>
          <li>分析学习进度和成果</li>
          <li>优化项目管理策略</li>
          <li>提供跨学科整合建议</li>
        </ul>
      </div>
      
      <div class="conversation-settings">
        <h4>对话设置</h4>
        <el-form size="small">
          <el-form-item label="响应风格">
            <el-select v-model="responseStyle">
              <el-option label="详细解释" value="detailed" />
              <el-option label="简洁明了" value="concise" />
              <el-option label="启发引导" value="guided" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="专业程度">
            <el-slider
              v-model="expertiseLevel"
              :min="1"
              :max="5"
              :marks="expertiseMarks"
              show-tooltip
            />
          </el-form-item>
          
          <el-form-item>
            <el-checkbox v-model="autoSuggestions">自动建议</el-checkbox>
            <el-checkbox v-model="contextAware">上下文感知</el-checkbox>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  context?: any
  conversationHistory: any[]
}>()

// Emits
const emit = defineEmits<{
  'send-message': [message: string]
}>()

// 响应式数据
const inputMessage = ref('')
const isTyping = ref(false)
const isVoiceMode = ref(false)
const historyContainer = ref()

// 设置选项
const responseStyle = ref('detailed')
const expertiseLevel = ref(3)
const autoSuggestions = ref(true)
const contextAware = ref(true)

const expertiseMarks = {
  1: '初学者',
  2: '基础',
  3: '中等',
  4: '进阶',
  5: '专家'
}

// 头像URLs
const userAvatar = ref('https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png')
const aiAvatar = ref('https://cube.elemecdn.com/9/c2/f0ee8a3c7c9638a54940382568c9dpng.png')

// 快速建议
const quickSuggestions = ref([
  '如何制定学习计划？',
  '这个项目的难点在哪里？',
  '推荐一些学习资源',
  '如何提高学习效率？',
  '分析我的学习进度'
])

// 上下文信息
const contextItems = computed(() => {
  if (!props.context) return []
  
  return [
    { id: '1', label: `项目: ${props.context.projectId}`, type: 'primary' },
    { id: '2', label: `阶段: ${props.context.phase}`, type: 'success' },
    { id: '3', label: `学科: ${props.context.subjects?.join(', ')}`, type: 'info' }
  ]
})

// 方法
const sendMessage = () => {
  if (!inputMessage.value.trim() || isTyping.value) return
  
  emit('send-message', inputMessage.value.trim())
  inputMessage.value = ''
  
  // 模拟AI思考过程
  isTyping.value = true
  setTimeout(() => {
    isTyping.value = false
    scrollToBottom()
  }, 1000 + Math.random() * 2000)
}

const sendQuickMessage = (message: string) => {
  inputMessage.value = message
  sendMessage()
}

const formatTime = (timestamp: Date): string => {
  return new Intl.DateTimeFormat('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(timestamp))
}

const formatMessageContent = (content: string): string => {
  // 简单的markdown解析，支持**粗体**和*斜体*
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br>')
}

const applySuggestion = (suggestion: string) => {
  ElMessage.success(`应用建议: ${suggestion}`)
  // 这里可以添加具体的建议应用逻辑
}

const toggleLike = (messageId: string) => {
  const message = props.conversationHistory.find(m => m.id === messageId)
  if (message) {
    message.liked = !message.liked
  }
}

const shareMessage = (message: any) => {
  navigator.clipboard.writeText(message.message)
  ElMessage.success('消息已复制到剪贴板')
}

const copyMessage = (content: string) => {
  navigator.clipboard.writeText(content)
  ElMessage.success('内容已复制到剪贴板')
}

const toggleVoiceInput = () => {
  isVoiceMode.value = !isVoiceMode.value
  if (isVoiceMode.value) {
    startVoiceRecording()
  } else {
    stopVoiceRecording()
  }
}

const startVoiceRecording = () => {
  // 模拟语音输入
  ElMessage.info('开始语音输入...')
  setTimeout(() => {
    if (isVoiceMode.value) {
      inputMessage.value = '这是通过语音输入的文本内容'
      isVoiceMode.value = false
    }
  }, 3000)
}

const stopVoiceRecording = () => {
  ElMessage.info('语音输入已停止')
}

const attachFile = () => {
  ElMessage.info('文件上传功能开发中...')
}

const insertEmoji = () => {
  ElMessage.info('表情功能开发中...')
}

const scrollToBottom = () => {
  nextTick(() => {
    if (historyContainer.value) {
      historyContainer.value.scrollTop = historyContainer.value.scrollHeight
    }
  })
}

// 监听对话历史变化，自动滚动到底部
watch(() => props.conversationHistory, () => {
  scrollToBottom()
}, { deep: true })

// 生命周期
onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.ai-assistant {
  display: flex;
  height: 600px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.conversation-history {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #f8f9fa;
}

.message-bubble {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.user-message {
  flex-direction: row-reverse;
}

.user-message .message-content {
  background: #409eff;
  color: white;
}

.ai-message .message-content {
  background: white;
  color: #333;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.message-content {
  max-width: 70%;
  padding: 16px;
  border-radius: 16px;
  position: relative;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 12px;
  opacity: 0.7;
}

.sender-name {
  font-weight: 600;
}

.message-text {
  line-height: 1.6;
  margin-bottom: 12px;
}

.suggestions {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
}

.suggestions h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
}

.suggestion-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.message-feedback {
  margin-top: 12px;
  opacity: 0;
  transition: opacity 0.3s;
}

.message-bubble:hover .message-feedback {
  opacity: 1;
}

.typing-indicator {
  margin-bottom: 20px;
}

.typing-animation {
  display: flex;
  gap: 4px;
  align-items: center;
}

.typing-animation span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #409eff;
  animation: typing 1.4s infinite;
}

.typing-animation span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-animation span:nth-child(3) {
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

.quick-suggestions {
  padding: 16px 20px;
  background: white;
  border-top: 1px solid #e4e7ed;
}

.suggestion-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
}

.suggestion-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.message-input {
  background: white;
  border-top: 1px solid #e4e7ed;
  padding: 20px;
}

.input-tools {
  margin-bottom: 12px;
}

.input-area {
  position: relative;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}

.character-count {
  font-size: 12px;
  color: #666;
}

.assistant-sidebar {
  width: 300px;
  background: #f8f9fa;
  border-left: 1px solid #e4e7ed;
  padding: 20px;
  overflow-y: auto;
}

.assistant-sidebar h4 {
  margin: 0 0 16px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.context-panel,
.assistant-capabilities,
.conversation-settings {
  margin-bottom: 32px;
}

.context-items {
  display: flex;
  flex-wrap: wrap;
}

.capability-list {
  margin: 0;
  padding-left: 20px;
  font-size: 14px;
  line-height: 1.8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ai-assistant {
    flex-direction: column;
    height: auto;
  }
  
  .assistant-sidebar {
    width: auto;
    border-left: none;
    border-top: 1px solid #e4e7ed;
  }
  
  .message-content {
    max-width: 90%;
  }
  
  .suggestion-buttons {
    flex-direction: column;
  }
}
</style>