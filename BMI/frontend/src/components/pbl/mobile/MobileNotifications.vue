<template>
  <div class="mobile-notifications">
    <div class="notifications-header">
      <div class="header-controls">
        <el-button 
          type="text" 
          size="small"
          @click="markAllAsRead"
          :disabled="unreadCount === 0"
        >
          全部已读
        </el-button>
        <el-button 
          type="text" 
          size="small"
          @click="clearAllNotifications"
          :disabled="notifications.length === 0"
        >
          清空全部
        </el-button>
      </div>
      
      <div class="notification-stats">
        <span class="unread-count">{{ unreadCount }}条未读</span>
        <span class="total-count">共{{ notifications.length }}条通知</span>
      </div>
    </div>

    <div class="notifications-filters">
      <el-segmented 
        v-model="activeFilter"
        :options="filterOptions"
        size="small"
      />
    </div>

    <div class="notifications-list">
      <div v-if="filteredNotifications.length === 0" class="empty-state">
        <el-empty 
          :image-size="120"
          description="暂无通知"
        >
          <template #image>
            <el-icon size="60" color="#ccc">
              <Bell />
            </el-icon>
          </template>
        </el-empty>
      </div>

      <div 
        v-for="notification in filteredNotifications"
        :key="notification.id"
        class="notification-item"
        :class="{ 
          unread: !notification.read,
          [`type-${notification.type}`]: true
        }"
        @click="handleNotificationClick(notification)"
      >
        <div class="notification-icon">
          <el-icon :size="20" :color="getTypeColor(notification.type)">
            <component :is="getTypeIcon(notification.type)" />
          </el-icon>
        </div>

        <div class="notification-content">
          <div class="notification-header">
            <h6 class="notification-title">{{ notification.title }}</h6>
            <span class="notification-time">{{ formatTime(notification.time) }}</span>
          </div>
          
          <p class="notification-message">{{ notification.message }}</p>
          
          <div v-if="notification.actions" class="notification-actions">
            <el-button 
              v-for="action in notification.actions"
              :key="action.key"
              :type="action.type || 'primary'"
              size="small"
              @click.stop="handleAction(notification, action)"
            >
              {{ action.label }}
            </el-button>
          </div>
        </div>

        <div class="notification-meta">
          <el-badge 
            v-if="!notification.read" 
            :value="''"
            :is-dot="true"
            class="unread-badge"
          />
          
          <el-dropdown trigger="click" @click.stop>
            <el-button type="text" size="small" class="more-button">
              <el-icon><MoreFilled /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item 
                  @click="markAsRead(notification)"
                  :disabled="notification.read"
                >
                  标记已读
                </el-dropdown-item>
                <el-dropdown-item 
                  @click="deleteNotification(notification.id)"
                  divided
                >
                  删除通知
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </div>

    <!-- 加载更多 -->
    <div v-if="hasMoreNotifications" class="load-more">
      <el-button 
        type="text" 
        @click="loadMoreNotifications"
        :loading="loading"
        class="load-more-button"
      >
        加载更多通知
      </el-button>
    </div>

    <!-- 通知设置 -->
    <div class="notification-settings">
      <el-button 
        type="text" 
        @click="showSettings = true"
        class="settings-button"
      >
        <el-icon><Setting /></el-icon>
        通知设置
      </el-button>
    </div>

    <!-- 设置对话框 -->
    <el-dialog 
      v-model="showSettings" 
      title="通知设置" 
      width="90%"
      :before-close="saveSettings"
    >
      <div class="settings-content">
        <el-form :model="settings" label-width="100px">
          <el-form-item label="推送通知">
            <el-switch v-model="settings.pushEnabled" />
            <p class="setting-desc">允许浏览器推送通知</p>
          </el-form-item>
          
          <el-form-item label="声音提醒">
            <el-switch v-model="settings.soundEnabled" />
            <p class="setting-desc">新通知时播放提示音</p>
          </el-form-item>
          
          <el-form-item label="通知类型">
            <el-checkbox-group v-model="settings.enabledTypes">
              <el-checkbox 
                v-for="type in notificationTypes"
                :key="type.key"
                :label="type.key"
              >
                {{ type.label }}
              </el-checkbox>
            </el-checkbox-group>
          </el-form-item>
          
          <el-form-item label="勿扰时间">
            <el-time-picker
              v-model="settings.quietHours.start"
              placeholder="开始时间"
              format="HH:mm"
              value-format="HH:mm"
            />
            <span style="margin: 0 8px;">至</span>
            <el-time-picker
              v-model="settings.quietHours.end"
              placeholder="结束时间"
              format="HH:mm"
              value-format="HH:mm"
            />
            <p class="setting-desc">在此时间段内不会收到通知</p>
          </el-form-item>
        </el-form>
      </div>
      
      <template #footer>
        <el-button @click="showSettings = false">取消</el-button>
        <el-button type="primary" @click="saveSettings">保存设置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Bell, MoreFilled, Setting, TrendCharts, 
  User, CollectionTag, ChatDotRound, 
  InfoFilled, WarningFilled, SuccessFilled
} from '@element-plus/icons-vue'

