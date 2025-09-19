<template>
  <div class="collaboration-health">
    <div class="health-header">
      <h3>协作健康度</h3>
      <div class="header-actions">
        <el-select v-model="analysisScope" placeholder="分析范围" size="small">
          <el-option label="全班级" value="class" />
          <el-option label="按小组" value="group" />
          <el-option label="个体分析" value="individual" />
        </el-select>
        <el-button @click="generateReport" type="primary" size="small" :loading="generating">
          <el-icon><Document /></el-icon>
          生成报告
        </el-button>
      </div>
    </div>

    <div class="health-dashboard">
      <!-- 协作概览卡片 -->
      <div class="collaboration-card overview-card">
        <div class="card-header">
          <h4>协作概览</h4>
          <el-icon class="header-icon"><Connection /></el-icon>
        </div>
        <div class="overview-content">
          <div class="score-display">
            <div class="main-score">
              <span class="score-number">{{ overallCollaborationScore }}</span>
              <span class="score-suffix">分</span>
            </div>
            <div class="score-label">{{ getCollaborationLevel(overallCollaborationScore) }}</div>
          </div>
          <div class="score-breakdown">
            <div class="breakdown-item">
              <span class="breakdown-label">团队合作</span>
              <el-progress 
                :percentage="metrics.collaboration.teamworkScore" 
                :color="getScoreColor(metrics.collaboration.teamworkScore)"
                :stroke-width="6"
              />
            </div>
            <div class="breakdown-item">
              <span class="breakdown-label">沟通频率</span>
              <el-progress 
                :percentage="metrics.collaboration.communicationFrequency" 
                :color="getScoreColor(metrics.collaboration.communicationFrequency)"
                :stroke-width="6"
              />
            </div>
            <div class="breakdown-item">
              <span class="breakdown-label">领导力分布</span>
              <el-progress 
                :percentage="metrics.collaboration.leadershipDistribution" 
                :color="getScoreColor(metrics.collaboration.leadershipDistribution)"
                :stroke-width="6"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- 团队动态分析 -->
      <div class="collaboration-card team-dynamics">
        <div class="card-header">
          <h4>团队动态分析</h4>
          <el-icon class="header-icon"><Histogram /></el-icon>
        </div>
        <div class="dynamics-content">
          <div class="network-visualization">
            <svg viewBox="0 0 300 200" class="collaboration-network">
              <!-- 连接线 -->
              <g class="connections">
                <line 
                  v-for="connection in networkConnections" 
                  :key="`${connection.from}-${connection.to}`"
                  :x1="connection.fromPos.x" 
                  :y1="connection.fromPos.y"
                  :x2="connection.toPos.x" 
                  :y2="connection.toPos.y"
                  :stroke="getConnectionColor(connection.strength)"
                  :stroke-width="connection.strength * 3"
                  opacity="0.6"
                />
              </g>
              <!-- 节点 -->
              <g class="nodes">
                <circle
                  v-for="node in networkNodes"
                  :key="node.id"
                  :cx="node.x"
                  :cy="node.y"
                  :r="node.size"
                  :fill="node.color"
                  :stroke="node.active ? '#409eff' : '#ddd'"
                  :stroke-width="node.active ? 3 : 1"
                  class="network-node"
                  @click="selectNode(node)"
                />
                <text
                  v-for="node in networkNodes"
                  :key="`text-${node.id}`"
                  :x="node.x"
                  :y="node.y + 4"
                  text-anchor="middle"
                  class="node-label"
                  font-size="10"
                  fill="#333"
                >
                  {{ node.label }}
                </text>
              </g>
            </svg>
          </div>
          <div class="network-legend">
            <div class="legend-item">
              <div class="legend-line strong"></div>
              <span>强连接</span>
            </div>
            <div class="legend-item">
              <div class="legend-line medium"></div>
              <span>中等连接</span>
            </div>
            <div class="legend-item">
              <div class="legend-line weak"></div>
              <span>弱连接</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 冲突与解决 -->
      <div class="collaboration-card conflict-analysis">
        <div class="card-header">
          <h4>冲突分析</h4>
          <el-icon class="header-icon"><Warning /></el-icon>
        </div>
        <div class="conflict-content">
          <div class="conflict-overview">
            <div class="conflict-metric">
              <div class="metric-value">{{ metrics.collaboration.conflictLevel }}%</div>
              <div class="metric-label">冲突程度</div>
              <div class="metric-status" :class="getConflictStatus(metrics.collaboration.conflictLevel)">
                {{ getConflictStatusText(metrics.collaboration.conflictLevel) }}
              </div>
            </div>
            <div class="resolution-rate">
              <el-progress 
                type="circle"
                :percentage="conflictResolutionRate"
                :width="80"
                :color="getResolutionColor(conflictResolutionRate)"
              >
                <template #default="{ percentage }">
                  <span class="resolution-text">{{ percentage }}%</span>
                </template>
              </el-progress>
              <div class="resolution-label">解决率</div>
            </div>
          </div>
          
          <div class="conflict-incidents">
            <div class="incident-header">
              <span class="header-text">近期冲突事件</span>
              <el-tag :type="conflictTrend.type" size="small">{{ conflictTrend.text }}</el-tag>
            </div>
            <div class="incident-list">
              <div v-for="incident in recentConflicts" :key="incident.id" class="incident-item">
                <div class="incident-main">
                  <div class="incident-title">{{ incident.title }}</div>
                  <div class="incident-time">{{ incident.time }}</div>
                </div>
                <div class="incident-status" :class="incident.status">
                  {{ getIncidentStatusText(incident.status) }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 角色分布与贡献 -->
      <div class="collaboration-card role-distribution">
        <div class="card-header">
          <h4>角色分布</h4>
          <el-icon class="header-icon"><User /></el-icon>
        </div>
        <div class="role-content">
          <div class="role-chart">
            <div class="chart-container">
              <svg viewBox="0 0 200 200" class="pie-chart">
                <circle
                  v-for="(segment, index) in pieSegments"
                  :key="index"
                  cx="100"
                  cy="100"
                  :r="60"
                  fill="none"
                  :stroke="segment.color"
                  :stroke-width="20"
                  :stroke-dasharray="`${segment.length} ${377 - segment.length}`"
                  :stroke-dashoffset="segment.offset"
                  class="pie-segment"
                />
              </svg>
              <div class="chart-center">
                <div class="center-value">{{ totalMembers }}</div>
                <div class="center-label">成员</div>
              </div>
            </div>
          </div>
          <div class="role-legend">
            <div v-for="role in roleDistribution" :key="role.name" class="role-item">
              <div class="role-color" :style="{ backgroundColor: role.color }"></div>
              <div class="role-info">
                <div class="role-name">{{ role.name }}</div>
                <div class="role-count">{{ role.count }}人 ({{ role.percentage }}%)</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 协作模式分析 -->
      <div class="collaboration-card pattern-analysis">
        <div class="card-header">
          <h4>协作模式</h4>
          <el-icon class="header-icon"><Pie /></el-icon>
        </div>
        <div class="pattern-content">
          <div class="pattern-types">
            <div v-for="pattern in collaborationPatterns" :key="pattern.type" class="pattern-type">
              <div class="pattern-header">
                <span class="pattern-name">{{ pattern.name }}</span>
                <span class="pattern-strength" :class="pattern.level">{{ pattern.strengthText }}</span>
              </div>
              <div class="pattern-description">{{ pattern.description }}</div>
              <div class="pattern-metrics">
                <div class="pattern-metric">
                  <span class="metric-name">出现频率</span>
                  <el-rate 
                    v-model="pattern.frequency" 
                    disabled 
                    max="5"
                    size="small"
                  />
                </div>
                <div class="pattern-metric">
                  <span class="metric-name">效果评分</span>
                  <el-rate 
                    v-model="pattern.effectiveness" 
                    disabled 
                    max="5"
                    size="small"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 改进建议 -->
      <div class="collaboration-card improvement-suggestions">
        <div class="card-header">
          <h4>改进建议</h4>
          <el-icon class="header-icon"><Opportunity /></el-icon>
        </div>
        <div class="suggestions-content">
          <div v-for="suggestion in improvementSuggestions" :key="suggestion.id" class="suggestion-item">
            <div class="suggestion-header">
              <div class="suggestion-priority" :class="suggestion.priority">
                {{ getPriorityText(suggestion.priority) }}
              </div>
              <div class="suggestion-category">{{ suggestion.category }}</div>
            </div>
            <div class="suggestion-title">{{ suggestion.title }}</div>
            <div class="suggestion-description">{{ suggestion.description }}</div>
            <div class="suggestion-actions">
              <el-button 
                v-for="action in suggestion.actions" 
                :key="action"
                type="text" 
                size="small"
                @click="implementSuggestion(suggestion, action)"
              >
                {{ action }}
              </el-button>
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
  Document, Connection, Histogram, Warning, 
  User, Pie, Opportunity 
} from '@element-plus/icons-vue'
import type { ProjectHealthMetrics } from '@/types'

