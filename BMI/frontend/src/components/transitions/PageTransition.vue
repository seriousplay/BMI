<template>
  <transition
    :name="transitionName"
    :mode="mode"
    :duration="duration"
    :css="true"
    @before-enter="handleBeforeEnter"
    @enter="handleEnter"
    @after-enter="handleAfterEnter"
    @before-leave="handleBeforeLeave"
    @leave="handleLeave"
    @after-leave="handleAfterLeave"
  >
    <slot />
  </transition>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useResponsive } from '@/composables/useResponsive'

export type TransitionType = 
  | 'slide-left' 
  | 'slide-right' 
  | 'slide-up' 
  | 'slide-down'
  | 'fade' 
  | 'zoom' 
  | 'flip'
  | 'bounce'
  | 'elastic'
  | 'auto'

interface Props {
  type?: TransitionType
  duration?: number | { enter: number; leave: number }
  mode?: 'in-out' | 'out-in'
  disabled?: boolean
  direction?: 'forward' | 'backward' | 'auto'
}

const props = withDefaults(defineProps<Props>(), {
  type: 'auto',
  duration: 300,
  mode: 'out-in',
  disabled: false,
  direction: 'auto'
})

const emit = defineEmits<{
  beforeEnter: [el: Element]
  enter: [el: Element]
  afterEnter: [el: Element]
  beforeLeave: [el: Element]
  leave: [el: Element]
  afterLeave: [el: Element]
}>()

const { isMobile, isTablet } = useResponsive()

// 过渡状态
const isTransitioning = ref(false)

// 根据设备和props计算过渡名称
const transitionName = computed(() => {
  if (props.disabled) return ''
  
  if (props.type === 'auto') {
    // 根据设备自动选择过渡效果
    if (isMobile.value) {
      return props.direction === 'backward' ? 'slide-right' : 'slide-left'
    } else if (isTablet.value) {
      return 'slide-up'
    } else {
      return 'fade'
    }
  }
  
  return props.type
})

// 过渡钩子函数
const handleBeforeEnter = (el: Element) => {
  isTransitioning.value = true
  emit('beforeEnter', el)
}

const handleEnter = (el: Element) => {
  emit('enter', el)
}

const handleAfterEnter = (el: Element) => {
  isTransitioning.value = false
  emit('afterEnter', el)
}

const handleBeforeLeave = (el: Element) => {
  isTransitioning.value = true
  emit('beforeLeave', el)
}

const handleLeave = (el: Element) => {
  emit('leave', el)
}

const handleAfterLeave = (el: Element) => {
  emit('afterLeave', el)
}
</script>

<style scoped>
/* 通用过渡设置 */
.fade-enter-active,
.fade-leave-active,
.slide-left-enter-active,
.slide-left-leave-active,
.slide-right-enter-active,
.slide-right-leave-active,
.slide-up-enter-active,
.slide-up-leave-active,
.slide-down-enter-active,
.slide-down-leave-active,
.zoom-enter-active,
.zoom-leave-active,
.flip-enter-active,
.flip-leave-active,
.bounce-enter-active,
.bounce-leave-active,
.elastic-enter-active,
.elastic-leave-active {
  transition-property: transform, opacity;
  transition-timing-function: cubic-bezier(0.25, 0.8, 0.25, 1);
  will-change: transform, opacity;
}

/* 淡入淡出 */
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 左滑 */
.slide-left-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.slide-left-leave-to {
  transform: translateX(-100%);
  opacity: 0;
}

/* 右滑 */
.slide-right-enter-from {
  transform: translateX(-100%);
  opacity: 0;
}

.slide-right-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

/* 上滑 */
.slide-up-enter-from {
  transform: translateY(100%);
  opacity: 0;
}

.slide-up-leave-to {
  transform: translateY(-100%);
  opacity: 0;
}

/* 下滑 */
.slide-down-enter-from {
  transform: translateY(-100%);
  opacity: 0;
}

.slide-down-leave-to {
  transform: translateY(100%);
  opacity: 0;
}

/* 缩放 */
.zoom-enter-from {
  transform: scale(0.9);
  opacity: 0;
}

.zoom-leave-to {
  transform: scale(1.1);
  opacity: 0;
}

/* 翻转 */
.flip-enter-from {
  transform: rotateY(-90deg);
  opacity: 0;
}

