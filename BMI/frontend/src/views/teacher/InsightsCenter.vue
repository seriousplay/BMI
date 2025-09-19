<template>
  <div class="insights-center">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-content">
        <h2 class="page-title">数据洞察中心</h2>
        <p class="page-subtitle">深入分析教学数据，发现学习规律，优化教学策略</p>
      </div>
      <div class="header-actions">
        <el-select v-model="selectedTimeRange" class="time-select">
          <el-option label="近7天" value="7d" />
          <el-option label="近30天" value="30d" />
          <el-option label="近90天" value="90d" />
          <el-option label="本学期" value="semester" />
        </el-select>
        <el-button type="primary" @click="generateReport">
          <el-icon><Document /></el-icon>
          生成报告
        </el-button>
      </div>
    </div>

    <!-- 核心指标概览 -->
    <div class="metrics-overview">
      <el-row :gutter="24">
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="metric-card engagement">
            <div class="metric-content">
              <div class="metric-icon">
                <el-icon><TrendCharts /></el-icon>
              </div>
              <div class="metric-info">
                <div class="metric-value">{{ metrics.engagement }}%</div>
                <div class="metric-label">学习参与度</div>
                <div class="metric-change" :class="{ positive: metrics.engagementChange > 0 }">
                  <el-icon><ArrowUp /></el-icon>
                  {{ Math.abs(metrics.engagementChange) }}%
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="metric-card performance">
            <div class="metric-content">
              <div class="metric-icon">
                <el-icon><Trophy /></el-icon>
              </div>
              <div class="metric-info">
                <div class="metric-value">{{ metrics.performance }}%</div>
                <div class="metric-label">平均成绩</div>
                <div class="metric-change" :class="{ positive: metrics.performanceChange > 0 }">
                  <el-icon><ArrowUp /></el-icon>
                  {{ Math.abs(metrics.performanceChange) }}%
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="metric-card completion">
            <div class="metric-content">
              <div class="metric-icon">
                <el-icon><CircleCheck /></el-icon>
              </div>
              <div class="metric-info">
                <div class="metric-value">{{ metrics.completion }}%</div>
                <div class="metric-label">作业完成率</div>
                <div class="metric-change" :class="{ positive: metrics.completionChange > 0 }">
                  <el-icon><ArrowUp /></el-icon>
                  {{ Math.abs(metrics.completionChange) }}%
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="metric-card satisfaction">
            <div class="metric-content">
              <div class="metric-icon">
                <el-icon><Star /></el-icon>
              </div>
              <div class="metric-info">
                <div class="metric-value">{{ metrics.satisfaction }}/5</div>
                <div class="metric-label">满意度评分</div>
                <div class="metric-change" :class="{ positive: metrics.satisfactionChange > 0 }">
                  <el-icon><ArrowUp /></el-icon>
                  {{ Math.abs(metrics.satisfactionChange) }}
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <el-tabs v-model="activeTab" class="insights-tabs" @tab-change="handleTabChange">
        <!-- 学习分析 -->
        <el-tab-pane label="学习分析" name="learning">
          <div class="learning-analytics">
            <el-row :gutter="24">
              <!-- 学习趋势图 -->
              <el-col :span="16">
                <el-card title="学习趋势分析" class="trend-card">
                  <div class="chart-container">
                    <div class="chart-header">
                      <h4>学习活跃度趋势</h4>
                      <div class="chart-legend">
                        <span class="legend-item">
                          <span class="legend-color active"></span>
                          活跃学生
                        </span>
                        <span class="legend-item">
                          <span class="legend-color completion"></span>
                          完成率
                        </span>
                        <span class="legend-item">
                          <span class="legend-color performance"></span>
                          平均成绩
                        </span>
                      </div>
                    </div>
                    <div class="mock-chart">
                      <canvas ref="trendChart" width="600" height="300"></canvas>
                    </div>
                  </div>
                </el-card>
              </el-col>
              
              <!-- 学科表现对比 -->
              <el-col :span="8">
                <el-card title="学科表现对比" class="subject-card">
                  <div class="subject-performance">
                    <div 
                      v-for="subject in subjectPerformance" 
                      :key="subject.name"
                      class="subject-item"
                    >
                      <div class="subject-info">
                        <span class="subject-name">{{ subject.name }}</span>
                        <span class="subject-score">{{ subject.score }}%</span>
                      </div>
                      <div class="subject-progress">
                        <el-progress 
                          :percentage="subject.score" 
                          :stroke-width="8"
                          :show-text="false"
                          :color="getSubjectColor(subject.name)"
                        />
                      </div>
                      <div class="subject-trend">
                        <el-icon 
                          :class="{ 'trend-up': subject.trend > 0, 'trend-down': subject.trend < 0 }"
                        >
                          <component :is="subject.trend > 0 ? 'ArrowUp' : 'ArrowDown'" />
                        </el-icon>
                        <span>{{ Math.abs(subject.trend) }}%</span>
                      </div>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>

            <!-- 学习行为分析 -->
            <el-row :gutter="24" style="margin-top: 24px;">
              <el-col :span="12">
                <el-card title="学习时间分布" class="behavior-card">
                  <div class="time-distribution">
                    <div class="time-chart">
                      <canvas ref="timeChart" width="400" height="200"></canvas>
                    </div>
                    <div class="time-insights">
                      <div class="insight-item">
                        <span class="insight-label">高峰时段</span>
                        <span class="insight-value">20:00-21:00</span>
                      </div>
                      <div class="insight-item">
                        <span class="insight-label">平均时长</span>
                        <span class="insight-value">45分钟</span>
                      </div>
                      <div class="insight-item">
                        <span class="insight-label">最长专注</span>
                        <span class="insight-value">90分钟</span>
                      </div>
                    </div>
                  </div>
                </el-card>
              </el-col>
              
              <el-col :span="12">
                <el-card title="错误模式分析" class="error-card">
                  <div class="error-patterns">
                    <div 
                      v-for="pattern in errorPatterns" 
                      :key="pattern.type"
                      class="pattern-item"
                    >
                      <div class="pattern-header">
                        <span class="pattern-name">{{ pattern.name }}</span>
                        <el-tag :type="getErrorSeverity(pattern.severity)">
                          {{ pattern.frequency }}次
                        </el-tag>
                      </div>
                      <div class="pattern-description">{{ pattern.description }}</div>
                      <div class="pattern-suggestion">
                        <el-icon><Star /></el-icon>
                        {{ pattern.suggestion }}
                      </div>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>

        <!-- 班级对比 -->
        <el-tab-pane label="班级对比" name="class-comparison">
          <div class="class-comparison">
            <el-row :gutter="24">
              <el-col :span="16">
                <el-card title="班级整体表现对比" class="comparison-card">
                  <div class="comparison-filters">
                    <el-select v-model="comparisonMetric" placeholder="选择对比指标">
                      <el-option label="平均成绩" value="score" />
                      <el-option label="完成率" value="completion" />
                      <el-option label="参与度" value="engagement" />
                      <el-option label="进步幅度" value="improvement" />
                    </el-select>
                  </div>
                  <div class="comparison-chart">
                    <canvas ref="comparisonChart" width="600" height="350"></canvas>
                  </div>
                </el-card>
              </el-col>
              
              <el-col :span="8">
                <el-card title="班级排名" class="ranking-card">
                  <div class="class-rankings">
                    <div 
                      v-for="(cls, index) in classRankings" 
                      :key="cls.id"
                      class="ranking-item"
                      :class="{ 'my-class': cls.isMyClass }"
                    >
                      <div class="rank-position">{{ index + 1 }}</div>
                      <div class="class-info">
                        <div class="class-name">{{ cls.name }}</div>
                        <div class="class-teacher">{{ cls.teacher }}</div>
                      </div>
                      <div class="class-score">{{ cls.score }}</div>
                      <el-icon class="trophy-icon" v-if="index < 3">
                        <Trophy />
                      </el-icon>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>

        <!-- 学生画像 -->
        <el-tab-pane label="学生画像" name="student-profile">
          <div class="student-profiles">
            <div class="profile-filters">
              <el-input 
                v-model="studentSearch" 
                placeholder="搜索学生..."
                :prefix-icon="Search"
                class="search-input"
              />
              <el-select v-model="profileFilter" placeholder="筛选条件">
                <el-option label="全部学生" value="all" />
                <el-option label="优秀学生" value="excellent" />
                <el-option label="需要关注" value="attention" />
                <el-option label="进步明显" value="improving" />
              </el-select>
            </div>

            <div class="student-grid">
              <el-card 
                v-for="student in filteredStudents" 
                :key="student.id"
                class="student-card"
                @click="viewStudentDetail(student)"
              >
                <div class="student-header">
                  <el-avatar :src="student.avatar" size="large">
                    {{ student.name.charAt(0) }}
                  </el-avatar>
                  <div class="student-basic">
                    <h4 class="student-name">{{ student.name }}</h4>
                    <p class="student-class">{{ student.class }}</p>
                    <el-tag :type="getStudentStatusType(student.status)">
                      {{ student.status }}
                    </el-tag>
                  </div>
                </div>

                <div class="student-metrics">
                  <div class="metric-row">
                    <span class="metric-label">学习指数</span>
                    <div class="metric-bar">
                      <el-progress 
                        :percentage="student.learningIndex" 
                        :show-text="false"
                        :stroke-width="6"
                      />
                      <span class="metric-value">{{ student.learningIndex }}%</span>
                    </div>
                  </div>
                  <div class="metric-row">
                    <span class="metric-label">专注度</span>
                    <div class="metric-bar">
                      <el-progress 
                        :percentage="student.focusLevel" 
                        :show-text="false"
                        :stroke-width="6"
                        color="#67C23A"
                      />
                      <span class="metric-value">{{ student.focusLevel }}%</span>
                    </div>
                  </div>
                  <div class="metric-row">
                    <span class="metric-label">互动性</span>
                    <div class="metric-bar">
                      <el-progress 
                        :percentage="student.interaction" 
                        :show-text="false"
                        :stroke-width="6"
                        color="#E6A23C"
                      />
                      <span class="metric-value">{{ student.interaction }}%</span>
                    </div>
                  </div>
                </div>

                <div class="student-tags">
                  <el-tag 
                    v-for="tag in student.tags" 
                    :key="tag"
                    size="small"
                    class="tag-item"
                  >
                    {{ tag }}
                  </el-tag>
                </div>

                <div class="student-insights">
                  <div class="insight">
                    <el-icon><Star /></el-icon>
                    <span>{{ student.strengths[0] }}</span>
                  </div>
                  <div class="improvement">
                    <el-icon><Warning /></el-icon>
                    <span>{{ student.improvements[0] }}</span>
                  </div>
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- AI推荐 -->
        <el-tab-pane label="AI推荐" name="ai-recommendations">
          <div class="ai-recommendations">
            <div class="recommendation-header">
              <h3>智能教学建议</h3>
              <el-button type="primary" @click="refreshRecommendations">
                <el-icon><Refresh /></el-icon>
                刷新建议
              </el-button>
            </div>

            <div class="recommendation-categories">
              <el-row :gutter="24">
                <el-col :span="8">
                  <el-card class="recommendation-card teaching">
                    <template #header>
                      <div class="card-header">
                        <el-icon><Reading /></el-icon>
                        <span>教学方法优化</span>
                      </div>
                    </template>
                    <div class="recommendations-list">
                      <div 
                        v-for="rec in recommendations.teaching" 
                        :key="rec.id"
                        class="recommendation-item"
                      >
                        <div class="rec-priority" :class="rec.priority">
                          {{ getPriorityText(rec.priority) }}
                        </div>
                        <div class="rec-content">
                          <h5 class="rec-title">{{ rec.title }}</h5>
                          <p class="rec-description">{{ rec.description }}</p>
                          <div class="rec-impact">
                            <span>预期提升: {{ rec.expectedImprovement }}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </el-card>
                </el-col>

                <el-col :span="8">
                  <el-card class="recommendation-card content">
                    <template #header>
                      <div class="card-header">
                        <el-icon><Document /></el-icon>
                        <span>内容个性化</span>
                      </div>
                    </template>
                    <div class="recommendations-list">
                      <div 
                        v-for="rec in recommendations.content" 
                        :key="rec.id"
                        class="recommendation-item"
                      >
                        <div class="rec-priority" :class="rec.priority">
                          {{ getPriorityText(rec.priority) }}
                        </div>
                        <div class="rec-content">
                          <h5 class="rec-title">{{ rec.title }}</h5>
                          <p class="rec-description">{{ rec.description }}</p>
                          <div class="rec-impact">
                            <span>适用学生: {{ rec.targetStudents }}名</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </el-card>
                </el-col>

                <el-col :span="8">
                  <el-card class="recommendation-card intervention">
                    <template #header>
                      <div class="card-header">
                        <el-icon><Warning /></el-icon>
                        <span>早期干预</span>
                      </div>
                    </template>
                    <div class="recommendations-list">
                      <div 
                        v-for="rec in recommendations.intervention" 
                        :key="rec.id"
                        class="recommendation-item"
                      >
                        <div class="rec-priority" :class="rec.priority">
                          {{ getPriorityText(rec.priority) }}
                        </div>
                        <div class="rec-content">
                          <h5 class="rec-title">{{ rec.title }}</h5>
                          <p class="rec-description">{{ rec.description }}</p>
                          <div class="rec-impact">
                            <span>关注学生: {{ rec.studentsCount }}名</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
            </div>

            <!-- AI洞察摘要 -->
            <el-card class="insights-summary" style="margin-top: 24px;">
              <template #header>
                <h3>本周AI洞察摘要</h3>
              </template>
              <div class="summary-content">
                <div class="key-findings">
                  <h4>关键发现</h4>
                  <ul>
                    <li>数学科目的学习参与度相比上周提升了12%，主要得益于互动式教学方法的应用</li>
                    <li>发现5名学生在晚上8-9点学习效率最高，建议在此时段安排重点内容复习</li>
                    <li>班级整体在应用题解答方面存在困难，建议增加实际问题情境的练习</li>
                  </ul>
                </div>
                <div class="action-items">
                  <h4>行动建议</h4>
                  <ul>
                    <li>继续推广小组讨论和同伴教学模式</li>
                    <li>为高效学习时段的学生制定个性化学习计划</li>
                    <li>设计更多贴近生活的数学应用题练习</li>
                  </ul>
                </div>
              </div>
            </el-card>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Document,
  TrendCharts,
  Trophy,
  CircleCheck,
  Star,
  ArrowUp,
  ArrowDown,
  Search,
  Refresh,
  Reading,
  Warning
} from '@element-plus/icons-vue'

