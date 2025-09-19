<template>
  <div class="teacher-dashboard">
    <!-- 顶部导航栏 -->
    <div class="dashboard-header">
      <div class="header-left">
        <h1 class="dashboard-title">
          <svg-icon name="dashboard" class="title-icon" />
          北冥智学教师工作台
        </h1>
        <p class="dashboard-subtitle">智能化教学管理与学生成长监控平台</p>
      </div>
      
      <div class="header-right">
        <div class="teacher-info">
          <AvatarComponent 
            :src="teacherProfile.avatar"
            :name="teacherProfile.name"
            :alt="teacherProfile.name"
            size="50px"
            show-initials
          />
          <div class="teacher-details">
            <div class="teacher-name">{{ teacherProfile.name }}</div>
            <div class="teacher-title">{{ teacherProfile.title || '教师' }}</div>
          </div>
        </div>
        
        <div class="quick-actions">
          <el-button type="primary" icon="el-icon-plus" @click="openAIAssistant">
            AI助手
          </el-button>
          <el-button type="success" icon="el-icon-connection" @click="openCollaboration">
            协作项目
          </el-button>
        </div>
      </div>
    </div>

    <!-- 主要功能区域 -->
    <div class="dashboard-main">
      <!-- 左侧导航菜单 -->
      <div class="sidebar">
        <el-menu
          :default-active="activeMenu"
          class="sidebar-menu"
          @select="handleMenuSelect"
          unique-opened
        >
          <el-sub-menu index="monitoring">
            <template #title>
              <el-icon><Monitor /></el-icon>
              <span>学习监控</span>
            </template>
            <el-menu-item index="student-monitor">
              <el-icon><User /></el-icon>
              <span>个体学习监控</span>
            </el-menu-item>
            <el-menu-item index="class-analytics">
              <el-icon><DataAnalysis /></el-icon>
              <span>班级学情分析</span>
            </el-menu-item>
            <el-menu-item index="efficiency-tracking">
              <el-icon><DataAnalysis /></el-icon>
              <span>效率追踪</span>
            </el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="collaboration">
            <template #title>
              <el-icon><Connection /></el-icon>
              <span>跨学科协作</span>
            </template>
            <el-menu-item index="graduate-aims">
              <el-icon><Flag /></el-icon>
              <span>毕业目标管理</span>
            </el-menu-item>
            <el-menu-item index="cross-projects">
              <el-icon><Files /></el-icon>
              <span>跨学科项目</span>
            </el-menu-item>
            <el-menu-item index="teacher-collab">
              <el-icon><UserFilled /></el-icon>
              <span>教师协作</span>
            </el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="ai-assistant">
            <template #title>
              <el-icon><UserFilled /></el-icon>
              <span>AI教学助手</span>
            </template>
            <el-menu-item index="lesson-planning">
              <el-icon><Document /></el-icon>
              <span>课程规划</span>
            </el-menu-item>
            <el-menu-item index="student-diagnosis">
              <el-icon><FirstAidKit /></el-icon>
              <span>学生诊断</span>
            </el-menu-item>
            <el-menu-item index="differentiation">
              <el-icon><Operation /></el-icon>
              <span>差异化教学</span>
            </el-menu-item>
            <el-menu-item index="assessment-design">
              <el-icon><Edit /></el-icon>
              <span>评估设计</span>
            </el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="management">
            <template #title>
              <el-icon><Setting /></el-icon>
              <span>教学管理</span>
            </template>
            <el-menu-item index="class-management">
              <el-icon><School /></el-icon>
              <span>班级管理</span>
            </el-menu-item>
            <el-menu-item index="assignment-center">
              <el-icon><Notebook /></el-icon>
              <span>作业中心</span>
            </el-menu-item>
            <el-menu-item index="communication">
              <el-icon><ChatDotSquare /></el-icon>
              <span>家校沟通</span>
            </el-menu-item>
          </el-sub-menu>
        </el-menu>
      </div>

      <!-- 主内容区域 -->
      <div class="content-area">
        <!-- 概览仪表板 -->
        <div v-if="activeMenu === 'overview'" class="overview-section">
          <!-- 核心指标卡片 -->
          <div class="metrics-grid">
            <div class="metric-card total-students">
              <div class="metric-icon">
                <el-icon><User /></el-icon>
              </div>
              <div class="metric-content">
                <div class="metric-value">{{ dashboardStats.totalStudents }}</div>
                <div class="metric-label">管理学生</div>
                <div class="metric-trend positive">
                  <el-icon><ArrowUp /></el-icon>
                  +5.2%
                </div>
              </div>
            </div>

            <div class="metric-card active-projects">
              <div class="metric-icon">
                <el-icon><Files /></el-icon>
              </div>
              <div class="metric-content">
                <div class="metric-value">{{ dashboardStats.activeProjects }}</div>
                <div class="metric-label">进行项目</div>
                <div class="metric-trend positive">
                  <el-icon><ArrowUp /></el-icon>
                  +12.8%
                </div>
              </div>
            </div>

            <div class="metric-card avg-efficiency">
              <div class="metric-icon">
                <el-icon><DataAnalysis /></el-icon>
              </div>
              <div class="metric-content">
                <div class="metric-value">{{ (dashboardStats.avgEfficiency * 100).toFixed(1) }}%</div>
                <div class="metric-label">平均效率</div>
                <div class="metric-trend" :class="dashboardStats.efficiencyTrend > 0 ? 'positive' : 'negative'">
                  <el-icon v-if="dashboardStats.efficiencyTrend > 0"><ArrowUp /></el-icon>
                  <el-icon v-else><ArrowDown /></el-icon>
                  {{ Math.abs(dashboardStats.efficiencyTrend).toFixed(1) }}%
                </div>
              </div>
            </div>

            <div class="metric-card pending-tasks">
              <div class="metric-icon">
                <el-icon><Bell /></el-icon>
              </div>
              <div class="metric-content">
                <div class="metric-value">{{ dashboardStats.pendingTasks }}</div>
                <div class="metric-label">待处理</div>
                <div class="metric-trend neutral">
                  <el-icon><Minus /></el-icon>
                  持平
                </div>
              </div>
            </div>
          </div>

          <!-- 快速访问区域 -->
          <div class="quick-access-section">
            <h3 class="section-title">快速访问</h3>
            <div class="quick-access-grid">
              <div class="quick-access-card" @click="navigateTo('student-monitor')">
                <div class="card-icon">
                  <el-icon><Monitor /></el-icon>
                </div>
                <div class="card-content">
                  <h4>成长陪伴</h4>
                  <p>实时陪伴学生学习成长与进步</p>
                </div>
              </div>

              <div class="quick-access-card" @click="navigateTo('cross-projects')">
                <div class="card-icon">
                  <el-icon><Connection /></el-icon>
                </div>
                <div class="card-content">
                  <h4>跨学科项目</h4>
                  <p>设计和管理跨学科协作项目</p>
                </div>
              </div>

              <div class="quick-access-card" @click="openAIAssistant">
                <div class="card-icon">
                  <el-icon><UserFilled /></el-icon>
                </div>
                <div class="card-content">
                  <h4>AI教学助手</h4>
                  <p>智能课程规划和教学建议</p>
                </div>
              </div>

              <div class="quick-access-card" @click="navigateTo('class-analytics')">
                <div class="card-icon">
                  <el-icon><DataAnalysis /></el-icon>
                </div>
                <div class="card-content">
                  <h4>学情分析</h4>
                  <p>深度分析班级整体学习状况</p>
                </div>
              </div>
            </div>
          </div>

          <!-- 最近活动和通知 -->
          <div class="activity-notification-section">
            <div class="recent-activities">
              <h3 class="section-title">最近活动</h3>
              <div class="activity-list">
                <div v-for="activity in recentActivities" :key="activity.id" class="activity-item">
                  <div class="activity-icon" :class="activity.type">
                    <el-icon>
                      <component :is="getActivityIcon(activity.type)" />
                    </el-icon>
                  </div>
                  <div class="activity-content">
                    <div class="activity-title">{{ activity.title }}</div>
                    <div class="activity-description">{{ activity.description }}</div>
                    <div class="activity-time">{{ formatTime(activity.time) }}</div>
                  </div>
                </div>
              </div>
            </div>

            <div class="notifications">
              <h3 class="section-title">
                通知中心
                <el-badge :value="unreadNotifications" class="notification-badge" />
              </h3>
              <div class="notification-list">
                <div v-for="notification in notifications" :key="notification.id" 
                     class="notification-item" :class="{ unread: !notification.isRead }">
                  <div class="notification-content">
                    <div class="notification-title">{{ notification.title }}</div>
                    <div class="notification-message">{{ notification.message }}</div>
                    <div class="notification-time">{{ formatTime(notification.time) }}</div>
                  </div>
                  <div class="notification-actions">
                    <el-button size="small" @click="markAsRead(notification.id)">标记已读</el-button>
                    <el-button size="small" type="primary" @click="handleNotification(notification)">处理</el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 学生成长陪伴组件 -->
        <StudentLearningMonitor 
          v-if="activeMenu === 'student-monitor'" 
          :teacher-id="teacherProfile.id"
          :class-id="selectedClassId"
        />

        <!-- 跨学科项目管理组件 -->
        <CrossCurricularProjectManager 
          v-if="activeMenu === 'cross-projects'"
          :teacher-id="teacherProfile.id"
        />

        <!-- AI助手界面 -->
        <AITeachingAssistant 
          v-if="activeMenu.startsWith('ai-') || activeMenu.includes('lesson-planning') || activeMenu.includes('diagnosis')"
          :teacher-id="teacherProfile.id"
          :scenario="getAIScenario(activeMenu)"
        />

        <!-- 班级分析组件 - 开发中 -->
        <!-- <ClassAnalytics 
          v-if="activeMenu === 'class-analytics'"
          :teacher-id="teacherProfile.id"
          :class-id="selectedClassId"
        /> -->

        <!-- 其他组件占位 -->
        <div v-if="!isValidMenuRoute" class="coming-soon">
          <el-result icon="info" title="功能开发中" sub-title="该功能正在开发中，敬请期待！">
            <template #extra>
              <el-button type="primary" @click="navigateTo('overview')">返回概览</el-button>
            </template>
          </el-result>
        </div>
      </div>
    </div>

    <!-- AI助手浮动窗口 -->
    <el-drawer
      v-model="aiAssistantVisible"
      title="AI教学助手"
      :size="600"
      direction="rtl"
    >
      <!-- AITeachingAssistantPanel 组件开发中 -->
      <div class="coming-soon-panel">
        <el-result 
          icon="info" 
          title="AI助手面板开发中" 
          sub-title="该功能正在开发中，敬请期待！"
        >
          <template #extra>
            <el-button type="primary" @click="aiAssistantVisible = false">关闭</el-button>
          </template>
        </el-result>
      </div>
      <!-- <AITeachingAssistantPanel 
        :teacher-id="teacherProfile.id"
        @close="aiAssistantVisible = false"
      /> -->
    </el-drawer>

    <!-- 协作项目快速创建弹窗 -->
    <el-dialog
      v-model="collaborationDialogVisible"
      title="创建跨学科协作项目"
      :width="800"
    >
      <div class="project-creator-placeholder">
        <p>协作项目创建功能正在开发中...</p>
        <el-button @click="collaborationDialogVisible = false">关闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElNotification } from 'element-plus'
