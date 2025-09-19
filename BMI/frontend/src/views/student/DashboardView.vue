<template>
  <div class="student-dashboard">
    <!-- Welcome Header -->
    <div class="welcome-section glass-white">
      <div class="welcome-content">
        <div class="student-greeting">
          <div class="greeting-avatar">
            <img 
              v-if="student?.profile.avatar_url" 
              :src="student.profile.avatar_url" 
              :alt="studentName" 
            />
            <span v-else class="avatar-placeholder">
              {{ studentName.charAt(0) }}
            </span>
          </div>
          <div class="greeting-text">
            <h1 class="greeting-title">
              Good {{ timeOfDay }}, {{ studentName }}! 
              <span class="wave">👋</span>
            </h1>
            <p class="greeting-subtitle">Ready to continue your learning journey?</p>
          </div>
        </div>
        
        <div class="ai-assistant-trigger">
          <el-button 
            type="primary" 
            size="large"
            class="ai-btn"
            @click="showAITutor = true"
          >
            <el-icon class="ai-icon">
              <ChatDotRound />
            </el-icon>
            Ask Your AI Tutor
          </el-button>
        </div>
      </div>
    </div>

    <!-- Quick Stats -->
    <div class="stats-grid">
      <div class="stat-card glass-white" v-for="stat in quickStats" :key="stat.label">
        <div class="stat-icon">
          <el-icon>
            <component :is="stat.icon" />
          </el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </div>
        <div class="stat-trend" :class="stat.trend > 0 ? 'positive' : 'negative'">
          <el-icon>
            <component :is="stat.trend > 0 ? 'TrendCharts' : 'Bottom'" />
          </el-icon>
          <span>{{ Math.abs(stat.trend) }}%</span>
        </div>
      </div>
    </div>

    <!-- Main Content Grid -->
    <div class="dashboard-grid">
      <!-- Continue Learning -->
      <div class="dashboard-card continue-learning glass-white">
        <div class="card-header">
          <h3 class="card-title">Continue Learning</h3>
          <router-link to="/student/courses" class="view-all-link">View All</router-link>
        </div>
        
        <div class="course-progress-list">
          <div 
            v-for="course in recentCourses" 
            :key="course.id"
            class="course-progress-item"
            @click="goToCourse(course.id)"
          >
            <div class="course-thumbnail">
              <img 
                v-if="course.thumbnail_url" 
                :src="course.thumbnail_url" 
                :alt="course.title"
              />
              <div v-else class="thumbnail-placeholder">
                <el-icon><Reading /></el-icon>
              </div>
            </div>
            
            <div class="course-info">
              <h4 class="course-title">{{ course.title }}</h4>
              <p class="course-instructor">{{ course.instructor.profile.first_name }}</p>
              <div class="course-progress">
                <el-progress 
                  :percentage="course.progress || 0"
                  :show-text="false"
                  :stroke-width="4"
                />
                <span class="progress-text">{{ course.progress || 0 }}% complete</span>
              </div>
            </div>
            
            <div class="course-actions">
              <el-button type="primary" size="small">Continue</el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- Weekly Goals -->
      <div class="dashboard-card weekly-goals glass-white">
        <div class="card-header">
          <h3 class="card-title">This Week's Goals</h3>
          <el-button type="text" @click="editGoals">Edit</el-button>
        </div>
        
        <div class="goals-list">
          <div 
            v-for="goal in weeklyGoals" 
            :key="goal.id"
            class="goal-item"
          >
            <div class="goal-progress">
              <div class="goal-info">
                <span class="goal-title">{{ goal.title }}</span>
                <span class="goal-status" :class="goal.status">
                  {{ goal.current_value }}/{{ goal.target_value }} {{ goal.unit }}
                </span>
              </div>
              <el-progress 
                :percentage="(goal.current_value / goal.target_value) * 100"
                :stroke-width="6"
                :show-text="false"
                :color="getGoalColor(goal.status)"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- Recent Achievements -->
      <div class="dashboard-card achievements glass-white">
        <div class="card-header">
          <h3 class="card-title">Recent Achievements</h3>
          <router-link to="/student/achievements" class="view-all-link">View All</router-link>
        </div>
        
        <div class="achievements-grid">
          <div 
            v-for="achievement in recentAchievements" 
            :key="achievement.id"
            class="achievement-badge"
          >
            <div class="achievement-icon">{{ achievement.icon }}</div>
            <div class="achievement-info">
              <h4 class="achievement-title">{{ achievement.title }}</h4>
              <p class="achievement-date">{{ formatDate(achievement.earned_at) }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Upcoming Assignments -->
      <div class="dashboard-card assignments glass-white">
        <div class="card-header">
          <h3 class="card-title">Upcoming Assignments</h3>
          <router-link to="/student/assignments" class="view-all-link">View All</router-link>
        </div>
        
        <div class="assignments-list">
          <div 
            v-for="assignment in upcomingAssignments" 
            :key="assignment.id"
            class="assignment-item"
          >
            <div class="assignment-subject">{{ assignment.subject }}</div>
            <div class="assignment-info">
              <h4 class="assignment-title">{{ assignment.title }}</h4>
              <div class="assignment-meta">
                <span class="due-date" :class="getDueDateClass(assignment.due_date)">
                  Due {{ formatDueDate(assignment.due_date) }}
                </span>
              </div>
            </div>
            <div class="assignment-actions">
              <el-button size="small" type="primary">Start</el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- Learning Progress Chart -->
      <div class="dashboard-card progress-chart glass-white">
        <div class="card-header">
          <h3 class="card-title">Learning Progress</h3>
          <el-select v-model="chartPeriod" size="small" style="width: 120px">
            <el-option label="This Week" value="week" />
            <el-option label="This Month" value="month" />
            <el-option label="This Year" value="year" />
          </el-select>
        </div>
        
        <div class="chart-container">
          <StudentProgressChart :period="chartPeriod" />
        </div>
      </div>
    </div>

    <!-- AI Tutor Modal -->
    <AITutorModal v-model="showAITutor" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  ChatDotRound, 
  Reading, 
 
  Trophy, 
  Clock
} from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import StudentProgressChart from '@/components/charts/StudentProgressChart.vue'
import AITutorModal from '@/components/ai/AITutorModal.vue'
import type { Student, Course, WeeklyGoal, Achievement } from '@/types'