// 响应式数据
const selectedTimeRange = ref('30d')
const activeTab = ref('learning')
const studentSearch = ref('')
const profileFilter = ref('all')
const comparisonMetric = ref('score')

// 核心指标数据
const metrics = reactive({
  engagement: 85,
  engagementChange: 8,
  performance: 78,
  performanceChange: 5,
  completion: 92,
  completionChange: -2,
  satisfaction: 4.3,
  satisfactionChange: 0.2
})

// 学科表现数据
const subjectPerformance = ref([
  { name: '数学', score: 82, trend: 5 },
  { name: '语文', score: 78, trend: -2 },
  { name: '英语', score: 85, trend: 8 },
  { name: '科学', score: 76, trend: 3 },
  { name: '历史', score: 80, trend: 1 }
])

// 错误模式数据
const errorPatterns = ref([
  {
    type: 'calculation',
    name: '计算错误',
    frequency: 23,
    severity: 'medium',
    description: '学生在基础运算中频繁出错',
    suggestion: '加强基础运算练习，使用数学游戏提高兴趣'
  },
  {
    type: 'comprehension',
    name: '理解偏差',
    frequency: 15,
    severity: 'high',
    description: '对题目理解不准确导致答题方向错误',
    suggestion: '加强阅读理解训练，多使用图像辅助说明'
  },
  {
    type: 'application',
    name: '应用困难',
    frequency: 18,
    severity: 'low',
    description: '知识点掌握但实际应用能力不足',
    suggestion: '增加实际情境练习，培养知识迁移能力'
  }
])

