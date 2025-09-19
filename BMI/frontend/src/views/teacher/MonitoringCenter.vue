<template>
  <div class="monitoring-center">
    <!-- 控制面板 -->
    <div class="control-panel">
      <div class="panel-header">
        <h1 class="center-title">
          <el-icon><Monitor /></el-icon>
          成长陪伴中心
        </h1>
        <div class="control-actions">
          <el-select 
            v-model="selectedClassId" 
            placeholder="选择班级"
            @change="handleClassChange"
            class="class-selector"
          >
            <el-option
              v-for="cls in classList"
              :key="cls.id"
              :label="cls.name"
              :value="cls.id"
            />
          </el-select>
          <el-button type="primary" @click="refreshData">
            <el-icon><Refresh /></el-icon>
            刷新数据
          </el-button>
        </div>
      </div>
    </div>

    <!-- 监控概览 -->
    <div class="monitoring-overview">
      <div class="overview-cards">
        <div class="overview-card online-students">
          <div class="card-icon">
            <el-icon><User /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-value">{{ onlineStudents.length }}</div>
            <div class="card-label">在线学生</div>
            <div class="card-total">/ {{ totalStudents }}</div>
          </div>
        </div>

        <div class="overview-card avg-efficiency">
          <div class="card-icon">
            <el-icon><TrendCharts /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-value">{{ (averageEfficiency * 100).toFixed(1) }}%</div>
            <div class="card-label">平均效率</div>
            <div class="card-trend positive">↗ +2.3%</div>
          </div>
        </div>

        <div class="overview-card alert-count">
          <div class="card-icon">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-value">{{ alertStudents.length }}</div>
            <div class="card-label">需要关注</div>
            <div class="card-trend negative" v-if="alertStudents.length > 0">需处理</div>
          </div>
        </div>

        <div class="overview-card active-tasks">
          <div class="card-icon">
            <el-icon><Document /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-value">{{ activeTasks }}</div>
            <div class="card-label">进行任务</div>
            <div class="card-trend neutral">—</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 异常预警面板 -->
    <div class="alert-panel" v-if="alertStudents.length > 0">
      <h2 class="section-title">
        <el-icon><Bell /></el-icon>
        异常预警
      </h2>
      <div class="alert-list">
        <div 
          v-for="alert in alertStudents" 
          :key="alert.id"
          class="alert-item"
          :class="alert.severity"
        >
          <div class="alert-avatar">
            <AvatarComponent 
              :src="alert.avatar"
              :name="alert.name"
              size="40px"
              show-initials
            />
          </div>
          <div class="alert-content">
            <h3 class="alert-title">{{ alert.name }}</h3>
            <p class="alert-message">{{ alert.message }}</p>
            <div class="alert-time">{{ formatTime(alert.time) }}</div>
          </div>
          <div class="alert-actions">
            <el-button size="small" @click="viewStudentDetail(alert.id)">查看详情</el-button>
            <el-button 
              v-if="alert.severity === 'critical'"
              type="danger" 
              size="small"
              @click="contactParent(alert.id)"
            >
              联系家长
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 学生状态监控 -->
    <div class="student-monitoring">
      <div class="monitoring-tabs">
        <el-tabs v-model="activeMonitoringTab" @tab-click="handleTabChange">
          <el-tab-pane label="实时状态" name="realtime">
            <div class="student-grid">
              <div 
                v-for="student in onlineStudents" 
                :key="student.id"
                class="student-card"
                :class="getStudentStatusClass(student)"
                @click="viewStudentDetail(student.id)"
              >
                <div class="student-header">
                  <AvatarComponent 
                    :src="student.avatar"
                    :name="student.name"
                    size="50px"
                    show-initials
                  />
                  <div class="student-info">
                    <h3 class="student-name">{{ student.name }}</h3>
                    <div class="student-status">{{ getStudentStatusText(student) }}</div>
                  </div>
                  <div class="status-indicator" :class="student.status"></div>
                </div>
                
                <div class="student-metrics">
                  <div class="metric-item">
                    <span class="metric-label">效率</span>
                    <div class="metric-bar">
                      <div 
                        class="metric-fill" 
                        :style="{ width: (student.efficiency * 100) + '%' }"
                      ></div>
                    </div>
                    <span class="metric-value">{{ (student.efficiency * 100).toFixed(0) }}%</span>
                  </div>
                  
                  <div class="metric-item">
                    <span class="metric-label">专注度</span>
                    <div class="metric-bar">
                      <div 
                        class="metric-fill focus" 
                        :style="{ width: (student.focus * 100) + '%' }"
                      ></div>
                    </div>
                    <span class="metric-value">{{ (student.focus * 100).toFixed(0) }}%</span>
                  </div>
                </div>

                <div class="student-activity">
                  <span class="activity-text">{{ student.currentActivity }}</span>
                  <span class="activity-time">{{ formatDuration(student.activityDuration) }}</span>
                </div>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="班级分析" name="analysis">
            <div class="class-analysis">
              <!-- 班级整体分析图表 -->
              <div class="analysis-charts">
                <div class="chart-container">
                  <h3>效率分布</h3>
                  <div class="efficiency-chart" ref="efficiencyChart"></div>
                </div>
                <div class="chart-container">
                  <h3>学习时长统计</h3>
                  <div class="time-chart" ref="timeChart"></div>
                </div>
              </div>
              
              <!-- 学科表现分析 -->
              <div class="subject-analysis">
                <h3>学科表现</h3>
                <div class="subject-grid">
                  <div 
                    v-for="subject in subjectPerformance" 
                    :key="subject.name"
                    class="subject-item"
                  >
                    <div class="subject-name">{{ subject.name }}</div>
                    <div class="subject-score">
                      <el-progress 
                        :percentage="subject.averageScore" 
                        :color="getScoreColor(subject.averageScore)"
                      />
                    </div>
                    <div class="subject-trend" :class="subject.trend > 0 ? 'positive' : 'negative'">
                      {{ subject.trend > 0 ? '↗' : '↘' }} {{ Math.abs(subject.trend).toFixed(1) }}%
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  Monitor, Refresh, User, TrendCharts, Warning, Document, Bell
} from '@element-plus/icons-vue'
import AvatarComponent from '@/components/common/AvatarComponent.vue'