import { teacherApi } from '@/services/teacherApi'
import { useAuthStore } from '@/stores/auth'
import { 
  Monitor, User, DataAnalysis, Connection, Flag, Files, UserFilled,
  Document, FirstAidKit, Operation, Edit, Setting, School, Notebook,
  ChatDotSquare, Bell, ArrowUp, ArrowDown, Minus, Plus
} from '@element-plus/icons-vue'

// 组件导入
import SvgIcon from '@/components/common/SvgIcon.vue'
import AvatarComponent from '@/components/common/AvatarComponent.vue'
import StudentLearningMonitor from '@/components/teacher/StudentLearningMonitor.vue'
import CrossCurricularProjectManager from '@/components/teacher/CrossCurricularProjectManager.vue'
import AITeachingAssistant from '@/components/teacher/AITeachingAssistant.vue'
// import AITeachingAssistantPanel from '@/components/teacher/AITeachingAssistantPanel.vue'
// import ClassAnalytics from '@/components/teacher/ClassAnalytics.vue'
// import QuickProjectCreator from '@/components/teacher/QuickProjectCreator.vue'

// 响应式数据
const router = useRouter()
const authStore = useAuthStore()
const activeMenu = ref('overview')
const selectedClassId = ref('')
const aiAssistantVisible = ref(false)
const collaborationDialogVisible = ref(false)

