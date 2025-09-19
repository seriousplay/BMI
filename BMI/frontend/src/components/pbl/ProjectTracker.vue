<template>
  <div class="project-tracker">
    <div class="tracker-layout">
      <!-- 左侧：项目进度概览 -->
      <div class="left-panel">
        <!-- 整体进度卡片 -->
        <div class="section">
          <h4 class="section-title">项目整体进度</h4>
          
          <div class="progress-overview-card">
            <div class="progress-header">
              <div class="project-info">
                <h5 class="project-title">{{ project.title }}</h5>
                <div class="project-status">
                  <el-tag :type="getStatusColor(project.status)">
                    {{ getStatusLabel(project.status) }}
                  </el-tag>
                  <span class="timeline-info">
                    {{ getDaysRemaining() }}天剩余
                  </span>
                </div>
              </div>
              
              <div class="progress-circle">
                <el-progress 
                  type="circle"
                  :percentage="overallProgress"
                  :width="80"
                  :color="getProgressColor(overallProgress)"
                />
              </div>
            </div>
            
            <div class="progress-metrics">
              <div class="metric-item">
                <div class="metric-value">{{ completedPhases }}/{{ totalPhases }}</div>
                <div class="metric-label">阶段完成</div>
              </div>
              <div class="metric-item">
                <div class="metric-value">{{ completedMilestones }}/{{ totalMilestones }}</div>
                <div class="metric-label">里程碑</div>
              </div>
              <div class="metric-item">
                <div class="metric-value">{{ activeGroups }}</div>
                <div class="metric-label">活跃小组</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 阶段进度 -->
        <div class="section">
          <h4 class="section-title">阶段进度详情</h4>
          
          <div class="phases-progress">
            <div 
              v-for="(phase, index) in project.phases"
              :key="phase.id"
              class="phase-progress-item"
              :class="{ active: currentPhaseIndex === index }"
              @click="setCurrentPhase(index)"
            >
              <div class="phase-header">
                <div class="phase-info">
                  <div class="phase-name">{{ phase.name }}</div>
                  <div class="phase-status">
                    <el-tag size="small" :type="getPhaseStatusColor(phase.status)">
                      {{ getPhaseStatusLabel(phase.status) }}
                    </el-tag>
                  </div>
                </div>
                <div class="phase-progress-value">
                  {{ getPhaseProgress(phase) }}%
                </div>
              </div>
              
              <el-progress 
                :percentage="getPhaseProgress(phase)"
                :color="getPhaseProgressColor(phase)"
                :stroke-width="6"
              />
              
              <div class="phase-meta">
                <span class="activities-count">{{ phase.activities.length }}个活动</span>
                <span class="phase-duration">{{ phase.duration }}天</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 快速操作 -->
        <div class="section">
          <h4 class="section-title">快速操作</h4>
          
          <div class="quick-actions">
            <el-button 
              type="primary"
              :icon="PlayArrow"
              @click="startNextPhase"
              :disabled="!canStartNextPhase()"
            >
              开始下一阶段
            </el-button>
            
            <el-button 
              :icon="Assignment"
              @click="viewMilestones"
            >
              查看里程碑
            </el-button>
            
            <el-button 
              :icon="Group"
              @click="manageGroups"
            >
              管理小组
            </el-button>
            
            <el-button 
              :icon="Analytics"
              @click="generateReport"
            >
              生成报告
            </el-button>
          </div>
        </div>
      </div>

      <!-- 右侧：详细追踪信息 -->
      <div class="right-panel">
        <!-- 当前活动追踪 -->
        <div class="section">
          <h4 class="section-title">
            当前活动追踪
            <el-button 
              @click="refreshActivities"
              type="primary"
              size="small"
              :loading="refreshing"
            >
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </h4>
          
          <div v-if="currentPhase" class="current-activities">
            <div 
              v-for="activity in currentPhase.activities"
              :key="activity.id"
              class="activity-item"
            >
              <div class="activity-header">
                <div class="activity-info">
                  <div class="activity-title">{{ activity.title }}</div>
                  <div class="activity-meta">
                    <el-tag size="small" :type="getActivityStatusColor(activity)">
                      {{ getActivityStatusLabel(activity) }}
                    </el-tag>
                    <span class="activity-duration">{{ activity.duration }}分钟</span>
                  </div>
                </div>
                <div class="activity-progress">
                  <el-progress 
                    type="circle"
                    :percentage="getActivityProgress(activity)"
                    :width="40"
                    :color="getActivityProgressColor(activity)"
                  />
                </div>
              </div>
              
              <div class="activity-groups">
                <div class="groups-header">
                  <span>参与小组进度:</span>
                </div>
                <div class="groups-list">
                  <div 
                    v-for="group in getActivityGroups(activity)"
                    :key="group.id"
                    class="group-progress"
                  >
                    <div class="group-info">
                      <span class="group-name">{{ group.name }}</span>
                      <span class="group-progress-value">{{ group.progress.overallProgress }}%</span>
                    </div>
                    <el-progress 
                      :percentage="group.progress.overallProgress"
                      :stroke-width="4"
                      :color="getGroupProgressColor(group)"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else class="no-current-phase">
            <el-empty description="暂无进行中的阶段" :image-size="100" />
          </div>
        </div>

        <!-- 里程碑追踪 -->
        <div class="section">
          <h4 class="section-title">里程碑追踪</h4>
          
          <div class="milestones-tracking">
            <div class="milestones-timeline">
              <div 
                v-for="milestone in upcomingMilestones"
                :key="milestone.id"
                class="milestone-item"
                :class="getMilestoneClass(milestone)"
              >
                <div class="milestone-marker">
                  <el-icon v-if="milestone.status === 'completed'">
                    <Check />
                  </el-icon>
                  <el-icon v-else-if="milestone.status === 'overdue'">
                    <Warning />
                  </el-icon>
                  <div v-else class="milestone-dot"></div>
                </div>
                
                <div class="milestone-content">
                  <div class="milestone-header">
                    <span class="milestone-title">{{ milestone.title }}</span>
                    <el-tag size="small" :type="getMilestoneTagColor(milestone.status)">
                      {{ getMilestoneStatusLabel(milestone.status) }}
                    </el-tag>
                  </div>
                  
                  <div class="milestone-desc">{{ milestone.description }}</div>
                  
                  <div class="milestone-meta">
                    <span class="milestone-date">
                      截止: {{ formatDate(milestone.dueDate) }}
                    </span>
                    <span class="milestone-submissions">
                      {{ milestone.submittedGroups.length }}/{{ totalGroups }}组已提交
                    </span>
                  </div>
                  
                  <div v-if="milestone.status !== 'completed'" class="milestone-progress">
                    <el-progress 
                      :percentage="getMilestoneProgress(milestone)"
                      :color="getMilestoneProgressColor(milestone)"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 风险预警 -->
        <div class="section">
          <h4 class="section-title">
            风险预警
            <el-badge :value="highRiskAlerts.length" :hidden="highRiskAlerts.length === 0" type="danger">
              <el-icon><Warning /></el-icon>
            </el-badge>
          </h4>
          
          <div class="risk-alerts">
            <div 
              v-for="alert in riskAlerts"
              :key="alert.id"
              class="alert-item"
              :class="getRiskLevelClass(alert.level)"
            >
              <div class="alert-icon">
                <el-icon v-if="alert.level === 'high'"><WarningFilled /></el-icon>
                <el-icon v-else-if="alert.level === 'medium'"><Warning /></el-icon>
                <el-icon v-else><InfoFilled /></el-icon>
              </div>
              
              <div class="alert-content">
                <div class="alert-title">{{ alert.title }}</div>
                <div class="alert-desc">{{ alert.description }}</div>
                <div class="alert-meta">
                  <span class="alert-time">{{ formatTimeAgo(alert.createdAt) }}</span>
                  <el-button @click="handleAlert(alert)" type="primary" link size="small">
                    处理
                  </el-button>
                </div>
              </div>
            </div>
            
            <div v-if="riskAlerts.length === 0" class="no-alerts">
              <el-result 
                icon="success"
                title="一切正常"
                sub-title="项目进展顺利，暂无风险预警"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { 
  PlayArrow, Assignment, Group, Analytics, Refresh, 
  Check, Warning, WarningFilled, InfoFilled 
} from '@element-plus/icons-vue'
import type { PBLProject, ProjectPhase, Milestone, StudentGroup } from '@/types'