const router = useRouter()

// 响应式数据
const selectedClassId = ref('class_001')
const activeMonitoringTab = ref('realtime')
const totalStudents = ref(86)
const averageEfficiency = ref(0.82)
const activeTasks = ref(12)

// 班级列表
const classList = ref([
  { id: 'class_001', name: '高二(1)班' },
  { id: 'class_002', name: '高二(2)班' },
  { id: 'class_003', name: '高二(3)班' }
])

// 在线学生数据
const onlineStudents = ref([
  {
    id: 'student_001',
    name: '张小明',
    avatar: '',
    status: 'active',
    efficiency: 0.85,
    focus: 0.92,
    currentActivity: '数学练习',
    activityDuration: 1800, // 30分钟
    lastActive: new Date()
  },
  {
    id: 'student_002',
    name: '李小红',
    avatar: '',
    status: 'idle',
    efficiency: 0.78,
    focus: 0.65,
    currentActivity: '休息中',
    activityDuration: 300, // 5分钟
    lastActive: new Date(Date.now() - 5 * 60 * 1000)
  },
  {
    id: 'student_003',
    name: '王小华',
    avatar: '',
    status: 'struggling',
    efficiency: 0.45,
    focus: 0.38,
    currentActivity: '语文阅读',
    activityDuration: 2400, // 40分钟
    lastActive: new Date()
  }
])

// 异常预警学生
const alertStudents = ref([
  {
    id: 'student_003',
    name: '王小华',
    avatar: '',
    severity: 'critical',
    message: '学习效率持续低于50%，建议立即关注',
    time: new Date()
  },
  {
    id: 'student_004',
    name: '赵小刚',
    avatar: '',
    severity: 'warning',
    message: '连续3天未完成作业，需要跟进',
    time: new Date(Date.now() - 2 * 60 * 60 * 1000)
  }
])

// 学科表现数据
const subjectPerformance = ref([
  { name: '数学', averageScore: 85, trend: 2.5 },
  { name: '语文', averageScore: 78, trend: -1.2 },
  { name: '英语', averageScore: 82, trend: 3.8 },
  { name: '物理', averageScore: 74, trend: 1.5 },
  { name: '化学', averageScore: 80, trend: -0.8 }
])

// 计算属性
const onlineCount = computed(() => onlineStudents.value.length)

// 方法
const handleClassChange = (classId: string) => {
  console.log('切换班级:', classId)
  refreshData()
}

const refreshData = () => {
  ElMessage.success('数据已刷新')
}

const handleTabChange = (tab: any) => {
  if (tab.name === 'analysis') {
    // 初始化图表
    nextTick(() => {
      initCharts()
    })
  }
}

const getStudentStatusClass = (student: any) => {
  return {
    'status-active': student.status === 'active',
    'status-idle': student.status === 'idle',
    'status-struggling': student.status === 'struggling'
  }
}

const getStudentStatusText = (student: any) => {
  const statusMap = {
    active: '学习中',
    idle: '休息中',
    struggling: '需要帮助'
  }
  return statusMap[student.status] || '未知状态'
}

