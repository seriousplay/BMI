/**
 * 语音服务 Composable
 * 统一管理语音录制、转录、播放功能
 */
import { ref, computed, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'

// 语音消息接口
export interface VoiceMessage {
  id: string
  sender: 'user' | 'ai'
  content: string
  timestamp: string
  audioUrl?: string
  duration?: number
  keywords?: string[]
}

// 语音服务配置
export interface VoiceServiceConfig {
  apiBaseUrl?: string
  speechToTextEndpoint?: string
  textToSpeechEndpoint?: string
  chatEndpoint?: string
  autoPlayResponses?: boolean
  maxRecordingDuration?: number
}

// 语音状态
export interface VoiceState {
  isRecording: boolean
  isThinking: boolean
  isPlaying: boolean
  isConversationActive: boolean
  statusMessage: string
  statusType: 'info' | 'success' | 'warning' | 'error'
  recordingDuration: number
  volumeLevel: number
  analyser: AnalyserNode | null
}

// 语音配置
export interface VoiceConfig {
  volume: number
  speechSpeed: number
  autoPlayResponses: boolean
  isMuted: boolean
}

const defaultServiceConfig: VoiceServiceConfig = {
  apiBaseUrl: 'http://localhost:8010',
  speechToTextEndpoint: '/api/v1/agents/speech-to-text',
  textToSpeechEndpoint: '/api/v1/agents/text-to-speech',
  chatEndpoint: '/api/v1/agents/chat',
  autoPlayResponses: true,
  maxRecordingDuration: 60
}

const defaultVoiceConfig: VoiceConfig = {
  volume: 80,
  speechSpeed: 1,
  autoPlayResponses: true,
  isMuted: false
}

export function useVoiceService(serviceConfig: Partial<VoiceServiceConfig> = {}) {
  const config = { ...defaultServiceConfig, ...serviceConfig }
  
  // 状态管理
  const voiceState = ref<VoiceState>({
    isRecording: false,
    isThinking: false,
    isPlaying: false,
    isConversationActive: false,
    statusMessage: '',
    statusType: 'info',
    recordingDuration: 0,
    volumeLevel: 0,
    analyser: null
  })

  const voiceConfig = ref<VoiceConfig>({ ...defaultVoiceConfig })
  const messages = ref<VoiceMessage[]>([])

  // 录音相关
  const mediaRecorder = ref<MediaRecorder | null>(null)
  const audioChunks = ref<Blob[]>([])
  const currentRecordingStream = ref<MediaStream | null>(null)
  const recordingTimer = ref<NodeJS.Timeout | null>(null)
  const volumeMonitoringFrame = ref<number | null>(null)

  // 播放相关
  const currentAudio = ref<HTMLAudioElement | null>(null)

  // 计算属性
  const canRecord = computed(() => !voiceState.value.isThinking && !voiceState.value.isPlaying)

  /**
   * 初始化语音服务
   */
  const initializeVoiceService = async (): Promise<boolean> => {
    try {
      console.log('🎯 初始化讯飞语音服务')
      await navigator.mediaDevices.getUserMedia({ audio: true })
      console.log('✅ 麦克风权限获取成功')
      return true
    } catch (error) {
      console.error('❌ 麦克风权限获取失败:', error)
      ElMessage.error('请允许麦克风权限以使用语音功能')
      return false
    }
  }

  /**
   * WebM到WAV格式转换
   */
  const convertWebMToWAV = async (webmBlob: Blob): Promise<Blob> => {
    try {
      console.log('🔄 前端转换WebM到WAV格式')
      const audioContext = new AudioContext({ sampleRate: 16000 })
      const arrayBuffer = await webmBlob.arrayBuffer()
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer)
      
      const channelData = audioBuffer.getChannelData(0)
      const length = channelData.length
      const sampleRate = 16000
      const channels = 1
      const bitDepth = 16
      
      const buffer = new ArrayBuffer(44 + length * 2)
      const view = new DataView(buffer)
      
      const writeString = (offset: number, string: string) => {
        for (let i = 0; i < string.length; i++) {
          view.setUint8(offset + i, string.charCodeAt(i))
        }
      }
      
      writeString(0, 'RIFF')
      view.setUint32(4, 36 + length * 2, true)
      writeString(8, 'WAVE')
      writeString(12, 'fmt ')
      view.setUint32(16, 16, true)
      view.setUint16(20, 1, true)
      view.setUint16(22, channels, true)
      view.setUint32(24, sampleRate, true)
      view.setUint32(28, sampleRate * channels * (bitDepth / 8), true)
      view.setUint16(32, channels * (bitDepth / 8), true)
      view.setUint16(34, bitDepth, true)
      writeString(36, 'data')
      view.setUint32(40, length * 2, true)
      
      let offset = 44
      for (let i = 0; i < length; i++) {
        const sample = Math.max(-1, Math.min(1, channelData[i]))
        view.setInt16(offset, sample * 0x7FFF, true)
        offset += 2
      }
      
      console.log('✅ 前端WebM到WAV转换成功')
      return new Blob([buffer], { type: 'audio/wav' })
    } catch (error) {
      console.warn('⚠️ 前端音频转换失败，使用原始格式:', error)
      return webmBlob
    }
  }

  /**
   * 开始音量监控
   */
  const startVolumeMonitoring = (stream: MediaStream) => {
    const audioContext = new AudioContext()
    const analyser = audioContext.createAnalyser()
    const microphone = audioContext.createMediaStreamSource(stream)
    
    analyser.fftSize = 256
    microphone.connect(analyser)
    voiceState.value.analyser = analyser
    
    const dataArray = new Uint8Array(analyser.frequencyBinCount)
    
    const updateVolume = () => {
      if (!voiceState.value.isRecording) return
      
      analyser.getByteFrequencyData(dataArray)
      const average = dataArray.reduce((a, b) => a + b) / dataArray.length
      voiceState.value.volumeLevel = (average / 255) * 100
      
      volumeMonitoringFrame.value = requestAnimationFrame(updateVolume)
    }
    
    updateVolume()
  }

  /**
   * 停止音量监控
   */
  const stopVolumeMonitoring = () => {
    if (volumeMonitoringFrame.value) {
      cancelAnimationFrame(volumeMonitoringFrame.value)
      volumeMonitoringFrame.value = null
    }
    voiceState.value.analyser = null
    voiceState.value.volumeLevel = 0
  }

  /**
   * 开始录音
   */
  const startRecording = async (): Promise<void> => {
    if (!canRecord.value) return

    try {
      console.log('🎤 开始录音')
      voiceState.value.isRecording = true
      voiceState.value.isConversationActive = true
      voiceState.value.statusMessage = '正在录音...'
      voiceState.value.statusType = 'info'
      voiceState.value.recordingDuration = 0

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: 44100,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        }
      })

      currentRecordingStream.value = stream
      startVolumeMonitoring(stream)

      const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
        ? 'audio/webm;codecs=opus'
        : 'audio/webm'

      mediaRecorder.value = new MediaRecorder(stream, { mimeType })
      audioChunks.value = []

      mediaRecorder.value.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunks.value.push(event.data)
        }
      }

      mediaRecorder.value.onstop = async () => {
        console.log('🎤 录音停止，开始处理音频')
        await processRecordedAudio()
      }

      mediaRecorder.value.start(100)

      // 录音时长计时器
      recordingTimer.value = setInterval(() => {
        voiceState.value.recordingDuration += 0.1
        if (voiceState.value.recordingDuration >= (config.maxRecordingDuration || 60)) {
          stopRecording()
        }
      }, 100)

    } catch (error) {
      console.error('❌ 录音启动失败:', error)
      ElMessage.error('无法访问麦克风，请检查权限设置')
      resetRecordingState()
    }
  }

  /**
   * 停止录音
   */
  const stopRecording = async (): Promise<void> => {
    if (!voiceState.value.isRecording) return

    console.log('🎤 停止录音')
    voiceState.value.isRecording = false
    voiceState.value.statusMessage = '正在处理语音...'

    try {
      if (mediaRecorder.value && mediaRecorder.value.state !== 'inactive') {
        mediaRecorder.value.stop()
      }

      if (currentRecordingStream.value) {
        currentRecordingStream.value.getTracks().forEach(track => track.stop())
        currentRecordingStream.value = null
      }

      stopVolumeMonitoring()

      if (recordingTimer.value) {
        clearInterval(recordingTimer.value)
        recordingTimer.value = null
      }

    } catch (error) {
      console.error('❌ 停止录音失败:', error)
      await processRecordedAudio()
    }
  }

  /**
   * 重置录音状态
   */
  const resetRecordingState = () => {
    voiceState.value.isRecording = false
    voiceState.value.statusMessage = ''
    voiceState.value.recordingDuration = 0
    stopVolumeMonitoring()

    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
      recordingTimer.value = null
    }
  }

  /**
   * 处理录制的音频
   */
  const processRecordedAudio = async (): Promise<void> => {
    try {
      if (audioChunks.value.length === 0) {
        console.warn('⚠️ 没有录制到音频数据')
        ElMessage.warning('没有录制到音频，请重试')
        resetRecordingState()
        return
      }

      if (voiceState.value.recordingDuration < 0.3) {
        ElMessage.warning('录音时间太短，请长按录制')
        resetRecordingState()
        return
      }

      // 立即显示思考状态
      voiceState.value.isThinking = true
      voiceState.value.statusMessage = 'AI导师思考中...'

      const audioBlob = new Blob(audioChunks.value, { type: 'audio/webm' })
      const wavBlob = await convertWebMToWAV(audioBlob)

      const transcript = await convertSpeechToText(wavBlob)

      if (transcript && transcript.trim()) {
        console.log('📝 转录结果:', transcript)

        const userMessage: VoiceMessage = {
          id: Date.now().toString(),
          sender: 'user',
          content: transcript,
          timestamp: new Date().toISOString()
        }

        messages.value.push(userMessage)
        await getAIResponse(transcript)
      } else {
        voiceState.value.statusMessage = '无法识别语音，请重试'
        voiceState.value.statusType = 'warning'
        setTimeout(() => {
          voiceState.value.statusMessage = ''
        }, 3000)
      }

    } catch (error) {
      console.error('❌ 语音处理失败:', error)
      voiceState.value.statusMessage = '语音处理失败，请重试'
      voiceState.value.statusType = 'error'
      setTimeout(() => {
        voiceState.value.statusMessage = ''
      }, 3000)
    } finally {
      voiceState.value.isThinking = false
      resetRecordingState()
    }
  }

  /**
   * 语音转文字
   */
  const convertSpeechToText = async (audioBlob: Blob): Promise<string> => {
    try {
      console.log('🎯 调用讯飞STT服务进行语音转文本')
      const formData = new FormData()
      formData.append('audio', audioBlob, 'recording.wav')

      const response = await fetch(`${config.apiBaseUrl}${config.speechToTextEndpoint}`, {
        method: 'POST',
        body: formData
      })

      if (!response.ok) {
        throw new Error(`STT API错误: ${response.status}`)
      }

      const result = await response.json()

      if (result.success && result.text) {
        console.log('✅ 讯飞STT转录成功:', result.text)
        return result.text.trim()
      } else {
        throw new Error(result.error || '语音识别失败')
      }

    } catch (error) {
      console.error('❌ 讯飞STT转录失败:', error)
      throw error
    }
  }

  /**
   * 获取AI回复
   */
  const getAIResponse = async (userMessage: string): Promise<void> => {
    try {
      const response = await fetch(`${config.apiBaseUrl}${config.chatEndpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          message: userMessage
        })
      })

      if (!response.ok) {
        throw new Error(`Chat API错误: ${response.status}`)
      }

      const data = await response.json()
      console.log('🤖 AI回复:', data)

      const aiMessage: VoiceMessage = {
        id: data.message_id || Date.now().toString(),
        sender: 'ai',
        content: data.content,
        timestamp: new Date().toISOString(),
        keywords: data.keywords || []
      }

      messages.value.push(aiMessage)

      // 自动播放AI回复
      if (voiceConfig.value.autoPlayResponses && !voiceConfig.value.isMuted) {
        await playTextAsSpeech(aiMessage.content)
      }

    } catch (error) {
      console.error('❌ AI回复失败:', error)
      
      const fallbackMessage: VoiceMessage = {
        id: Date.now().toString(),
        sender: 'ai',
        content: '抱歉，我现在无法回答您的问题。请稍后再试，或者尝试换一种方式提问。',
        timestamp: new Date().toISOString()
      }

      messages.value.push(fallbackMessage)

      if (voiceConfig.value.autoPlayResponses && !voiceConfig.value.isMuted) {
        await playTextAsSpeech(fallbackMessage.content)
      }
    }
  }

  /**
   * 文字转语音播放
   */
  const playTextAsSpeech = async (text: string): Promise<void> => {
    voiceState.value.isPlaying = true

    try {
      const response = await fetch(`${config.apiBaseUrl}${config.textToSpeechEndpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          text: text
        })
      })

      if (!response.ok) {
        throw new Error(`TTS API错误: ${response.status}`)
      }

      const result = await response.json()
      console.log('🎵 TTS回复:', result)

      if (result.success && result.audio_base64) {
        const audioData = atob(result.audio_base64)
        const arrayBuffer = new Uint8Array(audioData.length)
        for (let i = 0; i < audioData.length; i++) {
          arrayBuffer[i] = audioData.charCodeAt(i)
        }

        const blob = new Blob([arrayBuffer], { type: 'audio/wav' })
        const audioUrl = URL.createObjectURL(blob)
        const audio = new Audio(audioUrl)
        audio.volume = voiceConfig.value.volume / 100

        audio.onended = () => {
          voiceState.value.isPlaying = false
          URL.revokeObjectURL(audioUrl)
        }

        audio.onerror = () => {
          voiceState.value.isPlaying = false
          URL.revokeObjectURL(audioUrl)
          ElMessage.error('语音播放失败')
        }

        currentAudio.value = audio
        await audio.play()
      } else {
        throw new Error(result.error || 'TTS失败')
      }

    } catch (error) {
      console.error('❌ TTS失败:', error)
      voiceState.value.isPlaying = false
      ElMessage.error('语音播放失败')
    }
  }

  /**
   * 播放消息
   */
  const playMessage = async (message: VoiceMessage): Promise<void> => {
    if (message.sender === 'ai' && !voiceState.value.isPlaying) {
      await playTextAsSpeech(message.content)
    }
  }

  /**
   * 发送文字消息
   */
  const sendTextMessage = async (text: string): Promise<void> => {
    if (!text.trim() || voiceState.value.isThinking) return

    const userMessage: VoiceMessage = {
      id: Date.now().toString(),
      sender: 'user',
      content: text.trim(),
      timestamp: new Date().toISOString()
    }

    messages.value.push(userMessage)
    voiceState.value.isThinking = true
    await getAIResponse(text.trim())
    voiceState.value.isThinking = false
  }

  /**
   * 更新配置
   */
  const updateConfig = (newConfig: Partial<VoiceConfig>): void => {
    Object.assign(voiceConfig.value, newConfig)
    
    // 更新当前播放音频的音量
    if (currentAudio.value && newConfig.volume !== undefined) {
      currentAudio.value.volume = newConfig.volume / 100
    }
  }

  /**
   * 清空消息
   */
  const clearMessages = (): void => {
    messages.value = []
    voiceState.value.isConversationActive = false
  }

  /**
   * 提取关键词
   */
  const extractKeywords = (text: string): string[] => {
    // 简单的关键词提取逻辑
    const keywords = text.match(/[\u4e00-\u9fa5]{2,}/g) || []
    return [...new Set(keywords)].slice(0, 5)
  }

  // 清理资源
  onUnmounted(() => {
    if (voiceState.value.isRecording) {
      stopRecording()
    }

    if (currentAudio.value) {
      currentAudio.value.pause()
      currentAudio.value = null
    }

    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
    }

    stopVolumeMonitoring()
  })

  return {
    // 状态
    voiceState,
    config: voiceConfig,
    messages,
    
    // 方法
    initializeVoiceService,
    startRecording,
    stopRecording,
    playMessage,
    sendTextMessage,
    updateConfig,
    clearMessages,
    extractKeywords
  }
}