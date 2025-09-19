<template>
  <div class="ai-insights">
    <div class="insights-header">
      <h3>AI智能洞察</h3>
      <div class="header-actions">
        <el-select v-model="insightType" placeholder="洞察类型" size="small">
          <el-option label="全部洞察" value="all" />
          <el-option label="学习建议" value="learning" />
          <el-option label="教学建议" value="teaching" />
          <el-option label="风险预警" value="risk" />
          <el-option label="优化建议" value="optimization" />
        </el-select>
        <el-button @click="refreshInsights" type="primary" size="small" :loading="refreshing">
          <el-icon><Refresh /></el-icon>
          刷新洞察
        </el-button>
        <el-button @click="generateReport" type="default" size="small" :loading="generating">
          <el-icon><DocumentAdd /></el-icon>
          生成报告
        </el-button>
      </div>
    </div>

    <div class="insights-dashboard">
      <!-- AI分析概览 -->
      <div class="insight-card ai-overview">
        <div class="card-header">
          <h4>AI分析概览</h4>
          <el-icon class="header-icon"><MagicStick /></el-icon>
        </div>
        <div class="overview-content">
          <div class="analysis-stats">
            <div class="stat-item">
              <div class="stat-icon">🧠</div>
              <div class="stat-info">
                <div class="stat-label">分析深度</div>
                <div class="stat-value">{{ analysisDepth }}/10</div>
                <el-progress 
                  :percentage="analysisDepth * 10" 
                  :stroke-width="4"
                  :show-text="false"
                  color="#409eff"
                />
              </div>
            </div>
            
            <div class="stat-item">
              <div class="stat-icon">🎯</div>
              <div class="stat-info">
                <div class="stat-label">预测准确率</div>
                <div class="stat-value">{{ predictionAccuracy }}%</div>
                <el-progress 
                  :percentage="predictionAccuracy" 
                  :stroke-width="4"
                  :show-text="false"
                  color="#67c23a"
                />
              </div>
            </div>
            
            <div class="stat-item">
              <div class="stat-icon">⚡</div>
              <div class="stat-info">
                <div class="stat-label">实时性</div>
                <div class="stat-value">{{ realtimeScore }}/100</div>
                <el-progress 
                  :percentage="realtimeScore" 
                  :stroke-width="4"
                  :show-text="false"
                  color="#e6a23c"
                />
              </div>
            </div>
            
            <div class="stat-item">
              <div class="stat-icon">🔬</div>
              <div class="stat-info">
                <div class="stat-label">数据质量</div>
                <div class="stat-value">{{ dataQuality }}%</div>
                <el-progress 
                  :percentage="dataQuality" 
                  :stroke-width="4"
                  :show-text="false"
                  color="#f56c6c"
                />
              </div>
            </div>
          </div>
          
          <div class="ai-confidence">
            <div class="confidence-header">
              <span class="confidence-label">AI置信度</span>
              <span class="confidence-value" :class="getConfidenceLevel(aiConfidence).class">
                {{ aiConfidence }}% - {{ getConfidenceLevel(aiConfidence).text }}
              </span>
            </div>
            <div class="confidence-bar">
              <el-progress 
                :percentage="aiConfidence"
                :color="getConfidenceColor(aiConfidence)"
                :stroke-width="8"
                :show-text="false"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- 智能建议卡片 -->
      <div class="insight-card smart-recommendations">
        <div class="card-header">
          <h4>智能建议</h4>
          <el-icon class="header-icon"><BulbFilled /></el-icon>
        </div>
        <div class="recommendations-content">
          <div class="recommendation-filters">
            <el-radio-group v-model="recommendationFilter" size="small">
              <el-radio-button value="priority">按优先级</el-radio-button>
              <el-radio-button value="impact">按影响力</el-radio-button>
              <el-radio-button value="feasibility">按可行性</el-radio-button>
            </el-radio-group>
          </div>
          
          <div class="recommendation-list">
            <div 
              v-for="recommendation in filteredRecommendations" 
              :key="recommendation.id"
              class="recommendation-item"
              :class="recommendation.priority"
            >
              <div class="recommendation-header">
                <div class="recommendation-priority">
                  <el-tag :type="getPriorityTagType(recommendation.priority)" size="small">
                    {{ getPriorityText(recommendation.priority) }}
                  </el-tag>
                </div>
                <div class="recommendation-confidence">
                  置信度: {{ recommendation.confidence }}%
                </div>
              </div>
              
              <div class="recommendation-content">
                <h5 class="recommendation-title">{{ recommendation.title }}</h5>
                <p class="recommendation-description">{{ recommendation.description }}</p>
                
                <div class="recommendation-metrics">
                  <div class="metric">
                    <span class="metric-label">预期效果:</span>
                    <el-rate 
                      v-model="recommendation.expectedImpact" 
                      disabled 
                      size="small"
                      max="5"
                    />
                  </div>
                  <div class="metric">
                    <span class="metric-label">实施难度:</span>
                    <el-rate 
                      v-model="recommendation.implementationDifficulty" 
                      disabled 
                      size="small"
                      max="5"
                    />
                  </div>
                </div>
                
                <div class="recommendation-actions">
                  <el-button 
                    type="primary" 
                    size="small"
                    @click="implementRecommendation(recommendation)"
                  >
                    立即实施
                  </el-button>
                  <el-button 
                    type="default" 
                    size="small"
                    @click="scheduleRecommendation(recommendation)"
                  >
                    计划实施
                  </el-button>
                  <el-button 
                    type="text" 
                    size="small"
                    @click="viewRecommendationDetails(recommendation)"
                  >
                    查看详情
                  </el-button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 趋势预测 -->
      <div class="insight-card trend-prediction">
        <div class="card-header">
          <h4>趋势预测</h4>
          <el-icon class="header-icon"><TrendCharts /></el-icon>
        </div>
        <div class="prediction-content">
          <div class="prediction-timeline">
            <el-radio-group v-model="predictionPeriod" size="small">
              <el-radio-button value="week">一周</el-radio-button>
              <el-radio-button value="month">一月</el-radio-button>
              <el-radio-button value="semester">学期</el-radio-button>
            </el-radio-group>
          </div>
          
          <div class="prediction-charts">
            <div class="chart-container">
              <h5>学习效果预测</h5>
              <svg viewBox="0 0 400 200" class="prediction-chart">
                <!-- 网格线 -->
                <defs>
                  <pattern id="predictionGrid" width="40" height="20" patternUnits="userSpaceOnUse">
                    <path d="M 40 0 L 0 0 0 20" fill="none" stroke="#f0f0f0" stroke-width="0.5"/>
                  </pattern>
                </defs>
                <rect width="100%" height="100%" fill="url(#predictionGrid)" />
                
                <!-- 历史数据线 -->
                <path 
                  :d="historicalPath" 
                  fill="none" 
                  stroke="#409eff" 
                  stroke-width="2"
                  stroke-dasharray="none"
                />
                
                <!-- 预测数据线 -->
                <path 
                  :d="predictionPath" 
                  fill="none" 
                  stroke="#67c23a" 
                  stroke-width="2"
                  stroke-dasharray="5,5"
                />
                
                <!-- 置信区间 -->
                <path 
                  :d="confidenceArea" 
                  fill="rgba(103, 194, 58, 0.2)"
                  stroke="none"
                />
                
                <!-- 数据点 -->
                <circle 
                  v-for="(point, index) in chartDataPoints" 
                  :key="index"
                  :cx="point.x" 
                  :cy="point.y" 
                  r="3" 
                  :fill="point.type === 'historical' ? '#409eff' : '#67c23a'"
                />
              </svg>
            </div>
            
            <div class="prediction-summary">
              <div class="summary-item">
                <span class="summary-label">预测趋势:</span>
                <span class="summary-value" :class="predictionTrend.type">
                  {{ predictionTrend.text }}
                </span>
              </div>
              <div class="summary-item">
                <span class="summary-label">变化幅度:</span>
                <span class="summary-value">{{ predictionChange }}%</span>
              </div>
              <div class="summary-item">
                <span class="summary-label">关键节点:</span>
                <span class="summary-value">{{ keyMilestone }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 异常检测 -->
      <div class="insight-card anomaly-detection">
        <div class="card-header">
          <h4>异常检测</h4>
          <el-icon class="header-icon"><WarnTriangleFilled /></el-icon>
        </div>
        <div class="anomaly-content">
          <div class="anomaly-summary">
            <div class="anomaly-stats">
              <div class="anomaly-stat critical">
                <div class="stat-number">{{ anomalyCounts.critical }}</div>
                <div class="stat-label">严重异常</div>
              </div>
              <div class="anomaly-stat warning">
                <div class="stat-number">{{ anomalyCounts.warning }}</div>
                <div class="stat-label">警告异常</div>
              </div>
              <div class="anomaly-stat info">
                <div class="stat-number">{{ anomalyCounts.info }}</div>
                <div class="stat-label">信息异常</div>
              </div>
            </div>
            
            <div class="anomaly-trend">
              <span class="trend-label">异常趋势:</span>
              <span class="trend-indicator" :class="anomalyTrend.type">
                <el-icon><ArrowUp v-if="anomalyTrend.type === 'up'" /><ArrowDown v-else /></el-icon>
                {{ anomalyTrend.text }}
              </span>
            </div>
          </div>
          
          <div class="anomaly-list">
            <div 
              v-for="anomaly in recentAnomalies" 
              :key="anomaly.id"
              class="anomaly-item"
              :class="anomaly.severity"
            >
              <div class="anomaly-header">
                <div class="anomaly-icon">
                  <el-icon v-if="anomaly.severity === 'critical'"><WarnTriangleFilled /></el-icon>
                  <el-icon v-else-if="anomaly.severity === 'warning'"><Warning /></el-icon>
                  <el-icon v-else><InfoFilled /></el-icon>
                </div>
                <div class="anomaly-title">{{ anomaly.title }}</div>
                <div class="anomaly-time">{{ anomaly.detectedAt }}</div>
              </div>
              
              <div class="anomaly-details">
                <p class="anomaly-description">{{ anomaly.description }}</p>
                <div class="anomaly-metrics">
                  <span class="metric-item">
                    影响程度: {{ anomaly.impact }}
                  </span>
                  <span class="metric-item">
                    置信度: {{ anomaly.confidence }}%
                  </span>
                  <span class="metric-item">
                    相关性: {{ anomaly.correlation }}
                  </span>
                </div>
                
                <div class="anomaly-actions">
                  <el-button 
                    type="primary" 
                    size="small"
                    @click="investigateAnomaly(anomaly)"
                  >
                    深入调查
                  </el-button>
                  <el-button 
                    type="default" 
                    size="small"
                    @click="markAsResolved(anomaly)"
                  >
                    标记解决
                  </el-button>
                  <el-button 
                    type="text" 
                    size="small"
                    @click="ignoreAnomaly(anomaly)"
                  >
                    忽略
                  </el-button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 智能问答 -->
      <div class="insight-card ai-qa">
        <div class="card-header">
          <h4>智能问答</h4>
          <el-icon class="header-icon"><ChatLineSquare /></el-icon>
        </div>
        <div class="qa-content">
          <div class="chat-container">
            <div class="chat-messages">
              <div 
                v-for="message in chatMessages" 
                :key="message.id"
                class="chat-message"
                :class="message.type"
              >
                <div class="message-avatar">
                  <el-icon v-if="message.type === 'user'"><User /></el-icon>
                  <el-icon v-else><Robot /></el-icon>
                </div>
                <div class="message-content">
                  <div class="message-text">{{ message.content }}</div>
                  <div class="message-time">{{ message.timestamp }}</div>
                </div>
              </div>
            </div>
            
            <div class="chat-input">
              <el-input
                v-model="userQuestion"
                placeholder="请输入您的问题..."
                @keyup.enter="sendQuestion"
                :disabled="answering"
              >
                <template #append>
                  <el-button 
                    @click="sendQuestion"
                    :loading="answering"
                    type="primary"
                  >
                    发送
                  </el-button>
                </template>
              </el-input>
            </div>
          </div>
          
          <div class="suggested-questions">
            <h5>推荐问题</h5>
            <div class="question-tags">
              <el-tag
                v-for="question in suggestedQuestions"
                :key="question"
                @click="askSuggestedQuestion(question)"
                class="question-tag"
                type="info"
              >
                {{ question }}
              </el-tag>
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
  Refresh, DocumentAdd, MagicStick, BulbFilled, TrendCharts, 
  WarnTriangleFilled, Warning, InfoFilled, ChatLineSquare,
  User, Robot, ArrowUp, ArrowDown
} from '@element-plus/icons-vue'
import type { ProjectHealthMetrics } from '@/types'

