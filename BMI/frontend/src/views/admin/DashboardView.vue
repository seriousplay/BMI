<template>
  <div class="admin-dashboard">
    <!-- 页面头部 -->
    <div class="dashboard-header">
      <el-row :gutter="20">
        <el-col :span="12">
          <div class="welcome-section">
            <h1>管理员控制台</h1>
            <p>北冥智学系统管理中心</p>
          </div>
        </el-col>
        <el-col :span="12">
          <div class="admin-info">
            <el-avatar :size="40" :src="adminAvatar">
              <el-icon><User /></el-icon>
            </el-avatar>
            <div class="admin-details">
              <div class="admin-name">{{ adminProfile?.username || '管理员' }}</div>
              <div class="admin-role">{{ adminProfile?.role || 'admin' }}</div>
            </div>
            <el-button type="danger" text @click="handleLogout">
              <el-icon><SwitchButton /></el-icon>
              注销
            </el-button>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 系统状态概览 -->
    <div class="system-overview">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="status-card">
            <div class="status-item">
              <el-icon class="status-icon success"><CircleCheck /></el-icon>
              <div class="status-info">
                <div class="status-title">系统状态</div>
                <div class="status-value">正常运行</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="status-card">
            <div class="status-item">
              <el-icon class="status-icon info"><Connection /></el-icon>
              <div class="status-info">
                <div class="status-title">活跃服务</div>
                <div class="status-value">{{ activeServices }}/{{ totalServices }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="status-card">
            <div class="status-item">
              <el-icon class="status-icon warning"><UserFilled /></el-icon>
              <div class="status-info">
                <div class="status-title">在线用户</div>
                <div class="status-value">{{ onlineUsers }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="status-card">
            <div class="status-item">
              <el-icon class="status-icon primary"><Monitor /></el-icon>
              <div class="status-info">
                <div class="status-title">系统版本</div>
                <div class="status-value">v{{ systemInfo?.version || '1.0.0' }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 管理功能导航 -->
    <div class="management-grid">
      <el-row :gutter="20">
        <el-col :span="8" v-for="module in managementModules" :key="module.key">
          <el-card 
            class="module-card" 
            :class="{ disabled: !hasPermission(module.permission) }"
            @click="navigateToModule(module)"
          >
            <div class="module-content">
              <el-icon class="module-icon" :color="module.color">
                <component :is="module.icon" />
              </el-icon>
              <div class="module-info">
                <h3>{{ module.title }}</h3>
                <p>{{ module.description }}</p>
              </div>
              <div class="module-status">
                <el-tag :type="module.status === 'active' ? 'success' : 'info'" size="small">
                  {{ module.status === 'active' ? '可用' : '开发中' }}
                </el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 最近活动 -->
    <div class="recent-activities">
      <el-card>
        <template #header>
          <div class="activity-header">
            <h3>最近活动</h3>
            <el-button type="primary" text @click="refreshActivities">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </template>
        
        <el-timeline>
          <el-timeline-item 
            v-for="activity in recentActivities" 
            :key="activity.id"
            :timestamp="activity.timestamp"
            :type="activity.type"
          >
            <div class="activity-content">
              <h4>{{ activity.title }}</h4>
              <p>{{ activity.description }}</p>
            </div>
          </el-timeline-item>
        </el-timeline>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User, SwitchButton, CircleCheck, Connection, UserFilled, Monitor,
  Setting, Lightning, Lock, Document, Document as DataBoard,
  View, Document as DocIcon, Key, Refresh
} from '@element-plus/icons-vue'
import { adminAuthService, type AdminUser, type SystemInfo } from '@/services/adminAuthService'

const router = useRouter()

// 响应式数据
const adminProfile = ref<AdminUser | null>(null)
const systemInfo = ref<SystemInfo | null>(null)
const adminAvatar = ref('')

// 系统状态数据
const activeServices = ref(7)
const totalServices = ref(9)
const onlineUsers = ref(156)

// 管理模块配置
const managementModules = reactive([
  {
    key: 'system-config',
    title: '系统配置',
    description: '管理系统环境变量和基础配置',
    icon: 'Setting',
    color: '#409EFF',
    permission: 'system_config',
    status: 'active',
    route: '/admin/system-config'
  },
  {
    key: 'ai-config',
    title: 'AI配置',
    description: '管理AI模型和API配置',
    icon: 'Lightning',
    color: '#67C23A',
    permission: 'ai_config',
    status: 'active',
    route: '/admin/ai-config'
  },
  {
    key: 'prompt-management',
    title: 'Prompt管理',
    description: '管理AI提示词模板',
    icon: 'Document',
    color: '#E6A23C',
    permission: 'prompt_management',
    status: 'active',
    route: '/admin/prompt-management'
  },
  {
    key: 'user-management',
    title: '用户管理',
    description: '管理用户权限和角色',
    icon: 'UserFilled',
    color: '#F56C6C',
    permission: 'user_management',
    status: 'active',
    route: '/admin/user-management'
  },
  {
    key: 'service-monitor',
    title: '服务监控',
    description: '监控系统服务状态',
    icon: 'DataBoard',
    color: '#909399',
    permission: 'service_monitoring',
    status: 'active',
    route: '/admin/service-monitor'
  },
  {
    key: 'log-management',
    title: '日志管理',
    description: '查看和分析系统日志',
    icon: 'Document',
    color: '#606266',
    permission: 'log_management',
    status: 'active',
    route: '/admin/log-management'
  },
  {
    key: 'content-management',
    title: '内容管理',
    description: '管理课程和教育内容',
    icon: 'View',
    color: '#5CB87A',
    permission: 'content_management',
    status: 'develop',
    route: '/admin/content-management'
  },
  {
    key: 'security-management',
    title: '安全管理',
    description: '管理安全策略和访问控制',
    icon: 'Lock',
    color: '#FF7F50',
    permission: 'security_management',
    status: 'develop',
    route: '/admin/security-management'
  }
])

// 最近活动数据
const recentActivities = ref([
  {
    id: 1,
    title: '管理员登录',
    description: '管理员 admin 成功登录系统',
    timestamp: new Date().toLocaleString(),
    type: 'success'
  },
  {
    id: 2,
    title: '服务启动',
    description: 'AI代理服务 (端口8002) 启动成功',
    timestamp: new Date(Date.now() - 300000).toLocaleString(),
    type: 'success'
  },
  {
    id: 3,
    title: '系统更新',
    description: '语音服务配置已更新',
    timestamp: new Date(Date.now() - 600000).toLocaleString(),
    type: 'warning'
  }
])

// 权限检查
const hasPermission = (permission: string): boolean => {
  if (!adminProfile.value) return false
  return adminProfile.value.permissions.includes(permission)
}

// 导航到模块
const navigateToModule = (module: any) => {
  if (!hasPermission(module.permission)) {
    ElMessage.warning('您没有访问此功能的权限')
    return
  }
  
  if (module.status === 'develop') {
    ElMessage.info('此功能正在开发中，敬请期待')
    return
  }
  
  router.push(module.route)
}

// 注销登录
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要注销登录吗？', '确认注销', {
      type: 'warning'
    })
    
    adminAuthService.logout()
    ElMessage.success('已安全注销')
    router.push('/auth/admin-login')
  } catch (error) {
    // 用户取消
  }
}