// Props
const props = defineProps<{
  metrics: ProjectHealthMetrics
}>()

// 响应式数据
const analysisScope = ref('class')
const generating = ref(false)

// 计算属性
const overallCollaborationScore = computed(() => {
  return Math.round(
    (props.metrics.collaboration.teamworkScore + 
     props.metrics.collaboration.communicationFrequency + 
     (100 - props.metrics.collaboration.conflictLevel) + 
     props.metrics.collaboration.leadershipDistribution) / 4
  )
})

const conflictResolutionRate = computed(() => 85)

const conflictTrend = computed(() => {
  if (props.metrics.collaboration.conflictLevel < 20) {
    return { type: 'success', text: '低冲突' }
  } else if (props.metrics.collaboration.conflictLevel < 40) {
    return { type: 'warning', text: '中等冲突' }
  } else {
    return { type: 'danger', text: '高冲突' }
  }
})

const networkNodes = computed(() => [
  { id: 1, x: 150, y: 50, size: 15, color: '#409eff', label: 'A', active: true },
  { id: 2, x: 80, y: 100, size: 12, color: '#67c23a', label: 'B', active: false },
  { id: 3, x: 220, y: 100, size: 14, color: '#e6a23c', label: 'C', active: false },
  { id: 4, x: 100, y: 150, size: 10, color: '#f56c6c', label: 'D', active: false },
  { id: 5, x: 200, y: 150, size: 13, color: '#909399', label: 'E', active: false }
])