// 教师资料（从真实认证用户获取）
const teacherProfile = reactive({
  id: '',
  name: '',
  title: '教师',
  avatar: '',
  specializations: ['教学管理', '学生辅导'],
  yearsOfExperience: 1,
  totalClasses: 0,
  totalStudents: 0
})

// 仪表板统计数据
const dashboardStats = reactive({
  totalStudents: 86,
  activeProjects: 5,
  avgEfficiency: 0.78,
  efficiencyTrend: 3.2,
  pendingTasks: 12,
  completedGoals: 245,
  unresolvedChallenges: 8
})

// 最近活动
const recentActivities = ref([
  {
    id: '1',
    type: 'student_progress',
    title: '学生张小明学习效率显著提升',
    description: '数学学科效率从65%提升到82%',
    time: new Date(Date.now() - 2 * 60 * 60 * 1000)
  },
  {
    id: '2',
    type: 'project_update',
    title: '跨学科项目"环保创新"进入实施阶段',
    description: '涉及数学、科学、语文三个学科',
    time: new Date(Date.now() - 4 * 60 * 60 * 1000)
  },
  {
    id: '3',
    type: 'ai_recommendation',
    title: 'AI推荐了3个差异化教学策略',
    description: '针对学习困难学生的个性化方案',
    time: new Date(Date.now() - 6 * 60 * 60 * 1000)
  },
  {
    id: '4',
    type: 'collaboration',
    title: '与李老师的协作会议已安排',
    description: '讨论数学-物理融合教学方案',
    time: new Date(Date.now() - 8 * 60 * 60 * 1000)
  }
])