// Props
const props = defineProps<{
  notifications: any[]
}>()

// Emits
const emit = defineEmits<{
  'mark-read': [notificationId: string]
  'clear-all': []
  'delete-notification': [notificationId: string]
  'action-clicked': [notification: any, action: any]
}>()

// 响应式数据
const activeFilter = ref('all')
const loading = ref(false)
const hasMoreNotifications = ref(true)
const showSettings = ref(false)

const filterOptions = [
  { label: '全部', value: 'all' },
  { label: '未读', value: 'unread' },
  { label: '进度', value: 'progress' },
  { label: '推荐', value: 'recommendation' },
  { label: '系统', value: 'system' }
]

const notificationTypes = [
  { key: 'progress', label: '学习进度' },
  { key: 'recommendation', label: 'AI推荐' },
  { key: 'mention', label: '团队消息' },
  { key: 'system', label: '系统通知' },
  { key: 'achievement', label: '成就提醒' }
]

const settings = ref({
  pushEnabled: true,
  soundEnabled: true,
  enabledTypes: ['progress', 'recommendation', 'mention', 'system'],
  quietHours: {
    start: '22:00',
    end: '08:00'
  }
})

// 计算属性
const unreadCount = computed(() => {
  return props.notifications.filter(n => !n.read).length
})

const filteredNotifications = computed(() => {
  let filtered = [...props.notifications]
  
  switch (activeFilter.value) {
    case 'unread':
      filtered = filtered.filter(n => !n.read)
      break
    case 'progress':
    case 'recommendation':
    case 'system':
      filtered = filtered.filter(n => n.type === activeFilter.value)
      break
  }
  
  return filtered.sort((a, b) => new Date(b.time).getTime() - new Date(a.time).getTime())
})

// 方法
const getTypeIcon = (type: string): string => {
  const icons = {
    progress: 'TrendCharts',
    recommendation: 'CollectionTag',
    mention: 'ChatDotRound',
    system: 'InfoFilled',
    achievement: 'SuccessFilled',
    warning: 'WarningFilled'
  }
  return icons[type] || 'Bell'
}

const getTypeColor = (type: string): string => {
  const colors = {
    progress: '#409eff',
    recommendation: '#67c23a',
    mention: '#e6a23c',
    system: '#909399',
    achievement: '#f56c6c',
    warning: '#f56c6c'
  }
  return colors[type] || '#909399'
}

const formatTime = (time: string): string => {
  const now = new Date()
  const notificationTime = new Date(time)
  const diff = now.getTime() - notificationTime.getTime()
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  
  return new Intl.DateTimeFormat('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }).format(notificationTime)
}

const handleNotificationClick = (notification: any) => {
  if (!notification.read) {
    markAsRead(notification)
  }
  
  // 根据通知类型跳转到相应页面
  if (notification.route) {
    // 这里可以使用 router.push(notification.route)
    console.log('Navigate to:', notification.route)
  }
}

const markAsRead = (notification: any) => {
  if (!notification.read) {
    notification.read = true
    emit('mark-read', notification.id)
  }
}

const markAllAsRead = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要将所有${unreadCount.value}条未读通知标记为已读吗？`,
      '标记全部已读',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    props.notifications.forEach(n => {
      if (!n.read) {
        n.read = true
        emit('mark-read', n.id)
      }
    })
    
    ElMessage.success('已标记全部通知为已读')
  } catch {
    // 用户取消操作
  }
}

const clearAllNotifications = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要清空所有${props.notifications.length}条通知吗？此操作无法撤销。`,
      '清空所有通知',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    emit('clear-all')
    ElMessage.success('已清空所有通知')
  } catch {
    // 用户取消操作
  }
}

