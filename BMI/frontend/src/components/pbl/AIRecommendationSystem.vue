<template>
  <div class="ai-recommendation-system">
    <div class="system-header">
      <h3>AI智能推荐系统</h3>
      <div class="header-controls">
        <el-select v-model="activeMode" @change="switchMode" style="width: 150px;">
          <el-option label="智能助手" value="assistant" />
          <el-option label="学习路径" value="pathway" />
          <el-option label="资源推荐" value="resource" />
          <el-option label="项目优化" value="optimization" />
        </el-select>
        <el-button type="primary" @click="generateRecommendations">
          <el-icon><MagicStick /></el-icon>
          生成推荐
        </el-button>
      </div>
    </div>

    <!-- 智能助手模式 -->
    <div v-if="activeMode === 'assistant'" class="assistant-mode">
      <AIAssistant 
        :context="projectContext"
        :conversation-history="conversationHistory"
        @send-message="handleAssistantMessage"
      />
    </div>

    <!-- 学习路径推荐 -->
    <div v-if="activeMode === 'pathway'" class="pathway-mode">
      <LearningPathwayRecommendation 
        :student-profile="studentProfile"
        :project-data="projectData"
        :pathways="recommendedPathways"
        @pathway-selected="selectPathway"
        @customize-pathway="customizePathway"
      />
    </div>

    <!-- 资源推荐 -->
    <div v-if="activeMode === 'resource'" class="resource-mode">
      <ResourceRecommendation 
        :current-resources="currentResources"
        :recommended-resources="recommendedResources"
        :filters="resourceFilters"
        @apply-resource="applyResource"
        @save-resource="saveResource"
      />
    </div>

    <!-- 项目优化建议 -->
    <div v-if="activeMode === 'optimization'" class="optimization-mode">
      <ProjectOptimization 
        :project="project"
        :analytics-data="analyticsData"
        :optimization-suggestions="optimizationSuggestions"
        @apply-suggestion="applySuggestion"
        @ignore-suggestion="ignoreSuggestion"
      />
    </div>

    <!-- 个性化设置 -->
    <div class="personalization-panel">
      <el-collapse v-model="activePersonalizationPanel">
        <el-collapse-item title="个性化设置" name="personalization">
          <PersonalizationSettings 
            :preferences="userPreferences"
            :learning-style="learningStyle"
            :goals="learningGoals"
            @update-preferences="updatePreferences"
            @update-learning-style="updateLearningStyle"
            @update-goals="updateGoals"
          />
        </el-collapse-item>
        
        <el-collapse-item title="推荐历史" name="history">
          <RecommendationHistory 
            :history="recommendationHistory"
            :feedback="userFeedback"
            @rate-recommendation="rateRecommendation"
            @revisit-recommendation="revisitRecommendation"
          />
        </el-collapse-item>
        
        <el-collapse-item title="AI训练数据" name="training">
          <AITrainingData 
            :training-progress="trainingProgress"
            :model-performance="modelPerformance"
            :feedback-stats="feedbackStats"
            @contribute-data="contributeTrainingData"
          />
        </el-collapse-item>
      </el-collapse>
    </div>

    <!-- 实时通知 -->
    <div class="notification-area" v-if="notifications.length > 0">
      <h4>实时推荐</h4>
      <div class="notification-list">
        <el-card 
          v-for="notification in notifications"
          :key="notification.id"
          class="notification-card"
          shadow="hover"
        >
          <template #header>
            <div class="notification-header">
              <el-icon>
                <component :is="getNotificationIcon(notification.type)" />
              </el-icon>
              <span>{{ notification.title }}</span>
              <el-tag :type="getNotificationTypeColor(notification.type)" size="small">
                {{ notification.type }}
              </el-tag>
            </div>
          </template>
          
          <p>{{ notification.message }}</p>
          
          <div class="notification-actions">
            <el-button 
              type="primary" 
              size="small" 
              @click="acceptRecommendation(notification)"
            >
              接受推荐
            </el-button>
            <el-button 
              size="small" 
              @click="postponeRecommendation(notification.id)"
            >
              稍后处理
            </el-button>
            <el-button 
              size="small" 
              @click="dismissNotification(notification.id)"
            >
              忽略
            </el-button>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 智能分析面板 -->
    <div class="analytics-panel" v-if="showAnalytics">
      <h4>智能分析</h4>
      <el-row :gutter="20">
        <el-col :span="8">
          <div class="analytics-card">
            <div class="metric-title">推荐准确率</div>
            <div class="metric-value">{{ recommendationAccuracy }}%</div>
            <el-progress 
              :percentage="recommendationAccuracy" 
              :show-text="false"
              :color="getAccuracyColor(recommendationAccuracy)"
            />
          </div>
        </el-col>
        <el-col :span="8">
          <div class="analytics-card">
            <div class="metric-title">采纳率</div>
            <div class="metric-value">{{ adoptionRate }}%</div>
            <el-progress 
              :percentage="adoptionRate" 
              :show-text="false"
              :color="getAdoptionColor(adoptionRate)"
            />
          </div>
        </el-col>
        <el-col :span="8">
          <div class="analytics-card">
            <div class="metric-title">学习效果提升</div>
            <div class="metric-value">+{{ learningImprovement }}%</div>
            <el-progress 
              :percentage="Math.min(100, learningImprovement)" 
              :show-text="false"
              :color="getImprovementColor(learningImprovement)"
            />
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { MagicStick, Lightbulb, TrendCharts, Setting } from '@element-plus/icons-vue'
import AIAssistant from './ai/AIAssistant.vue'
import LearningPathwayRecommendation from './ai/LearningPathwayRecommendation.vue'
import ResourceRecommendation from './ai/ResourceRecommendation.vue'
import ProjectOptimization from './ai/ProjectOptimization.vue'
import PersonalizationSettings from './ai/PersonalizationSettings.vue'
import RecommendationHistory from './ai/RecommendationHistory.vue'
import AITrainingData from './ai/AITrainingData.vue'

