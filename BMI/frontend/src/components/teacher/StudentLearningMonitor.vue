<template>
  <div class="student-learning-monitor">
    <!-- 头部控制栏 -->
    <div class="monitor-header">
      <div class="header-left">
        <h2 class="monitor-title">
          <svg-icon name="monitor" class="title-icon" />
          学习成长监控台
        </h2>
        <p class="monitor-subtitle">实时追踪学生个性化学习路径与效率优化</p>
      </div>
      <div class="header-controls">
        <!-- 时间范围选择 -->
        <el-select v-model="selectedPeriod" placeholder="选择时间范围" class="period-select">
          <el-option label="今日" value="today" />
          <el-option label="本周" value="week" />
          <el-option label="本月" value="month" />
          <el-option label="本学期" value="semester" />
        </el-select>
        
        <!-- 学科过滤 -->
        <el-select v-model="selectedSubject" placeholder="选择学科" class="subject-select">
          <el-option label="全部学科" value="all" />
          <el-option v-for="subject in subjects" :key="subject" :label="subject" :value="subject" />
        </el-select>
        
        <!-- 实时刷新开关 -->
        <el-switch 
          v-model="realTimeMode" 
          active-text="实时陪伴" 
          inactive-text="手动刷新"
          @change="handleRealTimeToggle"
        />
      </div>
    </div>

    <!-- 学生列表和详情 -->
    <div class="monitor-main" v-loading="loading">
      <div class="students-panel">
        <!-- 学生搜索和筛选 -->
        <div class="students-search">
          <el-input
            v-model="searchQuery"
            placeholder="搜索学生姓名或ID..."
            prefix-icon="el-icon-search"
            @input="handleSearch"
          />
          
          <!-- 学生状态过滤 -->
          <div class="student-filters">
            <el-button-group>
              <el-button 
                :type="activeFilter === 'all' ? 'primary' : ''"
                @click="setFilter('all')"
                size="small"
              >
                全部 ({{ filteredStudents.length }})
              </el-button>
              <el-button 
                :type="activeFilter === 'active' ? 'primary' : ''"
                @click="setFilter('active')"
                size="small"
              >
                学习中 ({{ activeStudentsCount }})
              </el-button>
              <el-button 
                :type="activeFilter === 'challenges' ? 'warning' : ''"
                @click="setFilter('challenges')"
                size="small"
              >
                需关注 ({{ challengeStudentsCount }})
              </el-button>
              <el-button 
                :type="activeFilter === 'efficient' ? 'success' : ''"
                @click="setFilter('efficient')"
                size="small"
              >
                高效率 ({{ efficientStudentsCount }})
              </el-button>
            </el-button-group>
          </div>
        </div>

        <!-- 学生卡片列表 -->
        <div class="students-list">
          <div 
            v-for="student in paginatedStudents" 
            :key="student.id"
            class="student-card"
            :class="{ 
              'active': selectedStudent?.id === student.id,
              'has-challenges': student.unresolved_challenges > 0,
              'high-efficiency': student.efficiency_score >= 0.8
            }"
            @click="selectStudent(student)"
          >
            <!-- 学生头像和基本信息 -->
            <div class="student-avatar">
              <AvatarComponent 
                :src="student.avatar"
                :name="student.name"
                :alt="student.name"
                size="48px"
                show-initials
              />
              <div class="status-indicator" :class="getStudentStatus(student)"></div>
            </div>
            
            <div class="student-info">
              <div class="student-name">{{ student.name }}</div>
              <div class="student-meta">
                <span class="student-id">ID: {{ student.student_id }}</span>
                <span class="student-grade">{{ student.grade_level }}</span>
              </div>
            </div>

            <!-- 实时状态指标 -->
            <div class="student-metrics">
              <!-- 今日学习时长 -->
              <div class="metric-item">
                <div class="metric-value">{{ formatTime(student.today_study_time) }}</div>
                <div class="metric-label">今日学时</div>
              </div>
              
              <!-- 效率得分 -->
              <div class="metric-item">
                <div class="metric-value efficiency" :class="getEfficiencyClass(student.efficiency_score)">
                  {{ (student.efficiency_score * 100).toFixed(0) }}%
                </div>
                <div class="metric-label">学习效率</div>
              </div>
              
              <!-- 目标完成率 -->
              <div class="metric-item">
                <div class="metric-value">{{ student.goals_completion_rate }}%</div>
                <div class="metric-label">目标达成</div>
              </div>
            </div>

            <!-- 挑战警示 -->
            <div v-if="student.unresolved_challenges > 0" class="challenge-alert">
              <el-icon><Warning /></el-icon>
              {{ student.unresolved_challenges }}个待解决挑战
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <div class="students-pagination" v-if="totalStudents > pageSize">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="totalStudents"
            layout="prev, pager, next"
            small
          />
        </div>
      </div>

      <!-- 学生详情面板 -->
      <div class="student-detail-panel" v-if="selectedStudent">
        <!-- 学生详情头部 -->
        <div class="detail-header">
          <div class="student-profile">
            <AvatarComponent 
              :src="selectedStudent.avatar"
              :name="selectedStudent.name"
              :alt="selectedStudent.name"
              size="80px"
              show-initials
            />
            <div class="profile-info">
              <h3 class="profile-name">{{ selectedStudent.name }}</h3>
              <div class="profile-meta">
                <span class="meta-item">{{ selectedStudent.grade_level }}</span>
                <span class="meta-item">学号: {{ selectedStudent.student_id }}</span>
                <span class="meta-item">入学: {{ formatDate(selectedStudent.enrollment_date) }}</span>
              </div>
              <div class="profile-tags">
                <el-tag 
                  v-for="tag in selectedStudent.learning_tags" 
                  :key="tag"
                  size="small"
                  :type="getTagType(tag)"
                >
                  {{ tag }}
                </el-tag>
              </div>
            </div>
          </div>
          
          <div class="detail-actions">
            <el-button type="primary" icon="el-icon-chat-dot-round" @click="openCommunication">
              沟通交流
            </el-button>
            <el-button type="success" icon="el-icon-edit-outline" @click="setPersonalizedGoals">
              设定目标
            </el-button>
            <el-button type="warning" icon="el-icon-warning-outline" @click="viewChallenges">
              查看挑战
            </el-button>
          </div>
        </div>

        <!-- 实时学习仪表盘 -->
        <div class="learning-dashboard">
          <!-- 核心指标卡片 -->
          <div class="metrics-grid">
            <div class="metric-card">
              <div class="card-header">
                <h4>学习效率</h4>
                <el-tooltip content="基于学习时间、理解程度和目标达成率的综合评估" placement="top">
                  <el-icon><QuestionFilled /></el-icon>
                </el-tooltip>
              </div>
              <div class="card-content">
                <div class="efficiency-gauge">
                  <div 
                    class="gauge-fill" 
                    :style="{ width: `${selectedStudent.efficiency_score * 100}%` }"
                    :class="getEfficiencyClass(selectedStudent.efficiency_score)"
                  ></div>
                  <div class="gauge-value">{{ (selectedStudent.efficiency_score * 100).toFixed(1) }}%</div>
                </div>
                <div class="efficiency-details">
                  <div class="detail-item">
                    <span>相对同龄人:</span>
                    <span :class="selectedStudent.peer_comparison > 0 ? 'positive' : 'negative'">
                      {{ selectedStudent.peer_comparison > 0 ? '+' : '' }}{{ (selectedStudent.peer_comparison * 100).toFixed(1) }}%
                    </span>
                  </div>
                  <div class="detail-item">
                    <span>优化潜力:</span>
                    <span>{{ (selectedStudent.optimization_potential * 100).toFixed(1) }}%</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="metric-card">
              <div class="card-header">
                <h4>学习速度</h4>
                <el-tooltip content="每小时掌握的概念数量" placement="top">
                  <el-icon><QuestionFilled /></el-icon>
                </el-tooltip>
              </div>
              <div class="card-content">
                <div class="velocity-display">
                  <div class="velocity-value">{{ selectedStudent.learning_velocity.toFixed(1) }}</div>
                  <div class="velocity-unit">概念/小时</div>
                </div>
                <div class="velocity-trend">
                  <el-icon :class="getVelocityTrendClass(selectedStudent.velocity_trend)">
                    <component :is="getVelocityTrendIcon(selectedStudent.velocity_trend)" />
                  </el-icon>
                  <span>{{ selectedStudent.velocity_trend_text }}</span>
                </div>
              </div>
            </div>

            <div class="metric-card">
              <div class="card-header">
                <h4>知识保持率</h4>
                <el-tooltip content="已学知识的长期记忆保持程度" placement="top">
                  <el-icon><QuestionFilled /></el-icon>
                </el-tooltip>
              </div>
              <div class="card-content">
                <div class="retention-chart">
                  <div class="retention-bar">
                    <div 
                      class="retention-fill" 
                      :style="{ width: `${selectedStudent.retention_rate * 100}%` }"
                    ></div>
                  </div>
                  <div class="retention-value">{{ (selectedStudent.retention_rate * 100).toFixed(1) }}%</div>
                </div>
                <div class="retention-breakdown">
                  <div v-for="subject in selectedStudent.subject_retention" :key="subject.name" class="subject-retention">
                    <span class="subject-name">{{ subject.name }}</span>
                    <div class="subject-bar">
                      <div class="subject-fill" :style="{ width: `${subject.retention * 100}%` }"></div>
                    </div>
                    <span class="subject-value">{{ (subject.retention * 100).toFixed(0) }}%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 每日学习目标追踪 -->
          <div class="goals-tracking">
            <div class="section-header">
              <h4>每日学习目标追踪</h4>
              <div class="header-actions">
                <el-button size="small" @click="refreshGoals">刷新</el-button>
                <el-button size="small" type="primary" @click="addNewGoal">新增目标</el-button>
              </div>
            </div>
            
            <div class="goals-timeline">
              <div class="timeline-header">
                <div class="date-selector">
                  <el-date-picker
                    v-model="selectedDate"
                    type="date"
                    placeholder="选择日期"
                    @change="loadGoalsForDate"
                    size="small"
                  />
                </div>
                <div class="goals-summary">
                  <span class="summary-item">
                    已完成: <strong>{{ completedGoalsCount }}</strong>
                  </span>
                  <span class="summary-item">
                    进行中: <strong>{{ inProgressGoalsCount }}</strong>
                  </span>
                  <span class="summary-item">
                    未开始: <strong>{{ notStartedGoalsCount }}</strong>
                  </span>
                </div>
              </div>

              <div class="goals-list">
                <div 
                  v-for="goal in dailyGoals" 
                  :key="goal.id"
                  class="goal-item"
                  :class="`status-${goal.status}`"
                >
                  <div class="goal-status-indicator">
                    <el-icon v-if="goal.status === 'completed'"><SuccessFilled /></el-icon>
                    <el-icon v-else-if="goal.status === 'in_progress'"><Loading /></el-icon>
                    <el-icon v-else><Clock /></el-icon>
                  </div>
                  
                  <div class="goal-content">
                    <div class="goal-header">
                      <h5 class="goal-title">{{ goal.title }}</h5>
                      <div class="goal-meta">
                        <el-tag :type="getGoalTypeTag(goal.goal_type)" size="small">{{ goal.goal_type }}</el-tag>
                        <span class="goal-subject">{{ goal.subject }}</span>
                        <span class="goal-priority">优先级: {{ goal.priority_level }}/5</span>
                      </div>
                    </div>
                    
                    <div class="goal-description">{{ goal.description }}</div>
                    
                    <div class="goal-progress">
                      <div class="progress-bar">
                        <div 
                          class="progress-fill" 
                          :style="{ width: `${goal.progress_percentage}%` }"
                        ></div>
                      </div>
                      <span class="progress-text">{{ goal.progress_percentage.toFixed(1) }}%</span>
                    </div>
                    
                    <div class="goal-metrics">
                      <div class="metric-group">
                        <span class="metric-label">预计用时:</span>
                        <span class="metric-value">{{ formatTime(goal.expected_duration_minutes) }}</span>
                      </div>
                      <div class="metric-group" v-if="goal.actual_duration_minutes">
                        <span class="metric-label">实际用时:</span>
                        <span class="metric-value" :class="getTimeEfficiencyClass(goal.expected_duration_minutes, goal.actual_duration_minutes)">
                          {{ formatTime(goal.actual_duration_minutes) }}
                        </span>
                      </div>
                      <div class="metric-group" v-if="goal.mastery_level">
                        <span class="metric-label">掌握程度:</span>
                        <span class="metric-value">{{ (goal.mastery_level * 100).toFixed(1) }}%</span>
                      </div>
                    </div>
                    
                    <!-- AI推荐建议 -->
                    <div v-if="goal.ai_recommendations && goal.ai_recommendations.length > 0" class="goal-recommendations">
                      <div class="recommendations-header">
                        <el-icon><Sunny /></el-icon>
                        AI建议
                      </div>
                      <div class="recommendations-list">
                        <div v-for="rec in goal.ai_recommendations" :key="rec.id" class="recommendation-item">
                          {{ rec.suggestion }}
                        </div>
                      </div>
                    </div>
                  </div>
                  
                  <div class="goal-actions">
                    <el-button size="small" @click="editGoal(goal)">编辑</el-button>
                    <el-button size="small" type="primary" v-if="goal.status !== 'completed'" @click="markGoalCompleted(goal)">
                      完成
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 核心挑战识别与解决 -->
          <div class="challenges-section">
            <div class="section-header">
              <h4>核心挑战分析</h4>
              <div class="header-actions">
                <el-button size="small" @click="refreshChallenges">刷新分析</el-button>
                <el-button size="small" type="warning" @click="createInterventionPlan">制定干预方案</el-button>
              </div>
            </div>

            <div class="challenges-grid">
              <div 
                v-for="challenge in learningChallenges" 
                :key="challenge.id"
                class="challenge-card"
                :class="`level-${challenge.level}`"
              >
                <div class="challenge-header">
                  <div class="challenge-title">
                    <el-icon class="challenge-icon" :class="`challenge-${challenge.challenge_type}`">
                      <component :is="getChallengeIcon(challenge.challenge_type)" />
                    </el-icon>
                    <h5>{{ challenge.title }}</h5>
                  </div>
                  <el-tag :type="getChallengeLevelTag(challenge.level)" size="small">
                    {{ challenge.level }}
                  </el-tag>
                </div>

                <div class="challenge-content">
                  <p class="challenge-description">{{ challenge.description }}</p>
                  
                  <div class="challenge-stats">
                    <div class="stat-item">
                      <span class="stat-label">类型:</span>
                      <span class="stat-value">{{ getChallengeTypeText(challenge.challenge_type) }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="stat-label">出现频率:</span>
                      <span class="stat-value">{{ challenge.occurrence_count }}次</span>
                    </div>
                    <div class="stat-item">
                      <span class="stat-label">影响学科:</span>
                      <span class="stat-value">{{ challenge.subject }}</span>
                    </div>
                  </div>

                  <!-- 根本原因分析 -->
                  <div v-if="challenge.root_cause_analysis" class="root-cause-analysis">
                    <div class="analysis-header">根本原因分析</div>
                    <div class="analysis-content">
                      <div v-for="cause in challenge.root_cause_analysis.causes" :key="cause.id" class="cause-item">
                        <div class="cause-type">{{ cause.type }}</div>
                        <div class="cause-description">{{ cause.description }}</div>
                        <div class="cause-confidence">置信度: {{ (cause.confidence * 100).toFixed(1) }}%</div>
                      </div>
                    </div>
                  </div>

                  <!-- 干预策略建议 -->
                  <div v-if="challenge.intervention_strategies" class="intervention-strategies">
                    <div class="strategies-header">推荐干预策略</div>
                    <div class="strategies-list">
                      <div v-for="strategy in challenge.intervention_strategies" :key="strategy.id" class="strategy-item">
                        <div class="strategy-title">{{ strategy.title }}</div>
                        <div class="strategy-description">{{ strategy.description }}</div>
                        <div class="strategy-actions">
                          <el-button size="mini" type="primary" @click="implementStrategy(strategy)">
                            实施策略
                          </el-button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="challenge-actions">
                  <el-button size="small" @click="viewChallengeDetails(challenge)">详情</el-button>
                  <el-button size="small" type="success" v-if="!challenge.is_resolved" @click="markChallengeResolved(challenge)">
                    标记已解决
                  </el-button>
                </div>
              </div>
            </div>
          </div>

          <!-- 学习效率趋势图表 -->
          <div class="efficiency-trends">
            <div class="section-header">
              <h4>学习效率趋势</h4>
              <div class="header-actions">
                <el-button-group size="small">
                  <el-button 
                    :type="trendPeriod === 'week' ? 'primary' : ''"
                    @click="setTrendPeriod('week')"
                  >
                    近一周
                  </el-button>
                  <el-button 
                    :type="trendPeriod === 'month' ? 'primary' : ''"
                    @click="setTrendPeriod('month')"
                  >
                    近一月
                  </el-button>
                  <el-button 
                    :type="trendPeriod === 'semester' ? 'primary' : ''"
                    @click="setTrendPeriod('semester')"
                  >
                    本学期
                  </el-button>
                </el-button-group>
              </div>
            </div>
            
            <div class="trends-chart">
              <StudentEfficiencyChart 
                :student-id="selectedStudent.id" 
                :period="trendPeriod"
                :height="300"
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 对话框 -->
    <!-- 设定个性化目标对话框 -->
    <el-dialog
      v-model="goalDialogVisible"
      title="设定个性化学习目标"
      :width="600"
      :before-close="handleGoalDialogClose"
    >
      <div class="goal-form">
        <!-- 目标设定表单内容 -->
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="goalDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="savePersonalizedGoal">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 其他对话框... -->
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Warning, QuestionFilled, SuccessFilled, Loading, Clock, 
  Sunny, DataAnalysis, ChatDotRound, Edit 
} from '@element-plus/icons-vue'
import SvgIcon from '../common/SvgIcon.vue'
import AvatarComponent from '../common/AvatarComponent.vue'
import StudentEfficiencyChart from './StudentEfficiencyChart.vue'

