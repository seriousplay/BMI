<template>
  <div class="websocket-voice-chat">
    <div class="voice-chat-header">
      <h3>🎤 WebSocket实时语音对话</h3>
      <div class="connection-status" :class="connectionStatus">
        <span class="status-indicator"></span>
        {{ connectionStatusText }}
      </div>
    </div>

    <div class="voice-controls">
      <button 
        @click="toggleConnection" 
        :disabled="isConnecting"
        class="connection-btn"
        :class="{ 'connected': isConnected, 'connecting': isConnecting }"
      >
        {{ connectionButtonText }}
      </button>

      <button 
        @click="startRecording" 
        :disabled="!isConnected || isRecording"
        class="record-btn"
        :class="{ 'recording': isRecording }"
      >
        🎤 {{ isRecording ? '录音中...' : '开始录音' }}
      </button>

      <button 
        @click="stopRecording" 
        :disabled="!isRecording"
        class="stop-btn"
      >
        ⏹️ 停止录音
      </button>

      <button 
        @click="sendTestMessage" 
        :disabled="!isConnected"
        class="test-btn"
      >
        💬 发送测试消息
      </button>
    </div>

    <div class="chat-messages" ref="messagesContainer">
      <div 
        v-for="(message, index) in messages" 
        :key="index"
        class="message"
        :class="message.type"
      >
        <span class="timestamp">{{ formatTime(message.timestamp) }}</span>
        <span class="content">{{ message.content }}</span>
      </div>
    </div>

    <div class="audio-player" v-if="lastAudioUrl">
      <audio 
        :src="lastAudioUrl" 
        controls 
        autoplay 
        @ended="handleAudioEnded"
      ></audio>
    </div>

    <div class="recording-status" v-if="isRecording">
      <div class="recording-animation">
        <div class="pulse"></div>
      </div>
      <span>正在录音... {{ recordingDuration.toFixed(1) }}s</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'

interface VoiceMessage {
  type: 'user' | 'ai' | 'system' | 'error'
  content: string
  timestamp: Date
}

// 响应式状态
const isConnected = ref(false)
const isConnecting = ref(false)
const isRecording = ref(false)
const recordingDuration = ref(0)
const messages = ref<VoiceMessage[]>([])
const lastAudioUrl = ref<string | null>(null)
const messagesContainer = ref<HTMLElement>()

// WebSocket相关
let socket: WebSocket | null = null
let mediaRecorder: MediaRecorder | null = null
let audioChunks: Blob[] = []
let recordingTimer: number | null = null
let clientId: string = ''

// 计算属性
const connectionStatus = computed(() => {
  if (isConnecting.value) return 'connecting'
  return isConnected.value ? 'connected' : 'disconnected'
})

const connectionStatusText = computed(() => {
  if (isConnecting.value) return '连接中...'
  return isConnected.value ? '已连接' : '未连接'
})

const connectionButtonText = computed(() => {
  if (isConnecting.value) return '连接中...'
  return isConnected.value ? '断开连接' : '连接WebSocket'
})

