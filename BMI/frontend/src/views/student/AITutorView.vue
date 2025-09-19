<template>
  <div class="ai-tutor-view">
    <!-- Page Header -->
    <div class="page-header glass-white">
      <div class="header-content">
        <div class="header-info">
          <h1 class="page-title">北冥导师对话</h1>
          <p class="page-description">
            您的个性化AI学习伴侣，24/7全天候帮助您掌握任何学科。
          </p>
        </div>
        
        <div class="header-actions">
          <el-button 
            type="primary" 
            size="large"
            @click="startVoiceChat"
            class="voice-chat-btn"
          >
            <el-icon><Microphone /></el-icon>
            语音对话
          </el-button>
          
          <el-button 
            type="default" 
            size="large"
            @click="startNewSession"
            class="start-session-btn"
          >
            <el-icon><ChatDotRound /></el-icon>
            文字对话
          </el-button>
        </div>
      </div>
    </div>

    <!-- Quick Stats -->
    <div class="tutor-stats">
      <div class="stat-card glass-white" v-for="stat in tutorStats" :key="stat.label">
        <div class="stat-icon">
          <el-icon>
            <component :is="stat.icon" />
          </el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </div>
      </div>
    </div>

    <!-- Main Content -->
    <div class="tutor-content">
      <!-- Session History -->
      <div class="content-section">
        <div class="section-header">
          <h2 class="section-title">最近对话</h2>
          <div class="section-filters">
            <el-select v-model="selectedSubject" placeholder="所有学科" clearable>
              <el-option
                v-for="subject in subjects"
                :key="subject"
                :label="subject"
                :value="subject"
              />
            </el-select>
            
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="To"
              start-placeholder="Start date"
              end-placeholder="End date"
              format="MMM DD"
              value-format="YYYY-MM-DD"
            />
          </div>
        </div>

        <div class="sessions-grid">
          <div 
            v-for="session in filteredSessions" 
            :key="session.id"
            class="session-card glass-white"
            @click="openSession(session)"
          >
            <div class="session-header">
              <div class="session-subject">
                <el-tag :type="getSubjectTagType(session.subject)">
                  {{ session.subject }}
                </el-tag>
              </div>
              <div class="session-date">
                {{ formatSessionDate(session.start_time) }}
              </div>
            </div>
            
            <div class="session-content">
              <h3 class="session-title">{{ getSessionTitle(session) }}</h3>
              <p class="session-preview">{{ getSessionPreview(session) }}</p>
              
              <div class="session-stats">
                <div class="session-stat">
                  <el-icon><Clock /></el-icon>
                  <span>{{ getSessionDuration(session) }}</span>
                </div>
                <div class="session-stat">
                  <el-icon><ChatDotRound /></el-icon>
                  <span>{{ session.messages.length }} messages</span>
                </div>
              </div>
            </div>
            
            <div class="session-actions">
              <el-button type="text" @click.stop="continueSession(session)">
                Continue
              </el-button>
              <el-dropdown @command="(cmd: string) => handleSessionAction(cmd, session)" trigger="click">
                <el-button type="text">
                  <el-icon><MoreFilled /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="share">Share</el-dropdown-item>
                    <el-dropdown-item command="export">Export</el-dropdown-item>
                    <el-dropdown-item command="delete" divided>Delete</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </div>

        <!-- Empty State -->
        <div v-if="filteredSessions.length === 0" class="empty-state">
          <div class="empty-icon">
            <el-icon><ChatDotRound /></el-icon>
          </div>
          <h3>No AI Tutor Sessions Yet</h3>
          <p>Start your first session to get personalized help with your studies.</p>
          <el-button type="primary" @click="startNewSession">
            Start Your First Session
          </el-button>
        </div>
      </div>

      <!-- AI Capabilities -->
      <div class="content-section">
        <div class="section-header">
          <h2 class="section-title">What Your AI Tutor Can Help With</h2>
        </div>

        <div class="capabilities-grid">
          <div 
            v-for="capability in aiCapabilities" 
            :key="capability.id"
            class="capability-card glass-white"
            @click="startSessionWithTopic(capability.topic)"
          >
            <div class="capability-icon">
              <el-icon>
                <component :is="capability.icon" />
              </el-icon>
            </div>
            <h3 class="capability-title">{{ capability.title }}</h3>
            <p class="capability-description">{{ capability.description }}</p>
            <div class="capability-examples">
              <el-tag 
                v-for="example in capability.examples" 
                :key="example"
                size="small"
                class="example-tag"
              >
                {{ example }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>

      <!-- Study Tips -->
      <div class="content-section">
        <div class="section-header">
          <h2 class="section-title">AI-Generated Study Tips</h2>
          <el-button type="text" @click="refreshTips">
            <el-icon><RefreshRight /></el-icon>
            Refresh
          </el-button>
        </div>

        <div class="tips-container">
          <div 
            v-for="tip in studyTips" 
            :key="tip.id"
            class="tip-card glass-white"
          >
            <div class="tip-icon">{{ tip.icon }}</div>
            <div class="tip-content">
              <h4 class="tip-title">{{ tip.title }}</h4>
              <p class="tip-description">{{ tip.description }}</p>
            </div>
            <div class="tip-actions">
              <el-button 
                type="text" 
                size="small"
                @click="askAboutTip(tip)"
              >
                Learn More
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- AI Tutor Modal -->
    <AITutorModal v-model="showTutorModal" />
    
    <!-- Voice Chat Interface -->
    <VoiceChatInterface v-if="showVoiceChat" v-model="showVoiceChat" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, markRaw } from 'vue'