const networkConnections = computed(() => [
  { from: 1, to: 2, strength: 0.8, fromPos: { x: 150, y: 50 }, toPos: { x: 80, y: 100 } },
  { from: 1, to: 3, strength: 0.6, fromPos: { x: 150, y: 50 }, toPos: { x: 220, y: 100 } },
  { from: 2, to: 4, strength: 0.9, fromPos: { x: 80, y: 100 }, toPos: { x: 100, y: 150 } },
  { from: 3, to: 5, strength: 0.7, fromPos: { x: 220, y: 100 }, toPos: { x: 200, y: 150 } },
  { from: 4, to: 5, strength: 0.5, fromPos: { x: 100, y: 150 }, toPos: { x: 200, y: 150 } }
])

const recentConflicts = computed(() => [
  {
    id: 1,
    title: '任务分配争议',
    time: '2天前',
    status: 'resolved'
  },
  {
    id: 2,
    title: '意见分歧',
    time: '5天前',
    status: 'ongoing'
  },
  {
    id: 3,
    title: '时间安排冲突',
    time: '1周前',
    status: 'resolved'
  }
])

const roleDistribution = computed(() => [
  { name: '领导者', count: 8, percentage: 25, color: '#409eff' },
  { name: '执行者', count: 12, percentage: 38, color: '#67c23a' },
  { name: '协调者', count: 6, percentage: 19, color: '#e6a23c' },
  { name: '支持者', count: 6, percentage: 19, color: '#f56c6c' }
])

const totalMembers = computed(() => 
  roleDistribution.value.reduce((sum, role) => sum + role.count, 0)
)

const pieSegments = computed(() => {
  let offset = 0
  return roleDistribution.value.map(role => {
    const length = (role.percentage / 100) * 377
    const segment = {
      length,
      offset: -offset,
      color: role.color
    }
    offset += length
    return segment
  })
})

const collaborationPatterns = computed(() => [
  {
    type: 'star',
    name: '星型协作',
    description: '以核心成员为中心，其他成员围绕协作',
    frequency: 4,
    effectiveness: 3,
    level: 'high',
    strengthText: '强'
  },
  {
    type: 'mesh',
    name: '网状协作',
    description: '成员间充分交流，形成密集连接网络',
    frequency: 3,
    effectiveness: 4,
    level: 'medium',
    strengthText: '中'
  },
  {
    type: 'chain',
    name: '链式协作',
    description: '按顺序传递信息和任务',
    frequency: 2,
    effectiveness: 3,
    level: 'low',
    strengthText: '弱'
  }
])