// 组件props
interface Props {
  classId?: string
  teacherId?: string
  initialStudents?: Student[]
}

const props = withDefaults(defineProps<Props>(), {
  classId: '',
  teacherId: '',
  initialStudents: () => []
})

// 学生数据接口
interface Student {
  id: string
  student_id: string
  name: string
  avatar?: string
  grade_level: string
  enrollment_date: string
  learning_tags: string[]
  today_study_time: number // 分钟
  efficiency_score: number // 0-1
  goals_completion_rate: number // 百分比
  unresolved_challenges: number
  peer_comparison: number // 相对同龄人的差异
  optimization_potential: number // 优化潜力 0-1
  learning_velocity: number // 概念/小时
  velocity_trend: 'up' | 'down' | 'stable'
  velocity_trend_text: string
  retention_rate: number // 0-1
  subject_retention: Array<{
    name: string
    retention: number
  }>
}

// 学习目标接口
interface DailyLearningGoal {
  id: string
  title: string
  description: string
  goal_type: string
  subject: string
  status: 'not_started' | 'in_progress' | 'completed' | 'partially_completed'
  progress_percentage: number
  priority_level: number
  expected_duration_minutes: number
  actual_duration_minutes?: number
  mastery_level?: number
  ai_recommendations?: Array<{
    id: string
    suggestion: string
  }>
}