// Props
const props = defineProps<{
  project?: any
  studentProfile?: any
}>()

// 响应式数据
const activeMode = ref('assistant')
const activePersonalizationPanel = ref([''])
const showAnalytics = ref(true)

// 项目上下文数据
const projectContext = ref({
  projectId: props.project?.id || '',
  phase: props.project?.phase || 'planning',
  subjects: props.project?.subjects || [],
  objectives: props.project?.objectives || [],
  timeline: props.project?.timeline || {}
})

const studentProfile = ref({
  id: props.studentProfile?.id || '',
  name: props.studentProfile?.name || '',
  grade: props.studentProfile?.grade || '',
  learningStyle: props.studentProfile?.learningStyle || 'visual',
  strengths: props.studentProfile?.strengths || [],
  weaknesses: props.studentProfile?.weaknesses || [],
  interests: props.studentProfile?.interests || []
})

// AI推荐数据
const conversationHistory = ref<any[]>([])
const recommendedPathways = ref<any[]>([])
const currentResources = ref<any[]>([])
const recommendedResources = ref<any[]>([])
const optimizationSuggestions = ref<any[]>([])
const notifications = ref<any[]>([])

// 个性化设置
const userPreferences = ref({
  language: 'zh-CN',
  difficulty: 'adaptive',
  pace: 'moderate',
  feedback_frequency: 'regular',
  notification_enabled: true
})

const learningStyle = ref({
  visual: 70,
  auditory: 20,
  kinesthetic: 10
})

const learningGoals = ref([
  { id: '1', goal: '提高数学解题能力', priority: 'high', progress: 60 },
  { id: '2', goal: '增强科学实验技能', priority: 'medium', progress: 45 },
  { id: '3', goal: '提升团队协作能力', priority: 'high', progress: 80 }
])

// 历史和分析数据
const recommendationHistory = ref<any[]>([])
const userFeedback = ref<any[]>([])
const trainingProgress = ref({ current: 85, total: 100 })
const modelPerformance = ref({ accuracy: 92, precision: 88, recall: 85 })
const feedbackStats = ref({ positive: 78, neutral: 15, negative: 7 })

// 资源过滤器
const resourceFilters = ref({
  type: 'all',
  difficulty: 'all',
  subject: 'all',
  format: 'all'
})