// Props
const props = defineProps<{
  project: PBLProject
}>()

// 响应式数据
const currentPhaseIndex = ref(0)
const refreshing = ref(false)
const riskAlerts = ref<any[]>([])

// 模拟数据
const mockAlerts = [
  {
    id: 'alert1',
    level: 'high',
    title: '第3小组进度严重滞后',
    description: '该小组当前进度仅为35%，远低于预期进度，建议及时介入指导',
    createdAt: new Date().toISOString(),
    type: 'progress_delay'
  },
  {
    id: 'alert2',
    level: 'medium',
    title: '环保调研里程碑即将逾期',
    description: '距离提交截止时间还有2天，目前仅有60%的小组完成提交',
    createdAt: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
    type: 'milestone_risk'
  }
]

// 计算属性
const overallProgress = computed(() => {
  const totalPhases = props.project.phases.length
  if (totalPhases === 0) return 0
  
  const completedProgress = props.project.phases.reduce((sum, phase) => {
    return sum + getPhaseProgress(phase)
  }, 0)
  
  return Math.round(completedProgress / totalPhases)
})

const completedPhases = computed(() => {
  return props.project.phases.filter(phase => phase.status === 'completed').length
})

const totalPhases = computed(() => {
  return props.project.phases.length
})

const completedMilestones = computed(() => {
  return props.project.milestones.filter(m => m.status === 'completed').length
})

