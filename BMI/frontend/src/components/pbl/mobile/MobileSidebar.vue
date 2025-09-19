<template>
  <div class="mobile-sidebar">
    <div class="sidebar-header">
      <div class="user-info">
        <el-avatar :size="48" :src="userInfo.avatar">
          <el-icon><User /></el-icon>
        </el-avatar>
        <div class="user-details">
          <h4>{{ userInfo.name || '未登录' }}</h4>
          <p>{{ userInfo.role || '访客' }}</p>
        </div>
      </div>
      <el-button 
        type="text" 
        @click="$emit('close')"
        class="close-button"
      >
        <el-icon size="20"><Close /></el-icon>
      </el-button>
    </div>

    <div class="sidebar-content">
      <nav class="navigation-menu">
        <div 
          v-for="item in navigationItems"
          :key="item.key"
          class="nav-item"
          :class="{ 
            active: isActiveRoute(item.route),
            'has-children': item.children && item.children.length > 0
          }"
          @click="handleNavigation(item)"
        >
          <div class="nav-item-content">
            <div class="nav-item-main">
              <el-icon class="nav-icon">
                <component :is="item.icon" />
              </el-icon>
              <span class="nav-label">{{ item.label }}</span>
              <el-icon 
                v-if="item.children && item.children.length > 0"
                class="expand-icon"
                :class="{ expanded: expandedItems.includes(item.key) }"
              >
                <ArrowRight />
              </el-icon>
            </div>
            
            <!-- 子菜单 -->
            <div 
              v-if="item.children && expandedItems.includes(item.key)"
              class="nav-children"
            >
              <div 
                v-for="child in item.children"
                :key="child.key"
                class="nav-child-item"
                :class="{ active: isActiveRoute(child.route) }"
                @click.stop="navigateToChild(child)"
              >
                <el-icon class="child-icon">
                  <component :is="child.icon || 'Document'" />
                </el-icon>
                <span>{{ child.label }}</span>
              </div>
            </div>
          </div>
        </div>
      </nav>

      <!-- 快捷功能区 -->
      <div class="quick-actions">
        <h5>快捷功能</h5>
        <div class="action-grid">
          <div 
            v-for="action in quickActions"
            :key="action.key"
            class="action-item"
            @click="handleQuickAction(action.key)"
          >
            <el-icon :style="{ color: action.color }">
              <component :is="action.icon" />
            </el-icon>
            <span>{{ action.label }}</span>
          </div>
        </div>
      </div>

      <!-- 学习状态 -->
      <div class="learning-status">
        <h5>学习状态</h5>
        <div class="status-card">
          <div class="status-item">
            <span class="status-label">今日学习</span>
            <span class="status-value">{{ learningStatus.todayTime }}分钟</span>
          </div>
          <div class="status-item">
            <span class="status-label">本周目标</span>
            <div class="progress-wrapper">
              <el-progress 
                :percentage="learningStatus.weekProgress" 
                :show-text="false"
                :stroke-width="4"
              />
              <span class="progress-text">{{ learningStatus.weekProgress }}%</span>
            </div>
          </div>
          <div class="status-item">
            <span class="status-label">连续天数</span>
            <span class="status-value streak">{{ learningStatus.streak }}天</span>
          </div>
        </div>
      </div>
    </div>

    <div class="sidebar-footer">
      <el-button 
        type="text" 
        @click="handleLogout"
        class="logout-button"
      >
        <el-icon><SwitchButton /></el-icon>
        退出登录
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { 
  User, Close, ArrowRight, Document, Plus, 
  TrendCharts, Setting, CollectionTag, Edit, 
  Cpu, SwitchButton, Home
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  navigationItems: any[]
}>()

// Emits
const emit = defineEmits<{
  navigate: [route: string]
  close: []
}>()

// Router
const route = useRoute()

// 响应式数据
const expandedItems = ref<string[]>([])
const userInfo = ref({
  name: '张同学',
  role: '初中生',
  avatar: '/images/avatars/student.jpg'
})

const learningStatus = ref({
  todayTime: 45,
  weekProgress: 68,
  streak: 7
})

const quickActions = ref([
  { key: 'new-project', label: '新建项目', icon: 'Plus', color: '#409eff' },
  { key: 'ai-chat', label: 'AI助手', icon: 'Cpu', color: '#f56c6c' },
  { key: 'quick-note', label: '快速记录', icon: 'Edit', color: '#e6a23c' },
  { key: 'resource-search', label: '资源搜索', icon: 'CollectionTag', color: '#67c23a' }
])

// 计算属性
const isActiveRoute = (routePath: string): boolean => {
  return route.path === routePath || route.path.startsWith(routePath + '/')
}

// 方法
const handleNavigation = (item: any) => {
  if (item.children && item.children.length > 0) {
    toggleExpand(item.key)
  } else {
    emit('navigate', item.route)
  }
}

const navigateToChild = (child: any) => {
  emit('navigate', child.route)
}

const toggleExpand = (itemKey: string) => {
  const index = expandedItems.value.indexOf(itemKey)
  if (index > -1) {
    expandedItems.value.splice(index, 1)
  } else {
    expandedItems.value.push(itemKey)
  }
}

