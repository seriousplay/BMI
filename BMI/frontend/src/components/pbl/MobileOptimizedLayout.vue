<template>
  <div class="mobile-optimized-layout" :class="{ 'is-mobile': isMobile }">
    <!-- 移动端顶部导航 -->
    <div class="mobile-header" v-if="isMobile">
      <div class="header-left">
        <el-button 
          type="text" 
          @click="toggleSidebar"
          class="menu-button"
        >
          <el-icon size="24"><Menu /></el-icon>
        </el-button>
        <h3 class="page-title">{{ currentPageTitle }}</h3>
      </div>
      <div class="header-right">
        <el-button 
          type="text" 
          @click="showNotifications"
          class="notification-button"
        >
          <el-badge :value="notificationCount" :max="99" :hidden="notificationCount === 0">
            <el-icon size="20"><Bell /></el-icon>
          </el-badge>
        </el-button>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-container">
      <!-- 侧边栏 -->
      <div 
        class="sidebar-container"
        :class="{ 
          'sidebar-open': sidebarOpen,
          'sidebar-mobile': isMobile 
        }"
      >
        <MobileSidebar 
          :navigation-items="navigationItems"
          @navigate="handleNavigation"
          @close="closeSidebar"
        />
      </div>

      <!-- 内容区域 -->
      <div class="content-container" @click="closeSidebarOnMobile">
        <div class="content-wrapper">
          <!-- 面包屑导航 (桌面端) -->
          <el-breadcrumb 
            v-if="!isMobile && breadcrumbs.length > 1"
            class="breadcrumb-nav"
            separator="/"
          >
            <el-breadcrumb-item 
              v-for="(item, index) in breadcrumbs"
              :key="index"
              :to="item.path"
            >
              {{ item.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>

          <!-- 页面内容插槽 -->
          <div class="page-content">
            <slot />
          </div>
        </div>
      </div>
    </div>

    <!-- 移动端底部导航 -->
    <div class="mobile-bottom-nav" v-if="isMobile">
      <div 
        v-for="item in bottomNavItems"
        :key="item.key"
        class="nav-item"
        :class="{ active: currentRoute === item.route }"
        @click="navigateTo(item.route)"
      >
        <el-icon :size="20">
          <component :is="item.icon" />
        </el-icon>
        <span class="nav-label">{{ item.label }}</span>
      </div>
    </div>

    <!-- 移动端遮罩层 -->
    <div 
      v-if="isMobile && sidebarOpen"
      class="mobile-overlay"
      @click="closeSidebar"
    ></div>

    <!-- 通知抽屉 -->
    <el-drawer
      v-model="notificationDrawerOpen"
      title="通知中心"
      direction="rtl"
      size="80%"
      :with-header="true"
    >
      <MobileNotifications 
        :notifications="notifications"
        @mark-read="markNotificationRead"
        @clear-all="clearAllNotifications"
      />
    </el-drawer>

    <!-- 快捷操作浮动按钮 (移动端) -->
    <div class="mobile-fab" v-if="isMobile && showFab">
      <el-button 
        type="primary"
        circle
        size="large"
        @click="showQuickActions"
        class="fab-button"
      >
        <el-icon size="24"><Plus /></el-icon>
      </el-button>
    </div>

    <!-- 快捷操作面板 -->
    <el-drawer
      v-model="quickActionsOpen"
      title="快捷操作"
      direction="btt"
      size="40%"
      :with-header="true"
    >
      <MobileQuickActions 
        :actions="quickActions"
        @action-clicked="handleQuickAction"
      />
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { 
  Menu, Bell, Plus, Home, Document, 
  TrendCharts, User, Setting 
} from '@element-plus/icons-vue'
import MobileSidebar from './mobile/MobileSidebar.vue'
import MobileNotifications from './mobile/MobileNotifications.vue'
import MobileQuickActions from './mobile/MobileQuickActions.vue'

// Props
const props = defineProps<{
  showFab?: boolean
}>()

// Router
const route = useRoute()
const router = useRouter()

// 响应式数据
const isMobile = ref(false)
const sidebarOpen = ref(false)
const notificationDrawerOpen = ref(false)
const quickActionsOpen = ref(false)
const notificationCount = ref(3)

// 导航相关数据
const navigationItems = ref([
  { key: 'dashboard', label: '仪表盘', icon: 'Home', route: '/dashboard' },
  { key: 'projects', label: '项目管理', icon: 'Document', route: '/projects' },
  { key: 'analytics', label: '学习分析', icon: 'TrendCharts', route: '/analytics' },
  { key: 'profile', label: '个人中心', icon: 'User', route: '/profile' },
  { key: 'settings', label: '设置', icon: 'Setting', route: '/settings' }
])

const bottomNavItems = ref([
  { key: 'home', label: '首页', icon: 'Home', route: '/dashboard' },
  { key: 'projects', label: '项目', icon: 'Document', route: '/projects' },
  { key: 'analytics', label: '分析', icon: 'TrendCharts', route: '/analytics' },
  { key: 'profile', label: '我的', icon: 'User', route: '/profile' }
])

const quickActions = ref([
  { key: 'new-project', label: '新建项目', icon: 'Plus', color: '#409eff' },
  { key: 'add-resource', label: '添加资源', icon: 'CollectionTag', color: '#67c23a' },
  { key: 'quick-note', label: '快速记录', icon: 'Edit', color: '#e6a23c' },
  { key: 'ai-assistant', label: 'AI助手', icon: 'Cpu', color: '#f56c6c' }
])

const notifications = ref([
  {
    id: '1',
    title: '项目进度更新',
    message: '您的数学建模项目已完成80%',
    time: '5分钟前',
    read: false,
    type: 'progress'
  },
  {
    id: '2',
    title: 'AI推荐',
    message: '发现适合您的新学习资源',
    time: '1小时前',
    read: false,
    type: 'recommendation'
  },
  {
    id: '3',
    title: '团队消息',
    message: '张同学在项目中提到了您',
    time: '2小时前',
    read: true,
    type: 'mention'
  }
])

// 计算属性
const currentRoute = computed(() => route.path)

const currentPageTitle = computed(() => {
  const item = navigationItems.value.find(nav => nav.route === currentRoute.value)
  return item?.label || '北冥智学'
})

const breadcrumbs = computed(() => {
  // 根据当前路由生成面包屑
  const pathSegments = route.path.split('/').filter(Boolean)
  return pathSegments.map((segment, index) => ({
    title: segment,
    path: '/' + pathSegments.slice(0, index + 1).join('/')
  }))
})

// 方法
const checkMobile = () => {
  isMobile.value = window.innerWidth <= 768
}

const toggleSidebar = () => {
  sidebarOpen.value = !sidebarOpen.value
}

const closeSidebar = () => {
  sidebarOpen.value = false
}

const closeSidebarOnMobile = () => {
  if (isMobile.value && sidebarOpen.value) {
    closeSidebar()
  }
}

const showNotifications = () => {
  notificationDrawerOpen.value = true
}

const showQuickActions = () => {
  quickActionsOpen.value = true
}

const handleNavigation = (route: string) => {
  router.push(route)
  closeSidebar()
}

const navigateTo = (route: string) => {
  router.push(route)
}

const handleQuickAction = (actionKey: string) => {
  console.log('快捷操作:', actionKey)
  quickActionsOpen.value = false
  
  // 根据操作类型执行相应逻辑
  switch (actionKey) {
    case 'new-project':
      router.push('/projects/new')
      break
    case 'add-resource':
      // 显示添加资源对话框
      break
    case 'quick-note':
      // 显示快速记录面板
      break
    case 'ai-assistant':
      // 打开AI助手
      break
  }
}

const markNotificationRead = (notificationId: string) => {
  const notification = notifications.value.find(n => n.id === notificationId)
  if (notification) {
    notification.read = true
    updateNotificationCount()
  }
}

const clearAllNotifications = () => {
  notifications.value.forEach(n => n.read = true)
  updateNotificationCount()
}

const updateNotificationCount = () => {
  notificationCount.value = notifications.value.filter(n => !n.read).length
}

// 生命周期
onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
.mobile-optimized-layout {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f8f9fa;
}

/* 移动端头部 */
.mobile-header {
  display: none;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  z-index: 1000;
  padding: 0 16px;
  align-items: center;
  justify-content: space-between;
}

.is-mobile .mobile-header {
  display: flex;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.menu-button {
  padding: 8px;
}

.page-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.header-right {
  display: flex;
  align-items: center;
}

.notification-button {
  padding: 8px;
}

/* 主容器 */
.main-container {
  flex: 1;
  display: flex;
  position: relative;
  margin-top: 0;
}

.is-mobile .main-container {
  margin-top: 56px;
}

/* 侧边栏 */
.sidebar-container {
  width: 260px;
  background: white;
  border-right: 1px solid #e4e7ed;
  transition: transform 0.3s ease;
}

.sidebar-mobile {
  position: fixed;
  top: 56px;
  left: 0;
  bottom: 60px;
  width: 280px;
  z-index: 1001;
  transform: translateX(-100%);
}

.sidebar-open.sidebar-mobile {
  transform: translateX(0);
}

/* 内容区域 */
.content-container {
  flex: 1;
  overflow-y: auto;
  position: relative;
}

.content-wrapper {
  padding: 24px;
  min-height: calc(100vh - 120px);
}

.is-mobile .content-wrapper {
  padding: 16px;
  padding-bottom: 80px;
  min-height: calc(100vh - 136px);
}

.breadcrumb-nav {
  margin-bottom: 24px;
}

.page-content {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  min-height: 400px;
}

/* 底部导航 */
.mobile-bottom-nav {
  display: none;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: white;
  border-top: 1px solid #e4e7ed;
  z-index: 1000;
  padding: 0 8px;
  align-items: center;
  justify-content: space-around;
}

.is-mobile .mobile-bottom-nav {
  display: flex;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 8px 12px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 60px;
}

.nav-item:hover {
  background: #f0f9ff;
}

.nav-item.active {
  color: #409eff;
  background: #f0f9ff;
}

.nav-label {
  font-size: 12px;
  margin-top: 4px;
  line-height: 1;
}

/* 遮罩层 */
.mobile-overlay {
  position: fixed;
  top: 56px;
  left: 0;
  right: 0;
  bottom: 60px;
  background: rgba(0, 0, 0, 0.5);
  z-index: 1000;
}

/* 浮动操作按钮 */
.mobile-fab {
  position: fixed;
  bottom: 80px;
  right: 20px;
  z-index: 999;
}

.fab-button {
  width: 56px;
  height: 56px;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

.fab-button:hover {
  box-shadow: 0 6px 16px rgba(64, 158, 255, 0.4);
  transform: translateY(-2px);
}

/* 桌面端样式调整 */
@media (min-width: 769px) {
  .mobile-header,
  .mobile-bottom-nav,
  .mobile-fab,
  .mobile-overlay {
    display: none !important;
  }
  
  .sidebar-container {
    position: static;
    transform: none !important;
  }
  
  .content-wrapper {
    padding: 32px;
  }
}

/* 超小屏幕适配 */
@media (max-width: 480px) {
  .content-wrapper {
    padding: 12px;
  }
  
  .page-title {
    font-size: 16px;
  }
  
  .sidebar-mobile {
    width: 100%;
    right: 0;
  }
  
  .nav-item {
    padding: 6px 8px;
    min-width: 50px;
  }
  
  .nav-label {
    font-size: 11px;
  }
}

/* 暗色模式适配 */
@media (prefers-color-scheme: dark) {
  .mobile-optimized-layout {
    background: #1a1a1a;
  }
  
  .mobile-header,
  .sidebar-container,
  .mobile-bottom-nav {
    background: #2d2d2d;
    border-color: #404040;
  }
  
  .page-content {
    background: #2d2d2d;
  }
  
  .page-title {
    color: #ffffff;
  }
}
</style>