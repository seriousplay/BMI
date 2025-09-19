<template>
  <div class="project-optimization">
    <div class="optimization-overview">
      <h4>项目优化建议</h4>
      <div class="overview-stats">
        <div class="stat-card">
          <div class="stat-value">{{ totalSuggestions }}</div>
          <div class="stat-label">优化建议</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ highPrioritySuggestions }}</div>
          <div class="stat-label">高优先级</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ potentialImprovement }}%</div>
          <div class="stat-label">预期提升</div>
        </div>
      </div>
    </div>

    <div class="suggestions-list">
      <div 
        v-for="suggestion in optimizationSuggestions"
        :key="suggestion.id"
        class="suggestion-card"
        :class="{ 'high-priority': suggestion.priority === 'high' }"
      >
        <div class="suggestion-header">
          <div class="suggestion-title">
            <el-icon><component :is="getSuggestionIcon(suggestion.type)" /></el-icon>
            <h5>{{ suggestion.title }}</h5>
          </div>
          <div class="suggestion-meta">
            <el-tag 
              :type="getPriorityColor(suggestion.priority)" 
              size="small"
            >
              {{ getPriorityLabel(suggestion.priority) }}
            </el-tag>
            <el-tag 
              :type="getImpactColor(suggestion.impact)" 
              size="small"
            >
              {{ getImpactLabel(suggestion.impact) }}
            </el-tag>
          </div>
        </div>

        <div class="suggestion-content">
          <p>{{ suggestion.description }}</p>
          
          <div class="suggestion-actions-list">
            <h6>建议措施:</h6>
            <ul>
              <li v-for="action in suggestion.actions" :key="action">
                {{ action }}
              </li>
            </ul>
          </div>

          <div class="suggestion-metrics" v-if="suggestion.metrics">
            <div class="metrics-grid">
              <div 
                v-for="metric in suggestion.metrics"
                :key="metric.name"
                class="metric-item"
              >
                <span class="metric-name">{{ metric.name }}</span>
                <div class="metric-progress">
                  <div class="progress-bar">
                    <div 
                      class="progress-fill"
                      :style="{ 
                        width: `${metric.current}%`,
                        backgroundColor: getMetricColor(metric.current)
                      }"
                    ></div>
                  </div>
                  <span class="progress-text">{{ metric.current }}% → {{ metric.target }}%</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="suggestion-footer">
          <div class="suggestion-timeline">
            <el-icon><Clock /></el-icon>
            <span>预计耗时: {{ suggestion.estimated_time || '1-2天' }}</span>
          </div>
          <div class="suggestion-actions">
            <el-button 
              type="primary" 
              size="small"
              @click="applySuggestion(suggestion)"
            >
              应用建议
            </el-button>
            <el-button 
              size="small"
              @click="viewDetails(suggestion)"
            >
              查看详情
            </el-button>
            <el-button 
              size="small"
              @click="ignoreSuggestion(suggestion.id)"
            >
              暂时忽略
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 优化分析图表 -->
    <div class="optimization-analytics">
      <h4>优化效果分析</h4>
      <div class="analytics-grid">
        <div class="chart-container">
          <h5>项目健康度趋势</h5>
          <div class="health-trend-chart">
            <!-- 这里可以集成图表库如ECharts -->
            <div class="mock-chart">
              <div class="chart-line"></div>
              <div class="chart-points">
                <div 
                  v-for="(point, index) in healthTrendData"
                  :key="index"
                  class="chart-point"
                  :style="{ 
                    left: `${index * 20}%`,
                    bottom: `${point}%`
                  }"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <div class="improvements-summary">
          <h5>预期改进效果</h5>
          <div class="improvement-items">
            <div 
              v-for="improvement in expectedImprovements"
              :key="improvement.area"
              class="improvement-item"
            >
              <div class="improvement-area">{{ improvement.area }}</div>
              <div class="improvement-change">
                <span class="current">{{ improvement.current }}%</span>
                <el-icon><Right /></el-icon>
                <span class="target">{{ improvement.target }}%</span>
                <span class="increase">+{{ improvement.target - improvement.current }}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="showDetailDialog"
      :title="selectedSuggestion?.title"
      width="600px"
    >
      <div v-if="selectedSuggestion" class="suggestion-detail">
        <div class="detail-analysis">
          <h5>问题分析</h5>
          <p>{{ getDetailAnalysis(selectedSuggestion) }}</p>
        </div>

        <div class="detail-solution">
          <h5>解决方案</h5>
          <div class="solution-steps">
            <div 
              v-for="(step, index) in getSolutionSteps(selectedSuggestion)"
              :key="index"
              class="solution-step"
            >
              <div class="step-number">{{ index + 1 }}</div>
              <div class="step-content">
                <h6>{{ step.title }}</h6>
                <p>{{ step.description }}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="detail-resources">
          <h5>相关资源</h5>
          <div class="resource-list">
            <div 
              v-for="resource in getRelatedResources(selectedSuggestion)"
              :key="resource.id"
              class="resource-item"
            >
              <el-icon><Link /></el-icon>
              <span>{{ resource.title }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
        <el-button type="primary" @click="applySelectedSuggestion">
          应用此建议
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { 
  Clock, Right, Link, TrendCharts, 
  Setting, Warning, Lightbulb 
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  project: any
  analyticsData: any
  optimizationSuggestions: any[]
}>()

// Emits
const emit = defineEmits<{
  'apply-suggestion': [suggestion: any]
  'ignore-suggestion': [suggestionId: string]
}>()

// 响应式数据
const selectedSuggestion = ref<any>(null)
const showDetailDialog = ref(false)

// 模拟数据
const healthTrendData = ref([60, 65, 70, 68, 75, 80, 85])
const expectedImprovements = ref([
  { area: '团队协作', current: 78, target: 90 },
  { area: '进度管理', current: 65, target: 85 },
  { area: '学习效果', current: 82, target: 92 },
  { area: '资源利用', current: 70, target: 88 }
])

// 计算属性
const totalSuggestions = computed(() => props.optimizationSuggestions.length)

const highPrioritySuggestions = computed(() => 
  props.optimizationSuggestions.filter(s => s.priority === 'high').length
)

const potentialImprovement = computed(() => {
  const totalImprovement = expectedImprovements.value.reduce(
    (sum, item) => sum + (item.target - item.current), 0
  )
  return Math.round(totalImprovement / expectedImprovements.value.length)
})

// 方法
const getSuggestionIcon = (type: string) => {
  const icons = {
    timeline: 'Clock',
    collaboration: 'UserGroup',
    resource: 'Box',
    learning: 'Reading',
    performance: 'TrendCharts'
  }
  return icons[type] || 'Lightbulb'
}

const getPriorityColor = (priority: string): string => {
  const colors = {
    high: 'danger',
    medium: 'warning',
    low: 'info'
  }
  return colors[priority] || 'default'
}

const getPriorityLabel = (priority: string): string => {
  const labels = {
    high: '高优先级',
    medium: '中优先级',
    low: '低优先级'
  }
  return labels[priority] || priority
}

const getImpactColor = (impact: string): string => {
  const colors = {
    high: 'success',
    medium: 'primary',
    low: 'info'
  }
  return colors[impact] || 'default'
}

const getImpactLabel = (impact: string): string => {
  const labels = {
    high: '高影响',
    medium: '中影响',
    low: '低影响'
  }
  return labels[impact] || impact
}

const getMetricColor = (value: number): string => {
  if (value >= 80) return '#67c23a'
  if (value >= 60) return '#e6a23c'
  return '#f56c6c'
}

const applySuggestion = (suggestion: any) => {
  emit('apply-suggestion', suggestion)
  ElMessage.success(`已应用优化建议: ${suggestion.title}`)
}

const viewDetails = (suggestion: any) => {
  selectedSuggestion.value = suggestion
  showDetailDialog.value = true
}

const ignoreSuggestion = (suggestionId: string) => {
  emit('ignore-suggestion', suggestionId)
  ElMessage.info('已暂时忽略此建议')
}

const applySelectedSuggestion = () => {
  if (selectedSuggestion.value) {
    emit('apply-suggestion', selectedSuggestion.value)
    ElMessage.success(`已应用优化建议: ${selectedSuggestion.value.title}`)
  }
  showDetailDialog.value = false
}

const getDetailAnalysis = (suggestion: any): string => {
  const analyses = {
    timeline: '根据项目进度数据分析，当前时间安排存在不合理之处，可能导致后期时间紧张。',
    collaboration: '团队协作数据显示存在沟通效率问题，需要改进协作机制。',
    resource: '资源利用率分析表明存在浪费或配置不当的情况。',
    learning: '学习效果评估发现学生在某些知识点上理解不够深入。'
  }
  return analyses[suggestion.type] || '基于AI分析，发现项目在此方面存在优化空间。'
}

const getSolutionSteps = (suggestion: any): any[] => {
  const stepTemplates = {
    timeline: [
      { title: '重新评估任务优先级', description: '根据重要性和紧急性重新排序任务' },
      { title: '调整时间分配', description: '为关键任务分配更多时间缓冲' },
      { title: '设置检查点', description: '增加进度检查和调整机制' }
    ],
    collaboration: [
      { title: '明确角色分工', description: '为每个团队成员分配明确的职责' },
      { title: '建立沟通机制', description: '设定定期会议和汇报制度' },
      { title: '使用协作工具', description: '引入项目管理和协作工具' }
    ]
  }
  return stepTemplates[suggestion.type] || [
    { title: '分析现状', description: '深入了解当前存在的问题' },
    { title: '制定方案', description: '根据分析结果制定改进方案' },
    { title: '实施改进', description: '按计划执行改进措施' }
  ]
}

const getRelatedResources = (suggestion: any): any[] => {
  return [
    { id: '1', title: '项目管理最佳实践指南' },
    { id: '2', title: '团队协作工具使用教程' },
    { id: '3', title: '时间管理技巧分享' }
  ]
}
</script>

<style scoped>
.project-optimization {
  padding: 24px;
}

.optimization-overview {
  margin-bottom: 32px;
}

.optimization-overview h4 {
  margin: 0 0 20px 0;
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.overview-stats {
  display: flex;
  gap: 24px;
}

.stat-card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  text-align: center;
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.suggestions-list {
  margin-bottom: 32px;
}

.suggestion-card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 16px;
  transition: all 0.3s ease;
}

.suggestion-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.suggestion-card.high-priority {
  border-color: #f56c6c;
  background: #fef7f7;
}

.suggestion-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.suggestion-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.suggestion-title h5 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.suggestion-meta {
  display: flex;
  gap: 8px;
}

.suggestion-content {
  margin-bottom: 20px;
}

.suggestion-content p {
  color: #666;
  line-height: 1.6;
  margin-bottom: 16px;
}

.suggestion-actions-list h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.suggestion-actions-list ul {
  margin: 0 0 16px 0;
  padding-left: 20px;
  line-height: 1.6;
}

.suggestion-metrics {
  margin-top: 16px;
}

.metrics-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.metric-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.metric-name {
  font-size: 14px;
  color: #666;
  min-width: 80px;
}

.metric-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.progress-bar {
  width: 100px;
  height: 6px;
  background: #f0f0f0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 12px;
  color: #666;
  min-width: 80px;
}

.suggestion-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.suggestion-timeline {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #666;
}

.suggestion-actions {
  display: flex;
  gap: 8px;
}

.optimization-analytics {
  background: #f8f9fa;
  padding: 24px;
  border-radius: 16px;
}

.optimization-analytics h4 {
  margin: 0 0 24px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.analytics-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-container {
  background: white;
  padding: 20px;
  border-radius: 12px;
}

.chart-container h5 {
  margin: 0 0 16px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.health-trend-chart {
  height: 150px;
  position: relative;
}

.mock-chart {
  width: 100%;
  height: 100%;
  position: relative;
  background: linear-gradient(to right, #f0f9ff, #e0f2fe);
  border-radius: 8px;
}

.chart-line {
  position: absolute;
  top: 50%;
  left: 0;
  right: 0;
  height: 2px;
  background: #409eff;
  transform: translateY(-50%);
}

.chart-points {
  position: absolute;
  inset: 0;
}

.chart-point {
  position: absolute;
  width: 8px;
  height: 8px;
  background: #409eff;
  border-radius: 50%;
  transform: translate(-50%, 50%);
}

.improvements-summary {
  background: white;
  padding: 20px;
  border-radius: 12px;
}

.improvements-summary h5 {
  margin: 0 0 16px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.improvement-items {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.improvement-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.improvement-area {
  font-size: 14px;
  color: #1a1a1a;
  font-weight: 500;
}

.improvement-change {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.current {
  color: #666;
}

.target {
  color: #409eff;
  font-weight: 600;
}

.increase {
  color: #67c23a;
  font-weight: 600;
}

.suggestion-detail {
  padding: 20px 0;
}

.detail-analysis,
.detail-solution,
.detail-resources {
  margin-bottom: 24px;
}

.detail-analysis h5,
.detail-solution h5,
.detail-resources h5 {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.solution-steps {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.solution-step {
  display: flex;
  gap: 12px;
}

.step-number {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #409eff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.step-content h6 {
  margin: 0 0 4px 0;
  font-size: 14px;
  font-weight: 600;
}

.step-content p {
  margin: 0;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}

.resource-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.resource-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 8px;
  font-size: 14px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .overview-stats {
    flex-direction: column;
    gap: 16px;
  }
  
  .analytics-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .suggestion-footer {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .suggestion-actions {
    justify-content: center;
  }
}
</style>