const router = useRouter()
const authStore = useAuthStore()

// State
const showAITutor = ref(false)
const chartPeriod = ref<'week' | 'month' | 'year'>('week')

// Mock data - in production, fetch from API
const student = ref<Student | null>(null)
const recentCourses = ref<Course[]>([])
const weeklyGoals = ref<WeeklyGoal[]>([])
const recentAchievements = ref<Achievement[]>([])
const upcomingAssignments = ref<any[]>([])

// Computed
const studentName = computed(() => {
  if (student.value) {
    return `${student.value.profile.first_name} ${student.value.profile.last_name}`.trim()
  }
  return authStore.userName || 'Student'
})

const timeOfDay = computed(() => {
  const hour = new Date().getHours()
  if (hour < 12) return 'morning'
  if (hour < 17) return 'afternoon'
  return 'evening'
})

const quickStats = computed(() => [
  {
    label: 'Study Time Today',
    value: '2.5h',
    trend: 15,
    icon: Clock
  },
  {
    label: 'Courses Active',
    value: '4',
    trend: 0,
    icon: Reading
  },
  {
    label: 'Assignments Due',
    value: '3',
    trend: -25,
    icon: Reading
  },
  {
    label: 'Achievements',
    value: '12',
    trend: 20,
    icon: Trophy
  }
])

// Methods
const goToCourse = (courseId: string) => {
  router.push(`/student/courses/${courseId}`)
}

const editGoals = () => {
  // TODO: Implement goals editing
  console.log('Edit goals')
}

const getGoalColor = (status: string) => {
  const colors = {
    'completed': '#10b981',
    'active': '#3b82f6',
    'overdue': '#ef4444'
  }
  return colors[status as keyof typeof colors] || '#6b7280'
}