// Props
const props = defineProps<{
  metrics: ProjectHealthMetrics
}>()

// 响应式数据
const insightType = ref('all')
const refreshing = ref(false)
const generating = ref(false)
const recommendationFilter = ref('priority')
const predictionPeriod = ref('month')
const userQuestion = ref('')
const answering = ref(false)

// AI分析数据
const analysisDepth = ref(8)
const predictionAccuracy = ref(92)
const realtimeScore = ref(85)
const dataQuality = ref(94)
const aiConfidence = ref(88)

// 计算属性
const filteredRecommendations = computed(() => {
  // 根据过滤条件排序建议
  const recommendations = [
    {
      id: 1,
      priority: 'high',
      title: '优化小组协作流程',
      description: '建议重新分配团队角色，提高协作效率。基于协作数据分析，当前存在沟通瓶颈。',
      confidence: 87,
      expectedImpact: 4,
      implementationDifficulty: 2,
      category: 'collaboration'
    },
    {
      id: 2,
      priority: 'medium',
      title: '个性化学习路径调整',
      description: '根据学习进度分析，建议为部分学生调整学习节奏和内容难度。',
      confidence: 82,
      expectedImpact: 4,
      implementationDifficulty: 3,
      category: 'learning'
    },
    {
      id: 3,
      priority: 'high',
      title: '增强实践环节比重',
      description: '数据显示理论与实践比例失衡，建议增加25%的实践活动时间。',
      confidence: 90,
      expectedImpact: 5,
      implementationDifficulty: 3,
      category: 'curriculum'
    },
    {
      id: 4,
      priority: 'low',
      title: '优化评估方式',
      description: '当前评估方式可能不够全面，建议引入多元化评估指标。',
      confidence: 75,
      expectedImpact: 3,
      implementationDifficulty: 4,
      category: 'assessment'
    }
  ]

  return recommendations.sort((a, b) => {
    if (recommendationFilter.value === 'priority') {
      const priorityOrder = { high: 3, medium: 2, low: 1 }
      return priorityOrder[b.priority] - priorityOrder[a.priority]
    } else if (recommendationFilter.value === 'impact') {
      return b.expectedImpact - a.expectedImpact
    } else {
      return a.implementationDifficulty - b.implementationDifficulty
    }
  })
})

