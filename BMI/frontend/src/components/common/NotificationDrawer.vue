<template>
  <el-drawer
    v-model="visible"
    title="Notifications"
    direction="rtl"
    size="400px"
    class="notification-drawer"
  >
    <template #header>
      <div class="drawer-header">
        <h3>Notifications</h3>
        <el-button
          v-if="unreadNotifications.length > 0"
          type="text"
          size="small"
          @click="markAllAsRead"
        >
          Mark all read
        </el-button>
      </div>
    </template>

    <div class="notifications-container">
      <div v-if="notifications.length === 0" class="empty-state">
        <el-icon class="empty-icon"><Bell /></el-icon>
        <p>No notifications yet</p>
      </div>

      <div
        v-for="notification in notifications"
        :key="notification.id"
        class="notification-item"
        :class="{ 'unread': !notification.read }"
        @click="handleNotificationClick(notification)"
      >
        <div class="notification-icon">
          <el-icon>
            <component :is="getNotificationIcon(notification.type)" />
          </el-icon>
        </div>
        
        <div class="notification-content">
          <h4 class="notification-title">{{ notification.title }}</h4>
          <p class="notification-message">{{ notification.message }}</p>
          <span class="notification-time">{{ formatTime(notification.timestamp) }}</span>
        </div>
        
        <div class="notification-actions">
          <el-button
            type="text"
            size="small"
            @click.stop="removeNotification(notification.id)"
          >
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="drawer-footer">
        <el-button @click="clearAll" :disabled="notifications.length === 0">
          Clear All
        </el-button>
      </div>
    </template>
  </el-drawer>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Bell, 
  Close,
  InfoFilled, 
  SuccessFilled, 
  WarningFilled, 
  CircleCloseFilled 
} from '@element-plus/icons-vue'
import type { Notification } from '@/types'
import { formatDistanceToNow } from 'date-fns'

interface Props {
  modelValue: boolean
}

interface Emits {
  (e: 'update:modelValue', value: boolean): void
  (e: 'update:unreadCount', count: number): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const router = useRouter()

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

const notifications = ref<Notification[]>([])

const unreadNotifications = computed(() => 
  notifications.value.filter(n => !n.read)
)

const getNotificationIcon = (type: string) => {
  const icons = {
    info: InfoFilled,
    success: SuccessFilled,
    warning: WarningFilled,
    error: CircleCloseFilled
  }
  return icons[type as keyof typeof icons] || InfoFilled
}

const formatTime = (timestamp: string) => {
  return formatDistanceToNow(new Date(timestamp), { addSuffix: true })
}

const handleNotificationClick = (notification: Notification) => {
  if (!notification.read) {
    markAsRead(notification.id)
  }
  
  if (notification.action?.url) {
    router.push(notification.action.url)
    visible.value = false
  }
}

const markAsRead = (id: string) => {
  const notification = notifications.value.find(n => n.id === id)
  if (notification) {
    notification.read = true
  }
}

const markAllAsRead = () => {
  notifications.value.forEach(n => {
    n.read = true
  })
}

const removeNotification = (id: string) => {
  const index = notifications.value.findIndex(n => n.id === id)
  if (index > -1) {
    notifications.value.splice(index, 1)
  }
}

const clearAll = () => {
  notifications.value = []
}

// Watch unread count and emit changes
watch(unreadNotifications, (newUnread) => {
  emit('update:unreadCount', newUnread.length)
}, { immediate: true })

// Mock notifications for demo
onMounted(() => {
  notifications.value = [
    {
      id: '1',
      type: 'info',
      title: 'New Assignment',
      message: 'Math homework has been assigned for tomorrow.',
      timestamp: new Date(Date.now() - 1000 * 60 * 30).toISOString(), // 30 minutes ago
      read: false,
      action: {
        label: 'View Assignment',
        url: '/student/assignments'
      }
    },
    {
      id: '2',
      type: 'success',
      title: 'Achievement Unlocked',
      message: 'Congratulations! You earned the "Quick Learner" badge.',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(), // 2 hours ago
      read: false,
      action: {
        label: 'View Achievements',
        url: '/student/achievements'
      }
    },
    {
      id: '3',
      type: 'warning',
      title: 'Upcoming Deadline',
      message: 'Science project is due in 2 days.',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 4).toISOString(), // 4 hours ago
      read: true
    }
  ]
})
</script>

<style scoped>
.notification-drawer :deep(.el-drawer__header) {
  margin-bottom: 0;
  padding-bottom: 1rem;
  border-bottom: 1px solid #f0f0f0;
}

.drawer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.drawer-header h3 {
  margin: 0;
  font-size: 1.2rem;
  font-weight: 600;
}

.notifications-container {
  height: calc(100% - 120px);
  overflow-y: auto;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #999;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  opacity: 0.5;
}

.notification-item {
  display: flex;
  padding: 1rem;
  border-bottom: 1px solid #f5f5f5;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.notification-item:hover {
  background: #f8f9fa;
}

.notification-item.unread {
  background: rgba(59, 130, 246, 0.05);
}

.notification-item.unread::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: #3b82f6;
}

.notification-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 1rem;
  font-size: 1.2rem;
}

.notification-item[class*="info"] .notification-icon {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
}

.notification-item[class*="success"] .notification-icon {
  background: rgba(34, 197, 94, 0.1);
  color: #22c55e;
}

.notification-item[class*="warning"] .notification-icon {
  background: rgba(251, 191, 36, 0.1);
  color: #fbbf24;
}

.notification-item[class*="error"] .notification-icon {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.notification-content {
  flex: 1;
}

.notification-title {
  margin: 0 0 0.25rem 0;
  font-size: 0.9rem;
  font-weight: 600;
  color: #333;
}

.notification-message {
  margin: 0 0 0.5rem 0;
  font-size: 0.85rem;
  color: #666;
  line-height: 1.4;
}

.notification-time {
  font-size: 0.75rem;
  color: #999;
}

.notification-actions {
  flex-shrink: 0;
  display: flex;
  align-items: flex-start;
  padding-top: 0.25rem;
}

.drawer-footer {
  padding: 1rem 0 0 0;
  border-top: 1px solid #f0f0f0;
}

/* Custom scrollbar */
.notifications-container::-webkit-scrollbar {
  width: 4px;
}

.notifications-container::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 2px;
}

.notifications-container::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 2px;
}

.notifications-container::-webkit-scrollbar-thumb:hover {
  background: #a1a1a1;
}
</style>