<template>
  <div class="voice-chat-interface" :class="{ 'conversation-active': voiceState.isConversationActive }">
    <!-- Header -->
    <div class="voice-chat-header">
      <div class="tutor-info">
        <div class="tutor-avatar" :class="{ 
          'listening': voiceState.isRecording, 
          'speaking': voiceState.isPlaying, 
          'thinking': voiceState.isThinking 
        }">
          <div class="avatar-core">
            <el-icon class="avatar-icon">
              <ChatDotRound />
            </el-icon>
          </div>
          <div class="pulse-ring" v-if="voiceState.isRecording || voiceState.isPlaying"></div>
          <div class="thinking-dots" v-if="voiceState.isThinking">
            <div class="dot"></div>
            <div class="dot"></div>
            <div class="dot"></div>
          </div>
        </div>
        <div class="tutor-text">
          <h3 class="tutor-name">北冥导师</h3>
          <p class="tutor-status">{{ currentStatus }}</p>
        </div>
      </div>
      
      <div class="header-controls">
        <el-button 
          v-if="messages.length > 0"
          type="text" 
          @click="toggleConversationHistory"
          :class="{ 'active': showHistory }"
          :title="showHistory ? '隐藏对话详情' : `查看对话详情 (${messages.length})`"
          class="conversation-toggle-btn"
        >
          <el-icon><ChatRound /></el-icon>
          <span class="conversation-count" v-if="!showHistory">{{ messages.length }}</span>
        </el-button>
        
        <el-button 
          type="text" 
          @click="closeVoiceChat"
          title="关闭"
        >
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
    </div>

    <!-- Voice Visualization -->
    <div class="voice-visualization-container">
      <div class="waveform-display">
        <!-- Active Audio Waveform -->
        <AudioWaveform
          v-if="voiceState.isRecording || voiceState.isPlaying"
          :width="400"
          :height="200"
          :isActive="voiceState.isRecording || voiceState.isPlaying"
          :analyser="voiceState.analyser"
          :activeBarColor="voiceState.isRecording ? '#4caf50' : '#2196f3'"
        />
        
        <!-- Idle State -->
        <div class="idle-visualization" v-if="!voiceState.isRecording && !voiceState.isPlaying && !voiceState.isThinking">
          <div class="breathing-orb"></div>
          <p class="tap-to-talk">点击话筒开始对话</p>
        </div>
        
        <!-- Thinking State -->
        <div class="thinking-visualization" v-if="voiceState.isThinking">
          <div class="neural-network">
            <div class="node" v-for="i in 8" :key="i" :style="{ animationDelay: (i * 0.2) + 's' }"></div>
          </div>
          <p class="thinking-text">{{ thinkingMessage }}</p>
        </div>
      </div>
    </div>


    <!-- Conversation History Overlay -->
    <div class="conversation-overlay" v-show="showHistory">
      <div class="conversation-history">
        <div class="history-header">
          <h3>对话详情</h3>
          <el-button type="text" @click="toggleConversationHistory" class="close-btn">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
        
        <!-- 标签页导航 -->
        <el-tabs v-model="activeTab" class="history-tabs">
          <el-tab-pane label="对话记录" name="messages">
            <div class="history-messages" ref="historyContainer">
              <VoiceMessage
                v-for="message in messages"
                :key="message.id"
                :type="message.sender"
                :text="message.content"
                :timestamp="new Date(message.timestamp)"
                :audioUrl="message.audioUrl"
                :duration="message.duration"
              />
              <div class="history-actions">
                <el-button type="text" @click="clearHistory" size="small">
                  <el-icon><Delete /></el-icon>
                  清空对话记录
                </el-button>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="知识图谱" name="knowledge">
            <div class="knowledge-graph-container">
              <div class="knowledge-header">
                <h4>本次对话涉及的知识点</h4>
                <p class="knowledge-subtitle">点击节点查看详细信息</p>
              </div>
              <div class="knowledge-graph" ref="knowledgeGraphContainer">
                <!-- 知识图谱将在这里动态渲染 -->
                <div v-if="knowledgeGraph.nodes.length === 0" class="no-knowledge">
                  <el-icon class="no-knowledge-icon"><Document /></el-icon>
                  <p>开始对话后，这里会显示相关的知识图谱</p>
                </div>
                <KnowledgeGraph 
                  v-else
                  :nodes="knowledgeGraph.nodes"
                  :edges="knowledgeGraph.edges"
                  :width="600"
                  :height="400"
                  @nodeClick="onKnowledgeNodeClick"
                />
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <!-- Main Control Area -->
    <div class="voice-controls-container">
      <!-- Voice Level Indicator -->
      <div class="voice-level-indicator" v-if="voiceState.isRecording">
        <div class="level-bars">
          <div 
            class="level-bar"
            v-for="i in 5"
            :key="i"
            :class="{ 'active': voiceState.volumeLevel >= i * 20 }"
          ></div>
        </div>
        <p class="level-text">音量: {{ Math.round(voiceState.volumeLevel) }}%</p>
      </div>

      <!-- Recording Status -->
      <div class="recording-status" v-if="voiceState.statusMessage">
        <p :class="voiceState.statusType">{{ voiceState.statusMessage }}</p>
      </div>

      <!-- Main Voice Controls -->
      <div class="main-voice-controls">
        <VoiceRecordingButton
          :isRecording="voiceState.isRecording"
          :isThinking="voiceState.isThinking"
          :disabled="voiceState.isPlaying"
          :readyText="voiceState.isRecording ? `录音中 ${formatRecordingTime(voiceState.recordingDuration)}` : '点击开始录音'"
          @toggle-recording="handleToggleRecording"
        />

        <!-- Action Buttons -->
        <div class="action-buttons">
          <el-button 
            circle 
            @click="toggleMute"
            :type="config.isMuted ? 'danger' : 'default'"
            class="action-btn"
            title="静音/取消静音"
          >
            <el-icon>
              <Mute v-if="config.isMuted" />
              <VideoPlay v-else />
            </el-icon>
          </el-button>
          
          <el-button 
            circle 
            @click="adjustSpeechSpeed"
            class="action-btn"
            title="语速调节"
          >
            <el-icon><Timer /></el-icon>
          </el-button>
          
          <el-button 
            circle 
            @click="showSettings"
            class="action-btn"
            title="设置"
          >
            <el-icon><Setting /></el-icon>
          </el-button>
        </div>
      </div>
    </div>

    <!-- Settings Panel -->
    <div class="settings-panel" v-show="showSettingsPanel">
      <div class="settings-content">
        <h4>语音设置</h4>
        
        <div class="setting-item">
          <label>语音速度</label>
          <el-slider 
            v-model="config.speechSpeed" 
            :min="0.5" 
            :max="2" 
            :step="0.1"
            show-stops
          />
        </div>
        
        <div class="setting-item">
          <label>音量</label>
          <el-slider 
            v-model="config.volume" 
            :min="0" 
            :max="100"
          />
        </div>
        
        <div class="setting-item">
          <label>自动播放回复</label>
          <el-switch v-model="config.autoPlayResponses" />
        </div>
        
        <div class="setting-actions">
          <el-button @click="saveSettings" type="primary" size="small">保存</el-button>
          <el-button @click="showSettingsPanel = false" size="small">取消</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  ChatDotRound, 
  Microphone, 
  VideoPlay, 
  VideoPause,
  Mute, 
  Timer, 
  Setting, 
  Close, 
  List,
  Edit,
  ChatRound,
  Delete,
  Document
} from '@element-plus/icons-vue'

