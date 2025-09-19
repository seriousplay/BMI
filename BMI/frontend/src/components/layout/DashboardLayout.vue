<template>
  <div class="dashboard-layout">
    <!-- Sidebar -->
    <aside 
      class="sidebar glass"
      :class="{ 'collapsed': sidebarCollapsed }"
    >
      <div class="sidebar-header">
        <div class="logo" @click="toggleSidebar">
          <span class="logo-text" v-if="!sidebarCollapsed">北冥智学</span>
          <span class="logo-mini" v-else>北</span>
        </div>
      </div>
      
      <nav class="sidebar-nav">
        <template v-for="item in navigationItems" :key="item.path">
          <router-link 
            :to="item.path"
            class="nav-item"
            :class="{ 'active': $route.path === item.path }"
          >
            <el-icon class="nav-icon">
              <component :is="item.icon" />
            </el-icon>
            <span class="nav-text" v-if="!sidebarCollapsed">{{ item.title }}</span>
          </router-link>
        </template>
      </nav>
    </aside>
    
    <!-- Main content -->
    <div class="main-layout">
      <!-- Top header -->
      <header class="dashboard-header glass-white">
        <div class="header-left">
          <el-button 
            type="text" 
            @click="toggleSidebar"
            class="sidebar-toggle"
          >
            <el-icon>
              <Menu />
            </el-icon>
          </el-button>
          
          <div class="page-navigation">
            <!-- 面包屑导航 -->
            <el-breadcrumb 
              v-if="breadcrumbItems.length > 1"
              separator=">"
              class="breadcrumb-nav"
            >
              <el-breadcrumb-item 
                v-for="(item, index) in breadcrumbItems" 
                :key="item.path"
              >
                <router-link 
                  v-if="index < breadcrumbItems.length - 1"
                  :to="item.path"
                  class="breadcrumb-link"
                >
                  {{ item.title }}
                </router-link>
                <span v-else class="breadcrumb-current">{{ item.title }}</span>
              </el-breadcrumb-item>
            </el-breadcrumb>
            
            <h1 class="page-title">{{ pageTitle }}</h1>
          </div>
        </div>
        
        <div class="header-right">
          <!-- Search -->
          <div class="search-box">
            <el-input
              v-model="searchQuery"
              placeholder="搜索..."
              :prefix-icon="Search"
              clearable
              @keyup.enter="handleSearch"
            />
          </div>
          
          <!-- Notifications -->
          <el-button type="text" class="notification-btn" @click="showNotifications">
            <el-badge :value="unreadCount" :hidden="unreadCount === 0">
              <el-icon>
                <Bell />
              </el-icon>
            </el-badge>
          </el-button>
          
          <!-- User menu -->
          <el-dropdown @command="handleUserMenuCommand">
            <div class="user-menu">
              <AvatarComponent 
                :src="userStore.user?.profile?.avatar_url || ''"
                :name="userStore.userName"
                :alt="userStore.userName"
                size="40px"
                show-initials
              />
              <div class="user-info" v-if="!sidebarCollapsed">
                <span class="user-name">{{ userStore.userName }}</span>
                <span class="user-role">{{ userStore.userRole }}</span>
              </div>
            </div>
            
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人资料
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  设置
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      
      <!-- Page content -->
      <main class="dashboard-content">
        <router-view v-slot="{ Component, route }">
          <transition name="slide" mode="out-in">
            <component :is="Component" :key="route.path" />
          </transition>
        </router-view>
      </main>
    </div>
    
    <!-- Notification drawer -->
    <NotificationDrawer 
      v-model="notificationDrawerVisible"
      @update:unread-count="updateUnreadCount"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { 
  Menu, 
  Search, 
  Bell, 
  User, 
  Setting, 
  SwitchButton,
  House,
  Reading,
  ChatDotRound,
  TrendCharts,
  Trophy,
  Document,
  UserFilled,
  School,
  DataAnalysis,
  Histogram,
  Message,
  Calendar
} from '@element-plus/icons-vue'
import NotificationDrawer from '@/components/common/NotificationDrawer.vue'
import AvatarComponent from '@/components/common/AvatarComponent.vue'

const route = useRoute()
const userStore = useAuthStore()

// State
const sidebarCollapsed = ref(false)
const searchQuery = ref('')
const notificationDrawerVisible = ref(false)
const unreadCount = ref(0)

