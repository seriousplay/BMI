<template>
  <div class="voice-recording-container">
    <button
      @click="toggleRecording"
      :class="[
        'voice-record-button',
        {
          'recording': isRecording,
          'thinking': isThinking,
          'disabled': disabled
        }
      ]"
      :disabled="disabled"
    >
      <div class="button-content">
        <div v-if="isThinking" class="thinking-animation">
          <div class="dot"></div>
          <div class="dot"></div>
          <div class="dot"></div>
        </div>
        <div v-else class="mic-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
            <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
          </svg>
        </div>
      </div>
      
      <!-- Recording animation ring -->
      <div v-if="isRecording" class="recording-ring"></div>
    </button>
    
    <!-- Recording status text -->
    <div class="recording-status">
      <span v-if="isRecording" class="recording-text">正在录音...</span>
      <span v-else-if="isThinking" class="thinking-text">AI导师思考中...</span>
      <span v-else class="ready-text">{{ readyText }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
interface Props {
  isRecording?: boolean
  isThinking?: boolean
  disabled?: boolean
  readyText?: string
}

interface Emits {
  (e: 'toggle-recording'): void
}

const props = withDefaults(defineProps<Props>(), {
  isRecording: false,
  isThinking: false,
  disabled: false,
  readyText: '点击开始录音'
})

const emit = defineEmits<Emits>()

const toggleRecording = () => {
  if (!props.disabled) {
    emit('toggle-recording')
  }
}
</script>

<style scoped>
.voice-recording-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.voice-record-button {
  position: relative;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.voice-record-button:hover:not(.disabled) {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.voice-record-button.recording {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%);
  animation: pulse 1.5s infinite;
}

.voice-record-button.thinking {
  background: linear-gradient(135deg, #4ecdc4 0%, #44a08d 100%);
}

.voice-record-button.disabled {
  background: #ccc;
  cursor: not-allowed;
  box-shadow: none;
}

.button-content {
  position: relative;
  z-index: 2;
}

.mic-icon {
  display: flex;
  align-items: center;
  justify-content: center;
}

.thinking-animation {
  display: flex;
  gap: 4px;
  align-items: center;
}

.thinking-animation .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  animation: thinking 1.4s infinite ease-in-out;
}

.thinking-animation .dot:nth-child(1) {
  animation-delay: -0.32s;
}

.thinking-animation .dot:nth-child(2) {
  animation-delay: -0.16s;
}

.recording-ring {
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border: 2px solid rgba(255, 107, 107, 0.6);
  border-radius: 50%;
  animation: recordingRing 2s infinite;
}

.recording-status {
  text-align: center;
  font-size: 14px;
  font-weight: 500;
}

.recording-text {
  color: #ff6b6b;
  animation: pulse 1.5s infinite;
}

.thinking-text {
  color: #4ecdc4;
}

.ready-text {
  color: #667eea;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.02);
  }
}

@keyframes thinking {
  0%, 80%, 100% {
    transform: scale(0);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

@keyframes recordingRing {
  0% {
    transform: scale(1);
    opacity: 1;
  }
  100% {
    transform: scale(1.2);
    opacity: 0;
  }
}
</style>