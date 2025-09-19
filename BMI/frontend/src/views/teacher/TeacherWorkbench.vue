<template>
  <div class="teacher-workbench">
    <!-- 智能工作台头部 -->
    <div class="workbench-header">
      <div class="welcome-section">
        <div class="welcome-message">
          <h1 class="greeting">
            <span class="greeting-time">{{ greetingTime }}</span>，{{ teacherProfile.name }}
          </h1>
          <p class="date-info">
            {{ formatCurrentDate() }} · {{ formatCurrentTime() }}
          </p>
        </div>
        <div class="weather-widget">
          <el-icon class="weather-icon"><Sunny /></el-icon>
          <span class="temperature">22°C</span>
          <span class="weather-desc">晴朗</span>
        </div>
      </div>
    </div>

    <!-- 核心指标概览 -->
    <div class="metrics-overview">
      <h2 class="section-title">今日概览</h2>
      <div class="metrics-grid">
        <div class="metric-card students">
          <div class="metric-icon">
            <el-icon><User /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">{{ dashboardStats.totalStudents }}</div>
            <div class="metric-label">管理学生</div>
            <div class="metric-change positive">↗ +3</div>
          </div>
        </div>

        <div class="metric-card efficiency">
          <div class="metric-icon">
            <el-icon><TrendCharts /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">{{ (dashboardStats.avgEfficiency * 100).toFixed(0) }}%</div>
            <div class="metric-label">平均效率</div>
            <div class="metric-change positive">↗ +5.2%</div>
          </div>
        </div>

        <div class="metric-card alerts">
          <div class="metric-icon">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">{{ dashboardStats.pendingTasks }}</div>
            <div class="metric-label">需要关注</div>
            <div class="metric-change neutral">—</div>
          </div>
        </div>

        <div class="metric-card projects">
          <div class="metric-icon">
            <el-icon><Files /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">{{ dashboardStats.activeProjects }}</div>
            <div class="metric-label">进行项目</div>
            <div class="metric-change positive">↗ +2</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 今日优先级面板 -->
    <div class="priority-panel">
      <h2 class="section-title">
        <el-icon><Star /></el-icon>
        今日重点
      </h2>
      <div class="priority-grid">
        <div class="priority-item urgent">
          <div class="priority-badge">紧急</div>
          <div class="priority-content">
            <h3>张小明数学成绩持续下降</h3>
            <p>连续3次作业成绩低于70分，建议立即关注</p>
            <div class="priority-actions">
              <el-button type="danger" size="small" @click="navigateToMonitoring">查看详情</el-button>
              <el-button size="small">联系家长</el-button>
            </div>
          </div>
        </div>

        <div class="priority-item important">
          <div class="priority-badge">重要</div>
          <div class="priority-content">
            <h3>跨学科项目"环保创新"进度检查</h3>
            <p>项目截止还有3天，当前完成度65%</p>
            <div class="priority-actions">
              <el-button type="warning" size="small" @click="navigateToCollaboration">项目管理</el-button>
            </div>
          </div>
        </div>

        <div class="priority-item normal">
          <div class="priority-badge">提醒</div>
          <div class="priority-content">
            <h3>本周课程规划需要更新</h3>
            <p>下周一开始新单元，需要准备教学材料</p>
            <div class="priority-actions">
              <el-button type="primary" size="small" @click="navigateToTeachingStudio">课程设计</el-button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- AI智能推荐 -->
    <div class="ai-recommendations-section">
      <SmartRecommendations
        :class-id="currentClassId"
        :time-range="'7d'"
        :auto-refresh="true"
        :max-recommendations="6"
        @recommendation-applied="handleRecommendationApplied"
        @recommendation-dismissed="handleRecommendationDismissed"
        @refresh-requested="handleAIRefreshRequested"
      />
    </div>

    <!-- 快速操作中心 -->
    <div class="quick-actions-center">
      <h2 class="section-title">快速操作</h2>
      <div class="actions-grid">
        <div class="action-category">
          <h3 class="category-title">成长陪伴</h3>
          <div class="action-buttons">
            <el-button 
              type="primary" 
              class="action-btn"
              @click="navigateToMonitoring"
            >
              <el-icon><Monitor /></el-icon>
              学生状态
            </el-button>
            <el-button 
              class="action-btn"
              @click="navigateToMonitoring"
            >
              <el-icon><DataAnalysis /></el-icon>
              班级分析
            </el-button>
          </div>
        </div>

        <div class="action-category">
          <h3 class="category-title">教学工作室</h3>
          <div class="action-buttons">
            <el-button 
              type="success"
              class="action-btn"
              @click="navigateToTeachingStudio"
            >
              <el-icon><Document /></el-icon>
              创建课程
            </el-button>
            <el-button 
              class="action-btn"
              @click="navigateToTeachingStudio"
            >
              <el-icon><Edit /></el-icon>
              布置作业
            </el-button>
          </div>
        </div>

        <div class="action-category">
          <h3 class="category-title">协作中心</h3>
          <div class="action-buttons">
            <el-button 
              type="warning"
              class="action-btn"
              @click="navigateToCollaboration"
            >
              <el-icon><Connection /></el-icon>
              新建项目
            </el-button>
            <el-button 
              class="action-btn"
              @click="navigateToCollaboration"
            >
              <el-icon><ChatDotSquare /></el-icon>
              团队沟通
            </el-button>
          </div>
        </div>

        <div class="action-category">
          <h3 class="category-title">数据洞察</h3>
          <div class="action-buttons">
            <el-button 
              type="info"
              class="action-btn"
              @click="navigateToInsights"
            >
              <el-icon><PieChart /></el-icon>
              生成报告
            </el-button>
            <el-button 
              class="action-btn"
              @click="navigateToInsights"
            >
              <el-icon><TrendCharts /></el-icon>
              趋势分析
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 最近活动 -->
    <div class="recent-activities">
      <h2 class="section-title">最近活动</h2>
      <div class="activity-timeline">
        <div 
          v-for="activity in recentActivities" 
          :key="activity.id" 
          class="activity-item"
        >
          <div class="activity-time">{{ formatActivityTime(activity.time) }}</div>
          <div class="activity-icon" :class="activity.type">
            <el-icon>
              <component :is="getActivityIcon(activity.type)" />
            </el-icon>
          </div>
          <div class="activity-content">
            <h4 class="activity-title">{{ activity.title }}</h4>
            <p class="activity-desc">{{ activity.description }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'
import SmartRecommendations from '@/components/ai/SmartRecommendations.vue'
import type { AIRecommendation } from '@/services/aiService'
import { 
  User, TrendCharts, Warning, Files, Star, Monitor, DataAnalysis,
  Document, Edit, Connection, ChatDotSquare, PieChart, Sunny
} from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()

// 教师资料
const teacherProfile = reactive({
  id: '',
  name: '教师',
  avatar: '',
  title: '教师'
})

// 仪表板统计
const dashboardStats = reactive({
  totalStudents: 86,
  avgEfficiency: 0.82,
  pendingTasks: 5,
  activeProjects: 3
})

// 最近活动
const recentActivities = ref([
  {
    id: '1',
    type: 'student_progress',
    title: '学生李小红完成作业',
    description: '数学作业得分95分，表现优秀',
    time: new Date(Date.now() - 30 * 60 * 1000)
  },
  {
    id: '2',
    type: 'ai_recommendation',
    title: 'AI推荐个性化教学方案',
    description: '为3名学习困难学生生成专属学习计划',
    time: new Date(Date.now() - 2 * 60 * 60 * 1000)
  },
  {
    id: '3',
    type: 'collaboration',
    title: '收到项目协作邀请',
    description: '王老师邀请您参与"科技创新"跨学科项目',
    time: new Date(Date.now() - 4 * 60 * 60 * 1000)
  }
])

// AI推荐相关数据
const currentClassId = ref('class_001')

// 计算属性
const greetingTime = computed(() => {
  const hour = new Date().getHours()
  if (hour < 12) return '上午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

// 方法
const formatCurrentDate = () => {
  return new Date().toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long'
  })
}

const formatCurrentTime = () => {
  return new Date().toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatActivityTime = (time: Date) => {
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

const getActivityIcon = (type: string) => {
  const iconMap = {
    'student_progress': 'TrendCharts',
    'ai_recommendation': 'Star',
    'collaboration': 'Connection'
  }
  return iconMap[type] || 'Document'
}

// 导航方法
const navigateToMonitoring = () => {
  router.push('/teacher/monitoring')
}

const navigateToTeachingStudio = () => {
  router.push('/teacher/teaching-studio')
}

const navigateToCollaboration = () => {
  router.push('/teacher/collaboration')
}

const navigateToInsights = () => {
  router.push('/teacher/insights')
}

// AI推荐处理方法
const handleRecommendationApplied = (recommendation: AIRecommendation) => {
  console.log('应用推荐:', recommendation)
  ElMessage.success(`已应用推荐: ${recommendation.title}`)
  
  // 添加到活动记录
  recentActivities.value.unshift({
    id: `activity_${Date.now()}`,
    type: 'ai_recommendation',
    title: `应用AI建议: ${recommendation.title}`,
    description: recommendation.description,
    time: new Date()
  })
}

const handleRecommendationDismissed = (recommendation: AIRecommendation) => {
  console.log('忽略推荐:', recommendation)
  ElMessage.info(`已忽略推荐: ${recommendation.title}`)
}

const handleAIRefreshRequested = () => {
  console.log('AI推荐刷新请求')
  ElMessage.info('正在刷新AI推荐...')
}

// 生命周期
onMounted(async () => {
  // 初始化教师资料
  const authUser = authStore.user
  if (authUser) {
    Object.assign(teacherProfile, {
      id: authUser.id || '',
      name: authUser.user_metadata?.full_name || authUser.email?.split('@')[0] || '教师',
      title: authUser.user_metadata?.role || '教师',
      avatar: authUser.user_metadata?.avatar_url || ''
    })
  }
})
</script>

<style scoped>
.teacher-workbench {
  padding: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  color: white;
}

.workbench-header {
  margin-bottom: 32px;
}

.welcome-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
  backdrop-filter: blur(10px);
}

.greeting {
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 8px 0;
}

.greeting-time {
  color: #fbbf24;
}

.date-info {
  font-size: 1rem;
  opacity: 0.9;
  margin: 0;
}

.weather-widget {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.2);
  padding: 12px 16px;
  border-radius: 12px;
}

.weather-icon {
  font-size: 1.5rem;
  color: #fbbf24;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 20px 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.metrics-overview {
  margin-bottom: 32px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.metric-card {
  display: flex;
  align-items: center;
  gap: 16px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 16px;
  padding: 24px;
  backdrop-filter: blur(10px);
  transition: transform 0.3s ease;
}

.metric-card:hover {
  transform: translateY(-4px);
}

.metric-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  background: rgba(255, 255, 255, 0.2);
}

.metric-value {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 4px;
}

.metric-label {
  font-size: 0.875rem;
  opacity: 0.8;
  margin-bottom: 4px;
}

.metric-change {
  font-size: 0.75rem;
  font-weight: 600;
}

.metric-change.positive {
  color: #10b981;
}

.metric-change.neutral {
  color: #9ca3af;
}

.priority-panel {
  margin-bottom: 32px;
}

.priority-grid {
  display: grid;
  gap: 16px;
}

.priority-item {
  display: flex;
  gap: 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 20px;
  backdrop-filter: blur(10px);
}

.priority-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
  height: fit-content;
}