// 通知
const notifications = ref([
  {
    id: '1',
    title: '学生王小华需要重点关注',
    message: 'AI分析发现该学生在数学概念理解方面存在困难',
    time: new Date(Date.now() - 1 * 60 * 60 * 1000),
    isRead: false,
    type: 'student_alert'
  },
  {
    id: '2',
    title: '跨学科项目评估提醒',
    message: '"可持续发展"项目需要进行中期评估',
    time: new Date(Date.now() - 3 * 60 * 60 * 1000),
    isRead: false,
    type: 'project_reminder'
  },
  {
    id: '3',
    title: '家长沟通建议',
    message: 'AI建议与李小红家长沟通学习进展',
    time: new Date(Date.now() - 5 * 60 * 60 * 1000),
    isRead: true,
    type: 'parent_communication'
  }
])

// 计算属性
const unreadNotifications = computed(() => 
  notifications.value.filter(n => !n.isRead).length
)

const isValidMenuRoute = computed(() => {
  const validRoutes = [
    'overview', 'student-monitor', 'class-analytics', 'efficiency-tracking',
    'graduate-aims', 'cross-projects', 'teacher-collab',
    'lesson-planning', 'student-diagnosis', 'differentiation', 'assessment-design',
    'class-management', 'assignment-center', 'communication'
  ]
  return validRoutes.includes(activeMenu.value)
})

// 方法
const handleMenuSelect = (index: string) => {
  activeMenu.value = index
  if (index === 'student-monitor' && !selectedClassId.value) {
    selectedClassId.value = 'class_001' // 默认选择第一个班级
  }
}

const navigateTo = (route: string) => {
  activeMenu.value = route
  // Add actual Vue Router navigation for new routes
  const routeMap = {
    'ai-assistant': '/teacher/ai-assistant',
    'cross-projects': '/teacher/cross-curricular',
    'dashboard': '/teacher'
  }
  if (routeMap[route]) {
    router.push(routeMap[route])
  }
}

const openAIAssistant = () => {
  router.push('/teacher/ai-assistant')
}

const openCollaboration = () => {
  router.push('/teacher/cross-curricular')
}

const getAIScenario = (menuItem: string) => {
  const scenarioMap = {
    'lesson-planning': 'lesson_planning',
    'student-diagnosis': 'student_diagnosis',
    'differentiation': 'differentiation',
    'assessment-design': 'assessment_design'
  }
  return scenarioMap[menuItem] || 'lesson_planning'
}

const getActivityIcon = (type: string) => {
  const iconMap = {
    'student_progress': 'DataAnalysis',
    'project_update': 'Files',
    'ai_recommendation': 'UserFilled',
    'collaboration': 'Connection'
  }
  return iconMap[type] || 'Bell'
}