// 工具函数
const formatTime = (date: Date): string => {
  return date.toLocaleTimeString('zh-CN', { 
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const addMessage = (type: VoiceMessage['type'], content: string) => {
  messages.value.push({
    type,
    content,
    timestamp: new Date()
  })
  
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// WebSocket连接管理
const connectWebSocket = async () => {
  if (isConnected.value || isConnecting.value) return
  
  isConnecting.value = true
  clientId = `vue_client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  
  try {
    socket = new WebSocket(`ws://localhost:8005/ws/${clientId}`)
    
    socket.onopen = () => {
      isConnected.value = true
      isConnecting.value = false
      addMessage('system', 'WebSocket连接成功')
    }
    
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        handleWebSocketMessage(data)
      } catch (error) {
        console.error('解析WebSocket消息失败:', error)
        addMessage('error', `消息解析失败: ${error}`)
      }
    }
    
    socket.onclose = () => {
      isConnected.value = false
      isConnecting.value = false
      addMessage('system', 'WebSocket连接已关闭')
    }
    
    socket.onerror = (error) => {
      console.error('WebSocket错误:', error)
      isConnecting.value = false
      addMessage('error', 'WebSocket连接错误')
    }
    
  } catch (error) {
    console.error('WebSocket连接失败:', error)
    isConnecting.value = false
    addMessage('error', `连接失败: ${error}`)
  }
}

const disconnectWebSocket = () => {
  if (socket) {
    socket.close()
    socket = null
  }
  isConnected.value = false
  isConnecting.value = false
}

const toggleConnection = () => {
  if (isConnected.value) {
    disconnectWebSocket()
  } else {
    connectWebSocket()
  }
}

// WebSocket消息处理
const handleWebSocketMessage = (data: any) => {
  const { type } = data
  
  switch (type) {
    case 'stt_status':
      addMessage('system', `音频处理: ${data.message}`)
      break
      
    case 'stt_demo_notice':
      addMessage('warning', `⚠️ ${data.message}`)
      break
      
    case 'stt_partial':
      addMessage('user', `实时识别: ${data.text}`)
      break
      
    case 'stt_result':
      if (data.is_demo) {
        addMessage('warning', `${data.message || '演示模式'}: ${data.text}`)
      } else {
        addMessage('user', `识别完成: ${data.text}`)
      }
      break
      
    case 'ai_response':
      addMessage('ai', data.text)
      break
      
    case 'tts_result':
      addMessage('system', '收到语音合成结果')
      playAudioFromBase64(data.audio_base64)
      break
      
    case 'ai_thinking':
      addMessage('system', data.message)
      break
      
    case 'recording_started':
      addMessage('system', '开始录音')
      break
      
    case 'recording_stopped':
      addMessage('system', '录音结束')
      break
      
    case 'pong':
      console.log('收到pong响应')
      break
      
    case 'error':
      addMessage('error', data.message)
      break
      
    default:
      addMessage('system', `${type}: ${data.message || JSON.stringify(data)}`)
  }
}

// 音频录制管理
const startRecording = async () => {
  if (!isConnected.value || isRecording.value) return
  
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ 
      audio: {
        sampleRate: 16000,
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true
      }
    })
    
    mediaRecorder = new MediaRecorder(stream, { 
      mimeType: 'audio/webm;codecs=opus'
    })
    audioChunks = []
    recordingDuration.value = 0
    
    mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        console.log('🎵 收集到音频数据:', event.data.size, 'bytes')
        audioChunks.push(event.data)
        
        // 实时发送音频数据（每100ms一次）
        sendAudioData(event.data)
      }
    }
    
    mediaRecorder.onstop = () => {
      console.log('⏹️ 录音停止，总共收集音频片段:', audioChunks.length)
      
      // 停止所有音轨
      stream.getTracks().forEach(track => track.stop())
    }
    
    mediaRecorder.start(100) // 每100ms收集一次数据
    isRecording.value = true
    
    // 开始计时
    recordingTimer = setInterval(() => {
      recordingDuration.value += 0.1
    }, 100)
    
    // 发送开始录音消息
    sendWebSocketMessage({
      type: 'start_recording'
    })
    
    addMessage('system', '开始录音')
    
  } catch (error) {
    console.error('录音失败:', error)
    addMessage('error', `录音失败: ${error}`)
  }
}

const stopRecording = () => {
  if (!isRecording.value || !mediaRecorder) return
  
  mediaRecorder.stop()
  isRecording.value = false
  
  if (recordingTimer) {
    clearInterval(recordingTimer)
    recordingTimer = null
  }
  
  // 发送停止录音消息
  sendWebSocketMessage({
    type: 'stop_recording'
  })
  
  addMessage('system', `录音结束，时长: ${recordingDuration.value.toFixed(1)}s`)
}

// 音频数据发送
const sendAudioData = async (audioBlob: Blob) => {
  try {
    const arrayBuffer = await audioBlob.arrayBuffer()
    const base64 = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)))
    
    console.log('📤 发送音频数据到WebSocket, 大小:', arrayBuffer.byteLength, 'bytes, base64长度:', base64.length)
    
    sendWebSocketMessage({
      type: 'audio_chunk',
      audio_data: base64
    })
    
  } catch (error) {
    console.error('发送音频数据失败:', error)
    addMessage('error', `发送音频失败: ${error}`)
  }
}

// WebSocket消息发送
const sendWebSocketMessage = (message: any) => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    console.log('📡 发送WebSocket消息:', message.type)
    socket.send(JSON.stringify(message))
  } else {
    console.error('❌ WebSocket未连接，状态:', socket ? socket.readyState : 'null')
    addMessage('error', 'WebSocket未连接')
  }
}