const formatTime = (time: Date) => {
  const now = new Date()
  const diff = now.getTime() - time.getTime()
  
  if (diff < 60 * 1000) {
    return '刚刚'
  } else if (diff < 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 1000))}分钟前`
  } else {
    return `${Math.floor(diff / (60 * 60 * 1000))}小时前`
  }
}

const formatDuration = (seconds: number) => {
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) {
    return `${minutes}分钟`
  }
  const hours = Math.floor(minutes / 60)
  const remainingMinutes = minutes % 60
  return `${hours}小时${remainingMinutes}分钟`
}

const getScoreColor = (score: number) => {
  if (score >= 90) return '#67c23a'
  if (score >= 80) return '#409eff'
  if (score >= 70) return '#e6a23c'
  return '#f56c6c'
}

const viewStudentDetail = (studentId: string) => {
  // 这里可以打开学生详情页面或弹窗
  ElMessage.info(`查看学生 ${studentId} 的详情`)
}

const contactParent = (studentId: string) => {
  // 联系家长功能
  ElMessage.info(`联系学生 ${studentId} 的家长`)
}

const initCharts = () => {
  // 这里可以初始化ECharts图表
  console.log('初始化分析图表')
}

// 生命周期
onMounted(() => {
  refreshData()
})
</script>

<style scoped>
.monitoring-center {
  padding: 24px;
  background: #f5f7fa;
  min-height: 100vh;
}

.control-panel {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.center-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #333;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.control-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.class-selector {
  min-width: 150px;
}

.monitoring-overview {
  margin-bottom: 24px;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.overview-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.overview-card:hover {
  transform: translateY(-2px);
}

.card-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  color: white;
}

.online-students .card-icon {
  background: #10b981;
}

.avg-efficiency .card-icon {
  background: #3b82f6;
}

.alert-count .card-icon {
  background: #ef4444;
}

.active-tasks .card-icon {
  background: #f59e0b;
}

.card-value {
  font-size: 2rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 4px;
}

.card-label {
  font-size: 0.875rem;
  color: #666;
  margin-bottom: 4px;
}

.card-total {
  font-size: 0.75rem;
  color: #999;
}

.card-trend {
  font-size: 0.75rem;
  font-weight: 600;
}

.card-trend.positive {
  color: #10b981;
}

.card-trend.negative {
  color: #ef4444;
}

.card-trend.neutral {
  color: #9ca3af;
}

.alert-panel {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border-left: 4px solid #ef4444;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 20px 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.alert-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.alert-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  transition: all 0.3s ease;
}

.alert-item:hover {
  border-color: #d1d5db;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.alert-item.critical {
  background: #fef2f2;
  border-color: #fecaca;
}

.alert-item.warning {
  background: #fffbeb;
  border-color: #fed7aa;
}

.alert-content {
  flex: 1;
}

.alert-title {
  font-size: 1rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 4px 0;
}

.alert-message {
  font-size: 0.875rem;
  color: #666;
  margin: 0 0 8px 0;
}

.alert-time {
  font-size: 0.75rem;
  color: #999;
}

.alert-actions {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.student-monitoring {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.student-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.student-card {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.student-card:hover {
  border-color: #3b82f6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
}

.student-card.status-active {
  border-left: 4px solid #10b981;
}

.student-card.status-idle {
  border-left: 4px solid #f59e0b;
}

.student-card.status-struggling {
  border-left: 4px solid #ef4444;
}

.student-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  position: relative;
}

.student-info {
  flex: 1;
}

.student-name {
  font-size: 1rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 4px 0;
}

.student-status {
  font-size: 0.75rem;
  color: #666;
}

.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  position: absolute;
  top: 0;
  right: 0;
}

.status-indicator.active {
  background: #10b981;
}

.status-indicator.idle {
  background: #f59e0b;
}

.status-indicator.struggling {
  background: #ef4444;
}

.student-metrics {
  margin-bottom: 12px;
}

.metric-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.metric-label {
  font-size: 0.75rem;
  color: #666;
  min-width: 50px;
}

.metric-bar {
  flex: 1;
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  overflow: hidden;
}

.metric-fill {
  height: 100%;
  background: #3b82f6;
  transition: width 0.3s ease;
}

.metric-fill.focus {
  background: #10b981;
}

.metric-value {
  font-size: 0.75rem;
  font-weight: 600;
  color: #333;
  min-width: 35px;
}

.student-activity {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.75rem;
  color: #666;
  background: #f9fafb;
  padding: 8px 12px;
  border-radius: 6px;
}

.class-analysis {
  padding: 20px 0;
}

.analysis-charts {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  margin-bottom: 32px;
}

.chart-container {
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
}

.chart-container h3 {
  font-size: 1rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 16px 0;
}

.efficiency-chart,
.time-chart {
  height: 200px;
  background: white;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
}

.subject-analysis h3 {
  font-size: 1.125rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 16px 0;
}

.subject-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.subject-item {
  background: #f9fafb;
  border-radius: 8px;
  padding: 16px;
}

.subject-name {
  font-size: 0.875rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.subject-score {
  margin-bottom: 8px;
}

.subject-trend {
  font-size: 0.75rem;
  font-weight: 600;
}

.subject-trend.positive {
  color: #10b981;
}

.subject-trend.negative {
  color: #ef4444;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .overview-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .analysis-charts {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .monitoring-center {
    padding: 16px;
  }
  
  .panel-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .overview-cards {
    grid-template-columns: 1fr;
  }
  
  .student-grid {
    grid-template-columns: 1fr;
  }
  
  .alert-item {
    flex-direction: column;
    gap: 12px;
  }
}
</style>