.priority-item.urgent .priority-badge {
  background: #ef4444;
  color: white;
}

.priority-item.important .priority-badge {
  background: #f59e0b;
  color: white;
}

.priority-item.normal .priority-badge {
  background: #3b82f6;
  color: white;
}

.priority-content h3 {
  font-size: 1.125rem;
  font-weight: 600;
  margin: 0 0 8px 0;
}

.priority-content p {
  font-size: 0.875rem;
  opacity: 0.8;
  margin: 0 0 12px 0;
}

.priority-actions {
  display: flex;
  gap: 8px;
}

.quick-actions-center {
  margin-bottom: 32px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.action-category {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 20px;
  backdrop-filter: blur(10px);
}

.category-title {
  font-size: 1rem;
  font-weight: 600;
  margin: 0 0 16px 0;
  text-align: center;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.action-btn {
  width: 100%;
  justify-content: flex-start;
  gap: 8px;
}

.recent-activities {
  margin-bottom: 32px;
}

.activity-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-item {
  display: grid;
  grid-template-columns: 100px 40px 1fr;
  gap: 16px;
  align-items: center;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 16px;
  backdrop-filter: blur(10px);
}

.activity-time {
  font-size: 0.75rem;
  opacity: 0.7;
  text-align: right;
}

.activity-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
}

.activity-icon.student_progress {
  background: #10b981;
}

.activity-icon.ai_recommendation {
  background: #8b5cf6;
}

.activity-icon.collaboration {
  background: #f59e0b;
}

.activity-title {
  font-size: 0.875rem;
  font-weight: 600;
  margin: 0 0 4px 0;
}

.activity-desc {
  font-size: 0.75rem;
  opacity: 0.8;
  margin: 0;
}

/* AI推荐组件样式 */
.ai-recommendations-section {
  margin-bottom: 32px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .metrics-grid,
  .actions-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .teacher-workbench {
    padding: 16px;
  }
  
  .metrics-grid,
  .actions-grid {
    grid-template-columns: 1fr;
  }
  
  .welcome-section {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }
  
  .activity-item {
    grid-template-columns: 1fr;
    text-align: center;
  }
}
</style>