const formatTime = (time: Date) => {
  const now = new Date()
  const diff = now.getTime() - time.getTime()
  
  if (diff < 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 1000))}分钟前`
  } else if (diff < 24 * 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 60 * 1000))}小时前`
  } else {
    return time.toLocaleDateString('zh-CN')
  }
}

const markAsRead = (notificationId: string) => {
  const notification = notifications.value.find(n => n.id === notificationId)
  if (notification) {
    notification.isRead = true
    ElMessage.success('已标记为已读')
  }
}

const handleNotification = (notification: any) => {
  switch (notification.type) {
    case 'student_alert':
      navigateTo('student-monitor')
      break
    case 'project_reminder':
      navigateTo('cross-projects')
      break
    case 'parent_communication':
      navigateTo('communication')
      break
    default:
      ElMessage.info('正在处理通知...')
  }
  markAsRead(notification.id)
}

const handleProjectCreated = (projectData: any) => {
  ElNotification.success({
    title: '项目创建成功',
    message: `跨学科项目"${projectData.title}"已创建`
  })
  collaborationDialogVisible.value = false
  navigateTo('cross-projects')
}


const loadDashboardData = async () => {
  try {
    // 加载仪表板数据
    // 这里应该调用API获取实际数据
    console.log('加载仪表板数据...')
  } catch (error) {
    console.error('加载仪表板数据失败:', error)
    ElMessage.error('数据加载失败')
  }
}

// 生命周期
onMounted(async () => {
  // 使用真实认证用户数据初始化教师资料
  const authUser = authStore.user
  if (authUser) {
    // 从认证用户数据初始化教师资料
    Object.assign(teacherProfile, {
      id: authUser.id || '',
      name: authUser.user_metadata?.full_name || authUser.email?.split('@')[0] || '教师',
      title: authUser.user_metadata?.role || '教师',
      avatar: authUser.user_metadata?.avatar_url || '',
      specializations: authUser.user_metadata?.specializations || ['教学管理', '学生辅导'],
      yearsOfExperience: authUser.user_metadata?.years_of_experience || 1,
      totalClasses: authUser.user_metadata?.total_classes || 0,
      totalStudents: authUser.user_metadata?.total_students || 0
    })
  } else {
    // 如果没有认证用户，尝试初始化认证状态
    await authStore.initializeAuth()
    if (authStore.user) {
      Object.assign(teacherProfile, {
        id: authStore.user.id || '',
        name: authStore.user.user_metadata?.full_name || authStore.user.email?.split('@')[0] || '教师',
        title: authStore.user.user_metadata?.role || '教师',
        avatar: authStore.user.user_metadata?.avatar_url || '',
        specializations: authStore.user.user_metadata?.specializations || ['教学管理', '学生辅导'],
        yearsOfExperience: authStore.user.user_metadata?.years_of_experience || 1,
        totalClasses: authStore.user.user_metadata?.total_classes || 0,
        totalStudents: authStore.user.user_metadata?.total_students || 0
      })
    } else {
      // 如果仍然没有用户，重定向到登录页
      router.push('/auth/login')
      return
    }
  }

  // Initialize dashboard with Supabase data
  try {
    console.log('✅ 北冥智学教师工作台初始化成功')
    ElMessage.success(`🚀 欢迎使用北冥智学教师工作台，${teacherProfile.name}！`)
  } catch (error) {
    console.error('❌ Dashboard initialization error:', error)
  }
  
  loadDashboardData()
  
  // 定期刷新数据
  setInterval(loadDashboardData, 5 * 60 * 1000) // 每5分钟刷新
})

// 监听菜单变化
watch(activeMenu, (newMenu) => {
  console.log('切换到菜单:', newMenu)
})
</script>

<style scoped>
.teacher-dashboard {
  min-height: 100vh;
  background: #f5f7fa;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 30px;
  background: white;
  border-bottom: 1px solid #e5e7eb;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left .dashboard-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 28px;
  font-weight: 700;
  color: #1f2937;
  margin: 0 0 8px;
}

.title-icon {
  color: #3b82f6;
  font-size: 32px;
}

.dashboard-subtitle {
  color: #6b7280;
  font-size: 14px;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 24px;
}

.teacher-info {
  display: flex;
  align-items: center;
  gap: 12px;
}