const handleQuickAction = (actionKey: string) => {
  console.log('Quick action:', actionKey)
  
  switch (actionKey) {
    case 'new-project':
      emit('navigate', '/projects/new')
      break
    case 'ai-chat':
      emit('navigate', '/ai-assistant')
      break
    case 'quick-note':
      // 显示快速记录对话框
      ElMessage.info('快速记录功能开发中...')
      break
    case 'resource-search':
      emit('navigate', '/resources')
      break
  }
  
  emit('close')
}

const handleLogout = () => {
  ElMessage.success('已退出登录')
  emit('navigate', '/login')
  emit('close')
}
</script>

<style scoped>
.mobile-sidebar {
  height: 100%;
  background: white;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 侧边栏头部 */
.sidebar-header {
  padding: 20px 16px 16px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.user-details h4 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.user-details p {
  margin: 4px 0 0 0;
  font-size: 12px;
  color: #666;
}

.close-button {
  padding: 8px;
  color: #666;
}

/* 侧边栏内容 */
.sidebar-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px 0;
}

/* 导航菜单 */
.navigation-menu {
  margin-bottom: 24px;
}

.nav-item {
  margin: 0 12px 4px;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.nav-item:hover {
  background: #f8f9fa;
}

.nav-item.active {
  background: #f0f9ff;
}

.nav-item.active .nav-label {
  color: #409eff;
  font-weight: 600;
}

.nav-item-content {
  width: 100%;
}

.nav-item-main {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.nav-icon {
  font-size: 18px;
  color: #666;
  margin-right: 12px;
  min-width: 18px;
}

.nav-item.active .nav-icon {
  color: #409eff;
}

.nav-label {
  flex: 1;
  font-size: 14px;
  color: #1a1a1a;
}

.expand-icon {
  font-size: 14px;
  color: #999;
  transition: transform 0.3s ease;
}

.expand-icon.expanded {
  transform: rotate(90deg);
}

/* 子菜单 */
.nav-children {
  background: #fafafa;
  padding: 4px 0;
}

.nav-child-item {
  display: flex;
  align-items: center;
  padding: 8px 16px 8px 48px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 13px;
  color: #666;
}

.nav-child-item:hover {
  background: #f0f0f0;
  color: #1a1a1a;
}

.nav-child-item.active {
  background: #e6f7ff;
  color: #409eff;
  font-weight: 500;
}

.child-icon {
  font-size: 14px;
  margin-right: 8px;
  min-width: 14px;
}

/* 快捷功能区 */
.quick-actions {
  margin: 0 16px 24px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.quick-actions h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.action-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 8px;
  background: white;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: center;
}

.action-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.action-item .el-icon {
  font-size: 20px;
  margin-bottom: 4px;
}

.action-item span {
  font-size: 11px;
  color: #666;
}

/* 学习状态 */
.learning-status {
  margin: 0 16px;
  padding: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
}

.learning-status h5 {
  margin: 0 0 16px 0;
  font-size: 14px;
  font-weight: 600;
  color: white;
}

.status-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-label {
  font-size: 13px;
  opacity: 0.9;
}

.status-value {
  font-size: 14px;
  font-weight: 600;
}

.status-value.streak {
  color: #ffd700;
}

.progress-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  max-width: 80px;
}

.progress-wrapper .el-progress {
  flex: 1;
}

.progress-text {
  font-size: 12px;
  font-weight: 500;
  min-width: 28px;
}

/* 侧边栏底部 */
.sidebar-footer {
  padding: 16px;
  border-top: 1px solid #f0f0f0;
}

.logout-button {
  width: 100%;
  color: #666;
  justify-content: flex-start;
  padding: 12px 16px;
  border-radius: 8px;
}

.logout-button:hover {
  background: #f5f5f5;
  color: #f56c6c;
}

.logout-button .el-icon {
  margin-right: 8px;
}

/* 暗色模式 */
@media (prefers-color-scheme: dark) {
  .mobile-sidebar {
    background: #2d2d2d;
    color: #ffffff;
  }
  
  .sidebar-header {
    border-bottom-color: #404040;
  }
  
  .user-details h4 {
    color: #ffffff;
  }
  
  .nav-item:hover {
    background: #404040;
  }
  
  .nav-item.active {
    background: #1a365d;
  }
  
  .nav-label {
    color: #ffffff;
  }
  
  .nav-children {
    background: #404040;
  }
  
  .nav-child-item {
    color: #cccccc;
  }
  
  .nav-child-item:hover {
    background: #4a4a4a;
    color: #ffffff;
  }
  
  .quick-actions {
    background: #404040;
  }
  
  .quick-actions h5 {
    color: #ffffff;
  }
  
  .action-item {
    background: #2d2d2d;
  }
  
  .action-item span {
    color: #cccccc;
  }
  
  .sidebar-footer {
    border-top-color: #404040;
  }
  
  .logout-button {
    color: #cccccc;
  }
  
  .logout-button:hover {
    background: #404040;
  }
}

/* 超小屏幕适配 */
@media (max-width: 480px) {
  .action-grid {
    grid-template-columns: 1fr;
    gap: 8px;
  }
  
  .action-item {
    flex-direction: row;
    justify-content: flex-start;
    text-align: left;
    padding: 10px 12px;
  }
  
  .action-item .el-icon {
    margin-right: 8px;
    margin-bottom: 0;
  }
  
  .status-card {
    gap: 8px;
  }
  
  .status-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .progress-wrapper {
    width: 100%;
    max-width: none;
  }
}
</style>