// 班级排名数据
const classRankings = ref([
  { id: '1', name: '初二(1)班', teacher: '张老师', score: 92, isMyClass: false },
  { id: '2', name: '初二(3)班', teacher: '我', score: 89, isMyClass: true },
  { id: '3', name: '初二(2)班', teacher: '李老师', score: 87, isMyClass: false },
  { id: '4', name: '初二(4)班', teacher: '王老师', score: 85, isMyClass: false },
  { id: '5', name: '初二(5)班', teacher: '刘老师', score: 83, isMyClass: false }
])

// 学生画像数据
const students = ref([
  {
    id: '1',
    name: '张小明',
    class: '初二(3)班',
    avatar: '',
    status: '优秀',
    learningIndex: 92,
    focusLevel: 88,
    interaction: 85,
    tags: ['数学天才', '积极主动', '帮助他人'],
    strengths: ['逻辑思维强', '学习主动'],
    improvements: ['需要加强表达', '写作待提高']
  },
  {
    id: '2',
    name: '李小红',
    class: '初二(3)班',
    avatar: '',
    status: '需要关注',
    learningIndex: 68,
    focusLevel: 72,
    interaction: 45,
    tags: ['内向', '理解能力强', '缺乏自信'],
    strengths: ['理解力好', '做事认真'],
    improvements: ['需要鼓励参与', '提升自信心']
  },
  {
    id: '3',
    name: '王小华',
    class: '初二(3)班',
    avatar: '',
    status: '进步明显',
    learningIndex: 76,
    focusLevel: 80,
    interaction: 78,
    tags: ['努力上进', '有潜力', '团队合作'],
    strengths: ['进步快速', '合作意识强'],
    improvements: ['基础需夯实', '时间管理']
  }
])