import { 
  ChatDotRound, 
  Clock, 
  Calendar,
  TrendCharts,
  MoreFilled,
  RefreshRight,
  Reading,
  EditPen,
  Operation,
  Cpu,
  Microphone
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import AITutorModal from '@/components/ai/AITutorModal.vue'
import VoiceChatInterface from '@/components/ai/VoiceChatInterface.vue'
import type { AITutorSession } from '@/types'

// State
const showTutorModal = ref(false)
const showVoiceChat = ref(false)
const selectedSubject = ref('')
const dateRange = ref<[string, string] | null>(null)
const sessions = ref<AITutorSession[]>([])

// Mock data
const subjects = [
  'Mathematics', 'Physics', 'Chemistry', 'Biology', 
  'English', 'History', 'Geography', 'Computer Science'
]

const tutorStats = ref([
  { label: 'Total Sessions', value: '28', icon: markRaw(ChatDotRound) },
  { label: 'Study Hours', value: '42h', icon: markRaw(Clock) },
  { label: 'This Week', value: '5', icon: markRaw(Calendar) },
  { label: 'Avg. Score Improvement', value: '+12%', icon: markRaw(TrendCharts) }
])

const aiCapabilities = ref([
  {
    id: 1,
    title: 'Problem Solving',
    description: 'Get step-by-step solutions to math and science problems',
    icon: markRaw(Operation),
    topic: 'problem-solving',
    examples: ['Algebra', 'Calculus', 'Physics Problems']
  },
  {
    id: 2,
    title: 'Concept Explanation',
    description: 'Understand complex topics with clear explanations',
    icon: markRaw(Reading),
    topic: 'concepts',
    examples: ['Photosynthesis', 'Newton\'s Laws', 'Grammar Rules']
  },
  {
    id: 3,
    title: 'Essay Writing',
    description: 'Improve your writing skills with AI feedback',
    icon: markRaw(EditPen),
    topic: 'writing',
    examples: ['Essay Structure', 'Citations', 'Proofreading']
  },
  {
    id: 4,
    title: 'Programming Help',
    description: 'Learn coding concepts and debug your code',
    icon: markRaw(Cpu),
    topic: 'programming',
    examples: ['Python', 'JavaScript', 'Algorithm Design']
  }
])

const studyTips = ref([
  {
    id: 1,
    icon: '🧠',
    title: 'Active Recall Technique',
    description: 'Test yourself regularly instead of just re-reading notes. This strengthens memory pathways and improves retention.'
  },
  {
    id: 2,
    icon: '⏰',
    title: 'Pomodoro Technique',
    description: 'Study in 25-minute focused sessions with 5-minute breaks. This maintains concentration and prevents burnout.'
  },
  {
    id: 3,
    icon: '🔗',
    title: 'Connect New Knowledge',
    description: 'Link new concepts to what you already know. Creating mental connections makes information easier to remember.'
  },
  {
    id: 4,
    icon: '📝',
    title: 'Summarize in Your Own Words',
    description: 'After learning something new, explain it back in your own words. This reveals gaps in understanding.'
  }
])

// Computed
const filteredSessions = computed(() => {
  let filtered = sessions.value

  if (selectedSubject.value) {
    filtered = filtered.filter(session => 
      session.subject === selectedSubject.value
    )
  }

  if (dateRange.value) {
    const [start, end] = dateRange.value
    filtered = filtered.filter(session => {
      const sessionDate = new Date(session.start_time).toISOString().split('T')[0]
      return sessionDate >= start && sessionDate <= end
    })
  }

  return filtered.sort((a, b) => 
    new Date(b.start_time).getTime() - new Date(a.start_time).getTime()
  )
})

// Methods
const startNewSession = () => {
  showTutorModal.value = true
}

const startVoiceChat = () => {
  showVoiceChat.value = true
}

const openSession = (session: AITutorSession) => {
  // TODO: Open session details view
  console.log('Opening session:', session)
}

const continueSession = (_session: AITutorSession) => {
  // TODO: Continue existing session
  showTutorModal.value = true
}

const handleSessionAction = (action: string, session: AITutorSession) => {
  switch (action) {
    case 'share':
      ElMessage.info('Share functionality coming soon!')
      break
    case 'export':
      ElMessage.info('Export functionality coming soon!')
      break
    case 'delete':
      const index = sessions.value.findIndex(s => s.id === session.id)
      if (index > -1) {
        sessions.value.splice(index, 1)
        ElMessage.success('Session deleted')
      }
      break
  }
}

const startSessionWithTopic = (_topic: string) => {
  // TODO: Start session with specific topic
  showTutorModal.value = true
}

const askAboutTip = (_tip: any) => {
  // TODO: Start AI session about the study tip
  showTutorModal.value = true
}

const refreshTips = () => {
  // TODO: Fetch new study tips
  ElMessage.success('Study tips refreshed!')
}

const getSubjectTagType = (subject: string) => {
  const types: Record<string, string> = {
    'Mathematics': 'danger',
    'Physics': 'warning',
    'Chemistry': 'success',
    'Biology': 'info',
    'English': 'primary',
    'History': '',
    'Geography': 'warning',
    'Computer Science': 'success'
  }
  return types[subject] || ''
}

const formatSessionDate = (dateString: string) => {
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(dateString))
}