// 趋势预测数据
const chartDataPoints = computed(() => {
  const points = []
  // 历史数据点
  for (let i = 0; i < 6; i++) {
    points.push({
      x: 50 + i * 50,
      y: 150 - Math.random() * 80,
      type: 'historical'
    })
  }
  // 预测数据点
  for (let i = 0; i < 4; i++) {
    points.push({
      x: 300 + i * 25,
      y: 120 - i * 15 + Math.random() * 20,
      type: 'prediction'
    })
  }
  return points
})

const historicalPath = computed(() => {
  const historicalPoints = chartDataPoints.value.filter(p => p.type === 'historical')
  if (historicalPoints.length === 0) return ''
  
  let path = `M ${historicalPoints[0].x} ${historicalPoints[0].y}`
  for (let i = 1; i < historicalPoints.length; i++) {
    path += ` L ${historicalPoints[i].x} ${historicalPoints[i].y}`
  }
  return path
})

const predictionPath = computed(() => {
  const predictionPoints = chartDataPoints.value.filter(p => p.type === 'prediction')
  if (predictionPoints.length === 0) return ''
  
  let path = `M ${predictionPoints[0].x} ${predictionPoints[0].y}`
  for (let i = 1; i < predictionPoints.length; i++) {
    path += ` L ${predictionPoints[i].x} ${predictionPoints[i].y}`
  }
  return path
})