// AI推荐数据
const recommendations = reactive({
  teaching: [
    {
      id: '1',
      title: '增加互动问答环节',
      description: '根据数据分析，学生在互动环节的参与度提升了15%',
      priority: 'high',
      expectedImprovement: '参与度+12%'
    },
    {
      id: '2',
      title: '使用可视化教学工具',
      description: '抽象概念通过图像化展示，理解效率提升显著',
      priority: 'medium',
      expectedImprovement: '理解度+8%'
    }
  ],
  content: [
    {
      id: '1',
      title: '个性化习题推送',
      description: '为不同水平学生推送适配难度的练习题',
      priority: 'high',
      targetStudents: 12
    },
    {
      id: '2',
      title: '错题重点复习',
      description: '针对高频错误类型制定专项复习计划',
      priority: 'medium',
      targetStudents: 8
    }
  ],
  intervention: [
    {
      id: '1',
      title: '学习困难学生关注',
      description: '3名学生连续两周表现下滑，需要及时干预',
      priority: 'high',
      studentsCount: 3
    },
    {
      id: '2',
      title: '作业完成率下降预警',
      description: '5名学生作业完成率低于80%，需要关注',
      priority: 'medium',
      studentsCount: 5
    }
  ]
})

// 计算属性
const filteredStudents = computed(() => {
  let filtered = students.value

  if (studentSearch.value) {
    filtered = filtered.filter(s => s.name.includes(studentSearch.value))
  }

  if (profileFilter.value !== 'all') {
    const statusMap = {
      excellent: '优秀',
      attention: '需要关注',
      improving: '进步明显'
    }
    filtered = filtered.filter(s => s.status === statusMap[profileFilter.value as keyof typeof statusMap])
  }

  return filtered
})