// Import modular components
import { useVoiceService } from '@/composables/useVoiceService'
import VoiceRecordingButton from '@/components/voice/VoiceRecordingButton.vue'
import AudioWaveform from '@/components/voice/AudioWaveform.vue'
import VoiceMessage from '@/components/voice/VoiceMessage.vue'
import KnowledgeGraph from '@/components/ai/KnowledgeGraph.vue'

interface Props {
  modelValue: boolean
}

interface Emits {
  (e: 'update:modelValue', value: boolean): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

// Use the voice service composable
const {
  voiceState,
  config,
  messages,
  startRecording,
  stopRecording,
  playMessage,
  updateConfig,
  clearMessages
} = useVoiceService()

// Local state
const showHistory = ref(false)
const showSettingsPanel = ref(false)
const activeTab = ref('messages') // 当前活跃的标签页
const thinkingMessage = ref('正在思考...')
const historyContainer = ref<HTMLElement>()
const knowledgeGraphContainer = ref<HTMLElement>()

// 知识图谱数据
const knowledgeGraph = ref({
  nodes: [] as Array<{
    id: string
    label: string
    type: string
    level: number
    description?: string
  }>,
  edges: [] as Array<{
    source: string
    target: string
    relationship: string
  }>
})

// Computed properties
const isVoiceChatVisible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

const currentStatus = computed(() => {
  if (voiceState.value.isRecording) return '正在听您说话...'
  if (voiceState.value.isThinking) return '正在思考中...'
  if (voiceState.value.isPlaying) return '正在回复...'
  return '准备就绪'
})

// Thinking Messages
const thinkingMessages = [
  '正在分析您的问题...',
  '正在搜索相关知识...',
  '正在生成个性化回复...',
  '正在优化答案...'
]

// Methods
const handleToggleRecording = async () => {
  if (voiceState.value.isRecording) {
    await stopRecording()
  } else {
    await startRecording()
  }
}

const toggleConversationHistory = () => {
  showHistory.value = !showHistory.value
  if (showHistory.value) {
    scrollToBottom()
  }
}

const clearHistory = () => {
  clearMessages()
  ElMessage.success('对话历史已清空')
}

const toggleMute = () => {
  updateConfig({ isMuted: !config.value.isMuted })
  ElMessage.info(config.value.isMuted ? '已静音' : '已取消静音')
}

const adjustSpeechSpeed = () => {
  const speeds = [0.5, 0.75, 1, 1.25, 1.5, 2]
  const currentIndex = speeds.indexOf(config.value.speechSpeed)
  const nextIndex = (currentIndex + 1) % speeds.length
  updateConfig({ speechSpeed: speeds[nextIndex] })
  ElMessage.info(`语速已调整为 ${speeds[nextIndex]}x`)
}

const showSettings = () => {
  showSettingsPanel.value = !showSettingsPanel.value
}

const saveSettings = () => {
  // Save settings to localStorage
  localStorage.setItem('voiceChatSettings', JSON.stringify({
    speechSpeed: config.value.speechSpeed,
    volume: config.value.volume,
    autoPlayResponses: config.value.autoPlayResponses,
    isMuted: config.value.isMuted
  }))
  
  showSettingsPanel.value = false
  ElMessage.success('设置已保存')
}

const closeVoiceChat = () => {
  // Stop any ongoing activities
  if (voiceState.value.isRecording) {
    stopRecording()
  }
  
  isVoiceChatVisible.value = false
}

const scrollToBottom = () => {
  nextTick(() => {
    if (historyContainer.value) {
      historyContainer.value.scrollTop = historyContainer.value.scrollHeight
    }
  })
}

const formatRecordingTime = (seconds: number) => {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

// 知识图谱相关方法
const onKnowledgeNodeClick = (node: any) => {
  console.log('Knowledge node clicked:', node)
  // 可以在这里添加显示知识点详情的逻辑
}

const updateKnowledgeGraph = (conversationData: any) => {
  // 根据对话内容更新知识图谱
  // 这里可以根据AI回复中的知识点信息来动态构建图谱
  if (conversationData && conversationData.knowledgePoints) {
    knowledgeGraph.value.nodes = conversationData.knowledgePoints.map((point: any, index: number) => ({
      id: `node_${index}`,
      label: point.name || point.title,
      type: point.type || 'concept',
      level: point.level || 1,
      description: point.description
    }))
    
    // 构建边关系
    knowledgeGraph.value.edges = []
    for (let i = 0; i < knowledgeGraph.value.nodes.length - 1; i++) {
      knowledgeGraph.value.edges.push({
        source: `node_${i}`,
        target: `node_${i + 1}`,
        relationship: '关联'
      })
    }
  }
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

// Lifecycle hooks
onMounted(() => {
  // Load saved settings
  const savedSettings = localStorage.getItem('voiceChatSettings')
  if (savedSettings) {
    const settings = JSON.parse(savedSettings)
    updateConfig(settings)
  }
  
  // Add keyboard listeners
  document.addEventListener('keydown', handleKeyDown)
  document.addEventListener('keyup', handleKeyUp)
  
  // Start thinking message rotation
  let thinkingIndex = 0
  const thinkingInterval = setInterval(() => {
    if (voiceState.value.isThinking) {
      thinkingMessage.value = thinkingMessages[thinkingIndex]
      thinkingIndex = (thinkingIndex + 1) % thinkingMessages.length
    }
  }, 1500)
  
  // Cleanup thinking interval on unmount
  onUnmounted(() => {
    clearInterval(thinkingInterval)
  })
})

onUnmounted(() => {
  // Remove keyboard listeners
  document.removeEventListener('keydown', handleKeyDown)
  document.removeEventListener('keyup', handleKeyUp)
})
</script>

<style scoped>
/* Import existing styles but simplified */
.voice-chat-interface {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  flex-direction: column;
  z-index: 9999;
  transition: all 0.3s ease;
}

.voice-chat-interface.conversation-active {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

/* Header styles */
.voice-chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 2rem;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.tutor-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.tutor-avatar {
  position: relative;
  width: 60px;
  height: 60px;
  transition: all 0.3s ease;
}

.avatar-core {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.8rem;
  backdrop-filter: blur(10px);
  border: 2px solid rgba(255, 255, 255, 0.3);
  transition: all 0.3s ease;
}

.tutor-avatar.listening .avatar-core {
  background: rgba(76, 175, 80, 0.3);
  border-color: #4caf50;
  animation: listening-pulse 2s ease-in-out infinite;
}

.tutor-avatar.speaking .avatar-core {
  background: rgba(33, 150, 243, 0.3);
  border-color: #2196f3;
  animation: speaking-pulse 1.5s ease-in-out infinite;
}

.tutor-avatar.thinking .avatar-core {
  background: rgba(156, 39, 176, 0.3);
  border-color: #9c27b0;
  animation: thinking-pulse 3s ease-in-out infinite;
}

.pulse-ring {
  position: absolute;
  top: -10px;
  left: -10px;
  right: -10px;
  bottom: -10px;
  border: 2px solid rgba(255, 255, 255, 0.5);
  border-radius: 50%;
  animation: pulse-ring 2s ease-out infinite;
}

.thinking-dots {
  position: absolute;
  top: -15px;
  left: -15px;
  right: -15px;
  bottom: -15px;
}

.thinking-dots .dot {
  position: absolute;
  width: 4px;
  height: 4px;
  background: #9c27b0;
  border-radius: 50%;
  animation: thinking-dots 2s ease-in-out infinite;
}

.thinking-dots .dot:nth-child(1) {
  top: 0;
  left: 50%;
  animation-delay: 0s;
}

.thinking-dots .dot:nth-child(2) {
  top: 50%;
  right: 0;
  animation-delay: 0.6s;
}

.thinking-dots .dot:nth-child(3) {
  bottom: 0;
  left: 50%;
  animation-delay: 1.2s;
}

.tutor-text {
  flex: 1;
}

.tutor-name {
  margin: 0 0 0.25rem 0;
  font-size: 1.3rem;
  font-weight: 600;
}

.tutor-status {
  margin: 0;
  font-size: 0.9rem;
  opacity: 0.8;
}

.header-controls {
  display: flex;
  gap: 0.5rem;
}

.header-controls .el-button {
  color: white;
  width: 44px;
  height: 44px;
}

.header-controls .el-button.active {
  background: rgba(255, 255, 255, 0.2);
}

/* Voice Visualization */
.voice-visualization-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
}

.waveform-display {
  width: 100%;
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.idle-visualization {
  text-align: center;
}

.breathing-orb {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.3) 0%, rgba(255, 255, 255, 0.1) 70%, transparent 100%);
  margin: 0 auto 2rem;
  animation: breathing-pulse 3s ease-in-out infinite;
}

.tap-to-talk {
  font-size: 1.1rem;
  opacity: 0.8;
  margin: 0;
}

.thinking-visualization {
  text-align: center;
}

.neural-network {
  position: relative;
  width: 200px;
  height: 200px;
  margin: 0 auto 2rem;
}

.neural-network .node {
  position: absolute;
  width: 12px;
  height: 12px;
  background: #9c27b0;
  border-radius: 50%;
  animation: neural-pulse 3s ease-in-out infinite;
}

.neural-network .node:nth-child(1) { top: 0; left: 50%; }
.neural-network .node:nth-child(2) { top: 25%; right: 10%; }
.neural-network .node:nth-child(3) { top: 50%; right: 0; }
.neural-network .node:nth-child(4) { top: 75%; right: 10%; }
.neural-network .node:nth-child(5) { bottom: 0; left: 50%; }
.neural-network .node:nth-child(6) { top: 75%; left: 10%; }
.neural-network .node:nth-child(7) { top: 50%; left: 0; }
.neural-network .node:nth-child(8) { top: 25%; left: 10%; }

.thinking-text {
  font-size: 1.1rem;
  opacity: 0.9;
  margin: 0;
}

/* Real-time Messages Display */
.realtime-messages-container {
  max-height: 30vh;
  overflow-y: auto;
  padding: 1rem 2rem;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.current-conversation {
  max-width: 800px;
  margin: 0 auto;
}

.recent-messages {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.more-messages {
  text-align: center;
  margin-top: 0.5rem;
  padding-top: 0.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.more-messages .el-button {
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.9rem;
}

.more-messages .el-button:hover {
  color: white;
}

/* Conversation Overlay */
.conversation-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.9);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  padding: 2rem;
}

.conversation-history {
  width: 100%;
  max-width: 600px;
  max-height: 80vh;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  overflow: hidden;
  backdrop-filter: blur(20px);
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 2rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.history-header h3 {
  margin: 0;
  font-size: 1.3rem;
}

.history-messages {
  padding: 1rem;
  max-height: 60vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

/* Voice Controls */
.voice-controls-container {
  padding: 2rem;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.voice-level-indicator {
  text-align: center;
  margin-bottom: 1rem;
}

.level-bars {
  display: flex;
  justify-content: center;
  gap: 4px;
  margin-bottom: 0.5rem;
}

.level-bar {
  width: 8px;
  height: 20px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 4px;
  transition: all 0.2s ease;
}

.level-bar.active {
  background: #4caf50;
  transform: scaleY(1.2);
}

.level-text {
  font-size: 0.9rem;
  margin: 0;
  opacity: 0.8;
}

.recording-status {
  text-align: center;
  margin-bottom: 1rem;
}

.recording-status p {
  margin: 0;
  font-size: 0.9rem;
}

.recording-status .info { color: #2196f3; }
.recording-status .success { color: #4caf50; }
.recording-status .warning { color: #ff9800; }
.recording-status .error { color: #f44336; }

.main-voice-controls {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rem;
}

.action-buttons {
  display: flex;
  gap: 1rem;
}

.action-btn {
  width: 50px;
  height: 50px;
  color: white;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
}

.action-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

/* Settings Panel */
.settings-panel {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.9);
  backdrop-filter: blur(20px);
  padding: 2rem;
  border-top-left-radius: 20px;
  border-top-right-radius: 20px;
}

.settings-content h4 {
  margin: 0 0 1.5rem 0;
  font-size: 1.2rem;
  text-align: center;
}

.setting-item {
  margin-bottom: 1.5rem;
}

.setting-item label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.setting-item :deep(.el-slider) {
  margin-top: 0.5rem;
}

.setting-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin-top: 2rem;
}

/* Animations */
@keyframes listening-pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(76, 175, 80, 0.7);
  }
  50% {
    box-shadow: 0 0 0 20px rgba(76, 175, 80, 0);
  }
}

@keyframes speaking-pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(33, 150, 243, 0.7);
  }
  50% {
    box-shadow: 0 0 0 15px rgba(33, 150, 243, 0);
  }
}

@keyframes thinking-pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(156, 39, 176, 0.7);
  }
  50% {
    box-shadow: 0 0 0 25px rgba(156, 39, 176, 0);
  }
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

@keyframes thinking-dots {
  0%, 100% {
    opacity: 0.3;
    transform: scale(1);
  }
  50% {
    opacity: 1;
    transform: scale(1.5);
  }
}

@keyframes breathing-pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.7;
  }
  50% {
    transform: scale(1.1);
    opacity: 1;
  }
}

@keyframes neural-pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.5;
  }
  50% {
    transform: scale(1.5);
    opacity: 1;
  }
}