const getDueDateClass = (dueDate: string) => {
  const now = new Date()
  const due = new Date(dueDate)
  const diffDays = Math.ceil((due.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
  
  if (diffDays < 0) return 'overdue'
  if (diffDays <= 1) return 'urgent'
  if (diffDays <= 3) return 'soon'
  return 'normal'
}

const formatDate = (dateString: string) => {
  return new Intl.DateTimeFormat('en-US', { 
    month: 'short', 
    day: 'numeric' 
  }).format(new Date(dateString))
}

const formatDueDate = (dateString: string) => {
  const now = new Date()
  const due = new Date(dateString)
  const diffDays = Math.ceil((due.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
  
  if (diffDays < 0) return `${Math.abs(diffDays)} days ago`
  if (diffDays === 0) return 'today'
  if (diffDays === 1) return 'tomorrow'
  return `in ${diffDays} days`
}

// Initialize mock data
onMounted(async () => {
  // 使用真实认证用户数据而不是Mock数据
  const authUser = authStore.user
  if (authUser) {
    student.value = authUser
  } else {
    // 如果没有认证用户，尝试初始化认证状态
    await authStore.initializeAuth()
    if (authStore.user) {
      student.value = authStore.user
    } else {
      // 如果仍然没有用户，重定向到登录页
      router.push('/auth/login')
      return
    }
  }
  
  // Mock学习数据（后续可以从Supabase获取真实数据）
  student.value.parent_ids = []
  student.value.teacher_ids = []
  student.value.current_courses = []
  student.value.learning_progress = {
      total_study_time: 150,
      courses_completed: 2,
      achievements: [],
      skill_levels: [],
      weekly_goals: []
    }

  // Mock recent courses
  recentCourses.value = [
    {
      id: '1',
      title: 'Advanced Mathematics',
      description: 'Algebra and Geometry',
      subject: 'Mathematics',
      grade_level: 8,
      difficulty: 'intermediate',
      duration_hours: 40,
      instructor: {
        id: 'teacher-1',
        username: 'dr.smith',
        email: 'smith@school.edu',
        role: 'teacher' as const,
        profile: { 
          first_name: 'Dr. Smith', 
          last_name: '',
          language_preference: 'en' as const
        },
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        subjects: ['Mathematics'],
        classes: [],
        students: []
      },
      modules: [],
      enrollment_count: 150,
      rating: 4.8,
      created_at: new Date().toISOString(),
      progress: 65
    },
    {
      id: '2', 
      title: 'Introduction to Physics',
      description: 'Basic Physics Concepts',
      subject: 'Physics',
      grade_level: 8,
      difficulty: 'beginner',
      duration_hours: 30,
      instructor: {
        id: 'teacher-2',
        username: 'ms.johnson',
        email: 'johnson@school.edu',
        role: 'teacher' as const,
        profile: { 
          first_name: 'Ms. Johnson', 
          last_name: '',
          language_preference: 'en' as const
        },
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        subjects: ['Physics'],
        classes: [],
        students: []
      },
      modules: [],
      enrollment_count: 120,
      rating: 4.6,
      created_at: new Date().toISOString(),
      progress: 30
    }
  ] as Course[]

  // Mock weekly goals
  weeklyGoals.value = [
    {
      id: '1',
      title: 'Complete Math Homework',
      description: 'Finish all assigned exercises',
      target_value: 5,
      current_value: 3,
      unit: 'assignments',
      deadline: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(),
      status: 'active'
    },
    {
      id: '2',
      title: 'Study Time',
      description: 'Daily study sessions',
      target_value: 10,
      current_value: 7,
      unit: 'hours',
      deadline: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(),
      status: 'active'
    }
  ]

  // Mock achievements
  recentAchievements.value = [
    {
      id: '1',
      title: 'Quick Learner',
      description: 'Completed lesson in record time',
      icon: '🚀',
      earned_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
      category: 'academic'
    },
    {
      id: '2',
      title: 'Perfect Score',
      description: 'Scored 100% on quiz',
      icon: '🏆',
      earned_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
      category: 'academic'
    }
  ]

  // Mock assignments
  upcomingAssignments.value = [
    {
      id: '1',
      title: 'Quadratic Equations Practice',
      subject: 'Mathematics',
      due_date: new Date(Date.now() + 1 * 24 * 60 * 60 * 1000).toISOString()
    },
    {
      id: '2',
      title: 'Science Lab Report',
      subject: 'Physics',
      due_date: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString()
    }
  ]
})
</script>

<style scoped>
.student-dashboard {
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
  min-height: 100vh;
}

.welcome-section {
  margin-bottom: 2rem;
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.welcome-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.student-greeting {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.greeting-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  overflow: hidden;
  background: linear-gradient(135deg, var(--bmi-cyan), var(--bmi-light));
  display: flex;
  align-items: center;
  justify-content: center;
}

.greeting-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  color: white;
  font-size: 2rem;
  font-weight: bold;
}

.greeting-title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 0.5rem 0;
  color: #333;
}

.greeting-title .wave {
  animation: wave 2s ease-in-out infinite;
}

@keyframes wave {
  0%, 100% { transform: rotate(0deg); }
  25% { transform: rotate(20deg); }
  75% { transform: rotate(-10deg); }
}

.greeting-subtitle {
  color: #666;
  margin: 0;
  font-size: 1.1rem;
}

.ai-btn {
  height: 56px;
  padding: 0 2rem;
  font-size: 1rem;
  font-weight: 600;
  border-radius: 16px;
  background: linear-gradient(135deg, var(--bmi-cyan), var(--bmi-light));
  border: none;
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.3);
  transition: all 0.3s ease;
}

.ai-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(79, 172, 254, 0.4);
}

.ai-icon {
  animation: pulse-soft 2s infinite;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  padding: 1.5rem;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.5rem;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 0.25rem;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.85rem;
  font-weight: 600;
}

.stat-trend.positive {
  color: #10b981;
}

.stat-trend.negative {
  color: #ef4444;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
}

.dashboard-card {
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.dashboard-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.card-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.view-all-link {
  color: var(--bmi-blue);
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s ease;
}

.view-all-link:hover {
  color: var(--bmi-purple);
}

.course-progress-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 12px;
  margin-bottom: 1rem;
  transition: all 0.2s ease;
  cursor: pointer;
}

.course-progress-item:hover {
  background: rgba(102, 126, 234, 0.05);
}

.course-thumbnail {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  overflow: hidden;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
}

.thumbnail-placeholder {
  color: #9ca3af;
  font-size: 1.5rem;
}

.course-info {
  flex: 1;
}

.course-title {
  font-weight: 600;
  margin: 0 0 0.25rem 0;
  color: #333;
}

.course-instructor {
  color: #666;
  font-size: 0.9rem;
  margin: 0 0 0.5rem 0;
}

.course-progress {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.progress-text {
  font-size: 0.85rem;
  color: #666;
  min-width: 80px;
}

.goals-list {
  space-y: 1rem;
}

.goal-item {
  margin-bottom: 1rem;
}

.goal-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.goal-title {
  font-weight: 500;
  color: #333;
}

.goal-status {
  font-size: 0.9rem;
  color: #666;
}

.achievements-grid {
  display: grid;
  gap: 1rem;
}

.achievement-badge {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(120, 75, 162, 0.05));
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.achievement-icon {
  font-size: 2rem;
  width: 50px;
  text-align: center;
}

.achievement-title {
  font-weight: 600;
  margin: 0 0 0.25rem 0;
  color: #333;
}

.achievement-date {
  color: #666;
  font-size: 0.85rem;
  margin: 0;
}

.assignments-list {
  space-y: 1rem;
}

.assignment-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  margin-bottom: 1rem;
}

.assignment-subject {
  background: var(--bmi-blue);
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 500;
  white-space: nowrap;
}

.assignment-info {
  flex: 1;
}

.assignment-title {
  font-weight: 600;
  margin: 0 0 0.25rem 0;
  color: #333;
}

.due-date {
  font-size: 0.85rem;
}

.due-date.normal { color: #6b7280; }
.due-date.soon { color: #f59e0b; }
.due-date.urgent { color: #ef4444; }
.due-date.overdue { color: #dc2626; font-weight: 600; }

.chart-container {
  height: 300px;
  margin-top: 1rem;
}

/* Responsive design */
@media (max-width: 1024px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .student-dashboard {
    padding: 1rem;
  }
  
  .welcome-content {
    flex-direction: column;
    gap: 1.5rem;
    text-align: center;
  }
  
  .greeting-title {
    font-size: 1.5rem;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
  
  .dashboard-card {
    padding: 1.5rem;
  }
  
  .course-progress-item {
    flex-direction: column;
    text-align: center;
  }
  
  .assignment-item {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>