// 方法
const handleTabChange = (tabName: string) => {
  console.log('切换到标签页:', tabName)
}

const generateReport = () => {
  ElMessage.success('报告生成中，请稍候...')
  console.log('生成数据分析报告')
}

const getSubjectColor = (subject: string) => {
  const colors = {
    '数学': '#409EFF',
    '语文': '#67C23A',
    '英语': '#E6A23C',
    '科学': '#F56C6C',
    '历史': '#909399'
  }
  return colors[subject as keyof typeof colors] || '#409EFF'
}

const getErrorSeverity = (severity: string) => {
  const types = {
    high: 'danger',
    medium: 'warning',
    low: 'success'
  }
  return types[severity as keyof typeof types] || 'info'
}

const getStudentStatusType = (status: string) => {
  const types = {
    '优秀': 'success',
    '需要关注': 'warning',
    '进步明显': 'primary'
  }
  return types[status as keyof typeof types] || 'info'
}

const viewStudentDetail = (student: any) => {
  console.log('查看学生详情:', student)
  // TODO: 跳转到学生详情页
}

const refreshRecommendations = () => {
  ElMessage.success('AI建议已刷新')
  console.log('刷新AI推荐')
}

const getPriorityText = (priority: string) => {
  const texts = {
    high: '高',
    medium: '中',
    low: '低'
  }
  return texts[priority as keyof typeof texts] || '中'
}