const totalMilestones = computed(() => {
  return props.project.milestones.length
})

const activeGroups = computed(() => {
  return props.project.studentGroups.filter(group => 
    group.progress.lastActivity && 
    new Date(group.progress.lastActivity) > new Date(Date.now() - 24 * 60 * 60 * 1000)
  ).length
})

const totalGroups = computed(() => {
  return props.project.studentGroups.length
})

const currentPhase = computed(() => {
  return props.project.phases[currentPhaseIndex.value] || null
})

const upcomingMilestones = computed(() => {
  return props.project.milestones
    .filter(m => m.status !== 'completed')
    .sort((a, b) => new Date(a.dueDate).getTime() - new Date(b.dueDate).getTime())
    .slice(0, 5)
})

const highRiskAlerts = computed(() => {
  return riskAlerts.value.filter(alert => alert.level === 'high')
})

// 方法
const getStatusColor = (status: string) => {
  const colors = {
    draft: 'info',
    active: 'success',
    completed: '',
    archived: 'warning',
    paused: 'info'
  }
  return colors[status as keyof typeof colors] || ''
}

const getStatusLabel = (status: string) => {
  const labels = {
    draft: '草稿',
    active: '进行中',
    completed: '已完成',
    archived: '已归档',
    paused: '暂停'
  }
  return labels[status as keyof typeof labels] || status
}

const getDaysRemaining = () => {
  if (!props.project.timeline?.endDate) return 0
  
  const endDate = new Date(props.project.timeline.endDate)
  const today = new Date()
  const diffTime = endDate.getTime() - today.getTime()
  return Math.max(0, Math.ceil(diffTime / (1000 * 60 * 60 * 24)))
}

