<template>
  <div id="app">
    <router-view v-slot="{ Component, route }">
      <PageTransition
        :type="getTransitionType(route)"
        :direction="getTransitionDirection(route)"
        :disabled="prefersReducedMotion"
      >
        <component :is="Component" :key="route.path" />
      </PageTransition>
    </router-view>
    
    <!-- Global notifications -->
    <NotificationCenter />
    
    <!-- Global loading overlay -->
    <LoadingSpinner
      v-if="isGlobalLoading" 
      overlay
      size="large"
      text="加载中..."
    />
  </div>
</template>

<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useResponsive } from '@/composables/useResponsive'
import { useGlobalLoading } from '@/composables/useLoading'
import NotificationCenter from '@/components/common/NotificationCenter.vue'
import PageTransition from '@/components/transitions/PageTransition.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const route = useRoute()
const authStore = useAuthStore()
const { isMobile } = useResponsive()
const { isGlobalLoading } = useGlobalLoading()

// 检测用户是否偏好减少动画
const prefersReducedMotion = computed(() => {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
})

// 根据路由确定过渡类型
const getTransitionType = (currentRoute: any) => {
  // 从路由 meta 中获取过渡类型
  if (currentRoute.meta?.transition) {
    return currentRoute.meta.transition
  }
  
  // 根据路由路径智能选择过渡类型
  const path = currentRoute.path
  
  // 认证相关页面使用淡入淡出
  if (path.startsWith('/auth')) {
    return 'fade'
  }
  
  // 移动端使用滑动效果
  if (isMobile.value) {
    return 'slide-left'
  }
  
  // 桌面端默认使用淡入淡出
  return 'fade'
}

// 根据路由层级确定过渡方向
const getTransitionDirection = (currentRoute: any) => {
  const routeDepth = currentRoute.path.split('/').filter(Boolean).length
  const previousDepth = route.path.split('/').filter(Boolean).length
  
  // 更深层级使用 forward，返回上级使用 backward
  return routeDepth > previousDepth ? 'forward' : 'backward'
}

onMounted(async () => {
  // Initialize authentication state
  await authStore.initializeAuth()
})
</script>

<style scoped>
#app {
  min-height: 100vh;
  position: relative;
  overflow-x: hidden;
}

/* 全局加载遮罩样式优化 */
#app :deep(.loading-spinner.overlay) {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(8px);
}

/* 深色模式支持 */
@media (prefers-color-scheme: dark) {
  #app :deep(.loading-spinner.overlay) {
    background: rgba(0, 0, 0, 0.85);
  }
}

/* 确保页面过渡期间不出现水平滚动条 */
@media (max-width: 768px) {
  #app {
    overflow-x: hidden;
  }
}
</style>