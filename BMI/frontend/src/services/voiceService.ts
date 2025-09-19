/**
 * 北冥智学 - 语音服务
 * Bei Ming Intelligence - Voice Service
 * 
 * 集成STT和TTS功能，为AI智能导师提供完整的语音交互能力
 */

import axios from 'axios'

// 语音服务配置
interface VoiceConfig {
  sttUrl: string
  ttsUrl: string
  defaultVoice: string
  defaultLanguage: string
  maxRecordingDuration: number
  audioSampleRate: number
}

// STT识别结果
interface STTResult {
  success: boolean
  text: string
  confidence: number
  provider: string
  language: string
  duration?: number
  timestamp?: number
}

// TTS合成结果
interface TTSResult {
  success: boolean
  audio_data: string
  audio_format: string
  content_type: string
  text: string
  voice: string
  language: string
  duration: number
  provider: string
  size: number
  sample_rate: number
}

// 录音状态
interface RecordingState {
  isRecording: boolean
  mediaRecorder: MediaRecorder | null
  audioChunks: Blob[]
  startTime: number
}

class VoiceService {
  private config: VoiceConfig
  private recordingState: RecordingState = {
    isRecording: false,
    mediaRecorder: null,
    audioChunks: [],
    startTime: 0
  }

  constructor() {
    this.config = {
      sttUrl: import.meta.env.VITE_STT_SERVICE_URL || 'http://localhost:8011',
      ttsUrl: import.meta.env.VITE_TTS_SERVICE_URL || 'http://localhost:8012',
      defaultVoice: import.meta.env.VITE_DEFAULT_VOICE || 'female',
      defaultLanguage: import.meta.env.VITE_DEFAULT_LANGUAGE || 'zh-CN',
      maxRecordingDuration: parseInt(import.meta.env.VITE_AUDIO_MAX_DURATION) || 30,
      audioSampleRate: parseInt(import.meta.env.VITE_AUDIO_SAMPLE_RATE) || 16000
    }
  }

  /**
   * 检查浏览器语音支持
   */
  checkBrowserSupport(): { 
    webrtc: boolean
    mediaRecorder: boolean 
    audioContext: boolean
  } {
    return {
      webrtc: navigator.mediaDevices && navigator.mediaDevices.getUserMedia !== undefined,
      mediaRecorder: window.MediaRecorder !== undefined,
      audioContext: window.AudioContext !== undefined || (window as any).webkitAudioContext !== undefined
    }
  }

