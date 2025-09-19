<template>
  <div class="smart-learning-container">
    <!-- 页面头部 -->
    <div class="learning-header">
      <div class="header-content">
        <div class="header-info">
          <h1 class="page-title">🚀 智能学习中心</h1>
          <p class="page-description">
            体验真实LLM驱动的AI导师与个性化学习进展追踪
          </p>
        </div>
        
        <div class="header-actions">
          <el-button 
            type="primary" 
            size="large"
            @click="openAITutor"
            class="ai-tutor-btn"
          >
            <el-icon><ChatDotRound /></el-icon>
            开启AI导师对话
          </el-button>
        </div>
      </div>
    </div>

    <!-- 核心功能展示区 -->
    <div class="feature-showcase">
      <div class="feature-grid">
        
        <!-- AI导师功能卡片 -->
        <div class="feature-card ai-tutor-card">
          <div class="card-header">
            <div class="feature-icon ai-icon">
              <el-icon><ChatDotRound /></el-icon>
            </div>
            <div class="feature-info">
              <h3>🤖 智能AI导师</h3>
              <p>真实LLM驱动，提供自然流畅的学习指导</p>
            </div>
          </div>
          
          <div class="card-content">
            <div class="ai-capabilities">
              <div class="capability-item">
                <span class="capability-icon">📝</span>
                <span>作业辅导</span>
              </div>
              <div class="capability-item">
                <span class="capability-icon">🧮</span>
                <span>数学解题</span>
              </div>
              <div class="capability-item">
                <span class="capability-icon">📚</span>
                <span>概念解释</span>
              </div>
              <div class="capability-item">
                <span class="capability-icon">💻</span>
                <span>编程指导</span>
              </div>
            </div>
            
            <div class="card-actions">
              <el-button type="primary" @click="openAITutor" class="action-btn">
                立即体验
              </el-button>
              <el-button type="text" @click="viewAIHistory">
                查看历史对话
              </el-button>
            </div>
          </div>
        </div>

        <!-- 学习进度功能卡片 -->
        <div class="feature-card progress-card">
          <div class="card-header">
            <div class="feature-icon progress-icon">
              <el-icon><TrendCharts /></el-icon>
            </div>
            <div class="feature-info">
              <h3>📊 学习进展分析</h3>
              <p>可视化学习成果，追踪知识掌握情况</p>
            </div>
          </div>
          
          <div class="card-content">
            <div class="progress-preview">
              <div class="mini-chart" ref="miniRadarChart"></div>
              <div class="progress-stats">
                <div class="stat-item">
                  <div class="stat-value">{{ (demoStats.current_level * 100).toFixed(0) }}%</div>
                  <div class="stat-label">当前掌握度</div>
                </div>
                <div class="stat-item">
                  <div class="stat-value">{{ demoStats.total_conversations }}</div>
                  <div class="stat-label">总对话次数</div>
                </div>
              </div>
            </div>
            
            <div class="card-actions">
              <el-button type="primary" @click="viewDetailedProgress" class="action-btn">
                查看详细报告
              </el-button>
              <el-button type="text" @click="downloadReport">
                导出报告
              </el-button>
            </div>
          </div>
        </div>

      </div>
    </div>

    <!-- 快速开始区域 -->
    <div class="quick-start-section">
      <h2 class="section-title">🎯 快速开始学习</h2>
      
      <div class="quick-actions-grid">
        <div class="quick-action-card" @click="startMathSession">
          <div class="action-icon">🔢</div>
          <div class="action-content">
            <h4>数学辅导</h4>
            <p>解决数学难题，掌握解题方法</p>
          </div>
        </div>
        
        <div class="quick-action-card" @click="startPhysicsSession">
          <div class="action-icon">⚡</div>
          <div class="action-content">
            <h4>物理实验</h4>
            <p>理解物理概念，探索自然规律</p>
          </div>
        </div>
        
        <div class="quick-action-card" @click="startCodingSession">
          <div class="action-icon">💻</div>
          <div class="action-content">
            <h4>编程实践</h4>
            <p>学习编程语言，开发项目技能</p>
          </div>
        </div>
        
        <div class="quick-action-card" @click="startWritingSession">
          <div class="action-icon">✍️</div>
          <div class="action-content">
            <h4>写作指导</h4>
            <p>提升写作能力，完善表达技巧</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 最近活动 -->
    <div class="recent-activity-section">
      <h2 class="section-title">📈 最近学习活动</h2>
      
      <div class="activity-timeline">
        <div 
          v-for="activity in recentActivities" 
          :key="activity.id"
          class="activity-item"
        >
          <div class="activity-time">{{ activity.time }}</div>
          <div class="activity-content">
            <div class="activity-icon">{{ activity.icon }}</div>
            <div class="activity-details">
              <h4>{{ activity.title }}</h4>
              <p>{{ activity.description }}</p>
              <div class="activity-progress" v-if="activity.progress">
                <el-progress 
                  :percentage="activity.progress" 
                  :show-text="false"
                  :stroke-width="4"
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- AI导师模态框 -->
    <AITutorModal v-model="showAITutor" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  ChatDotRound, 
  TrendCharts
} from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import AITutorModal from '@/components/ai/AITutorModal.vue'