// 学习挑战接口
interface LearningChallenge {
  id: string
  title: string
  description: string
  challenge_type: string
  level: 'low' | 'medium' | 'high' | 'critical'
  subject: string
  occurrence_count: number
  is_resolved: boolean
  root_cause_analysis?: {
    causes: Array<{
      id: string
      type: string
      description: string
      confidence: number
    }>
  }
  intervention_strategies?: Array<{
    id: string
    title: string
    description: string
  }>
}

// 响应式数据
const loading = ref(false)
const realTimeMode = ref(false)
const searchQuery = ref('')
const selectedPeriod = ref('week')
const selectedSubject = ref('all')
const activeFilter = ref('all')
const selectedStudent = ref<Student | null>(null)
const selectedDate = ref(new Date())
const trendPeriod = ref('week')

// 学生相关数据
const students = ref<Student[]>([])
const subjects = ref<string[]>(['数学', '语文', '英语', '物理', '化学', '生物'])
const dailyGoals = ref<DailyLearningGoal[]>([])
const learningChallenges = ref<LearningChallenge[]>([])

// 分页
const currentPage = ref(1)
const pageSize = ref(20)

// 对话框状态
const goalDialogVisible = ref(false)

// 实时更新定时器
let realTimeTimer: NodeJS.Timeout | null = null