.teacher-name {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.teacher-title {
  font-size: 13px;
  color: #6b7280;
  margin-top: 2px;
}

.quick-actions {
  display: flex;
  gap: 12px;
}

.dashboard-main {
  display: flex;
  min-height: calc(100vh - 100px);
}

.sidebar {
  width: 280px;
  background: white;
  border-right: 1px solid #e5e7eb;
  box-shadow: 2px 0 4px rgba(0, 0, 0, 0.05);
}

.sidebar-menu {
  border: none;
  padding: 20px 0;
}

.sidebar-menu .el-menu-item,
.sidebar-menu .el-sub-menu__title {
  height: 50px;
  line-height: 50px;
  padding-left: 30px !important;
  margin: 4px 16px;
  border-radius: 8px;
  border: none;
}

.sidebar-menu .el-menu-item.is-active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.sidebar-menu .el-menu-item:hover {
  background: #f3f4f6;
  color: #3b82f6;
}

.content-area {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
}

.overview-section {
  space-y: 32px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  margin-bottom: 40px;
}

.metric-card {
  display: flex;
  align-items: center;
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.metric-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
  margin-right: 20px;
}

.metric-card.total-students .metric-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.metric-card.active-projects .metric-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.metric-card.avg-efficiency .metric-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.metric-card.pending-tasks .metric-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.metric-content {
  flex: 1;
}

.metric-value {
  font-size: 32px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1;
  margin-bottom: 8px;
}

.metric-label {
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 8px;
}

.metric-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  font-weight: 600;
}

.metric-trend.positive {
  color: #10b981;
}

.metric-trend.negative {
  color: #ef4444;
}

.metric-trend.neutral {
  color: #6b7280;
}

.quick-access-section {
  margin-bottom: 40px;
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e5e7eb;
}

.quick-access-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.quick-access-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 32px 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;
}

.quick-access-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
}

.quick-access-card .card-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: white;
  margin-bottom: 16px;
}

.quick-access-card h4 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.quick-access-card p {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
  line-height: 1.4;
}

.activity-notification-section {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 32px;
}

.recent-activities,
.notifications {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.activity-list,
.notification-list {
  space-y: 16px;
}

.activity-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 8px;
  transition: background 0.2s ease;
}

.activity-item:hover {
  background: #f3f4f6;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: white;
  flex-shrink: 0;
}

.activity-icon.student_progress {
  background: #10b981;
}

.activity-icon.project_update {
  background: #3b82f6;
}

.activity-icon.ai_recommendation {
  background: #8b5cf6;
}

.activity-icon.collaboration {
  background: #f59e0b;
}

.activity-title {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 4px;
}

.activity-description {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 4px;
}

.activity-time {
  font-size: 12px;
  color: #9ca3af;
}

.notification-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  margin-bottom: 12px;
  transition: all 0.2s ease;
}

.notification-item.unread {
  background: #eff6ff;
  border-color: #3b82f6;
}

.notification-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.notification-title {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 4px;
}

.notification-message {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 4px;
  line-height: 1.4;
}

.notification-time {
  font-size: 12px;
  color: #9ca3af;
}

.notification-actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.notification-badge {
  margin-left: 12px;
}

.coming-soon {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 500px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .metrics-grid,
  .quick-access-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .activity-notification-section {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-header {
    flex-direction: column;
    gap: 16px;
    padding: 20px;
  }
  
  .dashboard-main {
    flex-direction: column;
  }
  
  .sidebar {
    width: 100%;
    height: auto;
  }
  
  .metrics-grid,
  .quick-access-grid {
    grid-template-columns: 1fr;
  }
  
  .content-area {
    padding: 20px;
  }
}

/* 动画效果 */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.metric-card,
.quick-access-card,
.activity-item,
.notification-item {
  animation: fadeInUp 0.3s ease forwards;
}

.metric-card:nth-child(2) { animation-delay: 0.1s; }
.metric-card:nth-child(3) { animation-delay: 0.2s; }
.metric-card:nth-child(4) { animation-delay: 0.3s; }

.quick-access-card:nth-child(2) { animation-delay: 0.1s; }
.quick-access-card:nth-child(3) { animation-delay: 0.2s; }
.quick-access-card:nth-child(4) { animation-delay: 0.3s; }
</style>