const router = useRouter()

// 状态管理
const showAITutor = ref(false)
const miniRadarChart = ref<HTMLElement>()

// 演示数据
const demoStats = ref({
  current_level: 0.75,
  total_conversations: 42,
  improvement_rate: 0.15,
  learning_streak: 7
})

const recentActivities = ref([
  {
    id: 1,
    time: '2小时前',
    icon: '🤖',
    title: 'AI导师对话',
    description: '完成了二次方程的学习，掌握了配方法',
    progress: 85
  },
  {
    id: 2,
    time: '1天前',
    icon: '📊',
    title: '进度分析',
    description: '数学掌握度提升了12%，继续保持！',
    progress: null
  },
  {
    id: 3,
    time: '2天前',
    icon: '💻',
    title: '编程练习',
    description: '完成了Python基础语法的学习',
    progress: 92
  },
  {
    id: 4,
    time: '3天前',
    icon: '📝',
    title: '作文辅导',
    description: 'AI老师帮助优化了议论文结构',
    progress: 78
  }
])

// 方法
const openAITutor = () => {
  showAITutor.value = true
}

const viewAIHistory = () => {
  router.push('/student/ai-tutor')
}

const viewDetailedProgress = () => {
  router.push('/student/learning-progress')
}

const downloadReport = () => {
  ElMessage.success('学习报告导出功能开发中...')
}

const startMathSession = () => {
  showAITutor.value = true
  // 可以传递学科参数
}

const startPhysicsSession = () => {
  showAITutor.value = true
}

const startCodingSession = () => {
  showAITutor.value = true
}

const startWritingSession = () => {
  showAITutor.value = true
}

// 初始化迷你雷达图
const initMiniRadarChart = () => {
  if (!miniRadarChart.value) return
  
  const chart = echarts.init(miniRadarChart.value)
  const radarData = [
    { subject: '数学', level: 0.85 },
    { subject: '物理', level: 0.78 },
    { subject: '编程', level: 0.90 },
    { subject: '英语', level: 0.65 },
    { subject: '历史', level: 0.55 }
  ]
  
  const option = {
    radar: {
      indicator: radarData.map(item => ({
        name: item.subject,
        max: 1,
        color: '#718096'
      })),
      radius: '80%',
      splitNumber: 4,
      axisLine: {
        lineStyle: {
          color: '#e2e8f0'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f7fafc'
        }
      },
      axisLabel: {
        show: false
      }
    },
    series: [{
      type: 'radar',
      data: [{
        value: radarData.map(item => item.level),
        itemStyle: { 
          color: '#4299e1',
          opacity: 0.8
        },
        areaStyle: { 
          opacity: 0.2,
          color: '#4299e1'
        },
        lineStyle: {
          width: 2,
          color: '#4299e1'
        },
        symbol: 'none'
      }]
    }]
  }
  
  chart.setOption(option)
}

onMounted(() => {
  nextTick(() => {
    initMiniRadarChart()
  })
})
</script>

<style scoped>
.smart-learning-container {
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
  min-height: 100vh;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
}