const confidenceArea = computed(() => {
  // 简化的置信区间路径
  return 'M 300,100 L 375,80 L 375,120 L 300,140 Z'
})

const predictionTrend = computed(() => ({ type: 'up', text: '上升趋势' }))
const predictionChange = computed(() => '+12')
const keyMilestone = computed(() => '第8周期中考核')

// 异常检测数据
const anomalyCounts = computed(() => ({
  critical: 2,
  warning: 5,
  info: 8
}))

const anomalyTrend = computed(() => ({ type: 'down', text: '异常减少' }))

const recentAnomalies = computed(() => [
  {
    id: 1,
    severity: 'critical',
    title: '学习参与度急剧下降',
    description: '第3小组的学习参与度在过去3天内下降了35%，需要紧急关注。',
    detectedAt: '2小时前',
    impact: '高',
    confidence: 94,
    correlation: '强相关'
  },
  {
    id: 2,
    severity: 'warning',
    title: '作业提交时间异常',
    description: '发现多个学生的作业提交时间出现规律性延迟，可能存在系统性问题。',
    detectedAt: '6小时前',
    impact: '中',
    confidence: 78,
    correlation: '中相关'
  },
  {
    id: 3,
    severity: 'info',
    title: '讨论话题偏离',
    description: '讨论内容与预定主题的相关度有所降低，建议引导回归主题。',
    detectedAt: '1天前',
    impact: '低',
    confidence: 65,
    correlation: '弱相关'
  }
])