const getSessionTitle = (session: AITutorSession) => {
  if (session.messages.length > 0) {
    const firstMessage = session.messages.find(m => m.sender === 'student')
    if (firstMessage) {
      return firstMessage.content.slice(0, 50) + (firstMessage.content.length > 50 ? '...' : '')
    }
  }
  return `${session.subject} Study Session`
}

const getSessionPreview = (session: AITutorSession) => {
  const aiMessages = session.messages.filter(m => m.sender === 'ai_tutor')
  if (aiMessages.length > 0) {
    return aiMessages[0].content.slice(0, 100) + '...'
  }
  return 'AI tutor session'
}

const getSessionDuration = (session: AITutorSession) => {
  if (!session.end_time) return 'Ongoing'
  
  const start = new Date(session.start_time)
  const end = new Date(session.end_time)
  const diff = end.getTime() - start.getTime()
  const minutes = Math.floor(diff / 60000)
  
  if (minutes < 60) return `${minutes}m`
  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`
}

// Initialize mock sessions
onMounted(() => {
  sessions.value = [
    {
      id: '1',
      student_id: 'student1',
      subject: 'Mathematics',
      start_time: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
      end_time: new Date(Date.now() - 1 * 60 * 60 * 1000).toISOString(),
      status: 'completed',
      messages: [
        {
          id: '1',
          sender: 'student',
          content: 'Can you help me understand quadratic equations?',
          timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
          type: 'text'
        },
        {
          id: '2',
          sender: 'ai_tutor',
          content: 'Of course! Quadratic equations are polynomial equations of degree 2. Let me explain the standard form: ax² + bx + c = 0',
          timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000 + 60000).toISOString(),
          type: 'text'
        }
      ]
    },
    {
      id: '2',
      student_id: 'student1',
      subject: 'Physics',
      start_time: new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString(),
      end_time: new Date(Date.now() - 23.5 * 60 * 60 * 1000).toISOString(),
      status: 'completed',
      messages: [
        {
          id: '3',
          sender: 'student',
          content: 'What is Newton\'s second law of motion?',
          timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString(),
          type: 'text'
        },
        {
          id: '4',
          sender: 'ai_tutor',
          content: 'Newton\'s second law states that Force equals mass times acceleration (F = ma). This fundamental principle explains how objects accelerate when forces are applied.',
          timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000 + 120000).toISOString(),
          type: 'text'
        }
      ]
    }
  ]
})
</script>

<style scoped>
.ai-tutor-view {
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 2rem;
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 0.5rem 0;
  color: #333;
}

.page-description {
  color: #666;
  margin: 0;
  font-size: 1.1rem;
  max-width: 500px;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

.voice-chat-btn {
  height: 56px;
  padding: 0 2rem;
  font-size: 1rem;
  font-weight: 600;
  border-radius: 16px;
  background: linear-gradient(135deg, #4caf50, #8bc34a);
  border: none;
  box-shadow: 0 8px 25px rgba(76, 175, 80, 0.4);
  transition: all 0.3s ease;
}

.voice-chat-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(76, 175, 80, 0.5);
}

.start-session-btn {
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

.start-session-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(79, 172, 254, 0.4);
}

.tutor-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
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

.tutor-content {
  display: flex;
  flex-direction: column;
  gap: 3rem;
}

.content-section {
  background: transparent;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.section-filters {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.sessions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 1.5rem;
}

.session-card {
  padding: 1.5rem;
  border-radius: 16px;
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
}

.session-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
}

.session-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.session-date {
  font-size: 0.85rem;
  color: #666;
}

.session-title {
  font-weight: 600;
  margin: 0 0 0.5rem 0;
  color: #333;
  line-height: 1.4;
}

.session-preview {
  color: #666;
  margin: 0 0 1rem 0;
  line-height: 1.5;
  font-size: 0.9rem;
}

.session-stats {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.session-stat {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.85rem;
  color: #666;
}

.session-actions {
  position: absolute;
  top: 1rem;
  right: 1rem;
  display: flex;
  gap: 0.5rem;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.session-card:hover .session-actions {
  opacity: 1;
}

.capabilities-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

.capability-card {
  padding: 2rem;
  border-radius: 16px;
  text-align: center;
  transition: all 0.3s ease;
  cursor: pointer;
  border: 2px solid transparent;
}

.capability-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
  border-color: var(--bmi-blue);
}

.capability-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--bmi-cyan), var(--bmi-light));
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1rem;
  color: white;
  font-size: 2rem;
}

.capability-title {
  font-size: 1.2rem;
  font-weight: 600;
  margin: 0 0 0.75rem 0;
  color: #333;
}

.capability-description {
  color: #666;
  margin: 0 0 1.5rem 0;
  line-height: 1.5;
}

.capability-examples {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  justify-content: center;
}

.example-tag {
  background: rgba(102, 126, 234, 0.1);
  color: var(--bmi-blue);
  border: none;
}

.tips-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

.tip-card {
  padding: 1.5rem;
  border-radius: 16px;
  display: flex;
  gap: 1rem;
  transition: all 0.3s ease;
}

.tip-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.tip-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.tip-content {
  flex: 1;
}

.tip-title {
  font-weight: 600;
  margin: 0 0 0.5rem 0;
  color: #333;
}

.tip-description {
  color: #666;
  margin: 0;
  line-height: 1.5;
  font-size: 0.9rem;
}

.tip-actions {
  flex-shrink: 0;
  display: flex;
  align-items: flex-start;
  padding-top: 0.25rem;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  color: #666;
}

.empty-icon {
  font-size: 4rem;
  color: #cbd5e1;
  margin-bottom: 1rem;
}

.empty-state h3 {
  font-size: 1.3rem;
  font-weight: 600;
  margin: 0 0 0.5rem 0;
  color: #333;
}

.empty-state p {
  margin: 0 0 2rem 0;
  font-size: 1rem;
}

/* Responsive design */
@media (max-width: 1024px) {
  .sessions-grid {
    grid-template-columns: 1fr;
  }
  
  .capabilities-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  .ai-tutor-view {
    padding: 1rem;
  }
  
  .header-content {
    flex-direction: column;
    gap: 1.5rem;
    text-align: center;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .section-header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }
  
  .section-filters {
    flex-direction: column;
  }
  
  .tutor-stats {
    grid-template-columns: 1fr;
  }
  
  .tips-container {
    grid-template-columns: 1fr;
  }
  
  .tip-card {
    flex-direction: column;
    text-align: center;
  }
}
</style>