.flip-leave-to {
  transform: rotateY(90deg);
  opacity: 0;
}

/* 弹跳 */
.bounce-enter-active {
  transition-timing-function: cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.bounce-leave-active {
  transition-timing-function: cubic-bezier(0.55, 0.055, 0.675, 0.19);
}

.bounce-enter-from {
  transform: scale(0.3);
  opacity: 0;
}

.bounce-leave-to {
  transform: scale(0.3);
  opacity: 0;
}

/* 弹性 */
.elastic-enter-active {
  transition-timing-function: cubic-bezier(0.68, -0.55, 0.265, 1.55);
  transition-duration: 0.5s;
}

.elastic-leave-active {
  transition-timing-function: cubic-bezier(0.25, 0.46, 0.45, 0.94);
  transition-duration: 0.3s;
}

.elastic-enter-from {
  transform: scale(0) rotate(-360deg);
  opacity: 0;
}

.elastic-leave-to {
  transform: scale(0) rotate(360deg);
  opacity: 0;
}

/* 响应式优化 */
@media (max-width: 768px) {
  /* 移动端减少复杂动画 */
  .flip-enter-active,
  .flip-leave-active,
  .elastic-enter-active,
  .elastic-leave-active {
    transition-duration: 0.2s;
    transition-timing-function: ease-out;
  }
  
  .flip-enter-from {
    transform: scale(0.95);
    opacity: 0;
  }
  
  .flip-leave-to {
    transform: scale(1.05);
    opacity: 0;
  }
  
  .elastic-enter-from {
    transform: scale(0.9);
    opacity: 0;
  }
  
  .elastic-leave-to {
    transform: scale(1.1);
    opacity: 0;
  }
}

/* 减少动画效果偏好设置 */
@media (prefers-reduced-motion: reduce) {
  .fade-enter-active,
  .fade-leave-active,
  .slide-left-enter-active,
  .slide-left-leave-active,
  .slide-right-enter-active,
  .slide-right-leave-active,
  .slide-up-enter-active,
  .slide-up-leave-active,
  .slide-down-enter-active,
  .slide-down-leave-active,
  .zoom-enter-active,
  .zoom-leave-active,
  .flip-enter-active,
  .flip-leave-active,
  .bounce-enter-active,
  .bounce-leave-active,
  .elastic-enter-active,
  .elastic-leave-active {
    transition-duration: 0.1s;
    transition-timing-function: ease;
  }
  
  .slide-left-enter-from,
  .slide-left-leave-to,
  .slide-right-enter-from,
  .slide-right-leave-to,
  .slide-up-enter-from,
  .slide-up-leave-to,
  .slide-down-enter-from,
  .slide-down-leave-to {
    transform: none;
  }
  
  .zoom-enter-from,
  .zoom-leave-to,
  .flip-enter-from,
  .flip-leave-to,
  .bounce-enter-from,
  .bounce-leave-to,
  .elastic-enter-from,
  .elastic-leave-to {
    transform: none;
  }
}

/* 性能优化 */
.fade-enter-active,
.fade-leave-active,
.slide-left-enter-active,
.slide-left-leave-active,
.slide-right-enter-active,
.slide-right-leave-active,
.slide-up-enter-active,
.slide-up-leave-active,
.slide-down-enter-active,
.slide-down-leave-active,
.zoom-enter-active,
.zoom-leave-active,
.flip-enter-active,
.flip-leave-active,
.bounce-enter-active,
.bounce-leave-active,
.elastic-enter-active,
.elastic-leave-active {
  backface-visibility: hidden;
  perspective: 1000px;
  transform-style: preserve-3d;
}

/* 确保过渡期间不出现滚动条 */
.fade-enter-active,
.fade-leave-active,
.slide-left-enter-active,
.slide-left-leave-active,
.slide-right-enter-active,
.slide-right-leave-active,
.slide-up-enter-active,
.slide-up-leave-active,
.slide-down-enter-active,
.slide-down-leave-active,
.zoom-enter-active,
.zoom-leave-active,
.flip-enter-active,
.flip-leave-active,
.bounce-enter-active,
.bounce-leave-active,
.elastic-enter-active,
.elastic-leave-active {
  overflow: hidden;
}
</style>