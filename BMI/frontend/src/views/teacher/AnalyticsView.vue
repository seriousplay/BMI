<template>
  <div class="analytics-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <el-icon><DataAnalysis /></el-icon>
          数据分析
        </h1>
        <p class="page-description">深度洞察教学数据，优化教学策略</p>
      </div>
      <div class="header-right">
        <el-button-group>
          <el-button :type="timeRange === 'week' ? 'primary' : ''" @click="timeRange = 'week'">
            本周
          </el-button>
          <el-button :type="timeRange === 'month' ? 'primary' : ''" @click="timeRange = 'month'">
            本月
          </el-button>
          <el-button :type="timeRange === 'term' ? 'primary' : ''" @click="timeRange = 'term'">
            本学期
          </el-button>
        </el-button-group>
        <el-button type="primary" :icon="Download" @click="exportReport">
          导出报告
        </el-button>
      </div>
    </div>

    <!-- 核心指标概览 -->
    <div class="metrics-overview">
      <div class="metric-card">
        <div class="metric-header">
          <el-icon class="metric-icon student-icon"><User /></el-icon>
          <div class="metric-trend positive">
            <el-icon><ArrowUp /></el-icon>
            +12%
          </div>
        </div>
        <div class="metric-value">{{ overviewMetrics.totalStudents }}</div>
        <div class="metric-label">活跃学生数</div>
      </div>
      
      <div class="metric-card">
        <div class="metric-header">
          <el-icon class="metric-icon engagement-icon"><TrendCharts /></el-icon>
          <div class="metric-trend positive">
            <el-icon><ArrowUp /></el-icon>
            +8%
          </div>
        </div>
        <div class="metric-value">{{ overviewMetrics.avgEngagement }}%</div>
        <div class="metric-label">平均参与度</div>
      </div>
      
      <div class="metric-card">
        <div class="metric-header">
          <el-icon class="metric-icon performance-icon"><Trophy /></el-icon>
          <div class="metric-trend positive">
            <el-icon><ArrowUp /></el-icon>
            +5%
          </div>
        </div>
        <div class="metric-value">{{ overviewMetrics.avgScore }}</div>
        <div class="metric-label">平均成绩</div>
      </div>
      
      <div class="metric-card">
        <div class="metric-header">
          <el-icon class="metric-icon completion-icon"><CircleCheck /></el-icon>
          <div class="metric-trend negative">
            <el-icon><ArrowDown /></el-icon>
            -3%
          </div>
        </div>
        <div class="metric-value">{{ overviewMetrics.completionRate }}%</div>
        <div class="metric-label">作业完成率</div>
      </div>
    </div>

    <!-- 图表分析区域 -->
    <div class="charts-section">
      <div class="chart-row">
        <!-- 学习进度趋势 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3>学习进度趋势</h3>
            <el-select v-model="progressChartType" size="small" style="width: 120px">
              <el-option label="成绩趋势" value="score" />
              <el-option label="完成率" value="completion" />
              <el-option label="参与度" value="engagement" />
            </el-select>
          </div>
          <div class="chart-content">
            <div class="mock-chart progress-chart">
              <div class="chart-placeholder">
                <el-icon><TrendCharts /></el-icon>
                <p>学习进度趋势图</p>
                <div class="chart-data">
                  <div v-for="(point, index) in progressData" :key="index" class="data-point">
                    <div class="point-value">{{ point.value }}</div>
                    <div class="point-label">{{ point.label }}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 班级成绩分布 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3>班级成绩分布</h3>
            <el-select v-model="selectedClass" size="small" style="width: 120px">
              <el-option label="全部班级" value="all" />
              <el-option label="九年级1班" value="grade9-1" />
              <el-option label="九年级2班" value="grade9-2" />
            </el-select>
          </div>
          <div class="chart-content">
            <div class="mock-chart distribution-chart">
              <div class="chart-placeholder">
                <el-icon><PieChart /></el-icon>
                <p>成绩分布饼图</p>
                <div class="distribution-legend">
                  <div class="legend-item">
                    <div class="legend-color excellent"></div>
                    <span>优秀 (90-100): {{ scoreDistribution.excellent }}%</span>
                  </div>
                  <div class="legend-item">
                    <div class="legend-color good"></div>
                    <span>良好 (80-89): {{ scoreDistribution.good }}%</span>
                  </div>
                  <div class="legend-item">
                    <div class="legend-color average"></div>
                    <span>及格 (60-79): {{ scoreDistribution.average }}%</span>
                  </div>
                  <div class="legend-item">
                    <div class="legend-color poor"></div>
                    <span>不及格 (<60): {{ scoreDistribution.poor }}%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="chart-row">
        <!-- 学科表现对比 -->
        <div class="chart-card full-width">
          <div class="chart-header">
            <h3>学科表现对比</h3>
            <el-radio-group v-model="subjectViewType" size="small">
              <el-radio-button label="score">平均分</el-radio-button>
              <el-radio-button label="improvement">提升幅度</el-radio-button>
              <el-radio-button label="difficulty">题目难度</el-radio-button>
            </el-radio-group>
          </div>
          <div class="chart-content">
            <div class="mock-chart subject-comparison">
              <div class="comparison-bars">
                <div v-for="subject in subjectData" :key="subject.name" class="subject-bar">
                  <div class="bar-container">
                    <div 
                      class="bar-fill" 
                      :style="{ height: `${subject.percentage}%`, backgroundColor: subject.color }"
                    ></div>
                  </div>
                  <div class="bar-label">{{ subject.name }}</div>
                  <div class="bar-value">{{ subject.value }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 学生表现详情 -->
    <div class="student-performance-section">
      <div class="section-header">
        <h3>学生表现详情</h3>
        <div class="section-controls">
          <el-input
            v-model="studentSearchQuery"
            placeholder="搜索学生姓名..."
            :prefix-icon="Search"
            style="width: 200px"
            clearable
          />
          <el-select v-model="performanceFilter" placeholder="筛选条件" style="width: 150px">
            <el-option label="全部学生" value="all" />
            <el-option label="优秀学生" value="excellent" />
            <el-option label="需要帮助" value="struggling" />
            <el-option label="进步显著" value="improving" />
          </el-select>
        </div>
      </div>
      
      <div class="performance-table">
        <el-table :data="filteredStudentData" style="width: 100%">
          <el-table-column prop="name" label="学生姓名" width="120">
            <template #default="{ row }">
              <div class="student-cell">
                <el-avatar :size="32" :src="row.avatar" />
                <span>{{ row.name }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="className" label="班级" width="100" />
          <el-table-column prop="avgScore" label="平均分" width="100">
            <template #default="{ row }">
              <div class="score-cell">
                <span :class="getScoreClass(row.avgScore)">{{ row.avgScore }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="各科成绩" min-width="200">
            <template #default="{ row }">
              <div class="subject-scores">
                <div v-for="(score, subject) in row.subjectScores" :key="subject" class="subject-score">
                  <span class="subject-name">{{ subject }}:</span>
                  <span :class="getScoreClass(score)">{{ score }}</span>
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="engagement" label="参与度" width="100">
            <template #default="{ row }">
              <el-progress
                :percentage="row.engagement"
                :color="getEngagementColor(row.engagement)"
                :show-text="false"
                :stroke-width="8"
              />
              <span class="engagement-text">{{ row.engagement }}%</span>
            </template>
          </el-table-column>
          <el-table-column prop="trend" label="趋势" width="100">
            <template #default="{ row }">
              <div class="trend-cell">
                <el-icon v-if="row.trend === 'up'" class="trend-up"><ArrowUp /></el-icon>
                <el-icon v-else-if="row.trend === 'down'" class="trend-down"><ArrowDown /></el-icon>
                <el-icon v-else class="trend-stable"><Minus /></el-icon>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button size="small" @click="viewStudentDetail(row)">详情</el-button>
              <el-button size="small" type="primary" @click="sendFeedback(row)">反馈</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- AI洞察面板 -->
    <div class="ai-insights-panel">
      <div class="panel-header">
        <h3>
          <el-icon><MagicStick /></el-icon>
          AI智能洞察
        </h3>
        <el-button size="small" @click="refreshInsights" :loading="loadingInsights">
          <el-icon><Refresh /></el-icon>
          刷新洞察
        </el-button>
      </div>
      <div class="insights-content">
        <div class="insights-grid">
          <div v-for="insight in aiInsights" :key="insight.id" class="insight-card">
            <div class="insight-type" :class="insight.type">
              <el-icon v-if="insight.type === 'warning'"><WarningFilled /></el-icon>
              <el-icon v-else-if="insight.type === 'success'"><SuccessFilled /></el-icon>
              <el-icon v-else><InfoFilled /></el-icon>
            </div>
            <div class="insight-content">
              <h4>{{ insight.title }}</h4>
              <p>{{ insight.description }}</p>
              <div class="insight-suggestions" v-if="insight.suggestions">
                <h5>建议措施：</h5>
                <ul>
                  <li v-for="suggestion in insight.suggestions" :key="suggestion">{{ suggestion }}</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  DataAnalysis,
  Download,
  User,
  ArrowUp,
  ArrowDown,
  TrendCharts,
  Trophy,
  CircleCheck,
  PieChart,
  Search,
  Minus,
  MagicStick,
  Refresh,
  WarningFilled,
  SuccessFilled,
  InfoFilled
} from '@element-plus/icons-vue'

// 数据定义
const timeRange = ref('month')
const progressChartType = ref('score')
const selectedClass = ref('all')
const subjectViewType = ref('score')
const studentSearchQuery = ref('')
const performanceFilter = ref('all')
const loadingInsights = ref(false)

// 核心指标数据
const overviewMetrics = ref({
  totalStudents: 128,
  avgEngagement: 87,
  avgScore: 85.6,
  completionRate: 92
})

// 进度数据
const progressData = ref([
  { label: '第1周', value: 82 },
  { label: '第2周', value: 85 },
  { label: '第3周', value: 83 },
  { label: '第4周', value: 88 }
])

// 成绩分布
const scoreDistribution = ref({
  excellent: 35,
  good: 45,
  average: 15,
  poor: 5
})

// 学科数据
const subjectData = ref([
  { name: '数学', value: 88, percentage: 88, color: '#4f46e5' },
  { name: '语文', value: 85, percentage: 85, color: '#059669' },
  { name: '英语', value: 82, percentage: 82, color: '#dc2626' },
  { name: '物理', value: 78, percentage: 78, color: '#7c3aed' },
  { name: '化学', value: 80, percentage: 80, color: '#ea580c' }
])

// 学生数据
const studentData = ref([
  {
    id: 1,
    name: '张三',
    className: '九年级1班',
    avgScore: 92,
    subjectScores: { 数学: 95, 语文: 88, 英语: 91, 物理: 89, 化学: 93 },
    engagement: 95,
    trend: 'up',
    avatar: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHZpZXdCb3g9IjAgMCAzMiAzMiIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxNiIgY3k9IjE2IiByPSIxNiIgZmlsbD0iIzY2N2VlYSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiNmZmYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIwLjNlbSI+5bygPC90ZXh0Pjwvc3ZnPg=='
  },
  {
    id: 2,
    name: '李四',
    className: '九年级1班',
    avgScore: 78,
    subjectScores: { 数学: 75, 语文: 82, 英语: 76, 物理: 80, 化学: 77 },
    engagement: 68,
    trend: 'stable',
    avatar: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHZpZXdCb3g9IjAgMCAzMiAzMiIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxNiIgY3k9IjE2IiByPSIxNiIgZmlsbD0iIzY2N2VlYSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiNmZmYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIwLjNlbSI+5p2OPC90ZXh0Pjwvc3ZnPg=='
  },
  {
    id: 3,
    name: '王五',
    className: '九年级2班',
    avgScore: 85,
    subjectScores: { 数学: 88, 语文: 83, 英语: 87, 物理: 82, 化学: 85 },
    engagement: 85,
    trend: 'up',
    avatar: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHZpZXdCb3g9IjAgMCAzMiAzMiIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxNiIgY3k9IjE2IiByPSIxNiIgZmlsbD0iIzY2N2VlYSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiNmZmYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIwLjNlbSI+546LPC90ZXh0Pjwvc3ZnPg=='
  },
  {
    id: 4,
    name: '赵六',
    className: '九年级2班',
    avgScore: 65,
    subjectScores: { 数学: 62, 语文: 70, 英语: 63, 物理: 65, 化学: 65 },
    engagement: 45,
    trend: 'down',
    avatar: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHZpZXdCb3g9IjAgMCAzMiAzMiIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxNiIgY3k9IjE2IiByPSIxNiIgZmlsbD0iIzY2N2VlYSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiNmZmYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIwLjNlbSI+6LW1PC90ZXh0Pjwvc3ZnPg=='
  }
])

// AI洞察数据
const aiInsights = ref([
  {
    id: 1,
    type: 'warning',
    title: '数学学科需要关注',
    description: '发现有15%的学生在函数单元测试中得分较低，建议加强基础概念讲解。',
    suggestions: [
      '安排额外的函数概念复习课',
      '提供个性化练习题',
      '组织小组讨论活动'
    ]
  },
  {
    id: 2,
    type: 'success',
    title: '语文阅读理解进步显著',
    description: '本月语文阅读理解平均分提升了8分，学生理解能力明显改善。',
    suggestions: [
      '继续保持现有教学方法',
      '增加更多类似题型练习',
      '表彰进步学生'
    ]
  },
  {
    id: 3,
    type: 'info',
    title: '课堂参与度分析',
    description: '发现下午第一节课学生参与度相对较低，可能与午休时间有关。',
    suggestions: [
      '调整下午课程节奏',
      '增加互动环节',
      '考虑课间活动安排'
    ]
  }
])

// 计算属性
const filteredStudentData = computed(() => {
  let filtered = studentData.value

  if (studentSearchQuery.value) {
    filtered = filtered.filter(student => 
      student.name.includes(studentSearchQuery.value)
    )
  }

  if (performanceFilter.value !== 'all') {
    filtered = filtered.filter(student => {
      switch (performanceFilter.value) {
        case 'excellent':
          return student.avgScore >= 90
        case 'struggling':
          return student.avgScore < 70
        case 'improving':
          return student.trend === 'up'
        default:
          return true
      }
    })
  }

  return filtered
})

// 方法定义
const getScoreClass = (score: number) => {
  if (score >= 90) return 'score-excellent'
  if (score >= 80) return 'score-good'
  if (score >= 60) return 'score-average'
  return 'score-poor'
}

const getEngagementColor = (engagement: number) => {
  if (engagement >= 80) return '#10b981'
  if (engagement >= 60) return '#f59e0b'
  return '#ef4444'
}

const exportReport = () => {
  ElMessage.success('正在生成分析报告...')
}

const viewStudentDetail = (student: any) => {
  ElMessage.info(`查看 ${student.name} 的详细信息`)
}

const sendFeedback = (student: any) => {
  ElMessage.info(`向 ${student.name} 发送反馈`)
}

const refreshInsights = () => {
  loadingInsights.value = true
  setTimeout(() => {
    loadingInsights.value = false
    ElMessage.success('AI洞察已更新')
  }, 2000)
}

onMounted(() => {
  console.log('Analytics view mounted')
})
</script>

<style scoped>
.analytics-view {
  padding: 1.5rem;
  background-color: #f8f9fc;
  min-height: calc(100vh - 60px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header-left {
  flex: 1;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.8rem;
  font-weight: 600;
  color: #1a202c;
  margin: 0 0 0.5rem 0;
}

.page-description {
  color: #64748b;
  margin: 0;
  font-size: 1rem;
}

.header-right {
  display: flex;
  gap: 1rem;
  flex-shrink: 0;
}

.metrics-overview {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.metric-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.metric-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.metric-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.student-icon {
  background: #4f46e5;
}

.engagement-icon {
  background: #059669;
}

.performance-icon {
  background: #dc2626;
}

.completion-icon {
  background: #7c3aed;
}

.metric-trend {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.875rem;
  font-weight: 500;
}

.metric-trend.positive {
  color: #059669;
}

.metric-trend.negative {
  color: #dc2626;
}

.metric-value {
  font-size: 2.25rem;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 0.5rem;
}

.metric-label {
  color: #64748b;
  font-size: 0.875rem;
}

.charts-section {
  margin-bottom: 2rem;
}

.chart-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.chart-row .full-width {
  grid-column: 1 / -1;
}

.chart-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.chart-header h3 {
  margin: 0;
  color: #1a202c;
  font-size: 1.125rem;
}

.chart-content {
  height: 300px;
}

.mock-chart {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.chart-placeholder {
  text-align: center;
  color: #6b7280;
}

.chart-placeholder .el-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.chart-data {
  display: flex;
  gap: 2rem;
  margin-top: 1rem;
}

.data-point {
  text-align: center;
}

.point-value {
  font-size: 1.5rem;
  font-weight: 600;
  color: #4f46e5;
}

.point-label {
  font-size: 0.875rem;
  color: #6b7280;
  margin-top: 0.25rem;
}

.distribution-legend {
  margin-top: 1rem;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 2px;
}

.legend-color.excellent {
  background: #10b981;
}

.legend-color.good {
  background: #3b82f6;
}

.legend-color.average {
  background: #f59e0b;
}

.legend-color.poor {
  background: #ef4444;
}

.subject-comparison {
  padding: 2rem;
}

.comparison-bars {
  display: flex;
  justify-content: space-around;
  align-items: end;
  height: 200px;
}

.subject-bar {
  text-align: center;
  flex: 1;
  max-width: 80px;
}

.bar-container {
  height: 150px;
  display: flex;
  align-items: end;
  justify-content: center;
  margin-bottom: 0.5rem;
}

.bar-fill {
  width: 40px;
  border-radius: 4px 4px 0 0;
  transition: height 0.3s ease;
}

.bar-label {
  font-size: 0.875rem;
  color: #374151;
  margin-bottom: 0.25rem;
}

.bar-value {
  font-weight: 600;
  color: #1a202c;
}

.student-performance-section {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-header h3 {
  margin: 0;
  color: #1a202c;
}

.section-controls {
  display: flex;
  gap: 1rem;
}

.student-cell {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.score-cell .score-excellent {
  color: #059669;
  font-weight: 600;
}

.score-cell .score-good {
  color: #3b82f6;
  font-weight: 600;
}

.score-cell .score-average {
  color: #f59e0b;
  font-weight: 600;
}

.score-cell .score-poor {
  color: #ef4444;
  font-weight: 600;
}

.subject-scores {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.subject-score {
  display: flex;
  gap: 0.25rem;
  font-size: 0.875rem;
}

.subject-name {
  color: #6b7280;
}

.engagement-text {
  font-size: 0.75rem;
  color: #6b7280;
  margin-left: 0.5rem;
}

.trend-cell {
  display: flex;
  justify-content: center;
}

.trend-up {
  color: #059669;
}

.trend-down {
  color: #ef4444;
}

.trend-stable {
  color: #6b7280;
}

.ai-insights-panel {
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.panel-header h3 {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  font-size: 1.125rem;
}

.insights-content {
  padding: 1.5rem;
}

.insights-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
}

.insight-card {
  display: flex;
  gap: 1rem;
  padding: 1.5rem;
  background: #f8f9fc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.insight-type {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.insight-type.warning {
  background: #f59e0b;
}

.insight-type.success {
  background: #10b981;
}

.insight-type.info {
  background: #3b82f6;
}

.insight-content {
  flex: 1;
}

.insight-content h4 {
  margin: 0 0 0.5rem 0;
  color: #1a202c;
  font-size: 1rem;
}

.insight-content p {
  margin: 0 0 1rem 0;
  color: #6b7280;
  font-size: 0.875rem;
  line-height: 1.5;
}

.insight-suggestions h5 {
  margin: 0 0 0.5rem 0;
  color: #374151;
  font-size: 0.875rem;
}

.insight-suggestions ul {
  margin: 0;
  padding-left: 1rem;
}

.insight-suggestions li {
  color: #6b7280;
  font-size: 0.875rem;
  margin-bottom: 0.25rem;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .header-right {
    flex-direction: column;
    width: 100%;
  }

  .metrics-overview {
    grid-template-columns: repeat(2, 1fr);
  }

  .chart-row {
    grid-template-columns: 1fr;
  }

  .section-controls {
    flex-direction: column;
  }

  .insights-grid {
    grid-template-columns: 1fr;
  }

  .subject-scores {
    flex-direction: column;
    gap: 0.25rem;
  }

  .comparison-bars {
    flex-direction: column;
    height: auto;
    gap: 1rem;
  }

  .bar-container {
    height: 40px;
    width: 100%;
  }

  .bar-fill {
    width: 100%;
    height: 40px !important;
  }
}
</style>