const projectData = ref({
  current_phase: 'development',
  progress: 65,
  team_size: 4,
  timeline: '3 weeks',
  resources_used: ['lab', 'software', 'books']
})

const analyticsData = ref({
  engagement: 85,
  performance: 78,
  collaboration: 92,
  timeline_adherence: 73
})

// 计算属性
const recommendationAccuracy = computed(() => {
  // 模拟推荐准确率计算
  return Math.round(85 + Math.random() * 10)
})

const adoptionRate = computed(() => {
  // 模拟采纳率计算
  return Math.round(70 + Math.random() * 20)
})

const learningImprovement = computed(() => {
  // 模拟学习效果提升计算
  return Math.round(15 + Math.random() * 10)
})

// 方法
const switchMode = (mode: string) => {
  activeMode.value = mode
  loadModeData(mode)
}

const loadModeData = async (mode: string) => {
  switch (mode) {
    case 'assistant':
      await loadAssistantData()
      break
    case 'pathway':
      await loadPathwayData()
      break
    case 'resource':
      await loadResourceData()
      break
    case 'optimization':
      await loadOptimizationData()
      break
  }
}

const loadAssistantData = async () => {
  // 加载AI助手对话历史
  conversationHistory.value = [
    {
      id: '1',
      type: 'user',
      message: '我在数学部分遇到了困难，能帮我制定学习计划吗？',
      timestamp: new Date(Date.now() - 3600000)
    },
    {
      id: '2',
      type: 'assistant',
      message: '我理解您在数学方面的困难。根据您的学习风格和当前项目需求，我建议采用视觉化学习方法...',
      timestamp: new Date(Date.now() - 3550000),
      suggestions: [
        '使用几何画板工具',
        '观看相关教学视频',
        '制作概念图谱'
      ]
    }
  ]
}

const loadPathwayData = async () => {
  // 加载学习路径推荐
  recommendedPathways.value = [
    {
      id: '1',
      title: '数学基础强化路径',
      description: '针对当前项目的数学需求定制',
      duration: '2周',
      difficulty: 'medium',
      modules: ['代数基础', '几何应用', '数据分析'],
      match_score: 95
    },
    {
      id: '2',
      title: '跨学科综合路径',
      description: '整合数学、科学和艺术元素',
      duration: '3周',
      difficulty: 'high',
      modules: ['STEAM项目', '创意表达', '团队合作'],
      match_score: 87
    }
  ]
}

const loadResourceData = async () => {
  // 加载资源推荐
  recommendedResources.value = [
    {
      id: '1',
      title: 'Khan Academy 数学课程',
      type: '在线课程',
      rating: 4.8,
      match_score: 92,
      description: '免费的数学学习资源，包含互动练习',
      tags: ['数学', '免费', '互动']
    },
    {
      id: '2',
      title: 'GeoGebra 几何软件',
      type: '教学工具',
      rating: 4.7,
      match_score: 89,
      description: '强大的数学可视化工具',
      tags: ['几何', '可视化', '免费']
    }
  ]
}

const loadOptimizationData = async () => {
  // 加载优化建议
  optimizationSuggestions.value = [
    {
      id: '1',
      title: '调整项目时间安排',
      type: 'timeline',
      priority: 'high',
      impact: 'medium',
      description: '建议将数学部分的时间延长一周，以确保充分理解',
      actions: ['重新安排时间表', '增加复习时间', '设置检查点']
    },
    {
      id: '2',
      title: '增强团队协作',
      type: 'collaboration',
      priority: 'medium',
      impact: 'high',
      description: '建议引入角色轮换机制，让每个成员都有机会担任不同角色',
      actions: ['制定角色轮换计划', '设置协作工具', '定期团队反思']
    }
  ]
}

const generateRecommendations = async () => {
  // 生成新的AI推荐
  const newNotifications = [
    {
      id: Date.now().toString(),
      type: '学习建议',
      title: '发现学习瓶颈',
      message: '检测到您在几何概念理解上存在困难，建议使用可视化工具辅助学习',
      timestamp: new Date(),
      priority: 'high'
    }
  ]
  
  notifications.value.unshift(...newNotifications)
}