// 刷新活动
const refreshActivities = () => {
  ElMessage.success('活动列表已刷新')
  // TODO: 实际刷新活动数据
}

// 加载管理员资料
const loadAdminProfile = async () => {
  try {
    adminProfile.value = await adminAuthService.getProfile()
  } catch (error) {
    console.error('加载管理员资料失败:', error)
    ElMessage.error('加载管理员资料失败')
    router.push('/auth/admin-login')
  }
}

// 加载系统信息
const loadSystemInfo = async () => {
  try {
    systemInfo.value = await adminAuthService.getSystemInfo()
  } catch (error) {
    console.error('加载系统信息失败:', error)
  }
}

// 初始化
onMounted(() => {
  loadAdminProfile()
  loadSystemInfo()
})
</script>

<style scoped>
.admin-dashboard {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.dashboard-header {
  margin-bottom: 24px;
}

.welcome-section h1 {
  margin: 0 0 8px 0;
  color: #2c3e50;
  font-size: 28px;
  font-weight: 600;
}

.welcome-section p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.admin-info {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
}

.admin-details {
  text-align: right;
}

.admin-name {
  font-weight: 500;
  color: #2c3e50;
}

.admin-role {
  font-size: 12px;
  color: #7f8c8d;
}

.system-overview {
  margin-bottom: 24px;
}

.status-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.status-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-icon {
  font-size: 24px;
}

.status-icon.success {
  color: #67C23A;
}

.status-icon.info {
  color: #409EFF;
}

.status-icon.warning {
  color: #E6A23C;
}

.status-icon.primary {
  color: #606266;
}

.status-info {
  flex: 1;
}

.status-title {
  font-size: 12px;
  color: #7f8c8d;
  margin-bottom: 4px;
}

.status-value {
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
}

.management-grid {
  margin-bottom: 24px;
}

.module-card {
  cursor: pointer;
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  margin-bottom: 20px;
}

.module-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px 0 rgba(0, 0, 0, 0.15);
}

.module-card.disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.module-card.disabled:hover {
  transform: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.module-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 20px 0;
}

.module-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.module-info h3 {
  margin: 0 0 8px 0;
  color: #2c3e50;
  font-size: 16px;
  font-weight: 600;
}

.module-info p {
  margin: 0 0 12px 0;
  color: #7f8c8d;
  font-size: 13px;
  line-height: 1.4;
}

.recent-activities {
  margin-bottom: 24px;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.activity-header h3 {
  margin: 0;
  color: #2c3e50;
}

.activity-content h4 {
  margin: 0 0 4px 0;
  color: #2c3e50;
  font-size: 14px;
  font-weight: 500;
}

.activity-content p {
  margin: 0;
  color: #7f8c8d;
  font-size: 13px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .admin-dashboard {
    padding: 12px;
  }
  
  .dashboard-header .el-col {
    margin-bottom: 12px;
  }
  
  .admin-info {
    justify-content: flex-start;
  }
  
  .system-overview .el-col,
  .management-grid .el-col {
    margin-bottom: 12px;
  }
}
</style>