// 聊天数据
const chatMessages = ref([
  {
    id: 1,
    type: 'ai',
    content: '您好！我是您的AI学习助手。您可以向我询问关于项目进度、学习效果、协作情况等任何问题。',
    timestamp: '10:30'
  },
  {
    id: 2,
    type: 'user',
    content: '当前项目的主要风险点是什么？',
    timestamp: '10:32'
  },
  {
    id: 3,
    type: 'ai',
    content: '根据数据分析，当前主要风险点包括：1. 第3小组参与度下降35%；2. 整体进度略微滞后于计划；3. 部分学生在数据分析技能方面需要额外支持。建议优先关注参与度问题。',
    timestamp: '10:32'
  }
])

const suggestedQuestions = computed(() => [
  '如何提高学生参与度？',
  '项目进度是否正常？',
  '哪些学生需要额外帮助？',
  '协作效果如何改进？',
  '学习成果达到预期吗？'
])

// 方法
const getConfidenceLevel = (confidence: number) => {
  if (confidence >= 90) return { class: 'excellent', text: '极高' }
  if (confidence >= 80) return { class: 'high', text: '高' }
  if (confidence >= 70) return { class: 'medium', text: '中等' }
  return { class: 'low', text: '低' }
}

const getConfidenceColor = (confidence: number) => {
  if (confidence >= 90) return '#67c23a'
  if (confidence >= 80) return '#95d475'
  if (confidence >= 70) return '#e6a23c'
  return '#f56c6c'
}