const improvementSuggestions = computed(() => [
  {
    id: 1,
    priority: 'high',
    category: '沟通优化',
    title: '建立定期沟通机制',
    description: '建议每周安排固定时间进行团队沟通会议，提高信息传递效率',
    actions: ['安排会议', '制定议程', '跟踪执行']
  },
  {
    id: 2,
    priority: 'medium',
    category: '角色调整',
    title: '优化角色分配',
    description: '部分成员角色重叠，建议重新分配职责以提高协作效率',
    actions: ['角色分析', '重新分配', '确认调整']
  },
  {
    id: 3,
    priority: 'low',
    category: '工具支持',
    title: '引入协作工具',
    description: '使用在线协作平台，便于文档共享和实时沟通',
    actions: ['工具选型', '培训使用', '推广应用']
  }
])

// 方法
const getCollaborationLevel = (score: number) => {
  if (score >= 90) return '优秀协作'
  if (score >= 80) return '良好协作'
  if (score >= 70) return '一般协作'
  return '需要改进'
}

const getScoreColor = (score: number) => {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getConnectionColor = (strength: number) => {
  if (strength >= 0.8) return '#409eff'
  if (strength >= 0.6) return '#67c23a'
  return '#e6a23c'
}

const getConflictStatus = (level: number) => {
  if (level < 20) return 'low'
  if (level < 40) return 'medium'
  return 'high'
}

const getConflictStatusText = (level: number) => {
  if (level < 20) return '低冲突'
  if (level < 40) return '中等冲突'
  return '高冲突'
}

const getResolutionColor = (rate: number) => {
  if (rate >= 80) return '#67c23a'
  if (rate >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getIncidentStatusText = (status: string) => {
  const statusMap = {
    resolved: '已解决',
    ongoing: '处理中',
    pending: '待处理'
  }
  return statusMap[status] || status
}

const getPriorityText = (priority: string) => {
  const priorityMap = {
    high: '高优先级',
    medium: '中优先级',
    low: '低优先级'
  }
  return priorityMap[priority] || priority
}

const generateReport = async () => {
  generating.value = true
  // 模拟报告生成
  await new Promise(resolve => setTimeout(resolve, 2000))
  generating.value = false
  // 这里可以触发报告下载或显示
}

const selectNode = (node: any) => {
  // 处理节点选择
  console.log('Selected node:', node)
}

const implementSuggestion = (suggestion: any, action: string) => {
  // 处理建议实施
  console.log('Implementing:', suggestion.title, action)
}

onMounted(() => {
  // 组件初始化
})
</script>

<style scoped>
.collaboration-health {
  width: 100%;
}

.health-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.health-header h3 {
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

.health-dashboard {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 24px;
}

.collaboration-card {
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

/* 协作概览卡片 */
.overview-content {
  display: flex;
  gap: 24px;
  align-items: center;
}

.score-display {
  text-align: center;
  flex-shrink: 0;
}

.main-score {
  display: flex;
  align-items: baseline;
  justify-content: center;
  margin-bottom: 8px;
}

.score-number {
  font-size: 48px;
  font-weight: 700;
  color: #409eff;
}

.score-suffix {
  font-size: 20px;
  color: #666;
  margin-left: 4px;
}

.score-label {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.score-breakdown {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.breakdown-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.breakdown-label {
  min-width: 80px;
  font-size: 14px;
  color: #666;
}

/* 团队动态分析 */
.dynamics-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.network-visualization {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
}

.collaboration-network {
  width: 100%;
  height: 200px;
}

.network-node {
  cursor: pointer;
  transition: all 0.3s ease;
}

.network-node:hover {
  r: 18;
}

.node-label {
  pointer-events: none;
  font-weight: 600;
}

.network-legend {
  display: flex;
  justify-content: center;
  gap: 24px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-line {
  width: 24px;
  height: 3px;
  border-radius: 2px;
}

.legend-line.strong {
  background: #409eff;
}

.legend-line.medium {
  background: #67c23a;
}

.legend-line.weak {
  background: #e6a23c;
}

/* 冲突分析 */
.conflict-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.conflict-overview {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.conflict-metric {
  text-align: center;
}

.metric-value {
  font-size: 32px;
  font-weight: 700;
  color: #333;
  margin-bottom: 4px;
}

.metric-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.metric-status {
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 12px;
  font-weight: 600;
}

.metric-status.low {
  background: #f0f9ff;
  color: #67c23a;
}

.metric-status.medium {
  background: #fefbf2;
  color: #e6a23c;
}

.metric-status.high {
  background: #fef2f2;
  color: #f56c6c;
}

.resolution-rate {
  text-align: center;
}

.resolution-text {
  font-size: 14px;
  font-weight: 600;
}

.resolution-label {
  margin-top: 8px;
  font-size: 14px;
  color: #666;
}

.conflict-incidents {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
}

.incident-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.header-text {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.incident-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.incident-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: white;
  border-radius: 8px;
}

.incident-main {
  flex: 1;
}

.incident-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.incident-time {
  font-size: 12px;
  color: #999;
}

.incident-status {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.incident-status.resolved {
  background: #f0f9ff;
  color: #67c23a;
}

.incident-status.ongoing {
  background: #fefbf2;
  color: #e6a23c;
}

.incident-status.pending {
  background: #f5f5f5;
  color: #909399;
}

/* 角色分布 */
.role-content {
  display: flex;
  gap: 24px;
  align-items: center;
}

.role-chart {
  flex-shrink: 0;
}

.chart-container {
  position: relative;
  width: 200px;
  height: 200px;
}

.pie-chart {
  width: 100%;
  height: 100%;
}

.pie-segment {
  transform-origin: 100px 100px;
  transform: rotate(-90deg);
}

.chart-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.center-value {
  font-size: 24px;
  font-weight: 700;
  color: #333;
}

.center-label {
  font-size: 14px;
  color: #666;
}

.role-legend {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.role-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.role-color {
  width: 16px;
  height: 16px;
  border-radius: 50%;
}

.role-info {
  flex: 1;
}

.role-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 2px;
}

.role-count {
  font-size: 12px;
  color: #666;
}

/* 协作模式分析 */
.pattern-types {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.pattern-type {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.pattern-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.pattern-name {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.pattern-strength {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.pattern-strength.high {
  background: #f0f9ff;
  color: #67c23a;
}

.pattern-strength.medium {
  background: #fefbf2;
  color: #e6a23c;
}

.pattern-strength.low {
  background: #f5f5f5;
  color: #909399;
}

.pattern-description {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
}

.pattern-metrics {
  display: flex;
  gap: 24px;
}

.pattern-metric {
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-name {
  font-size: 12px;
  color: #666;
}

/* 改进建议 */
.suggestions-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestion-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
  border-left: 4px solid;
}

.suggestion-item:has(.suggestion-priority.high) {
  border-left-color: #f56c6c;
}

.suggestion-item:has(.suggestion-priority.medium) {
  border-left-color: #e6a23c;
}

.suggestion-item:has(.suggestion-priority.low) {
  border-left-color: #409eff;
}

.suggestion-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.suggestion-priority {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.suggestion-priority.high {
  background: #fef2f2;
  color: #f56c6c;
}

.suggestion-priority.medium {
  background: #fefbf2;
  color: #e6a23c;
}

.suggestion-priority.low {
  background: #f0f9ff;
  color: #409eff;
}

.suggestion-category {
  font-size: 12px;
  color: #666;
  background: white;
  padding: 4px 8px;
  border-radius: 4px;
}

.suggestion-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.suggestion-description {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
}

.suggestion-actions {
  display: flex;
  gap: 8px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .health-dashboard {
    grid-template-columns: 1fr;
  }
  
  .overview-content {
    flex-direction: column;
    text-align: center;
  }
  
  .score-breakdown {
    width: 100%;
  }
  
  .conflict-overview {
    flex-direction: column;
    gap: 16px;
  }
  
  .role-content {
    flex-direction: column;
  }
}

@media (max-width: 768px) {
  .health-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-actions {
    justify-content: space-between;
  }
  
  .pattern-metrics {
    flex-direction: column;
    gap: 12px;
  }
  
  .suggestion-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }
}
</style>