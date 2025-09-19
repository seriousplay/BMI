<template>
  <div class="audio-waveform" ref="canvasContainer">
    <canvas
      ref="canvas"
      :width="width"
      :height="height"
      :class="{ active: isActive }"
    ></canvas>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'

interface Props {
  width?: number
  height?: number
  isActive?: boolean
  analyser?: AnalyserNode | null
  barCount?: number
  barColor?: string
  activeBarColor?: string
}

const props = withDefaults(defineProps<Props>(), {
  width: 300,
  height: 60,
  isActive: false,
  analyser: null,
  barCount: 32,
  barColor: '#ddd',
  activeBarColor: '#667eea'
})

const canvas = ref<HTMLCanvasElement>()
const canvasContainer = ref<HTMLDivElement>()
let animationFrame: number | null = null
let ctx: CanvasRenderingContext2D | null = null

onMounted(() => {
  if (canvas.value) {
    ctx = canvas.value.getContext('2d')
    if (props.isActive && props.analyser) {
      startAnimation()
    } else {
      drawStaticBars()
    }
  }
})

onUnmounted(() => {
  if (animationFrame) {
    cancelAnimationFrame(animationFrame)
  }
})

watch(() => props.isActive, (newVal) => {
  if (newVal && props.analyser) {
    startAnimation()
  } else {
    stopAnimation()
    drawStaticBars()
  }
})

watch(() => props.analyser, (newAnalyser) => {
  if (newAnalyser && props.isActive) {
    startAnimation()
  }
})

const startAnimation = () => {
  if (!props.analyser || !ctx || !canvas.value) return
  
  const bufferLength = props.analyser.frequencyBinCount
  const dataArray = new Uint8Array(bufferLength)
  
  const animate = () => {
    if (!props.analyser || !ctx || !canvas.value) return
    
    props.analyser.getByteFrequencyData(dataArray)
    
    ctx.clearRect(0, 0, canvas.value.width, canvas.value.height)
    
    const barWidth = canvas.value.width / props.barCount
    const barSpacing = 2
    const actualBarWidth = barWidth - barSpacing
    
    for (let i = 0; i < props.barCount; i++) {
      const dataIndex = Math.floor((i / props.barCount) * bufferLength)
      const barHeight = (dataArray[dataIndex] / 255) * canvas.value.height * 0.8
      
      const x = i * barWidth
      const y = canvas.value.height - barHeight
      
      // Create gradient
      const gradient = ctx.createLinearGradient(0, y, 0, canvas.value.height)
      gradient.addColorStop(0, props.activeBarColor)
      gradient.addColorStop(1, props.activeBarColor + '80')
      
      ctx.fillStyle = gradient
      ctx.fillRect(x, y, actualBarWidth, barHeight)
    }
    
    animationFrame = requestAnimationFrame(animate)
  }
  
  animate()
}

const stopAnimation = () => {
  if (animationFrame) {
    cancelAnimationFrame(animationFrame)
    animationFrame = null
  }
}

const drawStaticBars = () => {
  if (!ctx || !canvas.value) return
  
  ctx.clearRect(0, 0, canvas.value.width, canvas.value.height)
  
  const barWidth = canvas.value.width / props.barCount
  const barSpacing = 2
  const actualBarWidth = barWidth - barSpacing
  
  for (let i = 0; i < props.barCount; i++) {
    const barHeight = 10 + Math.random() * 20 // Static random heights
    const x = i * barWidth
    const y = canvas.value.height - barHeight
    
    ctx.fillStyle = props.barColor
    ctx.fillRect(x, y, actualBarWidth, barHeight)
  }
}
</script>

<style scoped>
.audio-waveform {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  backdrop-filter: blur(10px);
}

canvas {
  transition: all 0.3s ease;
}

canvas.active {
  filter: drop-shadow(0 0 10px rgba(102, 126, 234, 0.3));
}
</style>