<template>
  <div class="loading-spinner" :class="[`size-${size}`, { overlay }]">
    <div class="spinner-container" :class="{ centered }">
      <!-- 主加载动画 -->
      <div class="spinner" :class="[variant, { 'with-logo': withLogo }]">
        <div v-if="withLogo" class="logo-container">
          <span class="logo-text">北</span>
        </div>
        <div v-else class="spinner-circle">
          <div class="spinner-path"></div>
        </div>
      </div>
      
      <!-- 加载文本 -->
      <div v-if="text || $slots.default" class="loading-text" :class="textClass">
        <slot>{{ text }}</slot>
      </div>
      
      <!-- 进度指示器 -->
      <div v-if="showProgress && progress !== undefined" class="progress-container">
        <div class="progress-bar">
          <div 
            class="progress-fill" 
            :style="{ width: `${Math.min(100, Math.max(0, progress))}%` }"
          ></div>
        </div>
        <div class="progress-text">{{ Math.round(progress) }}%</div>
      </div>
      
      <!-- 额外操作 -->
      <div v-if="$slots.actions" class="loading-actions">
        <slot name="actions"></slot>
      </div>
    </div>
    
    <!-- 遮罩层 -->
    <div v-if="overlay" class="loading-overlay" @click="handleOverlayClick"></div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  // 基础属性
  size?: 'small' | 'medium' | 'large' | 'xlarge'
  variant?: 'primary' | 'secondary' | 'success' | 'warning' | 'danger'
  text?: string
  textClass?: string
  
  // 布局属性
  overlay?: boolean
  centered?: boolean
  withLogo?: boolean
  
  // 进度属性
  showProgress?: boolean
  progress?: number
  
  // 交互属性
  dismissible?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  size: 'medium',
  variant: 'primary',
  text: '',
  textClass: '',
  overlay: false,
  centered: true,
  withLogo: false,
  showProgress: false,
  progress: 0,
  dismissible: false
})

const emit = defineEmits<{
  dismiss: []
}>()

const handleOverlayClick = () => {
  if (props.dismissible) {
    emit('dismiss')
  }
}
</script>

<style scoped>
.loading-spinner {
  position: relative;
}

.loading-spinner.overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
}

.spinner-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  position: relative;
  z-index: 10000;
}

.spinner-container.centered {
  text-align: center;
}

/* 加载动画尺寸 */
.loading-spinner.size-small .spinner {
  width: 24px;
  height: 24px;
}

.loading-spinner.size-medium .spinner {
  width: 40px;
  height: 40px;
}

.loading-spinner.size-large .spinner {
  width: 56px;
  height: 56px;
}

.loading-spinner.size-xlarge .spinner {
  width: 72px;
  height: 72px;
}

/* 基础旋转器样式 */
.spinner {
  position: relative;
  display: inline-block;
  border-radius: 50%;
}

.spinner-circle {
  width: 100%;
  height: 100%;
  position: relative;
  border-radius: 50%;
}

.spinner-path {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 3px solid transparent;
  border-top-color: currentColor;
  animation: spin 1s linear infinite;
}

/* 带Logo的旋转器 */
.spinner.with-logo {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  animation: pulse 2s ease-in-out infinite;
}

.logo-container {
  color: white;
  font-weight: bold;
}

.size-small .logo-container {
  font-size: 12px;
}

.size-medium .logo-container {
  font-size: 18px;
}

.size-large .logo-container {
  font-size: 24px;
}

.size-xlarge .logo-container {
  font-size: 30px;
}

/* 颜色变体 */
.spinner.primary {
  color: #409eff;
}

.spinner.secondary {
  color: #909399;
}

.spinner.success {
  color: #67c23a;
}

.spinner.warning {
  color: #e6a23c;
}

.spinner.danger {
  color: #f56c6c;
}

/* 加载文本样式 */
.loading-text {
  color: #606266;
  font-size: 14px;
  font-weight: 500;
  margin-top: 8px;
  max-width: 300px;
  line-height: 1.4;
}

.size-small .loading-text {
  font-size: 12px;
}

.size-large .loading-text {
  font-size: 16px;
}

.size-xlarge .loading-text {
  font-size: 18px;
}

/* 进度条样式 */
.progress-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  width: 200px;
  max-width: 100%;
}

.progress-bar {
  width: 100%;
  height: 4px;
  background-color: #e4e7ed;
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #409eff 0%, #67c23a 100%);
  border-radius: 2px;
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 12px;
  color: #909399;
  font-weight: 500;
}

/* 操作按钮区域 */
.loading-actions {
  margin-top: 16px;
}

/* 遮罩层 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  z-index: 9999;
}

/* 动画效果 */
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.05);
    opacity: 0.8;
  }
}

/* 淡入淡出动画 */
.loading-spinner {
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

/* 响应式调整 */
@media (max-width: 768px) {
  .progress-container {
    width: 150px;
  }
  
  .loading-text {
    font-size: 13px;
    max-width: 250px;
  }
  
  .loading-spinner.size-large .spinner {
    width: 48px;
    height: 48px;
  }
  
  .loading-spinner.size-xlarge .spinner {
    width: 60px;
    height: 60px;
  }
}

@media (max-width: 480px) {
  .progress-container {
    width: 120px;
  }
  
  .loading-text {
    font-size: 12px;
    max-width: 200px;
  }
  
  .spinner-container {
    gap: 8px;
  }
  
  .loading-actions {
    margin-top: 12px;
  }
}

/* 深色模式支持 */
@media (prefers-color-scheme: dark) {
  .loading-text {
    color: #a8abb2;
  }
  
  .progress-bar {
    background-color: #4c4d4f;
  }
  
  .progress-text {
    color: #a8abb2;
  }
  
  .loading-overlay {
    background-color: rgba(0, 0, 0, 0.7);
  }
}

/* 减少动画效果（无障碍） */
@media (prefers-reduced-motion: reduce) {
  .spinner-path {
    animation: none;
  }
  
  .spinner.with-logo {
    animation: none;
  }
  
  .loading-spinner {
    animation: none;
  }
  
  .progress-fill {
    transition: none;
  }
}
</style>