// Navigation items based on user role
const navigationItems = computed(() => {
  const role = userStore.userRole
  
  const navItems = {
    student: [
      { path: '/student', title: '首页', icon: House },
      { path: '/student/courses', title: '我的课程', icon: Reading },
      { path: '/student/ai-tutor', title: 'AI导师', icon: ChatDotRound },
      { path: '/student/progress', title: '学习进度', icon: TrendCharts },
      { path: '/student/assignments', title: '作业', icon: Document },
      { path: '/student/achievements', title: '成就', icon: Trophy }
    ],
    teacher: [
      { path: '/teacher', title: '工作台', icon: House },
      { path: '/teacher/monitoring', title: '成长陪伴', icon: DataAnalysis },
      { path: '/teacher/teaching-studio', title: '教学工作室', icon: Reading },
      { path: '/teacher/collaboration', title: '项目制学习', icon: UserFilled },
      { path: '/teacher/insights', title: '数据洞察', icon: TrendCharts }
    ],
    parent: [
      { path: '/parent', title: '首页', icon: House },
      { path: '/parent/children', title: '我的孩子', icon: UserFilled },
      { path: '/parent/reports', title: '学习报告', icon: Histogram },
      { path: '/parent/communication', title: '消息', icon: Message },
      { path: '/parent/calendar', title: '日历', icon: Calendar }
    ],
    admin: [
      { path: '/admin', title: '管理中心', icon: House },
      { path: '/admin/system-config', title: '系统配置', icon: Setting },
      { path: '/admin/ai-config', title: 'AI配置', icon: ChatDotRound },
      { path: '/admin/prompt-management', title: 'Prompt管理', icon: Document },
      { path: '/admin/user-management', title: '用户管理', icon: UserFilled },
      { path: '/admin/service-monitor', title: '服务监控', icon: DataAnalysis },
      { path: '/admin/log-management', title: '日志管理', icon: Document },
      { path: '/admin/content-management', title: '内容管理', icon: Reading },
      { path: '/admin/security-management', title: '安全管理', icon: Setting }
    ],
    super_admin: [
      { path: '/admin', title: '管理中心', icon: House },
      { path: '/admin/system-config', title: '系统配置', icon: Setting },
      { path: '/admin/ai-config', title: 'AI配置', icon: ChatDotRound },
      { path: '/admin/prompt-management', title: 'Prompt管理', icon: Document },
      { path: '/admin/user-management', title: '用户管理', icon: UserFilled },
      { path: '/admin/service-monitor', title: '服务监控', icon: DataAnalysis },
      { path: '/admin/log-management', title: '日志管理', icon: Document },
      { path: '/admin/content-management', title: '内容管理', icon: Reading },
      { path: '/admin/security-management', title: '安全管理', icon: Setting }
    ]
  }
  
  return navItems[role as keyof typeof navItems] || []
})

// Page title based on current route
const pageTitle = computed(() => {
  const currentItem = navigationItems.value.find(item => item.path === route.path)
  return currentItem?.title || route.meta?.title || '首页'
})

// 面包屑导航
const breadcrumbItems = computed(() => {
  const pathSegments = route.path.split('/').filter(segment => segment !== '')
  const items = []
  let currentPath = ''
  
  // 添加根路径
  if (pathSegments.length > 0) {
    const rootPath = `/${pathSegments[0]}`
    const rootItem = navigationItems.value.find(item => item.path === rootPath)
    if (rootItem) {
      items.push({
        title: rootItem.title,
        path: rootPath,
        isRoot: true
      })
    }
  }
  
  // 添加当前页面
  if (route.path !== `/${pathSegments[0]}`) {
    const currentItem = navigationItems.value.find(item => item.path === route.path)
    if (currentItem) {
      items.push({
        title: currentItem.title,
        path: route.path,
        isRoot: false
      })
    }
  }
  
  return items
})

// Methods
const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    // TODO: Implement search functionality
    console.log('Searching for:', searchQuery.value)
  }
}

const showNotifications = () => {
  notificationDrawerVisible.value = true
}

const updateUnreadCount = (count: number) => {
  unreadCount.value = count
}

const handleUserMenuCommand = async (command: string) => {
  switch (command) {
    case 'profile':
      // TODO: Navigate to profile page
      break
    case 'settings':
      // TODO: Navigate to settings page
      break
    case 'logout':
      await userStore.logout()
      break
  }
}

onMounted(() => {
  // Load initial notification count
  updateUnreadCount(3) // Mock data
})
</script>

<style scoped>
.dashboard-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  width: 280px;
  padding: 1.5rem 1rem;
  transition: all 0.3s ease;
  border-right: 1px solid rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.sidebar.collapsed {
  width: 80px;
}

.sidebar-header {
  margin-bottom: 2rem;
}

.logo {
  cursor: pointer;
  text-align: center;
  padding: 1rem;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.logo:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
}

.logo-text {
  font-size: 1.5rem;
  font-weight: bold;
  color: white;
}

.logo-mini {
  font-size: 1.8rem;
  font-weight: bold;
  color: white;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 12px;
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  transition: all 0.3s ease;
  position: relative;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
  transform: translateX(4px);
}

.nav-item.active {
  background: linear-gradient(135deg, var(--bmi-cyan), var(--bmi-light));
  color: white;
  box-shadow: 0 4px 20px rgba(79, 172, 254, 0.3);
}

.nav-icon {
  font-size: 1.2rem;
  min-width: 24px;
}

.nav-text {
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
}

.main-layout {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.dashboard-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 2rem;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.sidebar-toggle {
  font-size: 1.2rem;
  padding: 0.5rem;
}

.page-navigation {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.breadcrumb-nav {
  font-size: 0.875rem;
  margin: 0;
}

.breadcrumb-link {
  color: #666;
  text-decoration: none;
  transition: color 0.3s ease;
}

.breadcrumb-link:hover {
  color: var(--el-color-primary);
}

.breadcrumb-current {
  color: #333;
  font-weight: 500;
}

.page-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.search-box {
  width: 300px;
}

.notification-btn {
  padding: 0.5rem;
  font-size: 1.2rem;
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-menu:hover {
  background: rgba(0, 0, 0, 0.05);
}


.user-info {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.user-name {
  font-weight: 600;
  color: #333;
  font-size: 0.9rem;
}

.user-role {
  font-size: 0.75rem;
  color: #666;
  text-transform: capitalize;
}

.dashboard-content {
  flex: 1;
  overflow-y: auto;
  background: rgba(255, 255, 255, 0.02);
}

/* Responsive design */
@media (max-width: 1024px) {
  .search-box {
    width: 200px;
  }
}

@media (max-width: 768px) {
  .sidebar {
    position: absolute;
    z-index: 100;
    height: 100%;
    left: 0;
    transform: translateX(-100%);
  }
  
  .sidebar:not(.collapsed) {
    transform: translateX(0);
  }
  
  .main-layout {
    width: 100%;
  }
  
  .search-box {
    display: none;
  }
  
  .user-info {
    display: none;
  }
}
</style>