// 计算属性
const filteredStudents = computed(() => {
  let filtered = students.value

  // 搜索过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(s => 
      s.name.toLowerCase().includes(query) || 
      s.student_id.toLowerCase().includes(query)
    )
  }

  // 学科过滤
  if (selectedSubject.value !== 'all') {
    // 这里需要根据学生的学习记录进行过滤
    // 暂时保持所有学生
  }

  // 状态过滤
  if (activeFilter.value !== 'all') {
    filtered = filtered.filter(s => {
      switch (activeFilter.value) {
        case 'active':
          return s.today_study_time > 0
        case 'challenges':
          return s.unresolved_challenges > 0
        case 'efficient':
          return s.efficiency_score >= 0.8
        default:
          return true
      }
    })
  }

  return filtered
})

const paginatedStudents = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredStudents.value.slice(start, end)
})

const totalStudents = computed(() => filteredStudents.value.length)

const activeStudentsCount = computed(() => 
  students.value.filter(s => s.today_study_time > 0).length
)

const challengeStudentsCount = computed(() =>
  students.value.filter(s => s.unresolved_challenges > 0).length
)

const efficientStudentsCount = computed(() =>
  students.value.filter(s => s.efficiency_score >= 0.8).length
)

// 每日目标统计
const completedGoalsCount = computed(() =>
  dailyGoals.value.filter(g => g.status === 'completed').length
)