// 绘制图表的模拟函数
const drawTrendChart = () => {
  const canvas = document.querySelector('#trendChart') as HTMLCanvasElement
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  // 简单的模拟图表绘制
  ctx.fillStyle = '#f5f7fa'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  
  ctx.strokeStyle = '#409EFF'
  ctx.lineWidth = 2
  ctx.beginPath()
  ctx.moveTo(50, 250)
  ctx.lineTo(150, 200)
  ctx.lineTo(250, 180)
  ctx.lineTo(350, 160)
  ctx.lineTo(450, 140)
  ctx.lineTo(550, 120)
  ctx.stroke()

  ctx.fillStyle = '#333'
  ctx.font = '14px Arial'
  ctx.fillText('学习趋势图 (示例)', 20, 30)
}

const drawTimeChart = () => {
  const canvas = document.querySelector('#timeChart') as HTMLCanvasElement
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  ctx.fillStyle = '#f5f7fa'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  
  // 绘制简单的时间分布柱状图
  const bars = [60, 80, 120, 150, 100, 90, 70]
  const barWidth = 40
  const spacing = 10
  
  bars.forEach((height, index) => {
    const x = 30 + index * (barWidth + spacing)
    const y = 180 - height
    
    ctx.fillStyle = '#67C23A'
    ctx.fillRect(x, y, barWidth, height)
  })

  ctx.fillStyle = '#333'
  ctx.font = '12px Arial'
  ctx.fillText('学习时间分布 (示例)', 10, 20)
}

const drawComparisonChart = () => {
  const canvas = document.querySelector('#comparisonChart') as HTMLCanvasElement
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  ctx.fillStyle = '#f5f7fa'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  
  ctx.fillStyle = '#333'
  ctx.font = '14px Arial'
  ctx.fillText('班级对比图表 (示例)', 20, 30)
}

onMounted(() => {
  console.log('数据洞察中心组件已挂载')
  
  // 延迟绘制图表，确保DOM已渲染
  setTimeout(() => {
    drawTrendChart()
    drawTimeChart()
    drawComparisonChart()
  }, 100)
})
</script>

<style scoped>
.insights-center {
  padding: 24px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 14px;
  color: #666;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.time-select {
  width: 120px;
}

.metrics-overview {
  margin-bottom: 24px;
}

.metric-card {
  height: 120px;
}

.metric-card .el-card__body {
  padding: 20px;
  height: 100%;
}

.metric-content {
  display: flex;
  align-items: center;
  gap: 16px;
  height: 100%;
}

.metric-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
}

