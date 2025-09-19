<template>
  <div :class="['voice-message', `voice-message--${type}`]">
    <div class="voice-message__header">
      <div class="voice-message__avatar">
        <div v-if="type === 'user'" class="user-avatar">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
          </svg>
        </div>
        <div v-else class="ai-avatar">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
          </svg>
        </div>
      </div>
      <div class="voice-message__meta">
        <span class="voice-message__sender">{{ senderName }}</span>
        <span class="voice-message__time">{{ formatTime(timestamp) }}</span>
      </div>
    </div>
    
    <div class="voice-message__content">
      <div v-if="audioUrl" class="voice-message__audio">
        <button
          @click="togglePlayback"
          :class="['play-button', { playing: isPlaying }]"
        >
          <svg v-if="!isPlaying" width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
            <path d="M8 5v14l11-7z"/>
          </svg>
          <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
            <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
          </svg>
        </button>
        
        <div class="audio-progress">
          <div class="audio-waveform-mini">
            <div 
              v-for="i in 20" 
              :key="i"
              :class="['bar', { active: i <= playbackProgress * 20 }]"
            ></div>
          </div>
          <span class="audio-duration">{{ formatDuration(duration) }}</span>
        </div>
      </div>
      
      <div v-if="text" class="voice-message__text">
        {{ text }}
      </div>
      
      <div v-if="isTranscribing" class="voice-message__transcribing">
        <div class="transcribing-animation">
          <div class="dot"></div>
          <div class="dot"></div>
          <div class="dot"></div>
        </div>
        <span>转换中...</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { format } from 'date-fns'

interface Props {
  type: 'user' | 'ai'
  audioUrl?: string
  text?: string
  timestamp: Date
  isTranscribing?: boolean
  duration?: number
  senderName?: string
}

const props = withDefaults(defineProps<Props>(), {
  isTranscribing: false,
  duration: 0,
  senderName: ''
})

const isPlaying = ref(false)
const playbackProgress = ref(0)
const audio = ref<HTMLAudioElement>()

const defaultSenderName = computed(() => {
  return props.type === 'user' ? '学生' : 'AI导师'
})

const senderName = computed(() => {
  return props.senderName || defaultSenderName.value
})

onMounted(() => {
  if (props.audioUrl) {
    audio.value = new Audio(props.audioUrl)
    audio.value.addEventListener('ended', () => {
      isPlaying.value = false
      playbackProgress.value = 0
    })
    audio.value.addEventListener('timeupdate', updateProgress)
  }
})

onUnmounted(() => {
  if (audio.value) {
    audio.value.pause()
    audio.value.removeEventListener('ended', () => {})
    audio.value.removeEventListener('timeupdate', updateProgress)
  }
})

const togglePlayback = async () => {
  if (!audio.value) return
  
  if (isPlaying.value) {
    audio.value.pause()
    isPlaying.value = false
  } else {
    try {
      await audio.value.play()
      isPlaying.value = true
    } catch (error) {
      console.error('Audio playback failed:', error)
    }
  }
}

const updateProgress = () => {
  if (!audio.value) return
  playbackProgress.value = audio.value.currentTime / audio.value.duration
}

const formatTime = (date: Date) => {
  return format(date, 'HH:mm')
}

const formatDuration = (seconds: number) => {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}
</script>

<style scoped>
.voice-message {
  display: flex;
  flex-direction: column;
  max-width: 70%;
  margin-bottom: 16px;
  animation: slideIn 0.3s ease-out;
}

.voice-message--user {
  align-self: flex-end;
}

.voice-message--ai {
  align-self: flex-start;
}

.voice-message__header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.voice-message__avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.ai-avatar {
  background: linear-gradient(135deg, #4ecdc4 0%, #44a08d 100%);
  color: white;
}

.voice-message__meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.voice-message__sender {
  font-size: 12px;
  font-weight: 600;
  color: #333;
}

.voice-message__time {
  font-size: 11px;
  color: #666;
}

.voice-message__content {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 12px;
  position: relative;
}

.voice-message--user .voice-message__content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.voice-message--ai .voice-message__content {
  background: #f8f9fa;
  color: #333;
}

.voice-message__audio {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.play-button {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.2);
  color: inherit;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.play-button:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.05);
}

.audio-progress {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
}

.audio-waveform-mini {
  display: flex;
  gap: 2px;
  align-items: center;
  flex: 1;
}

.audio-waveform-mini .bar {
  width: 2px;
  height: 16px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 1px;
  transition: all 0.2s ease;
}

.audio-waveform-mini .bar.active {
  background: rgba(255, 255, 255, 0.8);
  height: 20px;
}

.audio-duration {
  font-size: 12px;
  opacity: 0.8;
  min-width: 35px;
}

.voice-message__text {
  font-size: 14px;
  line-height: 1.4;
  white-space: pre-wrap;
}

.voice-message__transcribing {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  opacity: 0.8;
}

.transcribing-animation {
  display: flex;
  gap: 3px;
}

.transcribing-animation .dot {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: currentColor;
  animation: transcribing 1.4s infinite ease-in-out;
}

.transcribing-animation .dot:nth-child(1) {
  animation-delay: -0.32s;
}

.transcribing-animation .dot:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes transcribing {
  0%, 80%, 100% {
    transform: scale(0);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}
</style>