  /**
   * 请求麦克风权限
   */
  async requestMicrophonePermission(): Promise<boolean> {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      // 获取权限后立即停止流
      stream.getTracks().forEach(track => track.stop())
      return true
    } catch (error) {
      console.error('麦克风权限请求失败:', error)
      return false
    }
  }

  /**
   * 开始录音
   */
  async startRecording(): Promise<void> {
    if (this.recordingState.isRecording) {
      throw new Error('已在录音中')
    }

    // 检查浏览器支持
    const support = this.checkBrowserSupport()
    if (!support.webrtc || !support.mediaRecorder) {
      throw new Error('浏览器不支持录音功能')
    }

    // 请求麦克风权限
    const hasPermission = await this.requestMicrophonePermission()
    if (!hasPermission) {
      throw new Error('需要麦克风权限才能录音')
    }

    try {
      // 获取音频流
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: this.config.audioSampleRate,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        }
      })

      // 创建MediaRecorder
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: this.getSupportedMimeType()
      })

      // 重置音频块数组
      this.recordingState.audioChunks = []

      // 监听数据事件
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.recordingState.audioChunks.push(event.data)
        }
      }

      // 监听停止事件
      mediaRecorder.onstop = () => {
        // 停止所有音频轨道
        stream.getTracks().forEach(track => track.stop())
      }

      // 开始录音
      mediaRecorder.start(100) // 每100ms收集一次数据

      // 更新状态
      this.recordingState = {
        isRecording: true,
        mediaRecorder,
        audioChunks: this.recordingState.audioChunks,
        startTime: Date.now()
      }

      // 设置最大录音时长保护
      setTimeout(() => {
        if (this.recordingState.isRecording) {
          this.stopRecording()
        }
      }, this.config.maxRecordingDuration * 1000)

    } catch (error) {
      console.error('录音启动失败:', error)
      throw new Error(`录音启动失败: ${error}`)
    }
  }

  /**
   * 停止录音
   */
  async stopRecording(): Promise<Blob> {
    if (!this.recordingState.isRecording || !this.recordingState.mediaRecorder) {
      throw new Error('当前未在录音')
    }

    return new Promise((resolve, reject) => {
      const mediaRecorder = this.recordingState.mediaRecorder!

      mediaRecorder.onstop = () => {
        try {
          // 合并音频块
          const audioBlob = new Blob(this.recordingState.audioChunks, {
            type: this.getSupportedMimeType()
          })

          // 重置状态
          this.recordingState = {
            isRecording: false,
            mediaRecorder: null,
            audioChunks: [],
            startTime: 0
          }

          resolve(audioBlob)
        } catch (error) {
          reject(error)
        }
      }

      mediaRecorder.onerror = (error) => {
        reject(error)
      }

      // 停止录音
      mediaRecorder.stop()
    })
  }

  /**
   * 语音识别 - 将音频转换为文本
   */
  async recognizeSpeech(audioBlob: Blob, language?: string): Promise<string> {
    try {
      const formData = new FormData()
      formData.append('audio', audioBlob, 'recording.wav')
      formData.append('language', language || this.config.defaultLanguage)

      const response = await axios.post<STTResult>(`${this.config.sttUrl}/recognize`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 30000 // 30秒超时
      })

      if (response.data.success) {
        return response.data.text
      } else {
        throw new Error('语音识别失败')
      }
    } catch (error) {
      console.error('语音识别错误:', error)
      if (axios.isAxiosError(error)) {
        if (error.code === 'ECONNABORTED') {
          throw new Error('语音识别超时，请重试')
        } else if (error.response?.status === 400) {
          throw new Error('音频格式不支持或文件损坏')
        } else if (error.response?.status >= 500) {
          throw new Error('语音识别服务暂时不可用')
        }
      }
      throw new Error(`语音识别失败: ${error}`)
    }
  }

  /**
   * 语音合成 - 将文本转换为语音
   */
  async synthesizeSpeech(
    text: string, 
    voice?: string, 
    language?: string,
    speed?: number,
    pitch?: number
  ): Promise<string> {
    try {
      const response = await axios.post<TTSResult>(`${this.config.ttsUrl}/synthesize`, {
        text,
        voice: voice || this.config.defaultVoice,
        language: language || this.config.defaultLanguage,
        speed: speed || 1.0,
        pitch: pitch || 1.0,
        format: 'json'
      }, {
        timeout: 30000 // 30秒超时
      })

      if (response.data.success) {
        return response.data.audio_data
      } else {
        throw new Error('语音合成失败')
      }
    } catch (error) {
      console.error('语音合成错误:', error)
      if (axios.isAxiosError(error)) {
        if (error.code === 'ECONNABORTED') {
          throw new Error('语音合成超时，请重试')
        } else if (error.response?.status === 400) {
          throw new Error('文本内容不符合要求')
        } else if (error.response?.status >= 500) {
          throw new Error('语音合成服务暂时不可用')
        }
      }
      throw new Error(`语音合成失败: ${error}`)
    }
  }

  /**
   * 播放语音
   */
  async playAudio(audioData: string, format: string = 'wav'): Promise<void> {
    try {
      // 将Base64数据转换为Blob
      const binaryString = atob(audioData)
      const bytes = new Uint8Array(binaryString.length)
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i)
      }
      
      const audioBlob = new Blob([bytes], { type: `audio/${format}` })
      const audioUrl = URL.createObjectURL(audioBlob)

      // 创建音频元素并播放
      const audio = new Audio(audioUrl)
      
      return new Promise((resolve, reject) => {
        audio.onended = () => {
          URL.revokeObjectURL(audioUrl)
          resolve()
        }
        
        audio.onerror = (error) => {
          URL.revokeObjectURL(audioUrl)
          reject(new Error('音频播放失败'))
        }
        
        audio.play().catch(reject)
      })
    } catch (error) {
      console.error('音频播放错误:', error)
      throw new Error(`音频播放失败: ${error}`)
    }
  }

  /**
   * 完整的语音对话流程
   */
  async voiceChat(aiResponseText: string): Promise<{
    userText: string
    audioData: string
  }> {
    // 1. 开始录音
    await this.startRecording()
    
    // 2. 等待用户停止录音（需要外部控制）
    // 这里返回一个Promise，外部调用stopRecording时resolve
    
    return new Promise((resolve, reject) => {
      // 外部需要调用这个方法来完成对话
      (this as any)._completeVoiceChat = async () => {
        try {
          // 3. 停止录音
          const audioBlob = await this.stopRecording()
          
          // 4. 语音识别
          const userText = await this.recognizeSpeech(audioBlob)
          
          // 5. 语音合成AI回复
          const audioData = await this.synthesizeSpeech(aiResponseText)
          
          resolve({ userText, audioData })
        } catch (error) {
          reject(error)
        }
      }
    })
  }

  /**
   * 获取录音状态
   */
  getRecordingState(): RecordingState {
    return { ...this.recordingState }
  }

  /**
   * 获取支持的音频MIME类型
   */
  private getSupportedMimeType(): string {
    const types = [
      'audio/webm;codecs=opus',
      'audio/webm',
      'audio/ogg;codecs=opus',
      'audio/mp4',
      'audio/wav'
    ]
    
    for (const type of types) {
      if (MediaRecorder.isTypeSupported(type)) {
        return type
      }
    }
    
    return 'audio/webm' // 默认类型
  }

  /**
   * 获取可用的语音列表
   */
  async getAvailableVoices(): Promise<any[]> {
    try {
      const response = await axios.get(`${this.config.ttsUrl}/voices`)
      return response.data.voices || []
    } catch (error) {
      console.error('获取语音列表失败:', error)
      return []
    }
  }

  /**
   * 检查语音服务状态
   */
  async checkServiceStatus(): Promise<{
    stt: boolean
    tts: boolean
    sttProvider?: string
    ttsProvider?: string
  }> {
    const results = {
      stt: false,
      tts: false,
      sttProvider: '',
      ttsProvider: ''
    }

    try {
      const sttResponse = await axios.get(`${this.config.sttUrl}/health`, { timeout: 5000 })
      results.stt = sttResponse.data.status === 'healthy'
      results.sttProvider = sttResponse.data.provider
    } catch (error) {
      console.warn('STT服务检查失败:', error)
    }

    try {
      const ttsResponse = await axios.get(`${this.config.ttsUrl}/health`, { timeout: 5000 })
      results.tts = ttsResponse.data.status === 'healthy'
      results.ttsProvider = ttsResponse.data.provider
    } catch (error) {
      console.warn('TTS服务检查失败:', error)
    }

    return results
  }

  /**
   * 预览语音效果
   */
  async previewVoice(voice: string, text?: string): Promise<void> {
    const previewText = text || "你好，我是北冥智学AI导师"
    
    try {
      const audioData = await this.synthesizeSpeech(previewText, voice)
      await this.playAudio(audioData)
    } catch (error) {
      console.error('语音预览失败:', error)
      throw error
    }
  }
}

// 创建语音服务实例
export const voiceService = new VoiceService()

// 导出类型
export type {
  VoiceConfig,
  STTResult,
  TTSResult,
  RecordingState
}

export default voiceService