const inProgressGoalsCount = computed(() =>
  dailyGoals.value.filter(g => g.status === 'in_progress').length
)

const notStartedGoalsCount = computed(() =>
  dailyGoals.value.filter(g => g.status === 'not_started').length
)

// 方法
const loadStudents = async () => {
  loading.value = true
  try {
    // 使用模拟数据（Supabase集成后替换为真实API调用）
    // const response = await fetch(`/api/teacher/students?class_id=${props.classId}&period=${selectedPeriod.value}`)
    console.log('使用模拟学生数据，班级ID:', props.classId, '时间范围:', selectedPeriod.value)
    
    // 模拟学生数据
    students.value = [
      { id: 1, name: '张小明', className: '六年级1班', learningEfficiency: 85 },
      { id: 2, name: '李小红', className: '六年级1班', learningEfficiency: 92 },
      { id: 3, name: '王小刚', className: '六年级1班', learningEfficiency: 78 }
    ]
  } catch (error) {
    console.error('加载学生数据失败:', error)
    ElMessage.error('加载学生数据失败')
  } finally {
    loading.value = false
  }
}

const selectStudent = (student: Student) => {
  selectedStudent.value = student
  loadStudentDetail()
}

const loadStudentDetail = async () => {
  if (!selectedStudent.value) return
  
  try {
    // 并行加载学生详细数据
    await Promise.all([
      loadGoalsForDate(),
      loadChallenges(),
    ])
  } catch (error) {
    console.error('加载学生详情失败:', error)
    ElMessage.error('加载学生详情失败')
  }
}

const loadGoalsForDate = async () => {
  if (!selectedStudent.value) return
  
  try {
    const dateStr = selectedDate.value.toISOString().split('T')[0]
    // 使用模拟数据（Supabase集成后替换为真实API调用）
    // const response = await fetch(`/api/students/${selectedStudent.value.id}/goals?date=${dateStr}`)
    console.log('使用模拟日常目标数据，学生ID:', selectedStudent.value.id, '日期:', dateStr)
    
    // 模拟日常学习目标
    dailyGoals.value = [
      { id: 1, goal_title: '完成数学练习题', progress_percentage: 80, status: 'in_progress' },
      { id: 2, goal_title: '背诵古诗词', progress_percentage: 100, status: 'completed' }
    ]
  } catch (error) {
    console.error('加载学习目标失败:', error)
    ElMessage.error('加载学习目标失败')
  }
}

const loadChallenges = async () => {
  if (!selectedStudent.value) return
  
  try {
    // 使用模拟数据（Supabase集成后替换为真实API调用）
    // const response = await fetch(`/api/students/${selectedStudent.value.id}/challenges?status=unresolved`)
    console.log('使用模拟学习挑战数据，学生ID:', selectedStudent.value.id)
    
    // 模拟学习挑战
    learningChallenges.value = [
      { id: 1, challenge_title: '理解分数概念', is_resolved: false },
      { id: 2, challenge_title: '英语语法困难', is_resolved: false }
    ]
  } catch (error) {
    console.error('加载学习挑战失败:', error)
    ElMessage.error('加载学习挑战失败')
  }
}