// 测试消息
const sendTestMessage = () => {
  const testMessage = "什么是二次函数？"
  sendWebSocketMessage({
    type: 'text_message',
    text: testMessage
  })
  addMessage('user', `发送测试消息: ${testMessage}`)
}

// 音频播放
const playAudioFromBase64 = (audioBase64: string) => {
  try {
    const audioBytes = Uint8Array.from(atob(audioBase64), c => c.charCodeAt(0))
    const audioBlob = new Blob([audioBytes], { type: 'audio/wav' })
    const audioUrl = URL.createObjectURL(audioBlob)
    
    // 清理之前的URL
    if (lastAudioUrl.value) {
      URL.revokeObjectURL(lastAudioUrl.value)
    }
    
    lastAudioUrl.value = audioUrl
    
  } catch (error) {
    console.error('播放音频失败:', error)
    addMessage('error', `音频播放失败: ${error}`)
  }
}

const handleAudioEnded = () => {
  addMessage('system', '音频播放完成')
}

// 组件生命周期
onMounted(() => {
  addMessage('system', 'WebSocket语音聊天组件已加载')
})

onUnmounted(() => {
  // 清理资源
  disconnectWebSocket()
  
  if (recordingTimer) {
    clearInterval(recordingTimer)
  }
  
  if (lastAudioUrl.value) {
    URL.revokeObjectURL(lastAudioUrl.value)
  }
})
</script>

<style scoped>
.websocket-voice-chat {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 15px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  color: white;
}

.voice-chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.3);
}

.voice-chat-header h3 {
  margin: 0;
  font-size: 1.5em;
  font-weight: 600;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  font-size: 0.9em;
}

.status-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #ff4444;
}

.connection-status.connected .status-indicator {
  background: #44ff44;
  animation: pulse 2s infinite;
}

.connection-status.connecting .status-indicator {
  background: #ffaa44;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.5; }
  100% { opacity: 1; }
}

.voice-controls {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.voice-controls button {
  padding: 12px 20px;
  border: none;
  border-radius: 25px;
  background: rgba(255, 255, 255, 0.2);
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  font-weight: 500;
  backdrop-filter: blur(10px);
}

.voice-controls button:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
}

.voice-controls button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.connection-btn.connected {
  background: rgba(255, 68, 68, 0.3);
}

.connection-btn.connecting {
  background: rgba(255, 170, 68, 0.3);
  animation: pulse 1s infinite;
}

.record-btn.recording {
  background: rgba(255, 68, 68, 0.5);
  animation: pulse 1s infinite;
}

.chat-messages {
  max-height: 400px;
  overflow-y: auto;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 10px;
  padding: 15px;
  margin-bottom: 20px;
  backdrop-filter: blur(5px);
}

.message {
  margin-bottom: 10px;
  padding: 8px 12px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(5px);
}

.message.user {
  background: rgba(68, 255, 68, 0.2);
  border-left: 3px solid #44ff44;
}

.message.ai {
  background: rgba(68, 170, 255, 0.2);
  border-left: 3px solid #44aaff;
}

.message.system {
  background: rgba(255, 255, 255, 0.1);
  border-left: 3px solid #ffffff;
  font-style: italic;
}

.message.error {
  background: rgba(255, 68, 68, 0.2);
  border-left: 3px solid #ff4444;
}

.timestamp {
  font-size: 0.8em;
  opacity: 0.7;
  margin-right: 10px;
}

.content {
  font-size: 0.95em;
}

.audio-player {
  margin-bottom: 20px;
}

.audio-player audio {
  width: 100%;
  border-radius: 8px;
}

.recording-status {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: rgba(255, 68, 68, 0.2);
  border-radius: 10px;
  backdrop-filter: blur(10px);
}

.recording-animation {
  position: relative;
  width: 30px;
  height: 30px;
}

.pulse {
  position: absolute;
  width: 100%;
  height: 100%;
  background: #ff4444;
  border-radius: 50%;
  animation: pulseRecord 1.5s infinite;
}

@keyframes pulseRecord {
  0% {
    transform: scale(1);
    opacity: 1;
  }
  100% {
    transform: scale(1.5);
    opacity: 0;
  }
}

/* 滚动条样式 */
.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}
</style>