const handleAssistantMessage = (message: string) => {
  // 处理用户消息并生成AI回复
  const userMessage = {
    id: Date.now().toString(),
    type: 'user',
    message: message,
    timestamp: new Date()
  }
  
  conversationHistory.value.push(userMessage)
  
  // 模拟AI回复
  setTimeout(() => {
    const aiReply = {
      id: (Date.now() + 1).toString(),
      type: 'assistant',
      message: `我理解您的问题。基于您的学习档案和当前项目进展，我建议...`,
      timestamp: new Date(),
      suggestions: ['建议1', '建议2', '建议3']
    }
    conversationHistory.value.push(aiReply)
  }, 1000)
}

const getNotificationIcon = (type: string) => {
  const icons = {
    '学习建议': 'Lightbulb',
    '资源推荐': 'CollectionTag',
    '进度提醒': 'Bell',
    '优化建议': 'TrendCharts'
  }
  return icons[type] || 'InfoFilled'
}

const getNotificationTypeColor = (type: string) => {
  const colors = {
    '学习建议': 'primary',
    '资源推荐': 'success',
    '进度提醒': 'warning',
    '优化建议': 'info'
  }
  return colors[type] || 'default'
}

const acceptRecommendation = (notification: any) => {
  console.log('接受推荐:', notification)
  dismissNotification(notification.id)
}

const postponeRecommendation = (notificationId: string) => {
  const notification = notifications.value.find(n => n.id === notificationId)
  if (notification) {
    notification.postponed = true
    // 30分钟后再次提醒
    setTimeout(() => {
      notification.postponed = false
    }, 1800000)
  }
}

const dismissNotification = (notificationId: string) => {
  notifications.value = notifications.value.filter(n => n.id !== notificationId)
}

const getAccuracyColor = (accuracy: number) => {
  if (accuracy >= 90) return '#67c23a'
  if (accuracy >= 80) return '#e6a23c'
  return '#f56c6c'
}

const getAdoptionColor = (rate: number) => {
  if (rate >= 80) return '#67c23a'
  if (rate >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getImprovementColor = (improvement: number) => {
  if (improvement >= 20) return '#67c23a'
  if (improvement >= 10) return '#e6a23c'
  return '#f56c6c'
}

// 其他方法的实现...
const selectPathway = (pathway: any) => { console.log('选择路径:', pathway) }
const customizePathway = (pathway: any) => { console.log('自定义路径:', pathway) }
const applyResource = (resource: any) => { console.log('应用资源:', resource) }
const saveResource = (resource: any) => { console.log('保存资源:', resource) }
const applySuggestion = (suggestion: any) => { console.log('应用建议:', suggestion) }
const ignoreSuggestion = (suggestionId: string) => { console.log('忽略建议:', suggestionId) }
const updatePreferences = (prefs: any) => { userPreferences.value = { ...prefs } }
const updateLearningStyle = (style: any) => { learningStyle.value = { ...style } }
const updateGoals = (goals: any[]) => { learningGoals.value = [...goals] }
const rateRecommendation = (rating: any) => { console.log('评价推荐:', rating) }
const revisitRecommendation = (recommendationId: string) => { console.log('重访推荐:', recommendationId) }
const contributeTrainingData = (data: any) => { console.log('贡献训练数据:', data) }

// 生命周期
onMounted(() => {
  loadModeData(activeMode.value)
  generateRecommendations()
})
</script>

<style scoped>
.ai-recommendation-system {
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.system-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
}

.system-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1a1a1a;
}

.header-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.assistant-mode,
.pathway-mode,
.resource-mode,
.optimization-mode {
  margin-bottom: 32px;
}

.personalization-panel {
  margin: 32px 0;
}

.notification-area {
  margin: 32px 0;
}

.notification-area h4 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.notification-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.notification-card {
  border-radius: 12px;
}

.notification-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.notification-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}

.analytics-panel {
  margin-top: 32px;
}

.analytics-panel h4 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.analytics-card {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  text-align: center;
}

.metric-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 24px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ai-recommendation-system {
    padding: 16px;
  }
  
  .system-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-controls {
    justify-content: center;
  }
  
  .analytics-panel .el-row {
    gap: 12px;
  }
  
  .analytics-card {
    margin-bottom: 12px;
  }
}
</style>