/* 页面头部 */
.learning-header {
  margin-bottom: 3rem;
  padding: 2.5rem;
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  border-radius: 24px;
  color: white;
  box-shadow: 0 20px 60px rgba(79, 172, 254, 0.3);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 2rem;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 1rem 0;
  background: linear-gradient(45deg, #fff, #e2e8f0);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-description {
  font-size: 1.2rem;
  opacity: 0.9;
  margin: 0;
  max-width: 500px;
  line-height: 1.6;
}

.ai-tutor-btn {
  height: 60px;
  padding: 0 2.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.2);
  border: 2px solid rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.ai-tutor-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-3px);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.2);
}

/* 功能展示区 */
.feature-showcase {
  margin-bottom: 3rem;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 2rem;
}

.feature-card {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  border: 1px solid rgba(79, 172, 254, 0.1);
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.12);
  border-color: var(--bmi-blue);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.feature-icon {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.8rem;
  color: white;
}

.ai-icon {
  background: linear-gradient(135deg, var(--bmi-cyan), var(--bmi-light));
}

.progress-icon {
  background: linear-gradient(135deg, #48bb78, #38a169);
}

.feature-info h3 {
  margin: 0 0 0.5rem 0;
  font-size: 1.4rem;
  font-weight: 600;
  color: #2d3748;
}

.feature-info p {
  margin: 0;
  color: #718096;
  line-height: 1.5;
}

.card-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

/* AI能力展示 */
.ai-capabilities {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.capability-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background: #f8fafc;
  border-radius: 10px;
  font-weight: 500;
  color: #4a5568;
}

.capability-icon {
  font-size: 1.2rem;
}

/* 进度预览 */
.progress-preview {
  display: flex;
  align-items: center;
  gap: 2rem;
}

.mini-chart {
  width: 120px;
  height: 120px;
  flex-shrink: 0;
}

.progress-stats {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  flex: 1;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--bmi-blue);
  margin-bottom: 0.25rem;
}

.stat-label {
  color: #718096;
  font-size: 0.9rem;
}

/* 卡片操作按钮 */
.card-actions {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.action-btn {
  flex: 1;
  height: 45px;
  border-radius: 12px;
  font-weight: 600;
}

/* 快速开始区域 */
.quick-start-section {
  margin-bottom: 3rem;
}

.section-title {
  font-size: 1.8rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 2rem 0;
  text-align: center;
}

.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
}

.quick-action-card {
  background: white;
  border-radius: 16px;
  padding: 2rem;
  display: flex;
  align-items: center;
  gap: 1.5rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.06);
  border: 2px solid transparent;
}

.quick-action-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.12);
  border-color: var(--bmi-light);
}

.action-icon {
  font-size: 2.5rem;
  flex-shrink: 0;
}

.action-content h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1.2rem;
  font-weight: 600;
  color: #2d3748;
}

.action-content p {
  margin: 0;
  color: #718096;
  line-height: 1.5;
}

/* 最近活动 */
.recent-activity-section {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
}

.activity-timeline {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.activity-item {
  display: flex;
  gap: 1rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e2e8f0;
}

.activity-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.activity-time {
  font-size: 0.85rem;
  color: #718096;
  font-weight: 500;
  min-width: 80px;
  flex-shrink: 0;
}

.activity-content {
  display: flex;
  gap: 1rem;
  flex: 1;
  align-items: flex-start;
}

.activity-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.activity-details {
  flex: 1;
}

.activity-details h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1rem;
  font-weight: 600;
  color: #2d3748;
}

.activity-details p {
  margin: 0 0 1rem 0;
  color: #718096;
  line-height: 1.5;
}

.activity-progress {
  max-width: 200px;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .feature-grid {
    grid-template-columns: 1fr;
  }
  
  .progress-preview {
    flex-direction: column;
    text-align: center;
  }
  
  .ai-capabilities {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .smart-learning-container {
    padding: 1rem;
  }
  
  .learning-header {
    padding: 1.5rem;
  }
  
  .header-content {
    flex-direction: column;
    text-align: center;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .quick-actions-grid {
    grid-template-columns: 1fr;
  }
  
  .quick-action-card {
    padding: 1.5rem;
  }
  
  .card-actions {
    flex-direction: column;
  }
  
  .activity-item {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .activity-content {
    flex-direction: row;
  }
}
</style>