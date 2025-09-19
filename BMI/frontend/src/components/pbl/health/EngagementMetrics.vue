<template>
  <div class="engagement-metrics">
    <div class="metrics-header">
      <h3>参与度分析</h3>
      <div class="header-actions">
        <el-select v-model="timeRange" placeholder="选择时间范围" size="small">
          <el-option label="近一周" value="week" />
          <el-option label="近一月" value="month" />
          <el-option label="项目全程" value="all" />
        </el-select>
        <el-button @click="refreshData" type="primary" size="small" :loading="loading">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <div class="metrics-grid">
      <!-- 总体参与度概览 -->
      <div class="metric-card overview">
        <div class="card-header">
          <span class="card-title">总体参与度</span>
          <el-icon class="card-icon"><User /></el-icon>
        </div>
        <div class="card-content">
          <div class="main-stat">
            <span class="stat-value">{{ overallEngagement }}%</span>
            <span class="stat-trend" :class="engagementTrend.type">
              <el-icon><ArrowUp v-if="engagementTrend.type === 'up'" /><ArrowDown v-else /></el-icon>
              {{ engagementTrend.value }}%
            </span>
          </div>
          <div class="stat-desc">{{ engagementTrend.description }}</div>
        </div>
      </div>

      <!-- 活跃学生数 -->
      <div class="metric-card active-students">
        <div class="card-header">
          <span class="card-title">活跃学生</span>
          <el-icon class="card-icon"><UserFilled /></el-icon>
        </div>
        <div class="card-content">
          <div class="progress-ring">
            <el-progress 
              type="circle"
              :percentage="activeStudentPercentage"
              :width="80"
              :color="getProgressColor(activeStudentPercentage)"
            />
          </div>
          <div class="progress-info">
            <div class="progress-numbers">
              {{ metrics.engagement.activeStudents }}/{{ metrics.engagement.totalStudents }}
            </div>
            <div class="progress-label">学生参与</div>
          </div>
        </div>
      </div>

      <!-- 参与频率分布 -->
      <div class="metric-card frequency-chart">
        <div class="card-header">
          <span class="card-title">参与频率分布</span>
          <el-icon class="card-icon"><DataAnalysis /></el-icon>
        </div>
        <div class="card-content">
          <div class="frequency-bars">
            <div v-for="freq in frequencyDistribution" :key="freq.label" class="frequency-bar">
              <div class="bar-label">{{ freq.label }}</div>
              <div class="bar-container">
                <div 
                  class="bar-fill" 
                  :style="{ width: `${freq.percentage}%`, backgroundColor: freq.color }"
                ></div>
              </div>
              <div class="bar-value">{{ freq.count }}人</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 互动质量评分 -->
      <div class="metric-card interaction-quality">
        <div class="card-header">
          <span class="card-title">互动质量</span>
          <el-icon class="card-icon"><ChatDotRound /></el-icon>
        </div>
        <div class="card-content">
          <div class="quality-items">
            <div class="quality-item">
              <span class="quality-label">讨论深度</span>
              <el-rate 
                v-model="interactionQuality.discussionDepth" 
                disabled 
                show-score 
                text-color="#ff9900"
                score-template="{value}"
              />
            </div>
            <div class="quality-item">
              <span class="quality-label">协作意愿</span>
              <el-rate 
                v-model="interactionQuality.collaborationWillingness" 
                disabled 
                show-score 
                text-color="#ff9900"
                score-template="{value}"
              />
            </div>
            <div class="quality-item">
              <span class="quality-label">问题提出</span>
              <el-rate 
                v-model="interactionQuality.questionAsking" 
                disabled 
                show-score 
                text-color="#ff9900"
                score-template="{value}"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- 时间分布热力图 -->
      <div class="metric-card time-heatmap">
        <div class="card-header">
          <span class="card-title">活跃时间分布</span>
          <el-icon class="card-icon"><Clock /></el-icon>
        </div>
        <div class="card-content">
          <div class="heatmap-grid">
            <div class="heatmap-labels">
              <div class="day-labels">
                <span v-for="day in daysOfWeek" :key="day" class="day-label">{{ day }}</span>
              </div>
              <div class="hour-labels">
                <span v-for="hour in hoursOfDay" :key="hour" class="hour-label">{{ hour }}</span>
              </div>
            </div>
            <div class="heatmap-cells">
              <div v-for="(day, dayIndex) in timeHeatmapData" :key="dayIndex" class="heatmap-row">
                <div 
                  v-for="(activity, hourIndex) in day" 
                  :key="hourIndex"
                  class="heatmap-cell"
                  :style="{ backgroundColor: getHeatmapColor(activity) }"
                  :title="`${daysOfWeek[dayIndex]} ${hoursOfDay[hourIndex]}:00 - ${activity}次活动`"
                ></div>
              </div>
            </div>
          </div>
          <div class="heatmap-legend">
            <span class="legend-label">活动频次:</span>
            <span class="legend-low">低</span>
            <div class="legend-gradient"></div>
            <span class="legend-high">高</span>
          </div>
        </div>
      </div>

      <!-- 参与趋势图 -->
      <div class="metric-card trend-chart">
        <div class="card-header">
          <span class="card-title">参与趋势</span>
          <el-icon class="card-icon"><TrendCharts /></el-icon>
        </div>
        <div class="card-content">
          <div class="trend-chart-container">
            <svg class="trend-svg" viewBox="0 0 300 150" preserveAspectRatio="xMidYMid meet">
              <!-- 网格线 -->
              <defs>
                <pattern id="grid" width="30" height="15" patternUnits="userSpaceOnUse">
                  <path d="M 30 0 L 0 0 0 15" fill="none" stroke="#f0f0f0" stroke-width="0.5"/>
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill="url(#grid)" />
              
              <!-- 趋势线 -->
              <path 
                :d="trendPath" 
                fill="none" 
                stroke="#409eff" 
                stroke-width="2"
                stroke-linecap="round"
              />
              
              <!-- 数据点 -->
              <circle 
                v-for="(point, index) in trendPoints" 
                :key="index"
                :cx="point.x" 
                :cy="point.y" 
                r="3" 
                fill="#409eff"
              />
            </svg>
          </div>
          <div class="trend-summary">
            <div class="trend-stat">
              <span class="trend-label">平均参与度</span>
              <span class="trend-value">{{ averageEngagement }}%</span>
            </div>
            <div class="trend-stat">
              <span class="trend-label">变化趋势</span>
              <span class="trend-value" :class="trendDirection.type">{{ trendDirection.text }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { 
  Refresh, User, UserFilled, DataAnalysis, 
  ChatDotRound, Clock, TrendCharts, ArrowUp, ArrowDown 
} from '@element-plus/icons-vue'
import type { ProjectHealthMetrics } from '@/types'

// Props
const props = defineProps<{
  metrics: ProjectHealthMetrics
}>()

// 响应式数据
const timeRange = ref('week')
const loading = ref(false)

// 计算属性
const overallEngagement = computed(() => {
  return Math.round(
    (props.metrics.engagement.activeStudents / props.metrics.engagement.totalStudents) * 100
  )
})

const activeStudentPercentage = computed(() => {
  return Math.round(
    (props.metrics.engagement.activeStudents / props.metrics.engagement.totalStudents) * 100
  )
})

const engagementTrend = computed(() => {
  // 模拟趋势数据
  const change = Math.random() > 0.5 ? Math.floor(Math.random() * 10) + 1 : -(Math.floor(Math.random() * 10) + 1)
  return {
    type: change > 0 ? 'up' : 'down',
    value: Math.abs(change),
    description: change > 0 ? '相比上周有所提升' : '相比上周有所下降'
  }
})

const frequencyDistribution = computed(() => {
  // 模拟频率分布数据
  return [
    { label: '高频参与', count: 12, percentage: 40, color: '#67c23a' },
    { label: '中频参与', count: 15, percentage: 50, color: '#e6a23c' },
    { label: '低频参与', count: 8, percentage: 27, color: '#f56c6c' },
    { label: '未参与', count: 3, percentage: 10, color: '#909399' }
  ]
})

const interactionQuality = computed(() => {
  return {
    discussionDepth: 4.2,
    collaborationWillingness: 3.8,
    questionAsking: 4.0
  }
})

const daysOfWeek = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
const hoursOfDay = ['8', '10', '12', '14', '16', '18', '20']

const timeHeatmapData = computed(() => {
  // 生成模拟热力图数据
  return Array.from({ length: 7 }, () => 
    Array.from({ length: 7 }, () => Math.floor(Math.random() * 20))
  )
})

const trendPoints = computed(() => {
  // 生成趋势图数据点
  const points = []
  for (let i = 0; i < 10; i++) {
    points.push({
      x: (i * 30) + 15,
      y: 120 - (Math.random() * 60 + 30)
    })
  }
  return points
})

const trendPath = computed(() => {
  if (trendPoints.value.length === 0) return ''
  
  let path = `M ${trendPoints.value[0].x} ${trendPoints.value[0].y}`
  for (let i = 1; i < trendPoints.value.length; i++) {
    path += ` L ${trendPoints.value[i].x} ${trendPoints.value[i].y}`
  }
  return path
})

const averageEngagement = computed(() => {
  return Math.round(trendPoints.value.reduce((sum, point) => sum + (120 - point.y), 0) / trendPoints.value.length)
})

const trendDirection = computed(() => {
  if (trendPoints.value.length < 2) return { type: 'neutral', text: '数据不足' }
  
  const firstY = trendPoints.value[0].y
  const lastY = trendPoints.value[trendPoints.value.length - 1].y
  
  if (lastY < firstY - 10) {
    return { type: 'up', text: '上升趋势' }
  } else if (lastY > firstY + 10) {
    return { type: 'down', text: '下降趋势' }
  } else {
    return { type: 'stable', text: '保持稳定' }
  }
})

// 方法
const refreshData = async () => {
  loading.value = true
  // 模拟数据刷新
  await new Promise(resolve => setTimeout(resolve, 1000))
  loading.value = false
}

const getProgressColor = (percentage: number) => {
  if (percentage >= 80) return '#67c23a'
  if (percentage >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getHeatmapColor = (activity: number) => {
  const intensity = activity / 20
  return `rgba(64, 158, 255, ${intensity})`
}

onMounted(() => {
  // 组件初始化
})
</script>

<style scoped>
.engagement-metrics {
  width: 100%;
}

.metrics-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.metrics-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 24px;
}

.metric-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f0f0;
  transition: all 0.3s ease;
}

.metric-card:hover {
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.card-icon {
  font-size: 20px;
  color: #409eff;
}

.card-content {
  width: 100%;
}

/* 总体参与度卡片 */
.overview .main-stat {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #333;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  font-weight: 600;
}

.stat-trend.up {
  color: #67c23a;
}

.stat-trend.down {
  color: #f56c6c;
}

.stat-desc {
  font-size: 14px;
  color: #666;
}

/* 活跃学生卡片 */
.active-students .card-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.progress-info {
  flex: 1;
}

.progress-numbers {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.progress-label {
  font-size: 14px;
  color: #666;
}

/* 频率分布卡片 */
.frequency-bars {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.frequency-bar {
  display: flex;
  align-items: center;
  gap: 12px;
}

.bar-label {
  min-width: 80px;
  font-size: 14px;
  color: #666;
}

.bar-container {
  flex: 1;
  height: 8px;
  background: #f5f5f5;
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.bar-value {
  min-width: 40px;
  font-size: 14px;
  font-weight: 600;
  color: #333;
  text-align: right;
}

/* 互动质量卡片 */
.quality-items {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.quality-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.quality-label {
  font-size: 14px;
  color: #666;
}

/* 时间热力图卡片 */
.heatmap-grid {
  margin-bottom: 16px;
}

.heatmap-labels {
  display: flex;
  margin-bottom: 8px;
}

.day-labels {
  display: flex;
  flex-direction: column;
  width: 40px;
  gap: 4px;
}

.day-label {
  height: 20px;
  font-size: 12px;
  color: #666;
  display: flex;
  align-items: center;
}

.hour-labels {
  display: flex;
  gap: 4px;
  margin-left: 40px;
}

.hour-label {
  width: 20px;
  font-size: 12px;
  color: #666;
  text-align: center;
}

.heatmap-cells {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-left: 40px;
}

.heatmap-row {
  display: flex;
  gap: 4px;
}

.heatmap-cell {
  width: 20px;
  height: 20px;
  border-radius: 2px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.heatmap-cell:hover {
  transform: scale(1.1);
}

.heatmap-legend {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: center;
}

.legend-label {
  font-size: 12px;
  color: #666;
}

.legend-low, .legend-high {
  font-size: 12px;
  color: #666;
}

.legend-gradient {
  width: 60px;
  height: 8px;
  background: linear-gradient(to right, rgba(64, 158, 255, 0.1), rgba(64, 158, 255, 1));
  border-radius: 4px;
}

/* 趋势图卡片 */
.trend-chart-container {
  margin-bottom: 16px;
}

.trend-svg {
  width: 100%;
  height: 150px;
}

.trend-summary {
  display: flex;
  justify-content: space-around;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.trend-stat {
  text-align: center;
}

.trend-label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.trend-value {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.trend-value.up {
  color: #67c23a;
}

.trend-value.down {
  color: #f56c6c;
}

.trend-value.stable {
  color: #409eff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .metrics-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-actions {
    justify-content: space-between;
  }
  
  .active-students .card-content {
    flex-direction: column;
    text-align: center;
  }
  
  .frequency-bar {
    flex-direction: column;
    gap: 8px;
  }
  
  .bar-container {
    width: 100%;
  }
  
  .trend-summary {
    flex-direction: column;
    gap: 12px;
  }
}
</style>