const getPriorityTagType = (priority: string) => {
  const tagMap = {
    high: 'danger',
    medium: 'warning',
    low: 'info'
  }
  return tagMap[priority] || 'info'
}

const getPriorityText = (priority: string) => {
  const textMap = {
    high: '高优先级',
    medium: '中优先级',
    low: '低优先级'
  }
  return textMap[priority] || priority
}

const refreshInsights = async () => {
  refreshing.value = true
  // 模拟刷新过程
  await new Promise(resolve => setTimeout(resolve, 2000))
  refreshing.value = false
}

const generateReport = async () => {
  generating.value = true
  // 模拟报告生成
  await new Promise(resolve => setTimeout(resolve, 3000))
  generating.value = false
}

const implementRecommendation = (recommendation: any) => {
  console.log('Implementing recommendation:', recommendation)
  // 实施建议的逻辑
}

const scheduleRecommendation = (recommendation: any) => {
  console.log('Scheduling recommendation:', recommendation)
  // 计划实施的逻辑
}

const viewRecommendationDetails = (recommendation: any) => {
  console.log('Viewing recommendation details:', recommendation)
  // 查看详情的逻辑
}

const investigateAnomaly = (anomaly: any) => {
  console.log('Investigating anomaly:', anomaly)
  // 调查异常的逻辑
}

const markAsResolved = (anomaly: any) => {
  console.log('Marking anomaly as resolved:', anomaly)
  // 标记解决的逻辑
}

const ignoreAnomaly = (anomaly: any) => {
  console.log('Ignoring anomaly:', anomaly)
  // 忽略异常的逻辑
}