/* Custom scrollbar for history */
.history-messages::-webkit-scrollbar {
  width: 6px;
}

.history-messages::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

.history-messages::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
}

.history-messages::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

/* 右上角对话按钮样式 */
.conversation-toggle-btn {
  position: relative;
  color: rgba(255, 255, 255, 0.8);
  font-size: 1.2rem;
  transition: all 0.3s ease;
}

.conversation-toggle-btn:hover {
  color: white;
  background: rgba(255, 255, 255, 0.1);
  transform: scale(1.05);
}

.conversation-toggle-btn.active {
  color: #4caf50;
  background: rgba(76, 175, 80, 0.2);
}

.conversation-count {
  position: absolute;
  top: -8px;
  right: -8px;
  background: #ff4757;
  color: white;
  border-radius: 50%;
  min-width: 18px;
  height: 18px;
  font-size: 11px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}

/* 关闭按钮样式 */
.close-btn {
  color: rgba(255, 255, 255, 0.8);
  font-size: 1.2rem;
}

.close-btn:hover {
  color: white;
  background: rgba(255, 255, 255, 0.1);
}

/* 标签页样式 */
.history-tabs {
  height: 100%;
}

.history-tabs .el-tabs__header {
  margin: 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.history-tabs .el-tabs__nav-wrap::after {
  background: rgba(255, 255, 255, 0.2);
}

.history-tabs .el-tabs__item {
  color: rgba(255, 255, 255, 0.7);
  font-weight: 500;
}

.history-tabs .el-tabs__item.is-active {
  color: white;
}

.history-tabs .el-tabs__active-bar {
  background: white;
}

/* 知识图谱容器样式 */
.knowledge-graph-container {
  padding: 1rem;
  height: calc(100vh - 200px);
  overflow-y: auto;
}

.knowledge-header {
  text-align: center;
  margin-bottom: 1.5rem;
}

.knowledge-header h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1.2rem;
  color: white;
}

