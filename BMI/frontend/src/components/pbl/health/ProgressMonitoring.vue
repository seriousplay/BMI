<template>
  <div class="progress-monitoring">
    <div class="monitoring-header">
      <h3>进度监控</h3>
      <div class="header-controls">
        <el-select v-model="selectedProject" placeholder="选择项目" size="small">
          <el-option label="全部项目" value="all" />
          <el-option label="环保调研" value="env-research" />
          <el-option label="历史探究" value="history-study" />
        </el-select>
        <el-button-group size="small">
          <el-button :type="viewMode === 'timeline' ? 'primary' : ''" @click="viewMode = 'timeline'">
            时间线
          </el-button>
          <el-button :type="viewMode === 'overview' ? 'primary' : ''" @click="viewMode = 'overview'">
            概览
          </el-button>
        </el-button-group>
      </div>
    </div>

    <div class="monitoring-content">
      <!-- 概览模式 -->
      <div v-if="viewMode === 'overview'" class="overview-grid">
        <!-- 整体进度卡片 -->
        <div class="progress-card main-progress">
          <div class="card-header">
            <h4>整体进度</h4>
            <el-tag :type="getProgressStatus(overallProgress).type" size="small">
              {{ getProgressStatus(overallProgress).text }}
            </el-tag>
          </div>
          <div class="progress-content">
            <div class="progress-circle">
              <el-progress 
                type="circle"
                :percentage="overallProgress"
                :width="120"
                :color="getProgressColor(overallProgress)"
              >
                <template #default="{ percentage }">
                  <span class="progress-text">{{ percentage }}%</span>
                </template>
              </el-progress>
            </div>
            <div class="progress-details">
              <div class="detail-item">
                <span class="detail-label">已完成里程碑</span>
                <span class="detail-value">{{ completedMilestones }}/{{ totalMilestones }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">预计完成时间</span>
                <span class="detail-value">{{ estimatedCompletion }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">延期风险</span>
                <span class="detail-value" :class="delayRisk.level">{{ delayRisk.text }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 阶段进度卡片 -->
        <div class="progress-card phase-progress">
          <div class="card-header">
            <h4>阶段进度</h4>
            <el-icon class="header-icon"><Operation /></el-icon>
          </div>
          <div class="phase-list">
            <div v-for="phase in projectPhases" :key="phase.id" class="phase-item">
              <div class="phase-header">
                <span class="phase-name">{{ phase.name }}</span>
                <span class="phase-status" :class="phase.status">{{ getPhaseStatusText(phase.status) }}</span>
              </div>
              <div class="phase-progress">
                <el-progress 
                  :percentage="phase.progress"
                  :status="getPhaseProgressStatus(phase.status)"
                  :stroke-width="8"
                />
              </div>
              <div class="phase-meta">
                <span class="phase-duration">{{ phase.duration }}天</span>
                <span class="phase-participants">{{ phase.participants }}人参与</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 关键指标卡片 -->
        <div class="progress-card key-metrics">
          <div class="card-header">
            <h4>关键指标</h4>
            <el-icon class="header-icon"><Odometer /></el-icon>
          </div>
          <div class="metrics-grid">
            <div class="metric-item">
              <div class="metric-icon">⏱️</div>
              <div class="metric-info">
                <div class="metric-label">按时完成率</div>
                <div class="metric-value">{{ metrics.progress.onTimeCompletion }}%</div>
              </div>
            </div>
            <div class="metric-item">
              <div class="metric-icon">⭐</div>
              <div class="metric-info">
                <div class="metric-label">质量评分</div>
                <div class="metric-value">{{ metrics.progress.qualityScore }}分</div>
              </div>
            </div>
            <div class="metric-item">
              <div class="metric-icon">🎯</div>
              <div class="metric-info">
                <div class="metric-label">目标达成率</div>
                <div class="metric-value">{{ goalAchievementRate }}%</div>
              </div>
            </div>
            <div class="metric-item">
              <div class="metric-icon">📈</div>
              <div class="metric-info">
                <div class="metric-label">效率指数</div>
                <div class="metric-value">{{ efficiencyIndex }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 风险预警卡片 -->
        <div class="progress-card risk-alerts">
          <div class="card-header">
            <h4>风险预警</h4>
            <el-icon class="header-icon"><Warning /></el-icon>
          </div>
          <div class="alert-list">
            <div v-for="alert in riskAlerts" :key="alert.id" class="alert-item" :class="alert.level">
              <div class="alert-icon">
                <el-icon v-if="alert.level === 'high'"><WarnTriangleFilled /></el-icon>
                <el-icon v-else-if="alert.level === 'medium'"><Warning /></el-icon>
                <el-icon v-else><InfoFilled /></el-icon>
              </div>
              <div class="alert-content">
                <div class="alert-title">{{ alert.title }}</div>
                <div class="alert-description">{{ alert.description }}</div>
                <div class="alert-suggestion">建议: {{ alert.suggestion }}</div>
              </div>
              <div class="alert-time">{{ alert.time }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 时间线模式 -->
      <div v-else class="timeline-view">
        <div class="timeline-header">
          <div class="timeline-controls">
            <el-date-picker
              v-model="timelineRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              size="small"
            />
            <el-select v-model="timelineFilter" placeholder="筛选类型" size="small">
              <el-option label="全部事件" value="all" />
              <el-option label="里程碑" value="milestone" />
              <el-option label="任务完成" value="task" />
              <el-option label="风险事件" value="risk" />
            </el-select>
          </div>
        </div>
        
        <div class="timeline-container">
          <el-timeline>
            <el-timeline-item
              v-for="event in filteredTimelineEvents"
              :key="event.id"
              :timestamp="event.timestamp"
              :type="getEventType(event.type)"
              :icon="getEventIcon(event.type)"
              :color="getEventColor(event.type)"
            >
              <div class="timeline-event">
                <div class="event-header">
                  <h5 class="event-title">{{ event.title }}</h5>
                  <el-tag :type="getEventTagType(event.type)" size="small">
                    {{ getEventTypeText(event.type) }}
                  </el-tag>
                </div>
                <div class="event-content">
                  <p class="event-description">{{ event.description }}</p>
                  <div v-if="event.participants" class="event-participants">
                    <span class="participants-label">参与者:</span>
                    <el-tag
                      v-for="participant in event.participants"
                      :key="participant"
                      size="small"
                      class="participant-tag"
                    >
                      {{ participant }}
                    </el-tag>
                  </div>
                  <div v-if="event.attachments" class="event-attachments">
                    <span class="attachments-label">相关文件:</span>
                    <el-link
                      v-for="attachment in event.attachments"
                      :key="attachment.name"
                      :href="attachment.url"
                      type="primary"
                      class="attachment-link"
                    >
                      {{ attachment.name }}
                    </el-link>
                  </div>
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { 
  Operation, Odometer, Warning, WarnTriangleFilled, 
  InfoFilled, SuccessFilled, Clock 
} from '@element-plus/icons-vue'
import type { ProjectHealthMetrics } from '@/types'

// Props
const props = defineProps<{
  metrics: ProjectHealthMetrics
}>()

// 响应式数据
const selectedProject = ref('all')
const viewMode = ref<'timeline' | 'overview'>('overview')
const timelineRange = ref<[Date, Date]>([new Date(), new Date()])
const timelineFilter = ref('all')

// 计算属性
const overallProgress = computed(() => {
  return Math.round(
    (props.metrics.progress.onTimeCompletion + props.metrics.progress.qualityScore) / 2
  )
})

const completedMilestones = computed(() => 8)
const totalMilestones = computed(() => 12)
const estimatedCompletion = computed(() => '2024-03-15')

const delayRisk = computed(() => {
  const progress = overallProgress.value
  if (progress >= 80) {
    return { level: 'low', text: '低风险' }
  } else if (progress >= 60) {
    return { level: 'medium', text: '中等风险' }
  } else {
    return { level: 'high', text: '高风险' }
  }
})

const projectPhases = computed(() => [
  {
    id: 1,
    name: '需求分析',
    progress: 100,
    status: 'completed',
    duration: 7,
    participants: 25
  },
  {
    id: 2,
    name: '方案设计',
    progress: 85,
    status: 'active',
    duration: 14,
    participants: 20
  },
  {
    id: 3,
    name: '实施执行',
    progress: 45,
    status: 'active',
    duration: 21,
    participants: 30
  },
  {
    id: 4,
    name: '成果展示',
    progress: 0,
    status: 'pending',
    duration: 7,
    participants: 25
  }
])

const goalAchievementRate = computed(() => 85)
const efficiencyIndex = computed(() => 4.2)

const riskAlerts = computed(() => [
  {
    id: 1,
    level: 'medium',
    title: '部分小组进度滞后',
    description: '第3小组的实施进度比计划慢了15%',
    suggestion: '安排同伴协作或教师介入指导',
    time: '2小时前'
  },
  {
    id: 2,
    level: 'low',
    title: '资源使用率偏低',
    description: '图书馆资源利用率仅为60%',
    suggestion: '引导学生充分利用可用资源',
    time: '1天前'
  }
])

const timelineEvents = computed(() => [
  {
    id: 1,
    timestamp: '2024-01-15 09:00',
    type: 'milestone',
    title: '项目启动会议',
    description: '全体成员参加项目启动会议，明确项目目标和分工',
    participants: ['张老师', '李同学', '王同学', '陈同学']
  },
  {
    id: 2,
    timestamp: '2024-01-18 14:30',
    type: 'task',
    title: '需求调研完成',
    description: '完成了第一阶段的用户需求调研，收集了50份有效问卷',
    participants: ['李同学', '王同学'],
    attachments: [
      { name: '调研报告.pdf', url: '#' },
      { name: '问卷数据.xlsx', url: '#' }
    ]
  },
  {
    id: 3,
    timestamp: '2024-01-20 16:00',
    type: 'risk',
    title: '技术难点发现',
    description: '在原型开发过程中发现了技术实现的复杂性超出预期',
    participants: ['陈同学', '张老师']
  },
  {
    id: 4,
    timestamp: '2024-01-22 10:00',
    type: 'milestone',
    title: '方案评审通过',
    description: '项目方案通过专家评审，可以进入下一阶段',
    participants: ['张老师', '专家组']
  }
])

const filteredTimelineEvents = computed(() => {
  if (timelineFilter.value === 'all') {
    return timelineEvents.value
  }
  return timelineEvents.value.filter(event => event.type === timelineFilter.value)
})

// 方法
const getProgressStatus = (progress: number) => {
  if (progress >= 80) {
    return { type: 'success', text: '顺利进行' }
  } else if (progress >= 60) {
    return { type: 'warning', text: '需要关注' }
  } else {
    return { type: 'danger', text: '存在风险' }
  }
}

const getProgressColor = (progress: number) => {
  if (progress >= 80) return '#67c23a'
  if (progress >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getPhaseStatusText = (status: string) => {
  const statusMap = {
    completed: '已完成',
    active: '进行中',
    pending: '待开始'
  }
  return statusMap[status] || status
}

const getPhaseProgressStatus = (status: string) => {
  if (status === 'completed') return 'success'
  if (status === 'active') return ''
  return ''
}

const getEventType = (type: string) => {
  const typeMap = {
    milestone: 'primary',
    task: 'success',
    risk: 'warning'
  }
  return typeMap[type] || ''
}

const getEventIcon = (type: string) => {
  const iconMap = {
    milestone: SuccessFilled,
    task: InfoFilled,
    risk: Warning
  }
  return iconMap[type] || InfoFilled
}

const getEventColor = (type: string) => {
  const colorMap = {
    milestone: '#409eff',
    task: '#67c23a',
    risk: '#e6a23c'
  }
  return colorMap[type] || '#909399'
}

const getEventTagType = (type: string) => {
  const tagMap = {
    milestone: 'primary',
    task: 'success',
    risk: 'warning'
  }
  return tagMap[type] || ''
}

const getEventTypeText = (type: string) => {
  const textMap = {
    milestone: '里程碑',
    task: '任务',
    risk: '风险'
  }
  return textMap[type] || type
}

onMounted(() => {
  // 初始化时间范围
  const now = new Date()
  const monthAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
  timelineRange.value = [monthAgo, now]
})
</script>

<style scoped>
.progress-monitoring {
  width: 100%;
}

.monitoring-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.monitoring-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.header-controls {
  display: flex;
  gap: 16px;
  align-items: center;
}

/* 概览模式样式 */
.overview-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  grid-template-rows: auto auto;
  gap: 24px;
}

.progress-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f0f0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h4 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.header-icon {
  font-size: 20px;
  color: #409eff;
}

/* 主进度卡片 */
.main-progress {
  grid-column: 1 / 2;
  grid-row: 1 / 2;
}

.progress-content {
  display: flex;
  gap: 32px;
  align-items: center;
}

.progress-circle {
  flex-shrink: 0;
}

.progress-text {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.progress-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.detail-label {
  font-size: 14px;
  color: #666;
}

.detail-value {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.detail-value.low {
  color: #67c23a;
}

.detail-value.medium {
  color: #e6a23c;
}

.detail-value.high {
  color: #f56c6c;
}

/* 阶段进度卡片 */
.phase-progress {
  grid-column: 2 / 3;
  grid-row: 1 / 3;
}

.phase-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.phase-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.phase-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.phase-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.phase-status {
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 4px;
}

.phase-status.completed {
  background: #f0f9ff;
  color: #67c23a;
}

.phase-status.active {
  background: #fef0e6;
  color: #e6a23c;
}

.phase-status.pending {
  background: #f5f5f5;
  color: #909399;
}

.phase-progress {
  margin-bottom: 8px;
}

.phase-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
}

/* 关键指标卡片 */
.key-metrics {
  grid-column: 1 / 2;
  grid-row: 2 / 3;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.metric-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.metric-icon {
  font-size: 24px;
}

.metric-info {
  flex: 1;
}

.metric-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.metric-value {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

/* 风险预警卡片 */
.risk-alerts {
  grid-column: 1 / 3;
  grid-row: 3 / 4;
}

.alert-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.alert-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  border-radius: 12px;
  border-left: 4px solid;
}

.alert-item.high {
  background: #fef2f2;
  border-left-color: #f56c6c;
}

.alert-item.medium {
  background: #fefbf2;
  border-left-color: #e6a23c;
}

.alert-item.low {
  background: #f0f9ff;
  border-left-color: #409eff;
}

.alert-icon {
  flex-shrink: 0;
  margin-top: 2px;
}

.alert-content {
  flex: 1;
}

.alert-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.alert-description {
  font-size: 13px;
  color: #666;
  margin-bottom: 8px;
}

.alert-suggestion {
  font-size: 12px;
  color: #409eff;
  background: rgba(64, 158, 255, 0.1);
  padding: 4px 8px;
  border-radius: 4px;
  display: inline-block;
}

.alert-time {
  font-size: 12px;
  color: #999;
  flex-shrink: 0;
}

/* 时间线模式样式 */
.timeline-view {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.timeline-header {
  margin-bottom: 24px;
}

.timeline-controls {
  display: flex;
  gap: 16px;
  align-items: center;
}

.timeline-container {
  max-height: 600px;
  overflow-y: auto;
}

.timeline-event {
  margin-bottom: 8px;
}

.event-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.event-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.event-content {
  margin-left: 16px;
}

.event-description {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #666;
}

.event-participants, .event-attachments {
  margin-bottom: 8px;
}

.participants-label, .attachments-label {
  font-size: 12px;
  color: #999;
  margin-right: 8px;
}

.participant-tag {
  margin-right: 4px;
}

.attachment-link {
  margin-right: 12px;
  font-size: 12px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .overview-grid {
    grid-template-columns: 1fr;
    grid-template-rows: auto auto auto auto;
  }
  
  .main-progress {
    grid-column: 1;
    grid-row: 1;
  }
  
  .phase-progress {
    grid-column: 1;
    grid-row: 2;
  }
  
  .key-metrics {
    grid-column: 1;
    grid-row: 3;
  }
  
  .risk-alerts {
    grid-column: 1;
    grid-row: 4;
  }
}

@media (max-width: 768px) {
  .monitoring-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-controls {
    justify-content: space-between;
  }
  
  .progress-content {
    flex-direction: column;
    text-align: center;
  }
  
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .alert-item {
    flex-direction: column;
    gap: 8px;
  }
  
  .timeline-controls {
    flex-direction: column;
    gap: 12px;
  }
}
</style>