const sendQuestion = async () => {
  if (!userQuestion.value.trim()) return
  
  // 添加用户消息
  const userMessage = {
    id: Date.now(),
    type: 'user',
    content: userQuestion.value,
    timestamp: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  chatMessages.value.push(userMessage)
  
  const question = userQuestion.value
  userQuestion.value = ''
  answering.value = true
  
  // 模拟AI回答
  await new Promise(resolve => setTimeout(resolve, 1500))
  
  const aiResponse = {
    id: Date.now() + 1,
    type: 'ai',
    content: `根据当前数据分析，关于"${question}"的问题，我建议...（这里是AI生成的智能回答）`,
    timestamp: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  chatMessages.value.push(aiResponse)
  answering.value = false
}

const askSuggestedQuestion = (question: string) => {
  userQuestion.value = question
  sendQuestion()
}

onMounted(() => {
  // 组件初始化
})
</script>

<style scoped>
.ai-insights {
  width: 100%;
}

.insights-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.insights-header h3 {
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

.insights-dashboard {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
}

.insight-card {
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

/* AI分析概览 */
.ai-overview {
  grid-column: 1 / -1;
}

.overview-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.analysis-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.stat-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.ai-confidence {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.confidence-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.confidence-label {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.confidence-value {
  font-size: 16px;
  font-weight: 600;
}

.confidence-value.excellent {
  color: #67c23a;
}

.confidence-value.high {
  color: #95d475;
}

.confidence-value.medium {
  color: #e6a23c;
}

.confidence-value.low {
  color: #f56c6c;
}

/* 智能建议 */
.recommendations-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.recommendation-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recommendation-item {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  border-left: 4px solid;
}

.recommendation-item.high {
  border-left-color: #f56c6c;
}

.recommendation-item.medium {
  border-left-color: #e6a23c;
}

.recommendation-item.low {
  border-left-color: #409eff;
}

.recommendation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.recommendation-confidence {
  font-size: 12px;
  color: #666;
}

.recommendation-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.recommendation-description {
  margin: 0 0 16px 0;
  font-size: 14px;
  color: #666;
  line-height: 1.5;
}

.recommendation-metrics {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
}

.metric {
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-label {
  font-size: 12px;
  color: #666;
}

.recommendation-actions {
  display: flex;
  gap: 8px;
}

/* 趋势预测 */
.prediction-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.prediction-charts {
  display: flex;
  gap: 24px;
}

.chart-container {
  flex: 2;
}

.chart-container h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.prediction-chart {
  width: 100%;
  height: 200px;
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
  box-sizing: border-box;
}

.prediction-summary {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.summary-label {
  font-size: 14px;
  color: #666;
}

.summary-value {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.summary-value.up {
  color: #67c23a;
}

.summary-value.down {
  color: #f56c6c;
}

/* 异常检测 */
.anomaly-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.anomaly-summary {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.anomaly-stats {
  display: flex;
  gap: 24px;
}

.anomaly-stat {
  text-align: center;
  padding: 12px 16px;
  border-radius: 8px;
}

.anomaly-stat.critical {
  background: #fef2f2;
  color: #f56c6c;
}

.anomaly-stat.warning {
  background: #fefbf2;
  color: #e6a23c;
}

.anomaly-stat.info {
  background: #f0f9ff;
  color: #409eff;
}

.stat-number {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
}

.anomaly-trend {
  display: flex;
  align-items: center;
  gap: 8px;
}

.trend-label {
  font-size: 14px;
  color: #666;
}

.trend-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  font-weight: 600;
}

.trend-indicator.up {
  color: #f56c6c;
}

.trend-indicator.down {
  color: #67c23a;
}

.anomaly-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.anomaly-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
  border-left: 4px solid;
}

.anomaly-item.critical {
  border-left-color: #f56c6c;
}

.anomaly-item.warning {
  border-left-color: #e6a23c;
}

.anomaly-item.info {
  border-left-color: #409eff;
}

.anomaly-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.anomaly-icon {
  flex-shrink: 0;
}

.anomaly-title {
  flex: 1;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.anomaly-time {
  font-size: 12px;
  color: #999;
}

.anomaly-description {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #666;
  line-height: 1.5;
}

.anomaly-metrics {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.metric-item {
  font-size: 12px;
  color: #666;
  background: white;
  padding: 4px 8px;
  border-radius: 4px;
}

.anomaly-actions {
  display: flex;
  gap: 8px;
}

/* 智能问答 */
.qa-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chat-container {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
  height: 400px;
  display: flex;
  flex-direction: column;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
}

.chat-message {
  display: flex;
  gap: 12px;
}

.chat-message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #409eff;
  color: white;
  flex-shrink: 0;
}

.chat-message.user .message-avatar {
  background: #67c23a;
}

.message-content {
  max-width: 70%;
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chat-message.user .message-content {
  background: #e7f3ff;
}

.message-text {
  font-size: 14px;
  line-height: 1.5;
  color: #333;
  margin-bottom: 4px;
}

.message-time {
  font-size: 12px;
  color: #999;
}

.suggested-questions h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.question-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.question-tag {
  cursor: pointer;
  transition: all 0.3s ease;
}

.question-tag:hover {
  background: #409eff;
  color: white;
}

/* 响应式设计 */
@media (max-width: 1400px) {
  .insights-dashboard {
    grid-template-columns: 1fr;
  }
  
  .analysis-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .prediction-charts {
    flex-direction: column;
  }
}

@media (max-width: 768px) {
  .insights-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-actions {
    justify-content: space-between;
  }
  
  .analysis-stats {
    grid-template-columns: 1fr;
  }
  
  .anomaly-summary {
    flex-direction: column;
    gap: 16px;
  }
  
  .recommendation-metrics {
    flex-direction: column;
    gap: 12px;
  }
  
  .anomaly-metrics {
    flex-direction: column;
    gap: 8px;
  }
  
  .chat-container {
    height: 300px;
  }
  
  .message-content {
    max-width: 85%;
  }
}
</style>