// 事件处理
const handleSearch = () => {
  currentPage.value = 1
}

const setFilter = (filter: string) => {
  activeFilter.value = filter
  currentPage.value = 1
}

const handleRealTimeToggle = (enabled: boolean) => {
  if (enabled) {
    startRealTimeUpdates()
  } else {
    stopRealTimeUpdates()
  }
}

const startRealTimeUpdates = () => {
  realTimeTimer = setInterval(() => {
    loadStudents()
    if (selectedStudent.value) {
      loadStudentDetail()
    }
  }, 30000) // 30秒更新一次
}

const stopRealTimeUpdates = () => {
  if (realTimeTimer) {
    clearInterval(realTimeTimer)
    realTimeTimer = null
  }
}

const setTrendPeriod = (period: string) => {
  trendPeriod.value = period
}

// 目标管理
const refreshGoals = () => {
  loadGoalsForDate()
}

const addNewGoal = () => {
  goalDialogVisible.value = true
}

const editGoal = (goal: DailyLearningGoal) => {
  // 编辑目标逻辑
}

const markGoalCompleted = async (goal: DailyLearningGoal) => {
  try {
    // 使用模拟数据（Supabase集成后替换为真实API调用）
    // await fetch(`/api/goals/${goal.id}/complete`, { method: 'POST' })
    console.log('模拟标记目标完成，目标ID:', goal.id)
    goal.status = 'completed'
    goal.progress_percentage = 100
    ElMessage.success('目标已完成')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 挑战管理
const refreshChallenges = () => {
  loadChallenges()
}

const viewChallengeDetails = (challenge: LearningChallenge) => {
  // 查看挑战详情
}

const markChallengeResolved = async (challenge: LearningChallenge) => {
  try {
    // 使用模拟数据（Supabase集成后替换为真实API调用）
    // await fetch(`/api/challenges/${challenge.id}/resolve`, { method: 'POST' })
    console.log('模拟标记挑战已解决，挑战ID:', challenge.id)
    challenge.is_resolved = true
    ElMessage.success('挑战已标记为已解决')
    refreshChallenges()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const implementStrategy = (strategy: any) => {
  // 实施干预策略
  ElMessage.info('正在准备实施策略...')
}

// 其他操作
const openCommunication = () => {
  // 打开沟通界面
}

const setPersonalizedGoals = () => {
  goalDialogVisible.value = true
}

const viewChallenges = () => {
  // 查看所有挑战
}

const createInterventionPlan = () => {
  // 创建干预方案
}

const savePersonalizedGoal = () => {
  // 保存个性化目标
  goalDialogVisible.value = false
}

const handleGoalDialogClose = () => {
  goalDialogVisible.value = false
}

// 辅助函数
const formatTime = (minutes: number): string => {
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return hours > 0 ? `${hours}h${mins}m` : `${mins}m`
}

const formatDate = (dateStr: string): string => {
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const getStudentStatus = (student: Student): string => {
  if (student.today_study_time > 0) return 'active'
  if (student.unresolved_challenges > 0) return 'warning'
  return 'inactive'
}

const getEfficiencyClass = (score: number): string => {
  if (score >= 0.8) return 'high'
  if (score >= 0.6) return 'medium'
  return 'low'
}

const getVelocityTrendClass = (trend: string): string => {
  return `trend-${trend}`
}

const getVelocityTrendIcon = (trend: string) => {
  switch (trend) {
    case 'up': return 'ArrowUp'
    case 'down': return 'ArrowDown'
    default: return 'Minus'
  }
}

const getGoalTypeTag = (type: string): string => {
  const typeMap: Record<string, string> = {
    'knowledge': '',
    'skill': 'success',
    'comprehension': 'info',
    'application': 'warning'
  }
  return typeMap[type] || ''
}

const getTimeEfficiencyClass = (expected: number, actual: number): string => {
  const ratio = actual / expected
  if (ratio <= 0.8) return 'efficient'
  if (ratio <= 1.2) return 'normal'
  return 'inefficient'
}

const getChallengeIcon = (type: string) => {
  // 根据挑战类型返回对应图标
  return 'Warning'
}

const getChallengeLevelTag = (level: string): string => {
  const levelMap: Record<string, string> = {
    'low': 'info',
    'medium': 'warning',
    'high': 'danger',
    'critical': 'danger'
  }
  return levelMap[level] || 'info'
}

const getChallengeTypeText = (type: string): string => {
  const typeMap: Record<string, string> = {
    'conceptual': '概念理解',
    'procedural': '程序性知识',
    'metacognitive': '元认知',
    'motivational': '动机问题',
    'attention': '注意力',
    'memory': '记忆相关',
    'transfer': '迁移应用',
    'emotional': '情感因素'
  }
  return typeMap[type] || type
}

const getTagType = (tag: string): string => {
  // 根据标签内容返回颜色类型
  if (tag.includes('优秀')) return 'success'
  if (tag.includes('需要')) return 'warning'
  return 'info'
}

// 生命周期
onMounted(() => {
  loadStudents()
})

onUnmounted(() => {
  stopRealTimeUpdates()
})

// 监听器
watch(() => [selectedPeriod.value, selectedSubject.value], () => {
  loadStudents()
})

watch(() => selectedDate.value, () => {
  if (selectedStudent.value) {
    loadGoalsForDate()
  }
})
</script>

<style scoped>
.student-learning-monitor {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.monitor-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-left .monitor-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.title-icon {
  color: #3b82f6;
  font-size: 28px;
}

.monitor-subtitle {
  margin: 8px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.header-controls {
  display: flex;
  gap: 16px;
  align-items: center;
}

.period-select,
.subject-select {
  width: 140px;
}

.monitor-main {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 20px;
  min-height: 600px;
}

.students-panel {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.students-search {
  margin-bottom: 16px;
}

.student-filters {
  margin-top: 12px;
}

.students-list {
  max-height: 70vh;
  overflow-y: auto;
  padding-right: 8px;
}

.student-card {
  display: flex;
  align-items: center;
  padding: 16px;
  margin-bottom: 12px;
  background: #fafbfc;
  border: 2px solid transparent;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.student-card:hover {
  border-color: #e5e7eb;
  transform: translateY(-2px);
}

.student-card.active {
  border-color: #3b82f6;
  background: #eff6ff;
}

.student-card.has-challenges {
  border-left: 4px solid #f59e0b;
}

.student-card.high-efficiency {
  border-left: 4px solid #10b981;
}

.student-avatar {
  position: relative;
  margin-right: 12px;
}

.student-avatar img {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.status-indicator {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 2px solid white;
}

.status-indicator.active { background: #10b981; }
.status-indicator.warning { background: #f59e0b; }
.status-indicator.inactive { background: #6b7280; }

.student-info {
  flex: 1;
  min-width: 0;
}

.student-name {
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 4px;
}

.student-meta {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
}

.student-metrics {
  display: flex;
  gap: 16px;
  align-items: center;
}

.metric-item {
  text-align: center;
}

.metric-value {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.metric-value.efficiency.high { color: #10b981; }
.metric-value.efficiency.medium { color: #f59e0b; }
.metric-value.efficiency.low { color: #ef4444; }

.metric-label {
  font-size: 11px;
  color: #6b7280;
  margin-top: 2px;
}

.challenge-alert {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  background: #fef3c7;
  color: #92400e;
  border-radius: 4px;
  font-size: 11px;
  margin-left: 12px;
}

.student-detail-panel {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow-y: auto;
  max-height: 85vh;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding-bottom: 20px;
  border-bottom: 1px solid #e5e7eb;
  margin-bottom: 24px;
}

.student-profile {
  display: flex;
  gap: 16px;
}

.profile-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  object-fit: cover;
}

.profile-name {
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.profile-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.meta-item {
  font-size: 14px;
  color: #6b7280;
}

.profile-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.detail-actions {
  display: flex;
  gap: 12px;
}

.learning-dashboard {
  space-y: 24px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.metric-card {
  padding: 20px;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-header h4 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.efficiency-gauge {
  position: relative;
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 12px;
}

.gauge-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.gauge-fill.high { background: linear-gradient(90deg, #10b981, #059669); }
.gauge-fill.medium { background: linear-gradient(90deg, #f59e0b, #d97706); }
.gauge-fill.low { background: linear-gradient(90deg, #ef4444, #dc2626); }

.gauge-value {
  position: absolute;
  top: -30px;
  right: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.efficiency-details {
  space-y: 4px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}

.detail-item .positive { color: #10b981; }
.detail-item .negative { color: #ef4444; }

.velocity-display {
  text-align: center;
  margin-bottom: 12px;
}

.velocity-value {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  line-height: 1;
}

.velocity-unit {
  font-size: 12px;
  color: #6b7280;
  margin-top: 4px;
}

.velocity-trend {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  font-size: 13px;
  color: #6b7280;
}

.trend-up { color: #10b981; }
.trend-down { color: #ef4444; }
.trend-stable { color: #6b7280; }

.retention-chart {
  margin-bottom: 16px;
}

.retention-bar {
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 8px;
}

.retention-fill {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6, #1d4ed8);
  border-radius: 4px;
  transition: width 0.3s ease;
}

.retention-value {
  text-align: center;
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.retention-breakdown {
  space-y: 8px;
}

.subject-retention {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.subject-name {
  width: 40px;
  color: #6b7280;
}

.subject-bar {
  flex: 1;
  height: 4px;
  background: #e5e7eb;
  border-radius: 2px;
  overflow: hidden;
}

.subject-fill {
  height: 100%;
  background: #3b82f6;
  border-radius: 2px;
  transition: width 0.3s ease;
}

.subject-value {
  width: 30px;
  text-align: right;
  color: #1f2937;
  font-weight: 500;
}

.goals-tracking,
.challenges-section,
.efficiency-trends {
  margin-bottom: 32px;
  padding: 20px;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e5e7eb;
}

.section-header h4 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 12px;
  background: white;
  border-radius: 6px;
}

.goals-summary {
  display: flex;
  gap: 16px;
}

.summary-item {
  font-size: 14px;
  color: #6b7280;
}

.goals-list {
  space-y: 12px;
}

.goal-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  transition: all 0.2s ease;
}

.goal-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.goal-item.status-completed {
  border-left: 4px solid #10b981;
  background: #f0fdf4;
}

.goal-item.status-in_progress {
  border-left: 4px solid #3b82f6;
  background: #eff6ff;
}

.goal-item.status-not_started {
  border-left: 4px solid #6b7280;
}

.goal-status-indicator {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #f3f4f6;
}

.goal-content {
  flex: 1;
  min-width: 0;
}

.goal-header {
  margin-bottom: 8px;
}

.goal-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.goal-meta {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.goal-subject,
.goal-priority {
  font-size: 12px;
  color: #6b7280;
}

.goal-description {
  font-size: 14px;
  color: #4b5563;
  margin-bottom: 12px;
  line-height: 1.4;
}

.goal-progress {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.progress-bar {
  flex: 1;
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6, #1d4ed8);
  border-radius: 3px;
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 12px;
  font-weight: 500;
  color: #1f2937;
  min-width: 40px;
  text-align: right;
}

.goal-metrics {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.metric-group {
  display: flex;
  gap: 4px;
  font-size: 13px;
}

.metric-label {
  color: #6b7280;
}

.metric-value {
  color: #1f2937;
  font-weight: 500;
}

.metric-value.efficient { color: #10b981; }
.metric-value.normal { color: #1f2937; }
.metric-value.inefficient { color: #ef4444; }

.goal-recommendations {
  padding: 12px;
  background: #f0f9ff;
  border-radius: 6px;
  border: 1px solid #bae6fd;
  margin-bottom: 12px;
}

.recommendations-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: #0369a1;
  margin-bottom: 8px;
}

.recommendations-list {
  space-y: 4px;
}

.recommendation-item {
  font-size: 13px;
  color: #0c4a6e;
  line-height: 1.4;
}

.goal-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex-shrink: 0;
}

.challenges-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 16px;
}

.challenge-card {
  padding: 20px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  transition: all 0.2s ease;
}

.challenge-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.challenge-card.level-low { border-left: 4px solid #6b7280; }
.challenge-card.level-medium { border-left: 4px solid #f59e0b; }
.challenge-card.level-high { border-left: 4px solid #ef4444; }
.challenge-card.level-critical { 
  border-left: 4px solid #dc2626; 
  background: #fef2f2;
}

.challenge-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.challenge-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.challenge-title h5 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.challenge-icon {
  font-size: 18px;
  color: #6b7280;
}

.challenge-description {
  font-size: 14px;
  color: #4b5563;
  line-height: 1.5;
  margin-bottom: 16px;
}

.challenge-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat-item {
  text-align: center;
  padding: 8px;
  background: #f9fafb;
  border-radius: 4px;
}

.stat-label {
  display: block;
  font-size: 11px;
  color: #6b7280;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 13px;
  font-weight: 500;
  color: #1f2937;
}

.root-cause-analysis,
.intervention-strategies {
  margin-bottom: 16px;
}

.analysis-header,
.strategies-header {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 8px;
  padding-bottom: 4px;
  border-bottom: 1px solid #e5e7eb;
}

.analysis-content,
.strategies-list {
  space-y: 8px;
}

.cause-item,
.strategy-item {
  padding: 12px;
  background: #f9fafb;
  border-radius: 6px;
  border-left: 3px solid #3b82f6;
}

.cause-type,
.strategy-title {
  font-size: 13px;
  font-weight: 500;
  color: #1f2937;
  margin-bottom: 4px;
}

.cause-description,
.strategy-description {
  font-size: 12px;
  color: #4b5563;
  line-height: 1.4;
  margin-bottom: 4px;
}

.cause-confidence {
  font-size: 11px;
  color: #6b7280;
}

.strategy-actions {
  margin-top: 8px;
}

.challenge-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.trends-chart {
  height: 300px;
  background: white;
  border-radius: 6px;
  padding: 16px;
}

.students-pagination {
  margin-top: 16px;
  text-align: center;
}

.goal-form {
  padding: 20px 0;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .monitor-main {
    grid-template-columns: 1fr;
  }
  
  .students-panel {
    margin-bottom: 20px;
  }
  
  .students-list {
    max-height: 400px;
  }
}

@media (max-width: 768px) {
  .monitor-header {
    flex-direction: column;
    gap: 16px;
  }
  
  .header-controls {
    width: 100%;
    justify-content: space-between;
  }
  
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .challenges-grid {
    grid-template-columns: 1fr;
  }
  
  .student-card {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .student-metrics {
    width: 100%;
    justify-content: space-between;
  }
}

/* 动画 */
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.status-indicator.active {
  animation: pulse 2s infinite;
}

/* 滚动条样式 */
.students-list::-webkit-scrollbar,
.student-detail-panel::-webkit-scrollbar {
  width: 6px;
}

.students-list::-webkit-scrollbar-track,
.student-detail-panel::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.students-list::-webkit-scrollbar-thumb,
.student-detail-panel::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.students-list::-webkit-scrollbar-thumb:hover,
.student-detail-panel::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>