const deleteNotification = async (notificationId: string) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条通知吗？',
      '删除通知',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    emit('delete-notification', notificationId)
    ElMessage.success('通知已删除')
  } catch {
    // 用户取消操作
  }
}

const handleAction = (notification: any, action: any) => {
  emit('action-clicked', notification, action)
}

const loadMoreNotifications = () => {
  loading.value = true
  
  // 模拟加载更多
  setTimeout(() => {
    loading.value = false
    hasMoreNotifications.value = false
    ElMessage.info('已加载全部通知')
  }, 1000)
}

const saveSettings = () => {
  // 保存通知设置到本地存储或服务器
  localStorage.setItem('notificationSettings', JSON.stringify(settings.value))
  showSettings.value = false
  ElMessage.success('通知设置已保存')
}

// 生命周期
onMounted(() => {
  // 从本地存储加载设置
  const savedSettings = localStorage.getItem('notificationSettings')
  if (savedSettings) {
    settings.value = { ...settings.value, ...JSON.parse(savedSettings) }
  }
})
</script>

<style scoped>
.mobile-notifications {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #f8f9fa;
}

/* 通知头部 */
.notifications-header {
  padding: 16px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
}

.header-controls {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-bottom: 12px;
}

.notification-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #666;
}

.unread-count {
  color: #f56c6c;
  font-weight: 600;
}

/* 过滤器 */
.notifications-filters {
  padding: 12px 16px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
}

/* 通知列表 */
.notifications-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
}

.empty-state {
  padding: 60px 20px;
  text-align: center;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  margin: 0 8px 8px;
  background: white;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  border-left: 4px solid transparent;
}

.notification-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transform: translateY(-1px);
}

.notification-item.unread {
  border-left-color: #409eff;
  background: #f8fcff;
}

.notification-item.type-progress {
  border-left-color: #409eff;
}

.notification-item.type-recommendation {
  border-left-color: #67c23a;
}

.notification-item.type-mention {
  border-left-color: #e6a23c;
}

.notification-item.type-warning {
  border-left-color: #f56c6c;
}

.notification-icon {
  margin-top: 2px;
  flex-shrink: 0;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.notification-title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
  line-height: 1.4;
}

.notification-time {
  font-size: 11px;
  color: #999;
  white-space: nowrap;
  margin-left: 8px;
}

.notification-message {
  margin: 0 0 12px 0;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  word-break: break-word;
}

.notification-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.notification-meta {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.unread-badge {
  margin-top: 2px;
}

.more-button {
  padding: 4px;
  color: #999;
}

/* 加载更多 */
.load-more {
  padding: 16px;
  text-align: center;
  background: white;
  margin: 8px;
  border-radius: 12px;
}

.load-more-button {
  color: #409eff;
}

/* 通知设置 */
.notification-settings {
  padding: 16px;
  background: white;
  border-top: 1px solid #e4e7ed;
  text-align: center;
}

.settings-button {
  color: #666;
  font-size: 13px;
}

.settings-button .el-icon {
  margin-right: 4px;
}

/* 设置对话框 */
.settings-content {
  max-height: 60vh;
  overflow-y: auto;
}

.setting-desc {
  margin: 4px 0 0 0;
  font-size: 12px;
  color: #999;
  line-height: 1.4;
}

/* 暗色模式 */
@media (prefers-color-scheme: dark) {
  .mobile-notifications {
    background: #1a1a1a;
  }
  
  .notifications-header,
  .notifications-filters,
  .notification-item,
  .load-more,
  .notification-settings {
    background: #2d2d2d;
    border-color: #404040;
  }
  
  .notification-title {
    color: #ffffff;
  }
  
  .notification-message {
    color: #cccccc;
  }
  
  .notification-item.unread {
    background: #1a2332;
  }
}

/* 响应式设计 */
@media (max-width: 480px) {
  .notifications-header,
  .notifications-filters {
    padding: 12px;
  }
  
  .notification-item {
    padding: 12px;
    margin: 0 4px 6px;
  }
  
  .notification-header {
    flex-direction: column;
    gap: 4px;
    align-items: flex-start;
  }
  
  .notification-time {
    margin-left: 0;
  }
  
  .notification-actions {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .header-controls {
    gap: 4px;
  }
  
  .notification-stats {
    flex-direction: column;
    gap: 4px;
    align-items: flex-start;
  }
}
</style>