const getProgressColor = (progress: number) => {
  if (progress >= 80) return '#67c23a'
  if (progress >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getPhaseProgress = (phase: ProjectPhase) => {
  // 模拟计算阶段进度
  if (phase.status === 'completed') return 100
  if (phase.status === 'not_started') return 0
  
  // 根据活动完成情况计算进度
  const totalActivities = phase.activities.length
  if (totalActivities === 0) return 0
  
  const completedActivities = Math.floor(Math.random() * totalActivities)
  return Math.round((completedActivities / totalActivities) * 100)
}

const getPhaseStatusColor = (status: string) => {
  const colors = {
    not_started: 'info',
    in_progress: 'warning',
    completed: 'success',
    blocked: 'danger'
  }
  return colors[status as keyof typeof colors] || ''
}

const getPhaseStatusLabel = (status: string) => {
  const labels = {
    not_started: '未开始',
    in_progress: '进行中',
    completed: '已完成',
    blocked: '受阻'
  }
  return labels[status as keyof typeof labels] || status
}

const getPhaseProgressColor = (phase: ProjectPhase) => {
  const progress = getPhaseProgress(phase)
  return getProgressColor(progress)
}

const getActivityProgress = (activity: any) => {
  // 模拟活动进度
  return Math.floor(Math.random() * 100)
}

const getActivityStatusColor = (activity: any) => {
  const progress = getActivityProgress(activity)
  if (progress === 100) return 'success'
  if (progress > 50) return 'warning'
  return ''
}

const getActivityStatusLabel = (activity: any) => {
  const progress = getActivityProgress(activity)
  if (progress === 100) return '已完成'
  if (progress > 0) return '进行中'
  return '未开始'
}

const getActivityProgressColor = (activity: any) => {
  return getProgressColor(getActivityProgress(activity))
}

const getActivityGroups = (activity: any) => {
  // 返回参与该活动的小组
  return props.project.studentGroups.slice(0, 3) // 模拟返回前3个小组
}

const getGroupProgressColor = (group: StudentGroup) => {
  return getProgressColor(group.progress.overallProgress)
}

const getMilestoneClass = (milestone: Milestone) => {
  return {
    'milestone-completed': milestone.status === 'completed',
    'milestone-overdue': milestone.status === 'overdue',
    'milestone-urgent': isUrgent(milestone)
  }
}

const getMilestoneTagColor = (status: string) => {
  const colors = {
    pending: 'info',
    in_progress: 'warning',
    completed: 'success',
    overdue: 'danger'
  }
  return colors[status as keyof typeof colors] || ''
}

const getMilestoneStatusLabel = (status: string) => {
  const labels = {
    pending: '待开始',
    in_progress: '进行中',
    completed: '已完成',
    overdue: '已逾期'
  }
  return labels[status as keyof typeof labels] || status
}

const getMilestoneProgress = (milestone: Milestone) => {
  return Math.round((milestone.submittedGroups.length / totalGroups.value) * 100)
}

const getMilestoneProgressColor = (milestone: Milestone) => {
  const progress = getMilestoneProgress(milestone)
  if (milestone.status === 'overdue') return '#f56c6c'
  return getProgressColor(progress)
}

const isUrgent = (milestone: Milestone) => {
  if (milestone.status === 'completed') return false
  
  const dueDate = new Date(milestone.dueDate)
  const today = new Date()
  const daysUntilDue = Math.ceil((dueDate.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
  
  return daysUntilDue <= 3 && daysUntilDue >= 0
}

const getRiskLevelClass = (level: string) => {
  return {
    'alert-high': level === 'high',
    'alert-medium': level === 'medium',
    'alert-low': level === 'low'
  }
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString('zh-CN')
}

const formatTimeAgo = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diffInHours = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60))
  
  if (diffInHours < 1) return '刚刚'
  if (diffInHours < 24) return `${diffInHours}小时前`
  
  const diffInDays = Math.floor(diffInHours / 24)
  return `${diffInDays}天前`
}

// 操作方法
const setCurrentPhase = (index: number) => {
  currentPhaseIndex.value = index
}

const canStartNextPhase = () => {
  const currentPhase = props.project.phases[currentPhaseIndex.value]
  return currentPhase && currentPhase.status === 'completed' && 
         currentPhaseIndex.value < props.project.phases.length - 1
}

const startNextPhase = () => {
  if (canStartNextPhase()) {
    currentPhaseIndex.value++
    // 这里可以添加启动下一阶段的逻辑
  }
}

const refreshActivities = async () => {
  refreshing.value = true
  
  try {
    // 模拟刷新
    await new Promise(resolve => setTimeout(resolve, 1000))
    // 这里可以添加实际的数据刷新逻辑
  } finally {
    refreshing.value = false
  }
}

const viewMilestones = () => {
  // 查看里程碑详情
  console.log('查看里程碑')
}

const manageGroups = () => {
  // 管理小组
  console.log('管理小组')
}

const generateReport = () => {
  // 生成报告
  console.log('生成报告')
}

const handleAlert = (alert: any) => {
  // 处理预警
  console.log('处理预警:', alert)
  const index = riskAlerts.value.findIndex(a => a.id === alert.id)
  if (index > -1) {
    riskAlerts.value.splice(index, 1)
  }
}

// 生命周期
onMounted(() => {
  // 加载模拟预警数据
  riskAlerts.value = [...mockAlerts]
  
  // 设置当前活跃阶段
  const activePhaseIndex = props.project.phases.findIndex(phase => 
    phase.status === 'in_progress'
  )
  if (activePhaseIndex !== -1) {
    currentPhaseIndex.value = activePhaseIndex
  }
})
</script>

<style scoped>
.project-tracker {
  padding: 24px;
}

.tracker-layout {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 32px;
  min-height: 600px;
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-overview-card {
  padding: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  color: white;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.project-title {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
}

.project-status {
  display: flex;
  align-items: center;
  gap: 12px;
}

.timeline-info {
  font-size: 14px;
  opacity: 0.9;
}

.progress-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.metric-item {
  text-align: center;
  padding: 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.metric-value {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 4px;
}

.metric-label {
  font-size: 12px;
  opacity: 0.8;
}

.phases-progress {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.phase-progress-item {
  padding: 16px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.phase-progress-item:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.phase-progress-item.active {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.phase-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.phase-info {
  flex: 1;
}

.phase-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.phase-progress-value {
  font-size: 18px;
  font-weight: 600;
  color: var(--el-color-primary);
}

.phase-meta {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: #666;
  margin-top: 12px;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.current-activities {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-height: 400px;
  overflow-y: auto;
}

.activity-item {
  padding: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  background: #fafafa;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.activity-info {
  flex: 1;
}

.activity-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.activity-meta {
  display: flex;
  gap: 12px;
  align-items: center;
}

.activity-duration {
  font-size: 14px;
  color: #666;
}

.activity-groups {
  margin-top: 16px;
}

.groups-header {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
}

.groups-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.group-progress {
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
}

.group-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.group-name {
  font-size: 14px;
  color: #333;
}

.group-progress-value {
  font-size: 14px;
  font-weight: 600;
  color: var(--el-color-primary);
}

.milestones-tracking {
  max-height: 400px;
  overflow-y: auto;
}

.milestones-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.milestone-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.milestone-item.milestone-urgent {
  background: rgba(255, 193, 7, 0.1);
  border-left: 4px solid #ffc107;
}

.milestone-item.milestone-overdue {
  background: rgba(245, 108, 108, 0.1);
  border-left: 4px solid #f56c6c;
}

.milestone-marker {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--el-color-primary);
  color: white;
  flex-shrink: 0;
}

.milestone-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: currentColor;
}

.milestone-content {
  flex: 1;
}

.milestone-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.milestone-title {
  font-weight: 600;
  color: #333;
}

.milestone-desc {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
  margin-bottom: 12px;
}

.milestone-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.risk-alerts {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
}

.alert-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  border-radius: 8px;
  border-left: 4px solid;
}

.alert-item.alert-high {
  background: rgba(245, 108, 108, 0.1);
  border-left-color: #f56c6c;
}

.alert-item.alert-medium {
  background: rgba(255, 193, 7, 0.1);
  border-left-color: #ffc107;
}

.alert-item.alert-low {
  background: rgba(23, 162, 184, 0.1);
  border-left-color: #17a2b8;
}

.alert-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  color: inherit;
}

.alert-content {
  flex: 1;
}

.alert-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.alert-desc {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
  margin-bottom: 8px;
}

.alert-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.alert-time {
  font-size: 12px;
  color: #999;
}

.no-current-phase,
.no-alerts {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .tracker-layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
}

@media (max-width: 768px) {
  .progress-header {
    flex-direction: column;
    gap: 16px;
  }
  
  .progress-metrics {
    grid-template-columns: 1fr;
  }
  
  .phase-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .milestone-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .milestone-meta {
    flex-direction: column;
    gap: 4px;
  }
}
</style>