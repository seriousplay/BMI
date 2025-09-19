<template>
  <teleport to="body">
    <div class="notification-center">
      <transition-group name="notification" tag="div">
        <div
          v-for="notification in notifications"
          :key="notification.id"
          class="notification-item"
          :class="`notification-${notification.type}`"
        >
          <div class="notification-content">
            <div class="notification-header">
              <el-icon class="notification-icon">
                <component :is="getNotificationIcon(notification.type)" />
              </el-icon>
              <span class="notification-title">{{ notification.title }}</span>
              <el-button
                type="text"
                size="small"
                class="close-btn"
                @click="removeNotification(notification.id)"
              >
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
            <p class="notification-message">{{ notification.message }}</p>
            <div v-if="notification.action" class="notification-action">
              <el-button
                type="primary"
                size="small"
                @click="handleNotificationAction(notification)"
              >
                {{ notification.action.label }}
              </el-button>
            </div>
          </div>
        </div>
      </transition-group>
    </div>
  </teleport>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Close, 
  InfoFilled, 
  SuccessFilled, 
  WarningFilled, 
  CircleCloseFilled 
} from '@element-plus/icons-vue'
import type { Notification } from '@/types'

const router = useRouter()
const notifications = ref<Notification[]>([])

const getNotificationIcon = (type: string) => {
  const icons = {
    info: InfoFilled,
    success: SuccessFilled,
    warning: WarningFilled,
    error: CircleCloseFilled
  }
  return icons[type as keyof typeof icons] || InfoFilled
}

const addNotification = (notification: Omit<Notification, 'id' | 'timestamp'>) => {
  const newNotification: Notification = {
    ...notification,
    id: Date.now().toString(),
    timestamp: new Date().toISOString(),
    read: false
  }
  
  notifications.value.unshift(newNotification)
  
  // Auto remove after 5 seconds for success/info, 8 seconds for warning/error
  const duration = ['success', 'info'].includes(notification.type) ? 5000 : 8000
  setTimeout(() => {
    removeNotification(newNotification.id)
  }, duration)
}

const removeNotification = (id: string) => {
  const index = notifications.value.findIndex(n => n.id === id)
  if (index > -1) {
    notifications.value.splice(index, 1)
  }
}

const handleNotificationAction = (notification: Notification) => {
  if (notification.action?.url) {
    router.push(notification.action.url)
  }
  removeNotification(notification.id)
}

// Global notification methods - removed for CSP compliance
// window.showNotification = addNotification

onMounted(() => {
  // Example notifications for demo
  setTimeout(() => {
    addNotification({
      type: 'info',
      title: 'Welcome!',
      message: 'Welcome to Bei Ming Intelligence learning platform.',
      read: false
    })
  }, 2000)
})
</script>

<style scoped>
.notification-center {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
  max-width: 400px;
  width: 100%;
}

.notification-item {
  margin-bottom: 1rem;
  border-radius: 12px;
  padding: 1rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.3s ease;
}

.notification-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.notification-info {
  background: rgba(59, 130, 246, 0.1);
  border-left: 4px solid #3b82f6;
}

.notification-success {
  background: rgba(34, 197, 94, 0.1);
  border-left: 4px solid #22c55e;
}

.notification-warning {
  background: rgba(251, 191, 36, 0.1);
  border-left: 4px solid #fbbf24;
}

.notification-error {
  background: rgba(239, 68, 68, 0.1);
  border-left: 4px solid #ef4444;
}

.notification-content {
  color: #333;
}

.notification-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.notification-icon {
  font-size: 1.2rem;
}

.notification-info .notification-icon {
  color: #3b82f6;
}

.notification-success .notification-icon {
  color: #22c55e;
}

.notification-warning .notification-icon {
  color: #fbbf24;
}

.notification-error .notification-icon {
  color: #ef4444;
}

.notification-title {
  font-weight: 600;
  flex: 1;
}

.close-btn {
  opacity: 0.7;
}

.close-btn:hover {
  opacity: 1;
}

.notification-message {
  margin: 0 0 0.5rem 0;
  color: #666;
  line-height: 1.5;
}

.notification-action {
  margin-top: 1rem;
}

/* Transitions */
.notification-enter-active {
  transition: all 0.3s ease;
}

.notification-leave-active {
  transition: all 0.3s ease;
}

.notification-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.notification-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

.notification-move {
  transition: transform 0.3s ease;
}

/* Responsive */
@media (max-width: 768px) {
  .notification-center {
    left: 20px;
    right: 20px;
    max-width: none;
  }
  
  .notification-item {
    padding: 0.75rem;
  }
}
</style>