.metric-card.engagement .metric-icon {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.metric-card.performance .metric-icon {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.metric-card.completion .metric-icon {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.metric-card.satisfaction .metric-icon {
  background: linear-gradient(135deg, #43e97b, #38f9d7);
}

.metric-info {
  flex: 1;
}

.metric-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.metric-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.metric-change {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #f56565;
}

.metric-change.positive {
  color: #48bb78;
}

.main-content {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.insights-tabs {
  padding: 24px;
}

.insights-tabs .el-tabs__content {
  padding-top: 24px;
}

/* 学习分析样式 */
.trend-card,
.subject-card,
.behavior-card,
.error-card {
  height: 400px;
}

.chart-container {
  height: 100%;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.chart-header h4 {
  margin: 0;
  color: #333;
}

.chart-legend {
  display: flex;
  gap: 16px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #666;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

.legend-color.active {
  background: #409EFF;
}

.legend-color.completion {
  background: #67C23A;
}

.legend-color.performance {
  background: #E6A23C;
}

.mock-chart {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.subject-performance {
  max-height: 320px;
  overflow-y: auto;
}

.subject-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.subject-item:last-child {
  border-bottom: none;
}

.subject-info {
  width: 80px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.subject-name {
  font-weight: 600;
  color: #333;
}

.subject-score {
  font-size: 12px;
  color: #666;
}

.subject-progress {
  flex: 1;
}

.subject-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  width: 40px;
}

.trend-up {
  color: #67C23A;
}

.trend-down {
  color: #F56C6C;
}

.time-distribution {
  display: flex;
  flex-direction: column;
  height: 320px;
}

.time-chart {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.time-insights {
  display: flex;
  justify-content: space-around;
  padding: 16px 0;
  border-top: 1px solid #f0f0f0;
}

.insight-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.insight-label {
  font-size: 12px;
  color: #666;
}

.insight-value {
  font-weight: 600;
  color: #333;
}

.error-patterns {
  max-height: 320px;
  overflow-y: auto;
}

.pattern-item {
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 12px;
  background: #f8f9fa;
}

.pattern-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.pattern-name {
  font-weight: 600;
  color: #333;
}

.pattern-description {
  color: #666;
  font-size: 14px;
  margin-bottom: 8px;
}

.pattern-suggestion {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #409EFF;
  font-size: 13px;
}

/* 班级对比样式 */
.comparison-card {
  height: 500px;
}

.comparison-filters {
  margin-bottom: 20px;
}

.comparison-chart {
  height: 350px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ranking-card {
  height: 500px;
}

.class-rankings {
  max-height: 420px;
  overflow-y: auto;
}

.ranking-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 8px;
  transition: all 0.3s;
}

.ranking-item:hover {
  background: #f5f7fa;
}

.ranking-item.my-class {
  background: #e6f7ff;
  border: 1px solid #91d5ff;
}

.rank-position {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.class-info {
  flex: 1;
}

.class-name {
  font-weight: 600;
  color: #333;
}

.class-teacher {
  font-size: 12px;
  color: #666;
}

.class-score {
  font-size: 18px;
  font-weight: bold;
  color: #409EFF;
}

.trophy-icon {
  color: #E6A23C;
  font-size: 20px;
}

/* 学生画像样式 */
.profile-filters {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  align-items: center;
}

.search-input {
  width: 300px;
}

.student-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.student-card {
  cursor: pointer;
  transition: all 0.3s ease;
}

.student-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.student-header {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.student-basic {
  flex: 1;
}

.student-name {
  margin: 0 0 4px 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.student-class {
  margin: 0 0 8px 0;
  font-size: 12px;
  color: #666;
}

.student-metrics {
  margin-bottom: 16px;
}

.metric-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.metric-row .metric-label {
  width: 60px;
  font-size: 12px;
  color: #666;
}

.metric-bar {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-bar .metric-value {
  font-size: 12px;
  color: #333;
  width: 40px;
}

.student-tags {
  margin-bottom: 12px;
}

.tag-item {
  margin-right: 4px;
  margin-bottom: 4px;
}

.student-insights {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.student-insights .insight,
.student-insights .improvement {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.insight {
  color: #67C23A;
}

.improvement {
  color: #E6A23C;
}

/* AI推荐样式 */
.recommendation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.recommendation-header h3 {
  margin: 0;
  color: #333;
}

.recommendation-categories {
  margin-bottom: 24px;
}

.recommendation-card {
  height: 400px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.recommendations-list {
  max-height: 320px;
  overflow-y: auto;
}

.recommendation-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 12px;
  background: #f8f9fa;
}

.rec-priority {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  text-align: center;
  min-width: 32px;
}

.rec-priority.high {
  background: #fee2e2;
  color: #dc2626;
}

.rec-priority.medium {
  background: #fef3c7;
  color: #d97706;
}

.rec-priority.low {
  background: #dcfce7;
  color: #16a34a;
}

.rec-content {
  flex: 1;
}

.rec-title {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.rec-description {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: #666;
  line-height: 1.4;
}

.rec-impact {
  font-size: 12px;
  color: #409EFF;
}

.insights-summary {
  border-left: 4px solid #409EFF;
}

.summary-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
}

.key-findings h4,
.action-items h4 {
  margin: 0 0 16px 0;
  color: #333;
  font-size: 16px;
}

.key-findings ul,
.action-items ul {
  margin: 0;
  padding-left: 20px;
}

.key-findings li,
.action-items li {
  margin-bottom: 12px;
  line-height: 1.5;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .insights-center {
    padding: 12px;
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }

  .header-actions {
    justify-content: center;
  }

  .student-grid {
    grid-template-columns: 1fr;
  }

  .profile-filters {
    flex-direction: column;
    align-items: stretch;
  }

  .search-input {
    width: 100%;
  }

  .summary-content {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .insights-tabs {
    padding: 16px;
  }
}
</style>