.knowledge-subtitle {
  margin: 0;
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.7);
}

.knowledge-graph {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 1rem;
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.no-knowledge {
  text-align: center;
  color: rgba(255, 255, 255, 0.6);
}

.no-knowledge-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  color: rgba(255, 255, 255, 0.4);
}

.no-knowledge p {
  margin: 0;
  font-size: 1rem;
}

/* 历史操作按钮 */
.history-actions {
  text-align: center;
  padding: 1rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  margin-top: 1rem;
}

.history-actions .el-button {
  color: rgba(255, 255, 255, 0.7);
}

.history-actions .el-button:hover {
  color: white;
  background: rgba(255, 255, 255, 0.1);
}

/* Responsive */
@media (max-width: 768px) {
  .voice-chat-header {
    padding: 1rem;
  }
  
  .tutor-name {
    font-size: 1.1rem;
  }
  
  .tutor-status {
    font-size: 0.8rem;
  }
  
  .voice-visualization-container {
    padding: 1rem;
  }
  
  .waveform-display {
    height: 200px;
  }
  
  .breathing-orb {
    width: 80px;
    height: 80px;
  }
  
  .neural-network {
    width: 150px;
    height: 150px;
  }
  
  .voice-controls-container {
    padding: 1.5rem 1rem;
  }
  
  .conversation-overlay {
    padding: 1rem;
  }
  
  .conversation-history {
    max-height: 85vh;
  }
  
  .history-header {
    padding: 1rem;
  }
  
  .settings-panel {
    padding: 1.5rem 1rem;
  }
}
</style>